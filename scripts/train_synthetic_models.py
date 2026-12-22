"""Run a fresh synthetic experiment. Existing output directories are never reused."""

import argparse
import platform
import shutil
import subprocess
import sys
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import pandas as pd
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))

from backend.inference.xgboost.features import apply_tool_baseline
from backend.training.dataset import FEATURES, make_data, prepare, write_json
from backend.training.evaluation import evaluate, select, tune
from backend.training.models import SUP, UNSUP, fit_all, predict, reload_all
from backend.training.report import render


def infer(models, frames, baseline, split, times):
    cuts, windows = frames
    features = apply_tool_baseline(windows, baseline)
    predictions = {}
    for name in UNSUP + SUP:
        start = perf_counter()
        predictions[name] = predict(
            name, models[name], features if name in SUP else cuts
        )
        times[name][split + "_s"] = perf_counter() - start
    features["anomaly_score"] = predictions["XGBoost"].score
    return predictions, features


def compare(reference, other):
    for name in reference:
        pd.testing.assert_frame_equal(reference[name], other[name], check_exact=True)


def calibration(models):
    return {
        name: (
            {str(k): v[1] for k, v in models[name].items()}
            if name == "ContextIF"
            else models[name]["thr"]
            if name == "M2"
            else models[name][1]
        )
        for name in UNSUP
    }


def run(root, seed, cycles):
    root.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(ROOT / "docs/experiment-plan.md", root / "plan.md")
    write_json(
        root / "config.json",
        {
            "seed": seed,
            "cycles": cycles,
            "features": FEATURES,
            "python": platform.python_version(),
            "versions": {
                p: version(p)
                for p in [
                    "numpy",
                    "pandas",
                    "scikit-learn",
                    "joblib",
                    "xgboost",
                    "plotly",
                ]
            },
            "plan_sha256": sha256((root / "plan.md").read_bytes()).hexdigest(),
        },
    )
    sessions, labels = make_data(root, seed, cycles)
    frames = {}
    fingerprints = []
    distribution = []
    for split in ("train", "validation", "test"):
        cuts, windows, hashes = prepare(root, sessions, labels, split)
        fingerprints.append(hashes)
        frames[split] = cuts, windows
        for unit, d in [
            (
                "all",
                labels[labels.split == split].rename(
                    columns={"label": "y", "session_id": "sid"}
                ),
            ),
            ("cut", cuts),
            ("window", windows),
        ]:
            distribution.append(
                {
                    "split": split,
                    "unit": unit,
                    "sessions": d.sid.nunique(),
                    "total": len(d),
                    "normal": int((d.y == 0).sum()),
                    "positive": int(d.y.sum()),
                }
            )
    fingerprints = pd.concat(fingerprints)
    if fingerprints.duplicated().any():
        raise ValueError("Duplicate session sensor sequence")
    fingerprints.rename("sensor_sha256").to_csv(root / "sensor_hashes.csv")
    print("Split and session checks complete", flush=True)
    folder = root / "models"
    folder.mkdir()
    models, baseline, train_times = fit_all(folder, frames["train"], seed)
    times = {
        name: {"model": name, "fit_s": value} for name, value in train_times.items()
    }
    validation, features = infer(
        models, frames["validation"], baseline, "validation", times
    )
    features.to_csv(root / "validation_features.csv", index=False)
    thresholds, grid = tune(validation)
    grid.to_csv(root / "threshold_grid.csv", index=False)
    val, types = evaluate(
        root, "validation", validation, frames["validation"][1], thresholds
    )
    selection = select(val)
    write_json(
        root / "selection.json",
        {
            "winners": selection,
            "supervised": thresholds,
            "reference": calibration(models),
        },
    )
    val.to_csv(root / "validation.csv", index=False)
    print("Validation selection locked", selection, flush=True)

    loaded = reload_all(folder)
    restored = pd.read_csv(
        folder / "train_normal_baseline.csv", float_precision="round_trip"
    )
    compare(
        validation, infer(loaded, frames["validation"], restored, "reload", times)[0]
    )
    with TemporaryDirectory(dir=root) as tmp:
        replay = Path(tmp)
        ss, ll = make_data(replay, seed, cycles)
        pd.testing.assert_frame_equal(sessions, ss)
        pd.testing.assert_frame_equal(labels, ll)
        train = prepare(replay, ss, ll, "train")[:2]
        other, other_base, _ = fit_all(replay, train, seed)
        compare(
            validation,
            infer(other, frames["validation"], other_base, "replay", times)[0],
        )
        if calibration(other) != calibration(models):
            raise ValueError("Calibration replay differs")
    write_json(
        root / "checks.json",
        {
            "unique_sessions": len(sessions),
            "unique_timestamps": len(labels),
            "unique_log_hashes": sessions.sha256.nunique(),
            "unique_sensor_sequences": fingerprints.nunique(),
            "baseline_sessions": int(sessions.baseline.sum()),
            "same_seed_validation": list(validation),
            "reload_validation": list(validation),
        },
    )
    subprocess.run(
        [sys.executable, "-m", "backend.training.verify", str(root)],
        cwd=ROOT,
        check=True,
    )
    print("Replay and production inference verified", flush=True)
    test, _ = infer(loaded, frames["test"], restored, "test", times)
    final, final_types = evaluate(root, "test", test, frames["test"][1], thresholds)
    metrics = pd.concat([val, final], ignore_index=True)
    details = pd.concat([types, final_types], ignore_index=True)
    timing = pd.DataFrame(times.values())
    counts = pd.DataFrame(distribution)
    for name, table in [
        ("test", final),
        ("metrics", metrics),
        ("by_type", details),
        ("timing", timing),
        ("distribution", counts),
    ]:
        table.to_csv(root / (name + ".csv"), index=False)
    render(root, metrics, details, selection, counts, timing)
    print(root / "report.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--run", default="phase4", help="New directory name below output/"
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--cycles", type=int, nargs=3, default=[16, 8, 8])
    args = parser.parse_args()
    if not args.run or args.run in (".", "..") or Path(args.run).name != args.run:
        parser.error("Use a simple directory name")
    target = ROOT / "output" / args.run
    if target.exists():
        parser.error(f"Already exists: {target}")
    with threadpool_limits(limits=1):
        run(target, args.seed, tuple(args.cycles))
