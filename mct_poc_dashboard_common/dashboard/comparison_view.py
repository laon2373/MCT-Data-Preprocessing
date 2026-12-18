"""기존 스크립트의 import 및 직접 실행 경로 유지."""

import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from frontend.views.comparison_view import (
    _kpi_row,
    _load_results,
    _style,
    render_comparison_view,
)

__all__ = ["_kpi_row", "_load_results", "_style", "render_comparison_view"]
