import pandas as pd

# 상대 Feature 계산 시 0으로 나누는 것을 방지하는 안전 하한
LOAD_EPS = 1.0
RPM_STD_EPS = 1.0
RPM_ERROR_EPS = 1.0


def calculate_base_features(
    valid_rows,
    valid_window_table,
):
    """
    1분 Window마다
    학습 때와 동일한 기본 Feature 11종을 계산한다.
    """

    rows = valid_rows.copy()

    rows["rpm_error"] = rows["spindle_rate"] - rows["spindle_rpm"]

    grouped = rows.groupby(
        [
            "source_segment_id",
            "window_id",
        ]
    )

    features = grouped.agg(
        # RPM 5종 중 4종
        rpm_mean=(
            "spindle_rpm",
            "mean",
        ),
        rpm_std=(
            "spindle_rpm",
            "std",
        ),
        rpm_min=(
            "spindle_rpm",
            "min",
        ),
        rpm_max=(
            "spindle_rpm",
            "max",
        ),
        # LOAD 3종
        load_mean=(
            "spindle_load",
            "mean",
        ),
        load_std=(
            "spindle_load",
            "std",
        ),
        load_max=(
            "spindle_load",
            "max",
        ),
        # RPM_ERROR 3종
        rpm_error_mean=(
            "rpm_error",
            "mean",
        ),
        rpm_error_std=(
            "rpm_error",
            "std",
        ),
        rpm_error_absmax=(
            "rpm_error",
            lambda s: s.abs().max(),
        ),
    ).reset_index()

    # RPM 5번째 Feature
    features["rpm_range"] = features["rpm_max"] - features["rpm_min"]

    std_columns = [
        "rpm_std",
        "load_std",
        "rpm_error_std",
    ]

    features[std_columns] = features[std_columns].fillna(0.0)

    feature_df = valid_window_table.merge(
        features,
        on=[
            "source_segment_id",
            "window_id",
        ],
        how="inner",
    )

    return feature_df


# =========================================================
# 8. 공구별 정상 Baseline 적용
# =========================================================


def apply_tool_baseline(
    feature_df,
    baseline,
):
    """
    Train Normal Baseline을 적용해
    상대 Feature 3종을 생성한다.

    Baseline이 없는 공구에는
    다른 공구나 전역 평균으로 fallback하지 않는다.
    """

    df = feature_df.copy()
    baseline_df = baseline.copy()

    df["current_tool"] = pd.to_numeric(
        df["current_tool"],
        errors="raise",
    ).astype(int)

    baseline_df["current_tool"] = pd.to_numeric(
        baseline_df["current_tool"],
        errors="raise",
    ).astype(int)

    df = df.merge(
        baseline_df,
        on="current_tool",
        how="left",
    )

    baseline_columns = [
        "load_center",
        "rpm_std_center",
        "rpmerr_center",
        "rpmerr_tol",
    ]

    df["supported"] = df[baseline_columns].notna().all(axis=1)

    df["reason"] = ""

    df.loc[
        ~df["supported"],
        "reason",
    ] = "train_normal_baseline 없음"

    supported_mask = df["supported"]

    # LOAD 정상 대비 비율
    df.loc[
        supported_mask,
        "load_vs_normal",
    ] = df.loc[
        supported_mask,
        "load_mean",
    ] / df.loc[
        supported_mask,
        "load_center",
    ].clip(lower=LOAD_EPS)

    # RPM 변동성 정상 대비 비율
    df.loc[
        supported_mask,
        "rpm_std_vs_normal",
    ] = df.loc[
        supported_mask,
        "rpm_std",
    ] / df.loc[
        supported_mask,
        "rpm_std_center",
    ].clip(lower=RPM_STD_EPS)

    # RPM_ERROR 정상 중심 대비 이탈
    df.loc[
        supported_mask,
        "rpm_error_vs_normal",
    ] = (
        df.loc[
            supported_mask,
            "rpm_error_mean",
        ]
        - df.loc[
            supported_mask,
            "rpmerr_center",
        ]
    ).abs() / df.loc[
        supported_mask,
        "rpmerr_tol",
    ].clip(lower=RPM_ERROR_EPS)

    return df
