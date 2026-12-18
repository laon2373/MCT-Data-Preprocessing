"""Compatibility imports for analysis scripts."""

import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.inference.xgboost.features import (
    LOAD_EPS,
    RPM_ERROR_EPS,
    RPM_STD_EPS,
    apply_tool_baseline,
    calculate_base_features,
)
from backend.inference.xgboost.pipeline import (
    BASELINE_PATH,
    FEATURE_COLUMNS_PATH,
    MODEL_PATH,
    load_model_artifacts,
    predict_windows,
    run_inference,
)
from backend.preprocessing.build_clean_dataset import prepare_clean_data
from backend.preprocessing.parse_mct_log import parse_raw_log
from backend.preprocessing.windows import (
    INTERVAL_THRESHOLD_SECONDS,
    MIN_WINDOW_SAMPLES,
    build_one_minute_windows,
    extract_cutting_segments,
    filter_valid_windows,
)
from backend.config import MODELS_DIR, PROJECT_ROOT

__all__ = [
    "apply_tool_baseline",
    "calculate_base_features",
    "LOAD_EPS",
    "RPM_STD_EPS",
    "RPM_ERROR_EPS",
    "BASELINE_PATH",
    "FEATURE_COLUMNS_PATH",
    "MODEL_PATH",
    "load_model_artifacts",
    "predict_windows",
    "run_inference",
    "prepare_clean_data",
    "parse_raw_log",
    "build_one_minute_windows",
    "extract_cutting_segments",
    "filter_valid_windows",
    "MIN_WINDOW_SAMPLES",
    "INTERVAL_THRESHOLD_SECONDS",
    "PROJECT_ROOT",
    "MODELS_DIR",
]
