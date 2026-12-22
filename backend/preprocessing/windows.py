import numpy as np
import pandas as pd

from .build_clean_dataset import INTERVAL_THRESHOLD_SECONDS

# 학습 데이터의 1분 Window 최소 표본 수
MIN_WINDOW_SAMPLES = 9


def extract_cutting_segments(clean_df):
    """
    실제 절삭 중인 데이터를 추출한 뒤
    연속 절삭 Segment로 분리한다.

    새 Segment 조건:
    1. 공구 변경
    2. 이전 절삭 행과 시간 차이 > 15초
    3. 중간에 비절삭 행 존재
    4. 날짜 변경
    5. 설비 변경
    """

    df = clean_df.copy()

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        format="%Y-%m-%d %H:%M:%S,%f",
        errors="raise",
    )

    # 비절삭 행을 제거하기 전에 설비별 순서를 확정해야 index_break가 유효하다.
    df = df.sort_values(["machine", "timestamp"]).reset_index(drop=True)

    # 실제 절삭 조건
    df["is_cutting"] = (
        df["status"].eq("STATUS_RUN") & df["spindle_rpm"].gt(0) & df["feed_rate"].gt(0)
    )

    cutting_df = df[df["is_cutting"]].copy()

    if cutting_df.empty:
        return cutting_df

    cutting_df["date"] = cutting_df["timestamp"].dt.date

    gap_seconds = cutting_df["timestamp"].diff().dt.total_seconds()

    machine_change = cutting_df["machine"].ne(cutting_df["machine"].shift())

    tool_change = cutting_df["current_tool"].ne(cutting_df["current_tool"].shift())

    date_change = cutting_df["date"].ne(cutting_df["date"].shift())

    # 원래 행 번호가 연속되지 않으면
    # 중간에 비절삭 행이 존재했다는 뜻
    index_break = cutting_df.index.to_series().diff().ne(1)

    new_segment = (
        gap_seconds.isna()
        | machine_change
        | gap_seconds.gt(INTERVAL_THRESHOLD_SECONDS)
        | tool_change
        | date_change
        | index_break
    )

    # Window와 Feature는 설비명 없이 이 ID로 묶으므로 전체 입력에서 유일해야 한다.
    cutting_df["source_segment_id"] = new_segment.cumsum()

    return cutting_df


# =========================================================
# 5. 1분 Window
# =========================================================


def build_one_minute_windows(segmented_df):
    """
    각 연속 절삭 Segment를
    Segment 시작 기준 60초 Window로 나눈다.
    """

    df = segmented_df.copy()

    segment_start = df.groupby("source_segment_id")["timestamp"].transform("min")

    df["elapsed_s"] = (df["timestamp"] - segment_start).dt.total_seconds()

    df["window_id"] = np.floor(df["elapsed_s"] / 60).astype(int)

    window_table = (
        df.groupby(
            [
                "source_segment_id",
                "window_id",
            ]
        )
        .agg(
            window_start=(
                "timestamp",
                "min",
            ),
            window_end=(
                "timestamp",
                "max",
            ),
            sample_count=(
                "timestamp",
                "size",
            ),
            current_tool=(
                "current_tool",
                "first",
            ),
        )
        .reset_index()
    )

    return df, window_table


# =========================================================
# 6. 표본 부족 Window 분리
# =========================================================


def filter_valid_windows(
    rows_with_window,
    window_table,
    min_samples=MIN_WINDOW_SAMPLES,
):
    """
    학습 때의 최소 표본 수인 9개 이상인
    Window만 모델 Feature 계산 대상으로 사용한다.
    """

    valid_window_table = window_table[
        window_table["sample_count"] >= min_samples
    ].copy()

    skipped_window_table = window_table[
        window_table["sample_count"] < min_samples
    ].copy()

    skipped_window_table["supported"] = False

    skipped_window_table["reason"] = "insufficient_samples"

    valid_keys = valid_window_table[
        [
            "source_segment_id",
            "window_id",
        ]
    ]

    valid_rows = rows_with_window.merge(
        valid_keys,
        on=[
            "source_segment_id",
            "window_id",
        ],
        how="inner",
    )

    return (
        valid_rows,
        valid_window_table.reset_index(drop=True),
        skipped_window_table.reset_index(drop=True),
    )
