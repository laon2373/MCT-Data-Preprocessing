import json

import numpy as np
import pandas as pd
from xgboost import XGBClassifier

from backend.config import MODELS_DIR
from backend.inference.xgboost.features import (
    apply_tool_baseline,
    calculate_base_features,
)
from backend.preprocessing.build_clean_dataset import prepare_clean_data
from backend.preprocessing.parse_mct_log import parse_raw_log
from backend.preprocessing.windows import (
    build_one_minute_windows,
    extract_cutting_segments,
    filter_valid_windows,
)

MODEL_PATH = MODELS_DIR / "xgboost_model.json"
FEATURE_COLUMNS_PATH = MODELS_DIR / "feature_columns.json"
BASELINE_PATH = MODELS_DIR / "train_normal_baseline.csv"


def load_model_artifacts():
    """
    추론에 필요한 산출물을 불러온다.

    1. 학습된 XGBoost 모델
    2. Feature 14개의 이름과 순서
    3. 공구별 Train Normal Baseline
    """

    model = XGBClassifier()
    model.load_model(MODEL_PATH)

    with open(
        FEATURE_COLUMNS_PATH,
        "r",
        encoding="utf-8",
    ) as f:
        feature_info = json.load(f)

    feature_columns = feature_info["feature_columns"]

    baseline = pd.read_csv(
        BASELINE_PATH,
        encoding="utf-8-sig",
    )

    return model, feature_columns, baseline


def predict_windows(
    feature_df,
    model,
    feature_columns,
):
    """
    지원 가능한 Window에 대해
    XGBoost Anomaly Score를 계산한다.

    Anomaly Score는 실제 고장 확률이 아니다.
    """

    result_df = feature_df.copy()

    result_df["anomaly_score"] = np.nan

    supported_mask = result_df["supported"]

    if supported_mask.sum() == 0:
        return result_df

    # 저장 당시 Feature 순서 그대로 사용
    X = result_df.loc[
        supported_mask,
        feature_columns,
    ]

    scores = model.predict_proba(X)[:, 1]

    result_df.loc[
        supported_mask,
        "anomaly_score",
    ] = scores

    return result_df


# =========================================================
# 10. 전체 추론 Pipeline
# =========================================================


def run_inference(log_path):
    """
    기업 원본 로그 하나를 입력받아
    Parsing부터 XGBoost Anomaly Score까지 수행한다.

    흐름:
    Raw Log
    → Parsing
    → Cleaning
    → Cutting Segment
    → 1분 Window
    → Feature 14종
    → XGBoost
    → Anomaly Score
    """

    model, feature_columns, baseline = load_model_artifacts()

    parsed_df, written_rows, skipped_lines = parse_raw_log(log_path)

    clean_df = prepare_clean_data(parsed_df)

    segmented_df = extract_cutting_segments(clean_df)

    # 실제 절삭 데이터가 하나도 없는 파일
    if segmented_df.empty:
        return {
            "written_rows": written_rows,
            "skipped_lines": skipped_lines,
            "clean_rows": len(clean_df),
            "cutting_rows": 0,
            "results": pd.DataFrame(),
            "skipped_windows": pd.DataFrame(),
        }

    (
        rows_with_window,
        window_table,
    ) = build_one_minute_windows(segmented_df)

    (
        valid_rows,
        valid_window_table,
        skipped_window_table,
    ) = filter_valid_windows(
        rows_with_window,
        window_table,
    )

    # 충분한 표본을 가진 Window가 없는 경우
    if valid_window_table.empty:
        return {
            "written_rows": written_rows,
            "skipped_lines": skipped_lines,
            "clean_rows": len(clean_df),
            "cutting_rows": len(segmented_df),
            "results": pd.DataFrame(),
            "skipped_windows": skipped_window_table,
        }

    feature_df = calculate_base_features(
        valid_rows,
        valid_window_table,
    )

    feature_df = apply_tool_baseline(
        feature_df,
        baseline,
    )

    result_df = predict_windows(
        feature_df,
        model,
        feature_columns,
    )

    return {
        "written_rows": written_rows,
        "skipped_lines": skipped_lines,
        "clean_rows": len(clean_df),
        "cutting_rows": len(segmented_df),
        "results": result_df,
        "skipped_windows": skipped_window_table,
    }
