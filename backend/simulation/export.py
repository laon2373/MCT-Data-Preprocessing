"""CP949 센서 로그와 UTF-8 정답을 서로 다른 파일로 내보낸다."""

import csv
import json
from dataclasses import asdict
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from random import Random
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .generator import derive_seed, simulate
from .scenarios import DEFAULTS, QA_CASES, STEP, corrupt

SENSORS = (
    "FEED_RATE",
    "SPINDLE_RATE",
    "X_AXIS",
    "Y_AXIS",
    "Z_AXIS",
    "CURRENT_TOOL",
    "X LOAD",
    "Y LOAD",
    "Z LOAD",
    "SPINDLE_LOAD",
    "SPINDLE_RPM",
    "DELTA_SPINDLE_RPM",
)
LABEL_COLUMNS = (
    "dataset_id",
    "split",
    "session_id",
    "machine",
    "timestamp",
    "phase",
    "block",
    "tool",
    "command_rpm",
    "scenario",
    "label",
    "anomaly_start",
    "anomaly_end",
    "strength",
    "seed",
    "session_seed",
)


def stamp(ts):
    return ts.strftime("%Y-%m-%d %H:%M:%S,%f")[:-3]


def encode_log(rows):
    lines = []
    for row in rows:
        prefix = f"{stamp(row['ts'])} [{row['machine']}] "
        for name in SENSORS:
            value = row[name]
            unit = "%" if name.endswith("LOAD") and value != "" else ""
            lines.append(f"{prefix}{name}: {value}{unit}\r\n")
        lines.append(
            f"{prefix}STATUS: {row['status']}, AUT_MODE: 1, RUN_MODE: 1, "
            f"EMERGENCY: 0, ALARM: {row['alarm']}, ERROR_MESSAGE: -\r\n"
        )
    return "".join(lines).encode("cp949")


def save_group(directory, logs):
    directory.mkdir(parents=True)
    with ZipFile(directory.with_suffix(".zip"), "x") as archive:
        for filename, data in logs:
            (directory / filename).write_bytes(data)
            # ZIP에 현재 시각, OS, 실제 파일 경로를 기록하지 않는다.
            info = ZipInfo(filename, (2000, 1, 1, 0, 0, 0))
            info.create_system = 0
            archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=6)


def generate(
    output: Path, seed: int, counts: tuple[int, int, int], events=None, qa=False
):
    """split별 cycle 수를 받아 새 디렉터리에만 기록한다."""
    events = DEFAULTS if events is None else events
    if len(counts) != 3 or any(not 1 <= n <= 16 for n in counts):
        raise ValueError("각 split의 cycle 수는 1~16입니다.")
    if events.keys() != DEFAULTS.keys():
        raise ValueError("여섯 가지 이상 설정이 필요합니다.")
    for kind, event in events.items():
        event.validate()
        if kind != event.kind:
            raise ValueError(kind)
    config = {
        "version": 1,
        "seed": seed,
        "cycles": counts,
        "step_seconds": STEP,
        "events": [asdict(events[k]) for k in DEFAULTS],
    }
    dataset_id = (
        "sim-" + sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()[:16]
    )
    output.mkdir(parents=True, exist_ok=False)
    sessions = []
    with (output / "labels.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(LABEL_COLUMNS)
        for index, (split, cycles) in enumerate(
            zip(("train", "validation", "test"), counts)
        ):
            start = datetime(2040, 1 + index, 1, 8)
            schedule = ([None, *[events[k] for k in DEFAULTS]]) * cycles
            Random(derive_seed(seed, split, "schedule")).shuffle(schedule)
            groups = {"normal": [], "anomaly": []}
            for i, event in enumerate(schedule):
                sid = f"s{index + 1}{i:04d}"
                child = derive_seed(seed, split, sid)
                rows = simulate(start + timedelta(hours=i), child, event)
                group = "anomaly" if event else "normal"
                filename = sid + ".log"
                groups[group].append((filename, encode_log(rows)))
                active = [r["ts"] for r in rows if r["label"]]
                begin = stamp(active[0]) if active else ""
                end = stamp(active[-1] + timedelta(seconds=STEP)) if active else ""
                sessions.append(
                    {
                        "session_id": sid,
                        "split": split,
                        "session_seed": child,
                        "path": f"{split}/{group}/{filename}",
                        "rows": len(rows),
                        "anomaly_rows": len(active),
                        "baseline": split == "train" and not event,
                    }
                )
                for row in rows:
                    injected = row["label"]
                    writer.writerow(
                        (
                            dataset_id,
                            split,
                            sid,
                            row["machine"],
                            stamp(row["ts"]),
                            row["phase"],
                            row["block"],
                            row["CURRENT_TOOL"],
                            row["SPINDLE_RATE"],
                            event.kind if injected else "normal",
                            injected,
                            begin if injected else "",
                            end if injected else "",
                            event.strength if injected else 0,
                            seed,
                            child,
                        )
                    )
            for group, logs in groups.items():
                save_group(output / split / group, logs)

    quality = []
    if qa:
        logs = []
        for i, case in enumerate(QA_CASES):
            child = derive_seed(seed, "qa", case)
            rows = simulate(datetime(2041, 1, i + 1, 8), child)
            damaged = corrupt(rows, case)
            logs.append((case + ".log", encode_log(damaged)))
            quality.append({"case": case, "session_seed": child, "rows": len(damaged)})
        save_group(output / "qa", logs)
    manifest = {
        "dataset_id": dataset_id,
        "config": config,
        "sessions": sessions,
        "qa": quality,
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return manifest
