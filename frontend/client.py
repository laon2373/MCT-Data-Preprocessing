from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import pandas as pd
import requests

from backend.config import API_BASE
from backend.preprocessing.archives import open_logs
from backend.services.xgb_summary import aggregate_zip_results

API_URL = API_BASE + "/predict"
M2_API_URL = API_BASE + "/predict/m2"


def _post(url, filename, file_bytes, mime, timeout, prefix=""):
    response = requests.post(
        url, files={"file": (filename, file_bytes, mime)}, timeout=timeout
    )
    if response.status_code != 200:
        detail = response.text
        try:
            detail = response.json().get("detail", detail)
        except (ValueError, AttributeError):
            pass
        raise RuntimeError(f"{prefix}HTTP {response.status_code} - {detail}")
    return response


def api_predict_log(filename, file_bytes):
    return _post(
        API_URL, filename, file_bytes, "text/plain", 300, f"{filename}: "
    ).json()


def api_predict_m2(filename, file_bytes):
    response = _post(M2_API_URL, filename, file_bytes, "application/octet-stream", 1800)
    try:
        archive = zipfile.ZipFile(io.BytesIO(response.content))
    except zipfile.BadZipFile as exc:
        raise RuntimeError(
            "FastAPI가 반환한 M2* 결과 파일을 읽을 수 없습니다."
        ) from exc

    with archive:
        df = pd.read_csv(
            archive.open("df.csv"),
            converters={"machine": str},
            parse_dates=["ts"],
            low_memory=False,
        )
        alarms = pd.read_csv(
            archive.open("alarms.csv"),
            converters={"machine": str},
            parse_dates=["시작", "종료"],
        )
        novel = pd.read_csv(
            archive.open("novel.csv"),
            converters={"machine": str},
            parse_dates=["시작", "종료"],
        )
        events = pd.read_csv(
            archive.open("events.csv"),
            converters={"machine": str},
            parse_dates=["시각"],
        )
        daily = pd.read_csv(
            archive.open("daily.csv"),
            parse_dates=["date"],
        )

        meta = json.loads(archive.read("meta.json").decode("utf-8"))
        summary = json.loads(archive.read("summary.json").decode("utf-8"))
        file_infos = json.loads(archive.read("file_infos.json").decode("utf-8"))

    for column in ["novel", "f_pt", "f_ew", "f_m3"]:
        if column not in df.columns:
            continue

        if df[column].dtype == object:
            df[column] = (
                df[column]
                .astype(str)
                .str.lower()
                .map(
                    {
                        "true": True,
                        "false": False,
                        "1": True,
                        "0": False,
                    }
                )
                .fillna(False)
            )
        else:
            df[column] = df[column].fillna(False).astype(bool)

    return {
        "df": df,
        "alarms": alarms,
        "novel": novel,
        "events": events,
        "daily": daily,
        "meta": meta,
        "summary": summary,
        "file_infos": file_infos,
    }


def analyze_zip(uploaded_bytes, notify):
    with open_logs(uploaded_bytes) as (archive, members):
        results = []
        for index, info in enumerate(members, 1):
            name = Path(info.filename).name
            notify(index, len(members), name)
            with archive.open(info) as source:
                results.append(api_predict_log(name, source.read()))
            notify(index, len(members), None)
    return aggregate_zip_results(results)


def model_health():
    """A 503 still carries the readiness of each individual model."""
    try:
        response = requests.get(API_BASE + "/health", timeout=5)
        if response.status_code in (200, 503):
            models = response.json()["models"]
            if isinstance(models, dict):
                return models
    except (requests.RequestException, ValueError, KeyError, TypeError):
        pass
    return {}
