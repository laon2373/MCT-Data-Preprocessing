
import pandas as pd
import pytest

from backend.inference.m2.tables import (
    episodes,
    make_alarm_table,
    make_novel_table,
    make_event_table,
)


def make_data(seconds):
    start = pd.Timestamp("2041-01-01 09:00:00")

    return pd.DataFrame({
        "ts": [
            start + pd.Timedelta(seconds=s)
            for s in seconds
        ],
        "machine": ["A"] * len(seconds),
        "tool": [1] * len(seconds),
        "band": [1] * len(seconds),
        "f_pt": [True] * len(seconds),
        "f_ew": [False] * len(seconds),
        "novel": [False] * len(seconds),
        "ms": [10.0] * len(seconds),
        "sload": [30.0] * len(seconds),
        "zload": [5.0] * len(seconds),
        "status": ["STATUS_RUN"] * len(seconds),
        "emg": [0] * len(seconds),
    })


@pytest.mark.parametrize(
    "boundary, expected_count",
    [
        ("same_context", 1),
        ("machine", 2),
        ("tool", 2),
        ("band", 2),
    ],
)
def test_alarm_episode_boundary(boundary, expected_count):
    df = make_data([0, 5])

    if boundary == "machine":
        df.loc[1, "machine"] = "B"

    elif boundary == "tool":
        df.loc[1, "tool"] = 2

    elif boundary == "band":
        df.loc[1, "band"] = 2

    result = make_alarm_table(df)

    assert len(result) == expected_count


def test_interleaved_machine_alarms():
    df = make_data([0, 2, 5])

    df["machine"] = ["A", "B", "A"]

    result = make_alarm_table(df)

    assert len(result) == 2


def test_machine_specific_alarm_duration():
    df = make_data([
        0, 5, 10,
        200, 210, 220,
    ])

    df["machine"] = [
        "A", "A", "A",
        "B", "B", "B",
    ]

    result = make_alarm_table(df)

    assert len(result) == 2
    assert sorted(result["지속초"].tolist()) == [15, 30]


def test_novel_machine_isolation():
    df = make_data([0, 5])

    df["machine"] = ["A", "B"]
    df["novel"] = True

    result = make_novel_table(df)

    assert len(result) == 2


@pytest.mark.parametrize(
    "boundary",
    ["machine", "event_type"],
)
def test_event_isolation(boundary):
    df = make_data([0, 5])

    df["status"] = "STATUS_ERROR"

    if boundary == "machine":
        df.loc[1, "machine"] = "B"

    elif boundary == "event_type":
        df.loc[1, "status"] = "STATUS_READY"
        df.loc[1, "emg"] = 1

    result = make_event_table(df)

    assert len(result) == 2


@pytest.mark.parametrize(
    "gap, expected_count",
    [
        (60, 1),
        (61, 2),
    ],
)
def test_episode_gap_boundary(gap, expected_count):
    df = make_data([0, gap])

    result = episodes(df, gap=60)

    assert len(result) == expected_count
