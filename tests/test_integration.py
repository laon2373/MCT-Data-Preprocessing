
import io
import json
import zipfile

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backend import config
from backend.api.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="module")
def samples():
    manifest_path = config.DATA_DIR / "manifest.json"
    labels_path = config.DATA_DIR / "labels.csv"

    assert manifest_path.exists(), (
        "합성데이터와 모델을 먼저 생성해야 합니다."
    )
    assert labels_path.exists()

    manifest = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    labels = pd.read_csv(labels_path)

    test_sessions = [
        session
        for session in manifest["sessions"]
        if session["split"] == "test"
    ]

    normal = next(
        session for session in test_sessions
        if session["anomaly_rows"] == 0
    )

    overload_ids = set(
        labels.loc[
            (labels["split"] == "test")
            & (labels["scenario"] == "overload"),
            "session_id",
        ]
    )

    overload = next(
        session for session in test_sessions
        if session["session_id"] in overload_ids
    )

    return {
        "normal": config.DATA_DIR / normal["path"],
        "overload": config.DATA_DIR / overload["path"],
    }


def test_real_model_readiness(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"

    assert response.json()["models"] == {
        "m2": "ready",
        "xgboost": "ready",
    }


@pytest.mark.parametrize(
    "scenario",
    ["normal", "overload"],
)
def test_real_m2_inference(client, samples, scenario):
    path = samples[scenario]

    response = client.post(
        "/predict/m2",
        files={
            "file": (
                path.name,
                path.read_bytes(),
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 200

    with zipfile.ZipFile(
        io.BytesIO(response.content)
    ) as archive:

        df = pd.read_csv(archive.open("df.csv"))

        summary = json.loads(
            archive.read("summary.json")
        )

        assert len(df) == 147
        assert summary["total_rows"] == len(df)

        assert df["analysis_status"].notna().all()

        alarms = df["f_pt"] | df["f_ew"]

        if scenario == "normal":
            assert not alarms.any()
            assert summary["alarm_count"] == 0
        else:
            assert alarms.any()
            assert summary["alarm_count"] > 0


@pytest.mark.parametrize(
    "scenario",
    ["normal", "overload"],
)
def test_real_xgboost_inference(client, samples, scenario):
    path = samples[scenario]

    response = client.post(
        "/predict",
        files={
            "file": (
                path.name,
                path.read_bytes(),
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["parsed_rows"] == 147
    assert result["clean_rows"] == 147
    assert result["supported_windows"] == 9
    assert result["unsupported_windows"] == 0

    threshold = result["score_policy"]["threshold"]
    score = result["score_max"]

    assert 0 <= threshold <= 1
    assert 0 <= score <= 1

    selection = json.loads(
        config.SELECTION.read_text(encoding="utf-8")
    )

    assert threshold == pytest.approx(
        float(selection["supervised"]["XGBoost"])
    )

    if scenario == "normal":
        assert score < threshold
    else:
        assert score >= threshold


def test_real_m2_zip_inference(client, samples):
    buffer = io.BytesIO()

    with zipfile.ZipFile(
        buffer, "w", zipfile.ZIP_DEFLATED
    ) as archive:
        for path in samples.values():
            archive.writestr(
                path.name,
                path.read_bytes(),
            )

    response = client.post(
        "/predict/m2",
        files={
            "file": (
                "integration.zip",
                buffer.getvalue(),
                "application/zip",
            )
        },
    )

    assert response.status_code == 200

    with zipfile.ZipFile(
        io.BytesIO(response.content)
    ) as archive:

        df = pd.read_csv(archive.open("df.csv"))

        summary = json.loads(
            archive.read("summary.json")
        )

        file_infos = json.loads(
            archive.read("file_infos.json")
        )

        assert len(df) == 294
        assert summary["total_rows"] == 294
        assert len(file_infos) == 2
        assert summary["alarm_count"] > 0
