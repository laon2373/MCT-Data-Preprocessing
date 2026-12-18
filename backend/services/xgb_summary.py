from __future__ import annotations

import math
import re
from collections import defaultdict

import pandas as pd

# 실제 2026년 5월 31일 로그에서 얻은 Anomaly Score 참고 분포
# 고장 임계값이 아님.
REFERENCE_P95 = 0.018857
REFERENCE_P99 = 0.136186
FEATURE_NAME_MAP = {
    "rpm_mean": "RPM 평균",
    "rpm_std": "RPM 변동성",
    "rpm_min": "RPM 최솟값",
    "rpm_max": "RPM 최댓값",
    "rpm_range": "RPM 변화 폭",
    "load_mean": "Spindle Load 평균",
    "load_std": "Spindle Load 변동성",
    "load_max": "Spindle Load 최댓값",
    "rpm_error_mean": "RPM 오차 평균",
    "rpm_error_std": "RPM 오차 변동성",
    "rpm_error_absmax": "RPM 오차 최대 절댓값",
    "load_vs_normal": "정상 대비 Spindle Load",
    "rpm_std_vs_normal": "정상 대비 RPM 변동",
    "rpm_error_vs_normal": "정상 대비 RPM 오차",
}


def safe_float(value):
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None

    if not math.isfinite(value):
        return None

    return value


def format_dt(value, with_date=True):
    dt = pd.to_datetime(
        value,
        errors="coerce",
    )

    if pd.isna(dt):
        return "-"

    return dt.strftime("%Y-%m-%d %H:%M:%S") if with_date else dt.strftime("%H:%M:%S")


def extract_log_date(filename):
    """
    Data.log_20260531.log처럼 파일명에 YYYYMMDD가 있으면 날짜를 추출한다.
    절삭 데이터가 0건인 날도 '업로드 데이터 기간'에는 포함하기 위함이다.
    """
    match = re.search(r"(20\d{6})", str(filename))

    if not match:
        return None

    dt = pd.to_datetime(
        match.group(1),
        format="%Y%m%d",
        errors="coerce",
    )

    if pd.isna(dt):
        return None

    return dt


def format_date_only(value):
    dt = pd.to_datetime(
        value,
        errors="coerce",
    )

    if pd.isna(dt):
        return "-"

    return dt.strftime("%Y-%m-%d")


def analysis_period_text(result):
    """
    실제 절삭/AI Window가 존재한 기간.
    """
    start = result.get("file_start")
    end = result.get("file_end")

    if not start or not end:
        return "분석 가능한 절삭 구간 없음"

    return f"{format_dt(start)} - {format_dt(end)}"


def uploaded_period_text(result):
    """
    사용자가 업로드한 로그 파일 자체의 기간.
    """
    start = result.get("upload_start_date")
    end = result.get("upload_end_date")

    if not start and not end:
        return analysis_period_text(result)

    if start == end:
        return format_date_only(start)

    return f"{format_date_only(start)} - {format_date_only(end)}"


def score_level(score):
    if score is None:
        return "결과 없음", "#898781"

    if score >= REFERENCE_P99:
        return "높은 이상 유사도", "#d03b3b"

    if score >= REFERENCE_P95:
        return "관찰 필요", "#fab219"

    return "낮은 이상 유사도", "#0ca30c"


def status_label(score):
    """사용자 화면용 쉬운 AI 분석 상태."""
    score = safe_float(score)

    if score is None:
        return "분석 결과 없음"
    if score >= REFERENCE_P99:
        return "우선 확인"
    if score >= REFERENCE_P95:
        return "관찰"
    return "일반 범위"


def percent_change_text(ratio):
    ratio = safe_float(ratio)
    if ratio is None:
        return "-"

    change = (ratio - 1.0) * 100
    sign = "+" if change >= 0 else ""
    return f"{sign}{change:.1f}%"


def multiple_text(value):
    value = safe_float(value)
    if value is None:
        return "-"
    return f"{value:.1f}배"


