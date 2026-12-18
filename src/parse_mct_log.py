"""기존 스크립트의 import 및 직접 실행 경로 유지."""

import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.preprocessing.parse_mct_log import (
    DATA_DIR,
    FIELDNAMES,
    KEY_MAPPING,
    LOG_PATTERN,
    OUTPUT_DIR,
    OUTPUT_FILE,
    PROJECT_DIR,
    STATUS_PATTERN,
    clean_numeric_value,
    main,
    parse_log_file,
    parse_raw_log,
    parse_status,
)

__all__ = [
    "clean_numeric_value",
    "main",
    "parse_log_file",
    "parse_raw_log",
    "parse_status",
    "PROJECT_DIR",
    "DATA_DIR",
    "OUTPUT_DIR",
    "OUTPUT_FILE",
    "LOG_PATTERN",
    "STATUS_PATTERN",
    "KEY_MAPPING",
    "FIELDNAMES",
]

if __name__ == "__main__":
    main()
