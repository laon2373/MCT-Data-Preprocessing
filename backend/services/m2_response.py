import io
import json
import os
import tempfile
import zipfile
from pathlib import Path

import pandas as pd

M2_RESPONSE_COLUMNS = [
    "ts",
    "machine",
    "analysis_status",
    "status",
    "state",
    "tool",
    "feed",
    "srate",
    "sload",
    "rpm",
    "band",
    "ms",
    "ss",
    "zload",
    "ewma",
    "novel",
    "f_pt",
    "f_ew",
    "f_m3",
]


def _zip_write_dataframe(
    archive: zipfile.ZipFile,
    filename: str,
    df: pd.DataFrame,
):
    """큰 DataFrame을 ZIP 안의 CSV로 스트리밍 저장."""
    with archive.open(filename, "w") as raw:
        with io.TextIOWrapper(
            raw,
            encoding="utf-8",
            newline="",
        ) as text:
            df.to_csv(text, index=False)


def _build_m2_response_zip(result: dict) -> Path:
    fd, temp_name = tempfile.mkstemp(suffix=".m2result.zip")
    os.close(fd)
    temp_path = Path(temp_name)

    try:
        _write_result(temp_path, result)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise
    return temp_path


def _write_result(temp_path, result):
    df = result["df"].copy()

    keep = [column for column in M2_RESPONSE_COLUMNS if column in df.columns]

    with zipfile.ZipFile(
        temp_path,
        mode="w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=6,
    ) as archive:
        _zip_write_dataframe(
            archive,
            "df.csv",
            df[keep],
        )
        _zip_write_dataframe(
            archive,
            "alarms.csv",
            result["alarms"],
        )
        _zip_write_dataframe(
            archive,
            "novel.csv",
            result["novel"],
        )
        _zip_write_dataframe(
            archive,
            "events.csv",
            result["events"],
        )
        _zip_write_dataframe(
            archive,
            "daily.csv",
            result["daily"],
        )

        archive.writestr(
            "meta.json",
            json.dumps(
                result.get("meta", {}),
                ensure_ascii=False,
                default=str,
            ),
        )
        archive.writestr(
            "summary.json",
            json.dumps(
                result.get("summary", {}),
                ensure_ascii=False,
                default=str,
            ),
        )
        archive.writestr(
            "file_infos.json",
            json.dumps(
                result.get("file_infos", []),
                ensure_ascii=False,
                default=str,
            ),
        )
