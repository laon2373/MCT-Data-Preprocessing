import numpy as np
import pandas as pd
import pytest

from backend.inference.xgboost.features import (
    calculate_base_features,
    apply_tool_baseline,
)

from backend.inference.xgboost.pipeline import (
    predict_windows,
)


def test_base_feature_calculation():
    rows = pd.DataFrame({
        "source_segment_id": [1, 1, 1],
        "window_id": [0, 0, 0],
        "spindle_rpm": [1000, 1100, 900],
        "spindle_rate": [1000, 1000, 1000],
        "spindle_load": [10, 20, 30],
    })

    windows = pd.DataFrame({
        "source_segment_id": [1],
        "window_id": [0],
        "current_tool": [1],
    })

    result = calculate_base_features(rows, windows)

    expected = {
        "rpm_mean": 1000,
        "rpm_std": 100,
        "rpm_min": 900,
        "rpm_max": 1100,
        "rpm_range": 200,
        "load_mean": 20,
        "load_std": 10,
        "load_max": 30,
        "rpm_error_mean": 0,
        "rpm_error_std": 100,
        "rpm_error_absmax": 100,
    }

    for column, value in expected.items():
        assert result.loc[0, column] == pytest.approx(value)

@pytest.fixture
def feature_data():
    return pd.DataFrame({
        "current_tool": [1],
        "load_mean": [20.0],
        "rpm_std": [10.0],
        "rpm_error_mean": [6.0],
    })


@pytest.fixture
def baseline_data():
    return pd.DataFrame({
        "current_tool": [1],
        "load_center": [10.0],
        "rpm_std_center": [5.0],
        "rpmerr_center": [0.0],
        "rpmerr_tol": [2.0],
    })

def test_baseline_calculation(feature_data, baseline_data):
    result = apply_tool_baseline(
        feature_data, baseline_data
    )

    assert result.loc[0, "supported"]
    assert result.loc[0, "load_vs_normal"] == pytest.approx(2.0)
    assert result.loc[0, "rpm_std_vs_normal"] == pytest.approx(2.0)
    assert result.loc[0, "rpm_error_vs_normal"] == pytest.approx(3.0)


def test_unknown_tool(feature_data, baseline_data):
    feature_data.loc[0, "current_tool"] = 99

    result = apply_tool_baseline(
        feature_data, baseline_data
    )

    assert not result.loc[0, "supported"]
    assert pd.isna(result.loc[0, "load_vs_normal"])


def test_zero_baseline_denominator(feature_data, baseline_data):
    baseline_data["load_center"] = 0.0
    baseline_data["rpm_std_center"] = 0.0
    baseline_data["rpmerr_tol"] = 0.0

    result = apply_tool_baseline(
        feature_data, baseline_data
    )

    assert result.loc[0, "load_vs_normal"] == pytest.approx(20)
    assert result.loc[0, "rpm_std_vs_normal"] == pytest.approx(10)
    assert result.loc[0, "rpm_error_vs_normal"] == pytest.approx(6)


def test_missing_baseline_value(feature_data, baseline_data):
    baseline_data.loc[0, "load_center"] = np.nan

    result = apply_tool_baseline(
        feature_data, baseline_data
    )

    assert not result.loc[0, "supported"]

def test_duplicate_baseline(feature_data, baseline_data):
    duplicated = pd.concat(
        [baseline_data, baseline_data],
        ignore_index=True,
    )

    with pytest.raises(ValueError):
        apply_tool_baseline(feature_data, duplicated)


def test_infinite_baseline(feature_data, baseline_data):
    baseline_data.loc[0, "load_center"] = np.inf

    with pytest.raises(ValueError):
        apply_tool_baseline(feature_data, baseline_data)


def test_fractional_tool(feature_data, baseline_data):
    feature_data["current_tool"] = [1.5]

    with pytest.raises(ValueError):
        apply_tool_baseline(feature_data, baseline_data)


def test_negative_tolerance(feature_data, baseline_data):
    baseline_data.loc[0, "rpmerr_tol"] = -1.0

    with pytest.raises(ValueError):
        apply_tool_baseline(feature_data, baseline_data)

class FakeModel:
    def __init__(self, score=0.8):
        self.score = score
        self.inputs = []

    def predict_proba(self, X):
        self.inputs.append(X.copy())

        return np.tile(
            [1 - self.score, self.score],
            (len(X), 1),
        )

def test_prediction_feature_order():
    df = pd.DataFrame({
        "supported": [True, False],
        "rpm_mean": [1000, 2000],
        "load_mean": [20, 30],
    })

    model = FakeModel()

    result = predict_windows(
        df, model, ["load_mean", "rpm_mean"]
    )

    assert len(model.inputs) == 1
    assert len(model.inputs[0]) == 1

    assert model.inputs[0].columns.tolist() == [
        "load_mean", "rpm_mean"
    ]

    assert result.loc[0, "anomaly_score"] == pytest.approx(0.8)
    assert pd.isna(result.loc[1, "anomaly_score"])


def test_all_unsupported_windows():
    df = pd.DataFrame({
        "supported": [False, False],
        "load_mean": [20, 30],
    })

    model = FakeModel()

    result = predict_windows(
        df, model, ["load_mean"]
    )

    assert len(model.inputs) == 0
    assert result["anomaly_score"].isna().all()

@pytest.mark.parametrize(
    "score",
    [-0.1, 1.1, np.nan, np.inf],
)
def test_invalid_prediction_score(score):
    df = pd.DataFrame({
        "supported": [True],
        "load_mean": [20.0],
    })

    model = FakeModel(score)

    with pytest.raises(ValueError):
        predict_windows(df, model, ["load_mean"])


@pytest.mark.parametrize(
    "value",
    [np.nan, np.inf],
)
def test_invalid_feature_value(value):
    df = pd.DataFrame({
        "supported": [True],
        "load_mean": [value],
    })

    model = FakeModel()

    with pytest.raises(ValueError):
        predict_windows(df, model, ["load_mean"])