def selected_window_explanation(row):
    """선택한 구간을 현장 사용자가 읽기 쉬운 문장으로 설명."""
    lines = []

    load_ratio = safe_float(row.get("load_vs_normal"))
    rpm_std = safe_float(row.get("rpm_std_vs_normal"))
    rpm_error = safe_float(row.get("rpm_error_vs_normal"))

    if load_ratio is not None:
        change = (load_ratio - 1) * 100
        if change >= 10:
            lines.append(
                f"Spindle 부하가 이 공구의 평소 기준보다 약 {change:.1f}% 높았습니다."
            )
        elif change >= 2:
            lines.append(f"Spindle 부하가 평소보다 약 {change:.1f}% 조금 높았습니다.")
        elif change <= -10:
            lines.append(f"Spindle 부하가 평소보다 약 {abs(change):.1f}% 낮았습니다.")
        else:
            lines.append("Spindle 부하는 이 공구의 평소 수준과 큰 차이가 없었습니다.")

    if rpm_std is not None:
        if rpm_std >= 2:
            lines.append(f"RPM 흔들림이 평소보다 약 {rpm_std:.1f}배 크게 나타났습니다.")
        elif rpm_std >= 1:
            lines.append("RPM 흔들림이 평소보다 다소 크게 나타났습니다.")
        else:
            lines.append("RPM 흔들림은 평소보다 크게 나타나지 않았습니다.")

    if rpm_error is not None:
        if rpm_error >= 1:
            lines.append(
                f"명령 RPM과 실제 RPM의 차이가 평소 기준보다 약 {rpm_error:.1f}배 크게 나타났습니다."
            )
        else:
            lines.append(
                "명령 RPM과 실제 RPM의 차이는 공구별 평소 기준 안쪽이었습니다."
            )

    return lines


def normalize_single_result(result):
    """
    단일 API 응답을 ZIP 집계와 동일한 구조로 맞춘다.
    """
    result = dict(result)

    filename = result.get(
        "filename",
        "uploaded.log",
    )

    result["analysis_mode"] = "single"
    result["file_count"] = 1
    result["filenames"] = [filename]

    uploaded_date = extract_log_date(filename)

    result["upload_start_date"] = (
        str(uploaded_date.date()) if uploaded_date is not None else None
    )
    result["upload_end_date"] = (
        str(uploaded_date.date()) if uploaded_date is not None else None
    )
    result["daily_results"] = [
        {
            "filename": filename,
            "score_max": result.get("score_max"),
            "score_mean": result.get("score_mean"),
            "highest_window": result.get("highest_window"),
            "top_contributions": result.get("top_contributions", []),
            "clean_rows": result.get("clean_rows", 0),
            "cutting_rows": result.get("cutting_rows", 0),
            "supported_windows": result.get("supported_windows", 0),
            "tool_summary": result.get("tool_summary", []),
            "cutting_segments": result.get("cutting_segments", []),
        }
    ]

    # 모든 Score 포인트에 파일명 부여
    score_series = []

    for item in result.get(
        "score_series",
        [],
    ):
        copied = dict(item)
        copied["source_file"] = filename
        score_series.append(copied)

    result["score_series"] = score_series

    top_windows = []

    for item in result.get(
        "top_windows",
        [],
    ):
        copied = dict(item)
        copied["source_file"] = filename
        top_windows.append(copied)

    result["top_windows"] = top_windows

    window_details = []

    for item in result.get(
        "window_details",
        [],
    ):
        copied = dict(item)
        copied["source_file"] = filename
        window_details.append(copied)

    result["window_details"] = window_details

    return result


