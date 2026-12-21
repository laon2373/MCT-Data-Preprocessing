"""기존 스크립트의 import 및 직접 실행 경로 유지."""

import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from backend.inference.m2.pipeline_core import (
    CF,
    GAP_RPM,
    PERSIST_K,
    Q,
    classify,
    fit_stats,
    fit_thresholds,
    flag_channels,
    is_novel,
    load_artifacts,
    lookup,
    order_measurements,
    persist,
    robust,
    save_artifacts,
    score_steady,
    train_mask,
)

__all__ = [
    "CF",
    "GAP_RPM",
    "PERSIST_K",
    "Q",
    "classify",
    "fit_stats",
    "fit_thresholds",
    "flag_channels",
    "is_novel",
    "load_artifacts",
    "lookup",
    "order_measurements",
    "persist",
    "robust",
    "save_artifacts",
    "score_steady",
    "train_mask",
]
