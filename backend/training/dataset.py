"""Build aligned sensor and target tables from newly generated sessions only."""

import json
from hashlib import sha256
from pathlib import Path

import pandas as pd

from backend.inference.m2 import pipeline_core as core
from backend.inference.m2.pipeline import clean_to_m2_schema
from backend.inference.xgboost.features import calculate_base_features
from backend.preprocessing.build_clean_dataset import prepare_clean_data
from backend.preprocessing.parse_mct_log import parse_raw_log
from backend.preprocessing.windows import (
    build_one_minute_windows,
    extract_cutting_segments,
    filter_valid_windows,
)
from backend.simulation.export import generate

FEATURES = [
    "rpm_mean",
    "rpm_std",
    "rpm_min",
    "rpm_max",
    "rpm_range",
    "load_mean",
    "load_std",
    "load_max",
    "rpm_error_mean",
    "rpm_error_std",
    "rpm_error_absmax",
    "load_vs_normal",
    "rpm_std_vs_normal",
    "rpm_error_vs_normal",
]
KEY = ["source_segment_id", "window_id"]
TIME = "%Y-%m-%d %H:%M:%S,%f"


def write_json(path, data):
    with path.open("x", encoding="utf-8") as out:
        json.dump(data, out, ensure_ascii=False, indent=2, allow_nan=False)


def make_data(root: Path, seed, cycles):
    folder = root / "data"
    manifest = generate(folder, seed, cycles, qa=False)
    return audit(root, manifest)


def audit(root, manifest):
    folder = root / "data"
    sessions = pd.DataFrame(manifest["sessions"])
    labels = pd.read_csv(folder / "labels.csv", dtype={"session_seed": str})
    labels["timestamp"] = pd.to_datetime(labels.timestamp, format=TIME)
    sessions["sha256"] = [
        sha256((folder / path).read_bytes()).hexdigest() for path in sessions.path
    ]
    if (
        manifest["qa"]
        or not sessions.baseline.eq(
            (sessions.split == "train") & (sessions.anomaly_rows == 0)
        ).all()
    ):
        raise ValueError("QA or invalid baseline selection")
    if any(
        sessions[k].duplicated().any() for k in ["session_id", "session_seed", "sha256"]
    ):
        raise ValueError("Duplicate session, random stream or LOG")
    bounds = labels.groupby("split").timestamp.agg(["min", "max"])
    if labels.timestamp.duplicated().any() or not (
        bounds.loc["train", "max"] < bounds.loc["validation", "min"]
        and bounds.loc["validation", "max"] < bounds.loc["test", "min"]
    ):
        raise ValueError("Split times overlap")
    if len(labels) != sessions.rows.sum() or set(labels.session_id) != set(
        sessions.session_id
    ):
        raise ValueError("Session manifest mismatch")
    sessions.to_csv(root / "sessions.csv", index=False)
    return sessions, labels


def _session(path, meta, targets):
    raw, n, skipped = parse_raw_log(path)
    clean = prepare_clean_data(raw)
    df = core.classify(clean_to_m2_schema(clean)).set_index("ts", drop=False)
    targets = targets.set_index("timestamp")
    if (
        skipped
        or n != meta.rows
        or len(df) != n
        or not df.index.equals(targets.index)
        or not targets.split.eq(meta.split).all()
        or not targets.machine.eq(df.machine).all()
        or targets.label.sum() != meta.anomaly_rows
        or not targets.session_seed.eq(str(meta.session_seed)).all()
    ):
        raise ValueError(f"Misaligned session {meta.session_id}")
    start = pd.to_datetime(targets.anomaly_start, format=TIME).min()
    end = pd.to_datetime(targets.anomaly_end, format=TIME).max()
    if not targets.label.eq((targets.index >= start) & (targets.index < end)).all():
        raise ValueError("Injection boundaries disagree")
    segmented = extract_cutting_segments(clean)
    rows, windows = build_one_minute_windows(segmented)
    rows, windows, excluded = filter_valid_windows(rows, windows)
    if len(excluded) or not windows.sample_count.eq(12).all():
        raise ValueError("Expected complete 12-sample simulation windows")
    features = calculate_base_features(rows, windows)
    rows = rows.merge(
        features[KEY].assign(wid=range(len(features))), on=KEY, validate="many_to_one"
    )
    cuts = df.loc[rows.timestamp].copy().reset_index(drop=True)
    cuts["wid"] = rows.wid.to_numpy()
    truth = targets.loc[rows.timestamp]
    cuts["y"] = truth.label.to_numpy()
    cuts["kind"] = truth.scenario.to_numpy()
    if cuts.y.sum() != meta.anomaly_rows:
        raise ValueError("Injected samples missing from cutting windows")
    features["wid"] = features.index
    features["y"] = cuts.groupby("wid").y.max()
    features["kind"] = features.wid.map(
        cuts[cuts.y == 1].groupby("wid").kind.first()
    ).fillna("normal")
    features["ts"] = features.window_start + pd.Timedelta(seconds=60)
    for table in (cuts, features):
        table["sid"] = meta.session_id
        table["baseline"] = meta.baseline
        table["onset"] = start
    return cuts, features


def prepare(root, sessions, labels, split):
    records = [
        _session(root / "data" / s.path, s, labels[labels.session_id == s.session_id])
        for s in sessions[sessions.split == split].itertuples()
    ]
    cuts, windows = [pd.concat(part, ignore_index=True) for part in zip(*records)]
    if windows.duplicated(["sid", "wid"]).any():
        raise ValueError("Duplicate window")
    # Compare complete sensor sequences independently of timestamps and session names.
    sensors = ["feed", "srate", "sload", "rpm", "drpm", "tool"]
    hashes = cuts.groupby("sid")[sensors].apply(
        lambda g: sha256(g.to_numpy(dtype="<f8").tobytes()).hexdigest()
    )
    return cuts, windows, hashes


def tool_baseline(windows):
    return (
        windows[windows.baseline]
        .groupby("current_tool")
        .agg(
            load_center=("load_mean", "median"),
            rpm_std_center=("rpm_std", "median"),
            rpmerr_center=("rpm_error_mean", "median"),
            rpmerr_tol=("rpm_error_mean", lambda x: (x - x.median()).abs().median()),
        )
        .reset_index()
    )
