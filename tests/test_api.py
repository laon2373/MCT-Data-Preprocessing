
import io
import json
import zipfile

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backend.api import main as api


@pytest.fixture
def client():
    with TestClient(api.app) as test_client:
        yield test_client


@pytest.fixture
def ready_models(monkeypatch):
    policy = {
        "threshold": 0.95,
        "p95": 0.003,
        "p99": 0.004,
    }

    def fake_check_model(name):
        return {} if name == "m2" else policy

    monkeypatch.setattr(api, "check_model", fake_check_model)

    return policy


@pytest.mark.parametrize(
    "m2_ready, xgb_ready, expected_status",
    [
        (True, True, 200),
        (True, False, 503),
        (False, True, 503),
        (False, False, 503),
    ],
)
def test_health_status(
    client, monkeypatch, m2_ready, xgb_ready, expected_status
):
    states = {
        "m2": m2_ready,
        "xgboost": xgb_ready,
    }

    monkeypatch.setattr(
        api,
        "check_model",
        lambda name: {} if states[name] else None,
    )

    response = client.get("/health")

    assert response.status_code == expected_status

    body = response.json()

    assert body["models"]["m2"] == (
        "ready" if m2_ready else "unavailable"
    )
    assert body["models"]["xgboost"] == (
        "ready" if xgb_ready else "unavailable"
    )
    assert body["status"] == (
        "ok" if expected_status == 200 else "not_ready"
    )


@pytest.mark.parametrize(
    "endpoint",
    ["/predict", "/predict/m2"],
)
def test_missing_upload(client, endpoint):
    response = client.post(endpoint)

    assert response.status_code == 422


@pytest.mark.parametrize(
    "endpoint, filename",
    [
        ("/predict", "test.txt"),
        ("/predict", "test.zip"),
        ("/predict/m2", "test.txt"),
    ],
)
def test_unsupported_extension(client, endpoint, filename):
    response = client.post(
        endpoint,
        files={
            "file": (
                filename,
                b"test",
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 400


@pytest.mark.parametrize(
    "endpoint",
    ["/predict", "/predict/m2"],
)
def test_empty_upload(
    client, ready_models, monkeypatch, endpoint
):
    calls = []

    def fake_analyze(*args):
        calls.append(args)
        return {}

    monkeypatch.setattr(api, "analyze_log", fake_analyze)
    monkeypatch.setattr(
        api, "analyze_m2_uploaded", fake_analyze
    )

    response = client.post(
        endpoint,
        files={
            "file": (
                "empty.log",
                b"",
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 400
    assert not calls


@pytest.mark.parametrize(
    "endpoint",
    ["/predict", "/predict/m2"],
)
def test_model_unavailable(client, monkeypatch, endpoint):
    monkeypatch.setattr(
        api, "check_model", lambda name: None
    )

    response = client.post(
        endpoint,
        files={
            "file": (
                "test.log",
                b"test data",
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 503


def test_xgboost_success_and_cleanup(
    client, ready_models, monkeypatch
):
    uploaded_paths = []
    content = b"synthetic log data"

    def fake_analyze(path, filename):
        uploaded_paths.append(path)

        assert path.exists()
        assert path.read_bytes() == content
        assert filename == "test.log"

        return {
            "anomaly_score": 0.8,
        }

    monkeypatch.setattr(api, "analyze_log", fake_analyze)

    response = client.post(
        "/predict",
        files={
            "file": (
                "test.log",
                content,
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["anomaly_score"] == 0.8
    assert response.json()["score_policy"] == ready_models

    assert len(uploaded_paths) == 1
    assert not uploaded_paths[0].exists()


def test_m2_zip_response_and_cleanup(
    client, ready_models, monkeypatch
):
    result_paths = []

    def fake_analyze(filename, content):
        return {
            "df": pd.DataFrame({
                "machine": ["MCT_TEST"],
                "analysis_status": ["test"],
            }),
            "alarms": pd.DataFrame(),
            "novel": pd.DataFrame(),
            "events": pd.DataFrame(),
            "daily": pd.DataFrame(),
            "meta": {},
            "summary": {"total_rows": 1},
            "file_infos": [],
        }

    original_builder = api._build_m2_response_zip

    def tracked_builder(result):
        path = original_builder(result)
        result_paths.append(path)
        return path

    monkeypatch.setattr(
        api, "analyze_m2_uploaded", fake_analyze
    )
    monkeypatch.setattr(
        api, "_build_m2_response_zip", tracked_builder
    )

    response = client.post(
        "/predict/m2",
        files={
            "file": (
                "test.log",
                b"synthetic log data",
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"

    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        expected_files = {
            "df.csv",
            "alarms.csv",
            "novel.csv",
            "events.csv",
            "daily.csv",
            "meta.json",
            "summary.json",
            "file_infos.json",
        }

        assert set(archive.namelist()) == expected_files

        summary = json.loads(archive.read("summary.json"))
        assert summary["total_rows"] == 1

    assert len(result_paths) == 1
    assert not result_paths[0].exists()


def make_empty_zip():
    buffer = io.BytesIO()

    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("readme.txt", "No LOG files")

    return buffer.getvalue()


@pytest.mark.parametrize(
    "content",
    [
        b"invalid zip data",
        make_empty_zip(),
    ],
    ids=["corrupted_zip", "zip_without_logs"],
)
def test_invalid_m2_zip(client, ready_models, content):
    response = client.post(
        "/predict/m2",
        files={
            "file": (
                "invalid.zip",
                content,
                "application/zip",
            )
        },
    )

    assert response.status_code == 400


def test_invalid_log_encoding(client, ready_models):
    response = client.post(
        "/predict/m2",
        files={
            "file": (
                "invalid.log",
                b"\x81",
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 400


@pytest.mark.parametrize(
    "endpoint",
    ["/predict", "/predict/m2"],
)
def test_internal_error_sanitization(
    client, ready_models, monkeypatch, endpoint
):
    private_message = "PRIVATE_INTERNAL_ERROR_PATH"

    def fake_analyze(*args):
        raise RuntimeError(private_message)

    monkeypatch.setattr(api, "analyze_log", fake_analyze)
    monkeypatch.setattr(
        api, "analyze_m2_uploaded", fake_analyze
    )

    response = client.post(
        endpoint,
        files={
            "file": (
                "test.log",
                b"test data",
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 500
    assert private_message not in response.text
