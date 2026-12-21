import pandas as pd
import pytest

from backend.preprocessing.parse_mct_log import parse_raw_log


def make_log(
    machine="가상MCT01",
    timestamp="2041-01-01 09:00:00,000",
):
    values = [
        "FEED_RATE: 200",
        "SPINDLE_RATE: 1000",
        "X_AXIS: 10000",
        "Y_AXIS: 20000",
        "Z_AXIS: 30000",
        "CURRENT_TOOL: 1",
        "X LOAD: 20%",
        "Y LOAD: 30%",
        "Z LOAD: 40%",
        "SPINDLE_LOAD: 50%",
        "SPINDLE_RPM: 1000",
        "DELTA_SPINDLE_RPM: 0",
        "STATUS: STATUS_RUN, AUT_MODE: 1, RUN_MODE: 1, "
        "EMERGENCY: 0, ALARM: 0, ERROR_MESSAGE: -",
    ]

    return "\n".join(
        f"{timestamp} [{machine}] {value}"
        for value in values
    ) + "\n"


def parse_test_log(tmp_path, content):
    path = tmp_path / "test.log"
    path.write_text(content, encoding="cp949")

    return parse_raw_log(path)


def test_valid_log(tmp_path):
    df, written, skipped = parse_test_log(
        tmp_path, make_log()
    )

    assert written == 1
    assert skipped == 0
    assert len(df) == 1

    assert df.loc[0, "machine"] == "가상MCT01"
    assert df.loc[0, "feed_rate"] == 200
    assert df.loc[0, "spindle_rpm"] == 1000
    assert df.loc[0, "spindle_load"] == 50
    assert df.loc[0, "alarm"] == 0


def test_multiple_records(tmp_path):
    content = make_log() + make_log(
        timestamp="2041-01-01 09:00:05,000"
    )

    df, written, skipped = parse_test_log(tmp_path, content)

    assert written == 2
    assert len(df) == 2


def test_incomplete_record(tmp_path):
    content = "\n".join(make_log().splitlines()[:-1])

    df, written, skipped = parse_test_log(tmp_path, content)

    assert written == 0
    assert df.empty


def test_invalid_line(tmp_path):
    content = "invalid log line\n" + make_log()

    df, written, skipped = parse_test_log(tmp_path, content)

    assert written == 1
    assert skipped == 1


def test_empty_log(tmp_path):
    df, written, skipped = parse_test_log(tmp_path, "")

    assert df.empty
    assert written == 0
    assert skipped == 0


def test_missing_sensor(tmp_path):
    content = "\n".join(
        line for line in make_log().splitlines()
        if "SPINDLE_LOAD:" not in line
    )

    df, written, skipped = parse_test_log(tmp_path, content)

    assert written == 1
    assert pd.isna(df.loc[0, "spindle_load"])


def test_missing_alarm(tmp_path):
    content = make_log().replace("ALARM: 0,", "ALARM: ,")

    df, written, skipped = parse_test_log(tmp_path, content)

    assert written == 1
    assert pd.isna(df.loc[0, "alarm"])


def test_mixed_machine_record(tmp_path):
    lines = make_log().splitlines()

    lines[9] = lines[9].replace("가상MCT01", "가상MCT02")

    content = "\n".join(lines)

    df, written, skipped = parse_test_log(tmp_path, content)

    assert written == 0
    assert df.empty


def test_mixed_timestamp_record(tmp_path):
    lines = make_log().splitlines()

    lines[9] = lines[9].replace(
        "09:00:00,000",
        "09:00:05,000"
    )

    content = "\n".join(lines)

    df, written, skipped = parse_test_log(tmp_path, content)

    assert written == 0
    assert df.empty