def aggregate_zip_results(
    results,
):
    if not results:
        raise ValueError("집계할 분석 결과가 없습니다.")

    all_scores = []
    all_top_windows = []
    all_window_details = []
    all_segments = []
    daily_results = []

    used_tools_set = set()
    supported_tools_set = set()
    unsupported_tools_set = set()
    tool_analysis_rows = defaultdict(
        lambda: {
            "analyzed_windows": 0,
            "baseline_missing_windows": 0,
            "insufficient_windows": 0,
        }
    )
    tool_rows = defaultdict(
        lambda: {
            "cutting_rows": 0,
            "rpm_weighted": 0.0,
            "rpm_weight": 0.0,
            "load_weighted": 0.0,
            "load_weight": 0.0,
        }
    )

    total_clean = 0
    total_cutting = 0
    total_supported = 0
    total_unsupported = 0
    total_insufficient = 0
    weighted_score_sum = 0.0
    weighted_score_n = 0

    interval_weighted = 0.0
    interval_weight = 0.0

    file_starts = []
    file_ends = []
    uploaded_dates = []

    global_highest = None
    global_highest_score = -1.0
    global_contributions = []

    for result in results:
        filename = result.get("filename", "-")

        uploaded_date = extract_log_date(filename)
        if uploaded_date is not None:
            uploaded_dates.append(uploaded_date)

        clean_rows = int(
            result.get(
                "clean_rows",
                0,
            )
        )

        cutting_rows = int(
            result.get(
                "cutting_rows",
                0,
            )
        )

        supported = int(
            result.get(
                "supported_windows",
                0,
            )
        )

        total_clean += clean_rows
        total_cutting += cutting_rows
        total_supported += supported
        total_unsupported += int(
            result.get(
                "unsupported_windows",
                0,
            )
        )
        total_insufficient += int(
            result.get(
                "insufficient_windows",
                0,
            )
        )

        score_mean = safe_float(result.get("score_mean"))

        if score_mean is not None and supported > 0:
            weighted_score_sum += score_mean * supported
            weighted_score_n += supported

        interval_mean = safe_float(result.get("sampling_interval_mean"))

        if interval_mean is not None and cutting_rows > 0:
            interval_weighted += interval_mean * cutting_rows
            interval_weight += cutting_rows

        if result.get("file_start"):
            file_starts.append(
                pd.to_datetime(
                    result["file_start"],
                    errors="coerce",
                )
            )

        if result.get("file_end"):
            file_ends.append(
                pd.to_datetime(
                    result["file_end"],
                    errors="coerce",
                )
            )

        daily_results.append(
            {
                "filename": filename,
                "score_max": result.get("score_max"),
                "score_mean": result.get("score_mean"),
                "highest_window": result.get("highest_window"),
                "top_contributions": result.get(
                    "top_contributions",
                    [],
                ),
                "clean_rows": clean_rows,
                "cutting_rows": cutting_rows,
                "supported_windows": supported,
                "tool_summary": result.get(
                    "tool_summary",
                    [],
                ),
                "cutting_segments": result.get(
                    "cutting_segments",
                    [],
                ),
            }
        )

        # 전체 Score 시계열
        for item in result.get(
            "score_series",
            [],
        ):
            copied = dict(item)
            copied["source_file"] = filename
            all_scores.append(copied)

        # 모든 AI 분석 완료 Window를 월간 상세 조회용으로 합친다.
        for item in result.get(
            "window_details",
            [],
        ):
            copied = dict(item)
            copied["source_file"] = filename
            all_window_details.append(copied)

        used_tools_set.update(
            int(tool)
            for tool in result.get(
                "used_tools",
                [],
            )
        )

        supported_tools_set.update(
            int(tool)
            for tool in result.get(
                "supported_tools",
                [],
            )
        )

        unsupported_tools_set.update(
            int(tool)
            for tool in result.get(
                "unsupported_tools",
                [],
            )
        )

        for item in result.get(
            "tool_analysis_summary",
            [],
        ):
            tool = int(item["tool"])
            agg_tool = tool_analysis_rows[tool]
            agg_tool["analyzed_windows"] += int(item.get("analyzed_windows", 0))
            agg_tool["baseline_missing_windows"] += int(
                item.get("baseline_missing_windows", 0)
            )
            agg_tool["insufficient_windows"] += int(item.get("insufficient_windows", 0))

        # 일별 Top10을 모으면 전체 Top10을 얻기에 충분하다.
        for item in result.get(
            "top_windows",
            [],
        ):
            copied = dict(item)
            copied["source_file"] = filename
            all_top_windows.append(copied)

        # Segment
        for item in result.get(
            "cutting_segments",
            [],
        ):
            copied = dict(item)
            copied["source_file"] = filename
            all_segments.append(copied)

        # 공구 요약
        for item in result.get(
            "tool_summary",
            [],
        ):
            tool = int(item["tool"])

            count = int(
                item.get(
                    "cutting_rows",
                    0,
                )
            )

            agg = tool_rows[tool]
            agg["cutting_rows"] += count

            rpm = safe_float(item.get("rpm_median"))

            load = safe_float(item.get("load_median"))

            if rpm is not None and count > 0:
                agg["rpm_weighted"] += rpm * count
                agg["rpm_weight"] += count

            if load is not None and count > 0:
                agg["load_weighted"] += load * count
                agg["load_weight"] += count

        # 전체 최고점
        score_max = safe_float(result.get("score_max"))

        if score_max is not None and score_max > global_highest_score:
            global_highest_score = score_max

            global_highest = dict(result.get("highest_window") or {})

            global_highest["source_file"] = filename

            global_contributions = result.get(
                "top_contributions",
                [],
            )

    all_top_windows.sort(
        key=lambda x: safe_float(x.get("anomaly_score")) or -1,
        reverse=True,
    )

    tool_summary = []

    for tool, agg in sorted(tool_rows.items()):
        cutting_rows = agg["cutting_rows"]

        tool_summary.append(
            {
                "tool": tool,
                "cutting_rows": cutting_rows,
                "cutting_ratio": (
                    cutting_rows / total_cutting if total_cutting > 0 else 0.0
                ),
                "rpm_median": (
                    agg["rpm_weighted"] / agg["rpm_weight"]
                    if agg["rpm_weight"] > 0
                    else None
                ),
                "load_median": (
                    agg["load_weighted"] / agg["load_weight"]
                    if agg["load_weight"] > 0
                    else None
                ),
            }
        )

    valid_starts = [value for value in file_starts if not pd.isna(value)]

    valid_ends = [value for value in file_ends if not pd.isna(value)]

    return {
        "analysis_mode": "zip",
        "filename": "ZIP 일괄 분석",
        "file_count": len(results),
        "filenames": [r.get("filename", "-") for r in results],
        "parsed_rows": sum(
            int(
                r.get(
                    "parsed_rows",
                    0,
                )
            )
            for r in results
        ),
        "clean_rows": total_clean,
        "cutting_rows": total_cutting,
        "cutting_ratio": (total_cutting / total_clean if total_clean > 0 else 0.0),
        "result_windows": sum(
            int(
                r.get(
                    "result_windows",
                    0,
                )
            )
            for r in results
        ),
        "supported_windows": total_supported,
        "unsupported_windows": total_unsupported,
        "insufficient_windows": total_insufficient,
        "score_mean": (
            weighted_score_sum / weighted_score_n if weighted_score_n > 0 else None
        ),
        "score_max": (global_highest_score if global_highest_score >= 0 else None),
        "highest_window": global_highest,
        "top_windows": all_top_windows[:50],
        "top_contributions": global_contributions,
        "score_series": all_scores,
        "window_details": all_window_details,
        "used_tools": sorted(used_tools_set),
        "supported_tools": sorted(supported_tools_set),
        "unsupported_tools": sorted(unsupported_tools_set),
        "tool_analysis_summary": [
            {
                "tool": tool,
                "analyzed_windows": values["analyzed_windows"],
                "baseline_missing_windows": values["baseline_missing_windows"],
                "insufficient_windows": values["insufficient_windows"],
                "analysis_supported": values["analyzed_windows"] > 0,
            }
            for tool, values in sorted(tool_analysis_rows.items())
        ],
        "used_tool_count": len(tool_summary),
        "segment_count": len(all_segments),
        "sampling_interval_mean": (
            interval_weighted / interval_weight if interval_weight > 0 else None
        ),
        "file_start": (str(min(valid_starts)) if valid_starts else None),
        "file_end": (str(max(valid_ends)) if valid_ends else None),
        "upload_start_date": (
            str(min(uploaded_dates).date()) if uploaded_dates else None
        ),
        "upload_end_date": (
            str(max(uploaded_dates).date()) if uploaded_dates else None
        ),
        "tool_summary": tool_summary,
        "cutting_segments": all_segments,
        "daily_results": daily_results,
    }


