import pandas as pd
import pytest

from backend.preprocessing.build_clean_dataset import prepare_clean_data


@pytest.mark.parametrize(
    "alarm, expected",
    [
        (0, False),
        (1, True),
        (100, True),
        (float("nan"), False),
    ],
)
def test_alarm_detection(alarm, expected):
    df = pd.DataFrame({
        "machine": ["MCT_TEST"],
        "timestamp": ["2041-01-01 09:00:00,000"],
        "x_axis": [10000],
        "y_axis": [20000],
        "z_axis": [30000],
        "alarm": [alarm],
        "emergency": [0],
        "spindle_load": [50],
    })

    result = prepare_clean_data(df)

    assert result.loc[0, "is_alarm"] == expected


@pytest.mark.parametrize(
    "spindle_load, expected",
    [
        (50, False),
        (99.99, False),
        (100, False),
        (100.01, True),
        (150, True),
    ],
)
def test_spindle_overload(spindle_load, expected):
    df = pd.DataFrame({
        "machine": ["MCT_TEST"],
        "timestamp": ["2041-01-01 09:00:00,000"],
        "x_axis": [10000],
        "y_axis": [20000],
        "z_axis": [30000],
        "alarm": [0],
        "emergency": [0],
        "spindle_load": [spindle_load],
    })

    result = prepare_clean_data(df)

    assert result.loc[0, "is_spindle_overload"] == expected

@pytest.mark.parametrize(
    "interval, expected",
    [
        (5, False),
        (14, False),
        (15, False),
        (16, True),
        (60, True),
    ],
)
def test_abnormal_interval(interval, expected):
    start = pd.Timestamp("2041-01-01 09:00:00")
    end = start + pd.Timedelta(seconds=interval)

    df = pd.DataFrame({
        "machine": ["MCT_TEST", "MCT_TEST"],
        "timestamp": [
            start.strftime("%Y-%m-%d %H:%M:%S,%f"),
            end.strftime("%Y-%m-%d %H:%M:%S,%f"),
        ],
        "x_axis": [10000, 10000],
        "y_axis": [20000, 20000],
        "z_axis": [30000, 30000],
        "alarm": [0, 0],
        "emergency": [0, 0],
        "spindle_load": [50, 50],
    })

    result = prepare_clean_data(df)

    assert result.loc[1, "interval_seconds"] == interval
    assert result.loc[1, "is_abnormal_interval"] == expected

@pytest.mark.parametrize(
    "emergency, expected_emergency, expected_reset",
    [
        (0, False, False),
        (1, True, False),
        (2, False, True),
    ],
)
def test_emergency_and_reset(
    emergency, expected_emergency, expected_reset
):
    df = pd.DataFrame({
        "machine": ["MCT_TEST"],
        "timestamp": ["2041-01-01 09:00:00,000"],
        "x_axis": [10000],
        "y_axis": [20000],
        "z_axis": [30000],
        "alarm": [0],
        "emergency": [emergency],
        "spindle_load": [50],
    })

    result = prepare_clean_data(df)

    assert result.loc[0, "is_emergency"] == expected_emergency
    assert result.loc[0, "is_reset"] == expected_reset

@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "machine": ["B", "A", "A", "B"],
        "timestamp": [
            "2041-01-01 09:00:00,000",
            "2041-01-01 09:00:05,000",
            "2041-01-01 09:00:00,000",
            "2041-01-01 09:00:10,000",
        ],
        "x_axis": [10000] * 4,
        "y_axis": [-20000] * 4,
        "z_axis": [0] * 4,
        "alarm": [0] * 4,
        "emergency": [0] * 4,
        "spindle_load": [50] * 4,
        "status": ["STATUS_RUN"] * 4,
        "spindle_rpm": [1000] * 4,
        "feed_rate": [200] * 4,
        "current_tool": [1] * 4,
    })


def test_timestamp_sorting(sample_data):
    result = prepare_clean_data(sample_data)

    assert result["machine"].tolist() == ["A", "A", "B", "B"]

    for _, group in result.groupby("machine"):
        assert group["timestamp"].is_monotonic_increasing


def test_machine_interval_isolation(sample_data):
    result = prepare_clean_data(sample_data)

    assert pd.isna(result.loc[0, "interval_seconds"])
    assert result.loc[1, "interval_seconds"] == 5
    assert pd.isna(result.loc[2, "interval_seconds"])
    assert result.loc[3, "interval_seconds"] == 10


