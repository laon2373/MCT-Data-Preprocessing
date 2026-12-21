from pathlib import Path

import pandas as pd

# 프로젝트 기준 경로
PROJECT_DIR = Path(__file__).resolve().parents[2]
INPUT_PATH = PROJECT_DIR / "output" / "mct_parsed.csv"
OUTPUT_PATH = PROJECT_DIR / "output" / "mct_clean.csv"

# 정상 수집 간격이 약 5~6초이므로 15초 초과를 수집 공백으로 표시
INTERVAL_THRESHOLD_SECONDS = 15


def prepare_clean_data(df):
    """
    기존 build_clean_dataset.py와 동일한 규칙으로
    Parsing 데이터를 분석용 Clean 데이터로 변환한다.
    """

    clean_df = df.copy()

    original_rows = len(clean_df)

    clean_df["timestamp"] = pd.to_datetime(
        clean_df["timestamp"],
        format="%Y-%m-%d %H:%M:%S,%f",
        errors="raise",
    )

    clean_df = clean_df.sort_values(["machine", "timestamp"]).reset_index(drop=True)

    # 직전 측정값과의 수집 간격
    clean_df["interval_seconds"] = (
        clean_df.groupby("machine")["timestamp"].diff().dt.total_seconds()
    )

    # 좌표 mm 변환
    clean_df["x_axis_mm"] = clean_df["x_axis"] / 10000
    clean_df["y_axis_mm"] = clean_df["y_axis"] / 10000
    clean_df["z_axis_mm"] = clean_df["z_axis"] / 10000

    # 상태 Flag
    # 결측은 판단 불가로 남기며 그 자체로 설비 이벤트를 발생시키지 않는다.
    clean_df["is_alarm_missing"] = clean_df["alarm"].isna()
    clean_df["is_alarm"] = ~clean_df["is_alarm_missing"] & clean_df["alarm"].ne(0)

    clean_df["is_emergency"] = clean_df["emergency"].eq(1)

    clean_df["is_reset"] = clean_df["emergency"].eq(2)

    clean_df["is_spindle_overload"] = clean_df["spindle_load"].gt(100)

    clean_df["is_abnormal_interval"] = clean_df["interval_seconds"].gt(
        INTERVAL_THRESHOLD_SECONDS
    )

    clean_df["has_event"] = clean_df[
        [
            "is_alarm",
            "is_emergency",
            "is_reset",
            "is_spindle_overload",
            "is_abnormal_interval",
        ]
    ].any(axis=1)

    # 기존 mct_clean.csv와 같은 timestamp 형식
    clean_df["timestamp"] = (
        clean_df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S,%f").str[:-3]
    )

    if len(clean_df) != original_rows:
        raise RuntimeError("Cleaning 과정에서 행 수가 변경되었습니다.")

    return clean_df


def main():
    # 파싱 완료 데이터 불러오기
    df = pd.read_csv(
        INPUT_PATH,
        encoding="utf-8-sig",
        low_memory=False,
    )

    original_rows = len(df)

    df = prepare_clean_data(df)

    # 최종 분석용 데이터 저장
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")

    print("[최종 정제 데이터 생성 완료]")
    print(f"입력 행 수: {original_rows:,}")
    print(f"출력 행 수: {len(df):,}")
    print(f"알람 행 수: {df['is_alarm'].sum():,}")
    print(f"실제 비상 상태 행 수: {df['is_emergency'].sum():,}")
    print(f"RESET 상태 행 수: {df['is_reset'].sum():,}")
    print(f"스핀들 부하 100% 초과: {df['is_spindle_overload'].sum():,}")
    print(f"수집 간격 15초 초과: {df['is_abnormal_interval'].sum():,}")
    print(f"전체 관심 관측치: {df['has_event'].sum():,}")
    print(f"저장 위치: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
