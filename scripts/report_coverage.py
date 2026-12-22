"""Render both test coverage scopes and enforce the HTTP service gate."""

import json
from pathlib import Path

from coverage import Coverage

RESULTS = Path("qa-results")
MINIMUM = 80
# Offline jobs and Streamlit-only presentation helpers. All remain in backend.json.
NON_HTTP = (
    "backend/training/",
    "backend/simulation/",
    "backend/preprocessing/validate_mct_data.py",
    "backend/services/m2_summary.py",
    "backend/services/xgb_summary.py",
    "backend/services/pdf_report.py",
)


def summarize(scope, expected):
    data = json.loads((RESULTS / f"{scope}.json").read_text(encoding="utf-8"))
    files = {Path(name).as_posix() for name in data["files"]}
    if not data["meta"]["branch_coverage"] or files != expected:
        raise SystemExit(f"{scope}: check branch tracking and file set: {files ^ expected}")

    totals = data["totals"]
    lines, branches = totals["num_statements"], totals["num_branches"]
    hits, taken = totals["covered_lines"], totals["covered_branches"]
    print(
        f"{scope} ({len(files)} files): "
        f"statements {hits}/{lines} ({hits / lines:.2%}), "
        f"branches {taken}/{branches} ({taken / branches:.2%}), "
        f"combined {(hits + taken) / (lines + branches):.2%}"
    )
    return hits + taken, lines + branches


def main():
    sources = {path.as_posix() for path in Path("backend").rglob("*.py")}
    summarize("backend", sources)
    core = {name for name in sources if not name.startswith(NON_HTTP)}
    cov = Coverage(config_file=".coveragerc")
    cov.load()
    cov.html_report(include=sorted(core), directory=str(RESULTS / "core-html"))
    cov.json_report(include=sorted(core), outfile=str(RESULTS / "core.json"))
    covered, possible = summarize("core", core)
    if 100 * covered < MINIMUM * possible:
        raise SystemExit(f"Core service coverage below {MINIMUM}%")


if __name__ == "__main__":
    main()
