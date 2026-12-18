"""기존 스크립트의 import 및 직접 실행 경로 유지."""

import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.preprocessing.validate_mct_data import (
    INPUT_FILE,
    NUMERIC_COLUMNS,
    PROJECT_DIR,
    REPORT_DIR,
    main,
)

__all__ = ["main", "PROJECT_DIR", "INPUT_FILE", "REPORT_DIR", "NUMERIC_COLUMNS"]

if __name__ == "__main__":
    main()