def build_reason_lines(
    highest,
    contributions,
):
    if not highest:
        return []

    lines = []

    load_ratio = safe_float(highest.get("load_vs_normal"))

    if load_ratio is not None:
        if load_ratio >= 1.10:
            lines.append(
                "Spindle Load가 공구별 정상 기준보다 "
                f"약 {(load_ratio - 1) * 100:.1f}% 높았습니다."
            )
        elif load_ratio >= 1.02:
            lines.append(
                "Spindle Load가 공구별 정상 기준보다 "
                f"약 {(load_ratio - 1) * 100:.1f}% 조금 높았습니다."
            )
        else:
            lines.append("Spindle Load는 공구별 정상 기준과 큰 차이가 없었습니다.")

    rpm_std = safe_float(highest.get("rpm_std_vs_normal"))

    if rpm_std is not None:
        if rpm_std >= 2:
            lines.append(
                "RPM 변동성이 공구별 정상 기준보다 "
                f"약 {rpm_std:.1f}배 크게 나타났습니다."
            )
        elif rpm_std >= 1:
            lines.append("RPM 변동성이 평소보다 다소 크게 나타났습니다.")
        else:
            lines.append("RPM 변동성은 평소보다 크게 나타나지 않았습니다.")

    rpm_error = safe_float(highest.get("rpm_error_vs_normal"))

    if rpm_error is not None:
        if rpm_error >= 1:
            lines.append(
                "명령 RPM과 실제 RPM의 차이가 "
                "공구별 정상 허용 기준보다 크게 나타났습니다."
            )
        else:
            lines.append(
                "명령 RPM과 실제 RPM의 차이는 공구별 정상 허용 기준 안쪽이었습니다."
            )

    if contributions:
        names = [
            FEATURE_NAME_MAP.get(
                item.get("feature"),
                item.get("feature"),
            )
            for item in contributions
        ]

        names = [name for name in names if name]

        if names:
            lines.append(
                "XGBoost 내부 판단에서는 "
                + ", ".join(names)
                + " 항목의 영향이 상대적으로 컸습니다."
            )

    return lines
