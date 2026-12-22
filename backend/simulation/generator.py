"""세션마다 독립적인 난수로 가상 공구와 가공 주기를 구성한다."""

from datetime import timedelta
from hashlib import sha256
from random import Random

from .scenarios import CUT_SECONDS, STEP, Event

# 공구 번호, 지령 RPM, 기본 이송량, 공구 부하 가산값
CONDITIONS = ((1, 3200, 180, 4), (1, 5200, 280, 4), (2, 4200, 250, 13))
MACHINE = "가상MCT01"


def derive_seed(seed, split, session):
    key = f"mct-v1/{seed}/{split}/{session}".encode()
    return int.from_bytes(sha256(key).digest()[:8], "big")


def simulate(start, session_seed, event: Event | None = None):
    rng = Random(session_seed)
    conditions = list(CONDITIONS)
    rng.shuffle(conditions)
    selected = rng.randint(1, len(conditions))
    if event and event.block is not None:
        selected = event.block

    rows = []
    previous = 0
    x = 0
    for block, (tool, target, nominal_feed, offset) in enumerate(conditions, 1):
        rest = (
            "tool_change" if block > 1 and conditions[block - 2][0] != tool else "idle"
        )
        phases = (
            (rest, 3),
            ("accel", 4),
            ("cut", CUT_SECONDS // STEP),
            ("decel", 4),
            ("stop", 2),
        )
        for phase, count in phases:
            for tick in range(count):
                rpm = feed = command = 0
                load = 0.0
                active = False
                if phase in ("accel", "decel"):
                    up = phase == "accel"
                    command = target if up else 0
                    rpm = round(
                        target * ((tick + 1) if up else (count - tick - 1)) / count
                    )
                    load = round(3 + rpm / 800 + rng.uniform(-1, 1), 2)
                elif phase == "cut":
                    command = target
                    feed = nominal_feed + rng.randint(-8, 8)
                    rpm = target + rng.randint(-12, 12)
                    load = round(
                        6 + offset + feed * 0.08 + rpm / 950 + rng.uniform(-1.2, 1.2), 2
                    )
                    if event and selected == block:
                        elapsed = tick * STEP - event.start
                        if 0 <= elapsed < event.duration:
                            active = True
                            rpm, load = event.inject(elapsed, rpm, load)
                    x += round(feed * STEP / 60 * 10000)

                rows.append(
                    {
                        "ts": start + timedelta(seconds=len(rows) * STEP),
                        "machine": MACHINE,
                        "phase": phase,
                        "block": block,
                        "label": int(active),
                        "FEED_RATE": feed,
                        "SPINDLE_RATE": command,
                        "X_AXIS": x,
                        "Y_AXIS": block * 120000,
                        "Z_AXIS": -25000 if feed else 0,
                        "CURRENT_TOOL": tool,
                        "X LOAD": round(feed / 13),
                        "Y LOAD": round(feed / 22),
                        "Z LOAD": 7 if feed else 0,
                        "SPINDLE_LOAD": load,
                        "SPINDLE_RPM": rpm,
                        "DELTA_SPINDLE_RPM": abs(rpm - previous),
                        "status": "STATUS_RUN"
                        if phase in ("accel", "cut", "decel")
                        else "STATUS_READY",
                        "alarm": 0,
                    }
                )
                previous = rpm
    return rows
