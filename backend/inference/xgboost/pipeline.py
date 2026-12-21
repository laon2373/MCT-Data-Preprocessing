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


def _feature_names(columns, model):
    if not isinstance(columns, (list, tuple, pd.Index)) or not len(columns):
        raise ValueError("Feature 명세 오류: 비어 있지 않은 이름 목록이 필요합니다.")
    names = list(columns)
    if any(not isinstance(name, str) or not name.strip() for name in names):
        raise ValueError("Feature 명세 오류: 유효하지 않은 열 이름")
    if len(set(names)) != len(names):
        raise ValueError("Feature 명세 오류: 중복된 열 이름")
    expected = getattr(model, "feature_names_in_", None)
    if expected is not None and list(expected) != names:
        raise ValueError("Feature 명세 오류: 모델의 열 이름 또는 순서와 다릅니다.")
    if getattr(model, "n_features_in_", len(names)) != len(names):
        raise ValueError("Feature 명세 오류: 모델의 입력 열 개수와 다릅니다.")
    return names


def _positive_column(model):
    # 클래스 메타데이터가 없는 이진 예측기는 기존 [정상, 이상] 계약을 따른다.
    classes = np.asarray(getattr(model, "classes_", [0, 1]))
    if classes.shape != (2,) or classes.tolist() not in ([0, 1], [1, 0]):
        raise ValueError(
            "모델 명세 오류: 정상 0과 합성 이상 1의 이진 분류가 필요합니다."
        )
    return int(np.flatnonzero(classes == 1)[0])


def _checked_scores(probabilities, row_count, positive_column):
    try:
        values = np.asarray(probabilities)
    except (ValueError, TypeError) as exc:
        raise ValueError("모델 출력 오류: predict_proba 배열 형식 오류") from exc
    if values.shape != (row_count, 2):
        raise ValueError(
            f"모델 출력 오류: predict_proba의 기대 크기는 ({row_count}, 2)입니다."
        )
    if values.dtype.kind not in "iuf" or not np.isfinite(values).all():
        raise ValueError("모델 출력 오류: 확률은 유한한 실수여야 합니다.")
    if ((values < 0) | (values > 1)).any():
        raise ValueError("모델 출력 오류: 확률이 0~1 범위를 벗어났습니다.")
    return values[:, positive_column]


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

    if not isinstance(feature_info, dict) or "feature_columns" not in feature_info:
        raise ValueError("Feature 명세 오류: feature_columns 항목이 필요합니다.")
    feature_columns = _feature_names(feature_info.get("feature_columns"), model)
    if len(feature_columns) != 14:
        raise ValueError("Feature 명세 오류: 기본 11개와 상대 3개가 필요합니다.")
    _positive_column(model)

    baseline = pd.read_csv(
        BASELINE_PATH,
        encoding="utf-8-sig",
        dtype={"current_tool": "string"},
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

    if not feature_df.columns.is_unique or "supported" not in feature_df:
        raise ValueError("Feature 입력 오류: 열 중복 또는 supported 누락")
    result_df = feature_df.copy()

    result_df["anomaly_score"] = np.nan

    if result_df.empty:
        return result_df
    supported_mask = result_df["supported"]

    if not pd.api.types.is_bool_dtype(supported_mask) or supported_mask.isna().any():
        raise ValueError(
            "Feature 입력 오류: supported는 결측 없는 참/거짓이어야 합니다."
        )
    if not supported_mask.any():
        return result_df

    names = _feature_names(feature_columns, model)
    missing = [name for name in names if name not in feature_df]
    if missing:
        raise ValueError(f"Feature 입력 오류: 필수 열 누락 {missing}")
    # 미지원 행의 문자열 등으로 object가 된 열은 지원 행만으로 타입을 다시 추론한다.
    X = feature_df.loc[supported_mask, names].infer_objects()
    for name, values in X.items():
        if (
            values.dtype.kind not in "iuf"
            or values.isna().any()
            or not np.isfinite(values).all()
        ):
            raise ValueError(f"Feature 입력 오류: {name}은 유한한 숫자여야 합니다.")

    positive_column = _positive_column(model)
    scores = _checked_scores(model.predict_proba(X), len(X), positive_column)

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
    입력 로그 하나를 입력받아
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

    # 업로드 기간에는 분석 가능한 Window가 없는 날짜도 포함한다.
    times = pd.to_datetime(clean_df["timestamp"], format="%Y-%m-%d %H:%M:%S,%f")
    period = {
        "upload_start_date": str(times.min().date()) if times.notna().any() else None,
        "upload_end_date": str(times.max().date()) if times.notna().any() else None,
    }
    segmented_df = extract_cutting_segments(clean_df)

    # 실제 절삭 데이터가 하나도 없는 파일
    if segmented_df.empty:
        return {
            **period,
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
            **period,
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
        **period,
        "written_rows": written_rows,
        "skipped_lines": skipped_lines,
        "clean_rows": len(clean_df),
        "cutting_rows": len(segmented_df),
        "results": result_df,
        "skipped_windows": skipped_window_table,
    }
