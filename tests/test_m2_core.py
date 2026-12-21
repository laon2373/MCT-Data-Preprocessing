import pandas as pd
import pytest

from backend.inference.m2.pipeline_core import (
    classify,
    robust,
    persist,
    lookup,
    flag_channels,
)


@pytest.mark.parametrize(
    "status, rpm, drpm, expected",
    [
        ("STATUS_READY", 1000, 0, "ready"),
        ("STATUS_ERROR", 1000, 0, "error"),
        ("STATUS_RUN", 1000, 0, "steady"),
        ("STATUS_RUN", 1200, 0, "steady"),
        ("STATUS_RUN", 1201, 0, "transient"),
        ("STATUS_RUN", 1000, 200, "steady"),
        ("STATUS_RUN", 1000, 201, "transient"),
    ],
)
def test_classify_state(status, rpm, drpm, expected):
    df = pd.DataFrame({
        "status": [status],
        "srate": [1000],
        "rpm": [rpm],
        "drpm": [drpm],
    })

    result = classify(df)

    assert result.loc[0, "state"] == expected

@pytest.mark.parametrize(
    "values, expected_median, expected_scale",
    [
        ([10, 10, 10], 10, 0.5),
        ([1, 2, 3], 2, 1.4826),
        ([10, 10, 10, 1000], 10, 0.5),
    ],
)
def test_robust_statistics(
    values, expected_median, expected_scale
):
    median, scale = robust(pd.Series(values))

    assert median == pytest.approx(expected_median)
    assert scale == pytest.approx(expected_scale)

@pytest.mark.parametrize(
    "flags, expected",
    [
        ([True] * 5, [False] * 5),

        ([True] * 6,
         [False] * 5 + [True]),

        ([True] * 7,
         [False] * 5 + [True, True]),

        ([True] * 5 + [False] + [True] * 6,
         [False] * 11 + [True]),
    ],
)
def test_persistence(flags, expected):
    result = persist(flags)

    assert result.tolist() == expected

@pytest.mark.parametrize(
    "tool, band, expected_load",
    [
        (1, 2, 10),
        (1, 9, 20),
        (99, 9, 30),
    ],
)
def test_statistics_lookup(tool, band, expected_load):
    stats = {
        "ctx": {(1, 2): ((10, 1), (100, 1))},
        "tool": {1: ((20, 1), (200, 1))},
        "glob": ((30, 1), (300, 1)),
    }

    result = lookup(stats, tool, band)

    assert result[0][0] == expected_load

def test_novel_context_persistence_isolation():
    df = pd.DataFrame({
        "novel": [True] * 5 + [False],
        "zload": [10.0] * 6,
        "ewma": [0.0] * 6,
        "m3": [0.0] * 6,
    })

    thresholds = {
        "thr_z": 3.0,
        "thr_ew": 3.0,
        "thr_m3": 1.0,
    }

    result = flag_channels(df, thresholds)

    assert not result["f_pt"].any()

from backend.inference.m2.pipeline_core import score_steady


def make_m2_data():
    return pd.DataFrame({
        "ts": pd.date_range(
            "2041-01-01 09:00:00",
            periods=6,
            freq="5s",
        ),
        "machine": ["A"] * 6,
        "tool": [1] * 6,
        "band": [1] * 6,
        "sload": [100.0] * 5 + [10.0],
        "feed": [100.0] * 6,
        "drpm": [0.0] * 6,
    })


def apply_boundary(df, boundary):
    if boundary == "machine":
        df.loc[5, "machine"] = "B"

    elif boundary == "gap":
        df.loc[5, "ts"] += pd.Timedelta(seconds=60)

    elif boundary == "tool":
        df.loc[5, "tool"] = 2

    elif boundary == "band":
        df.loc[5, "band"] = 2

    return df


@pytest.mark.parametrize(
    "boundary",
    ["machine", "gap", "tool", "band"],
)
def test_persistence_boundary(boundary):
    df = apply_boundary(make_m2_data(), boundary)

    df["novel"] = False
    df["zload"] = 10.0
    df["ewma"] = 0.0
    df["m3"] = 0.0

    thresholds = {
        "thr_z": 3.0,
        "thr_ew": 3.0,
        "thr_m3": 1.0,
    }

    result = flag_channels(df, thresholds)

    assert not result["f_pt"].any()

def make_reference_stats():
    pair = ((10.0, 1.0), (100.0, 1.0))

    return {
        "ctx": {
            (1, 1): pair,
            (2, 1): pair,
            (1, 2): pair,
        },
        "tool": {},
        "glob": pair,
    }


@pytest.mark.parametrize(
    "boundary",
    ["machine", "gap", "tool", "band"],
)
def test_rolling_boundary(boundary):
    df = apply_boundary(make_m2_data(), boundary)

    result = score_steady(df, make_reference_stats())

    assert result.loc[5, "rstd"] == pytest.approx(0.0)
    assert result.loc[5, "rmax_z"] == pytest.approx(0.0)

@pytest.mark.parametrize(
    "boundary",
    ["machine", "gap", "context_return"],
)
def test_ewma_boundary(boundary):
    df = make_m2_data()

    if boundary == "context_return":
        df.loc[4, "tool"] = 2
    else:
        df = apply_boundary(df, boundary)

    result = score_steady(df, make_reference_stats())

    assert result.loc[5, "ewma"] == pytest.approx(0.0)

@pytest.mark.parametrize(
    "zload, ewma, m3, expected",
    [
        (3.0, 3.0, 1.0, (False, False, False)),
        (3.01, 3.01, 0.0, (True, True, False)),
        (-3.01, -3.01, 0.0, (True, True, False)),
        (0.0, 0.0, 1.01, (False, False, True)),
    ],
)
def test_channel_thresholds(zload, ewma, m3, expected):
    df = pd.DataFrame({
        "novel": [False] * 6,
        "zload": [zload] * 6,
        "ewma": [ewma] * 6,
        "m3": [m3] * 6,
    })

    thresholds = {
        "thr_z": 3.0,
        "thr_ew": 3.0,
        "thr_m3": 1.0,
    }

    result = flag_channels(df, thresholds)

    actual = (
        bool(result.loc[5, "f_pt"]),
        bool(result.loc[5, "f_ew"]),
        bool(result.loc[5, "f_m3"]),
    )

    assert actual == expected