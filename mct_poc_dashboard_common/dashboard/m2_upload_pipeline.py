"""기존 스크립트의 import 및 직접 실행 경로 유지."""

import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from backend.inference.m2.pipeline import (
    _parse_one_log_path,
    analyze_uploaded_file,
    clean_to_m2_schema,
    parse_uploaded_file,
    parse_uploaded_log,
    parse_uploaded_zip,
    run_m2_inference_from_clean,
)
from backend.inference.m2.tables import (
    episodes,
    make_alarm_table,
    make_daily_table,
    make_event_table,
    make_novel_table,
)
from backend.config import ARTIFACT_PATH
from backend.preprocessing.archives import MAX_ZIP_FILES, MAX_ZIP_UNCOMPRESSED_BYTES

__all__ = [
    "_parse_one_log_path",
    "analyze_uploaded_file",
    "clean_to_m2_schema",
    "parse_uploaded_file",
    "parse_uploaded_log",
    "parse_uploaded_zip",
    "run_m2_inference_from_clean",
    "episodes",
    "make_alarm_table",
    "make_novel_table",
    "make_event_table",
    "make_daily_table",
    "ARTIFACT_PATH",
    "MAX_ZIP_FILES",
    "MAX_ZIP_UNCOMPRESSED_BYTES",
]