def test_axis_unit_conversion(sample_data):
    result = prepare_clean_data(sample_data)

    assert (result["x_axis_mm"] == 1).all()
    assert (result["y_axis_mm"] == -2).all()
    assert (result["z_axis_mm"] == 0).all()


def test_invalid_timestamp(sample_data):
    sample_data.loc[0, "timestamp"] = "invalid"

    with pytest.raises(ValueError):
        prepare_clean_data(sample_data)


def test_row_count_preserved(sample_data):
    result = prepare_clean_data(sample_data)

    assert len(result) == len(sample_data)

def test_segment_machine_isolation(sample_data):
    from backend.preprocessing.windows import extract_cutting_segments

    clean_df = prepare_clean_data(sample_data)
    result = extract_cutting_segments(clean_df)

    assert len(result) == len(clean_df)

    machine_counts = (
        result.groupby("source_segment_id")["machine"]
        .nunique()
    )

    assert (machine_counts == 1).all()

from backend.preprocessing.windows import (
    extract_cutting_segments,
    build_one_minute_windows,
    filter_valid_windows,
)


def make_cutting_data(
    sample_data, seconds, start="2041-01-01 09:00:00"
):
    row = sample_data.iloc[0].to_dict()

    df = pd.DataFrame([row.copy() for _ in seconds])

    start_time = pd.Timestamp(start)

    df["timestamp"] = [
        (start_time + pd.Timedelta(seconds=s))
        .strftime("%Y-%m-%d %H:%M:%S,%f")
        for s in seconds
    ]

    return df


@pytest.mark.parametrize(
    "seconds, tools, statuses, start, expected",
    [
        ([0, 5], [1, 1],
         ["STATUS_RUN"] * 2, "2041-01-01 09:00:00", 1),

        ([0, 15], [1, 1],
         ["STATUS_RUN"] * 2, "2041-01-01 09:00:00", 1),

        ([0, 16], [1, 1],
         ["STATUS_RUN"] * 2, "2041-01-01 09:00:00", 2),

        ([0, 5], [1, 2],
         ["STATUS_RUN"] * 2, "2041-01-01 09:00:00", 2),

        ([0, 5, 10], [1, 1, 1],
         ["STATUS_RUN", "STATUS_READY", "STATUS_RUN"],
         "2041-01-01 09:00:00", 2),

        ([0, 5], [1, 1],
         ["STATUS_RUN"] * 2, "2041-01-01 23:59:58", 2),
    ],
)
def test_segment_boundary(
    sample_data, seconds, tools, statuses, start, expected
):
    df = make_cutting_data(sample_data, seconds, start)

    df["current_tool"] = tools
    df["status"] = statuses

    result = extract_cutting_segments(
        prepare_clean_data(df)
    )

    assert result["source_segment_id"].nunique() == expected

def test_window_time_boundary(sample_data):
    df = make_cutting_data(
        sample_data, [0, 15, 30, 45, 59, 60]
    )

    segments = extract_cutting_segments(
        prepare_clean_data(df)
    )

    rows, windows = build_one_minute_windows(segments)

    assert rows["window_id"].tolist() == [0, 0, 0, 0, 0, 1]
    assert windows["sample_count"].tolist() == [5, 1]


@pytest.mark.parametrize(
    "sample_count, expected_valid",
    [
        (8, False),
        (9, True),
        (10, True),
    ],
)
def test_minimum_window_samples(
    sample_data, sample_count, expected_valid
):
    df = make_cutting_data(
        sample_data,
        list(range(0, sample_count * 5, 5))
    )

    segments = extract_cutting_segments(
        prepare_clean_data(df)
    )

    rows, windows = build_one_minute_windows(segments)

    valid_rows, valid_windows, skipped_windows = (
        filter_valid_windows(rows, windows)
    )

    if expected_valid:
        assert len(valid_rows) == sample_count
        assert len(valid_windows) == 1
        assert skipped_windows.empty
    else:
        assert valid_rows.empty
        assert valid_windows.empty
        assert len(skipped_windows) == 1
        assert skipped_windows.iloc[0]["reason"] == (
            "insufficient_samples"
        )