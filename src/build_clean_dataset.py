"""기존 스크립트의 import 및 직접 실행 경로 유지."""

import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.preprocessing.build_clean_dataset import (
    INPUT_PATH,
    INTERVAL_THRESHOLD_SECONDS,
    OUTPUT_PATH,
    PROJECT_DIR,
    main,
    prepare_clean_data,
)

__all__ = [
    "main",
    "prepare_clean_data",
    "PROJECT_DIR",
    "INPUT_PATH",
    "OUTPUT_PATH",
    "INTERVAL_THRESHOLD_SECONDS",
]

if __name__ == "__main__":
    main()
