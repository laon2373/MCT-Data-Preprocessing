"""Evaluate a separate, weaker injection schedule without changing the frozen selection."""

import argparse
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from threadpoolctl import threadpool_limits

from backend.inference.xgboost.features import apply_tool_baseline
from backend.simulation.export import generate, save_group
from backend.simulation.scenarios import Event

from .dataset import audit, prepare, write_json
from .evaluation import evaluate
from .models import SUP, UNSUP, predict, reload_all
from .report import comparison

PROJECT = Path(__file__).resolve().parents[2]
EVENTS = {
    name: Event(name, start, duration, 0.25)
    for name, start, duration in [
        ("overload", 50, 30),
        ("rpm_instability", 55, 30),
        ("rpm_error", 85, 40),
        ("degradation", 20, 80),
        ("breakage", 105, 20),
        ("spike", 25, 5),
    ]
}


def shifted_data(root):
    target = root / "data"
    target.mkdir()
    with TemporaryDirectory(dir=root) as tmp:
        src = Path(tmp) / "original"
        manifest = generate(src, 137, (1, 1, 8), EVENTS)
        manifest["dataset_id"] += "-2042"
        manifest["transform"] = {"year_offset": 2, "id_prefix": "r"}
        groups = {}
        for s in manifest["sessions"]:
            name = Path(s["path"])
            payload = (src / name).read_bytes().replace(b"2040-", b"2042-")
            new_name = "r" + name.name
            groups.setdefault(name.parent, []).append((new_name, payload))
            s["path"] = (name.parent / new_name).as_posix()
            s["session_id"] = "r" + s["session_id"]
        for folder, logs in groups.items():
            save_group(target / folder, logs)
        labels = pd.read_csv(src / "labels.csv", dtype={"session_seed": str})
        labels["dataset_id"] = manifest["dataset_id"]
        labels["session_id"] = "r" + labels.session_id
        for key in ["timestamp", "anomaly_start", "anomaly_end"]:
            labels[key] = labels[key].str.replace("2040-", "2042-", regex=False)
        labels.to_csv(target / "labels.csv", index=False)
    write_json(target / "manifest.json", manifest)
    return audit(root, manifest)


def run(base):
    frozen = json.loads((base / "selection.json").read_text(encoding="utf8"))
    root = base / "stress"
    root.mkdir()
    shutil.copyfile(PROJECT / "docs/phase4-stress.md", root / "plan.md")
    sessions, labels = shifted_data(root)
    old = pd.read_csv(base / "sessions.csv", dtype={"session_seed": str})
    for key in ["session_seed", "session_id", "sha256"]:
        if set(old[key]) & set(sessions[key].astype(str)):
            raise ValueError(f"Overlap: {key}")
    if labels.timestamp.min() <= pd.to_datetime(
        pd.read_csv(base / "data/labels.csv").timestamp.max(),
        format="%Y-%m-%d %H:%M:%S,%f",
    ):
        raise ValueError("Timestamp overlap")
    cuts, windows, hashes = prepare(root, sessions, labels, "test")
    if hashes.duplicated().any() or set(hashes) & set(
        pd.read_csv(base / "sensor_hashes.csv").sensor_sha256
    ):
        raise ValueError("Sensor overlap")
    hashes.rename("sensor_sha256").to_csv(root / "sensor_hashes.csv")
    directory = base / "models"
    models = reload_all(directory)
    baseline = pd.read_csv(
        directory / "train_normal_baseline.csv", float_precision="round_trip"
    )
    features = apply_tool_baseline(windows, baseline)
    outputs = {
        name: predict(name, models[name], features if name in SUP else cuts)
        for name in UNSUP + SUP
    }
    metrics, details = evaluate(root, "stress", outputs, windows, frozen["supervised"])
    metrics.to_csv(root / "metrics.csv", index=False)
    details.to_csv(root / "by_type.csv", index=False)
    comparison(base)
    print(
        metrics.query("unit=='window'")[
            ["model", "coverage", "f1", "overall_recall", "fpr"]
        ]
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="phase4")
    args = parser.parse_args()
    base = (PROJECT / "output" / args.run).resolve()
    if (
        base.parent != (PROJECT / "output").resolve()
        or not (base / "checks.json").is_file()
    ):
        parser.error("Use a locally generated, verified experiment directory")
    with threadpool_limits(limits=1):
        run(base)
