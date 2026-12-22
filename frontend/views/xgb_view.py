"""
합성 MCT 지도학습 이상 패턴 분석 대시보드

지원:
- 단일 .log 분석
- 여러 .log가 들어 있는 .zip 일괄 분석
- XGBoost Anomaly Score 추이
- 관찰 후보 구간 / 상세 해석
- 업로드 데이터 요약
- PDF 요약 보고서 다운로드

주의:
- Anomaly Score는 실제 고장 확률이 아니다.
"""

from __future__ import annotations

import hashlib
import html
import logging
from pathlib import Path
from zipfile import BadZipFile

import pandas as pd
import requests
import streamlit as st

from backend.services.xgb_summary import (
    FEATURE_NAME_MAP,
    analysis_period_text,
    build_reason_lines,
    format_dt,
    multiple_text,
    normalize_single_result,
    percent_change_text,
    safe_float,
    selected_window_explanation,
    status_label,
    uploaded_period_text,
)

try:
    import plotly.graph_objects as go
except ImportError:
    go = None


from backend.services.pdf_report import make_pdf_report
from frontend.client import analyze_zip as request_zip
from frontend.client import api_predict_log
from frontend.views.comparison_view import render_model_results


def analyze_zip(uploaded_bytes):
    progress = st.progress(0, text="로그 파일 분석 준비 중...")
    status = st.empty()

    def notify(index, total, name):
        if name is not None:
            status.info(f"[{index}/{total}] {name} 분석 중")
        else:
            progress.progress(index / total, text=f"{index}/{total} 로그 분석 완료")
            if index == total:
                status.success(f"{total}개 로그 파일 분석이 완료되었습니다.")

    try:
        return request_zip(uploaded_bytes, notify)
    finally:
        progress.empty()


from frontend.theme import NOBAR, T, kpi_row, section, style
from frontend.views.home import sample_path


def render_xgb_view():
    with st.container(border=True, key="inputs"):
        source = st.segmented_control(
            "입력 선택",
            ["로그 업로드", "정상 예시", "이상 주입 예시"],
            default="로그 업로드",
            label_visibility="collapsed",
        )
        if not source:
            st.info("분석할 입력을 선택하세요.")
            return
        if source == "로그 업로드":
            uploaded_file = st.file_uploader(
                "MCT 로그", type=["log", "zip"], label_visibility="collapsed"
            )
            if uploaded_file is None:
                st.caption(
                    "LOG 또는 ZIP을 선택하거나 합성 Test 예시로 분석을 시작하세요."
                )
                return
            filename, file_bytes = uploaded_file.name, uploaded_file.getvalue()
        else:
            try:
                sample = sample_path("normal" if source == "정상 예시" else "anomaly")
                filename, file_bytes = sample.name, sample.read_bytes()
            except (OSError, ValueError, KeyError, TypeError):
                st.info("합성 Test 로그가 없습니다. 실험 폴더를 확인하세요.")
                return
        current_hash = (filename, hashlib.sha256(file_bytes).hexdigest())
        suffix = Path(filename).suffix.lower()
        left, right = st.columns([3, 1], vertical_alignment="center")
        left.caption(
            f"{filename}  ·  {len(file_bytes) / 1024:,.1f} KB  ·  {'ZIP 일괄 분석' if suffix == '.zip' else '단일 LOG'}"
        )
        with right:
            if st.button(
                "분석 시작",
                type="primary",
                width="stretch",
            ):
                st.session_state.pop("supervised_result", None)
                try:
                    if suffix == ".log":
                        with st.spinner(
                            "로그 정제 → 절삭 구간 추출 → XGBoost 추론 중..."
                        ):
                            raw_result = api_predict_log(
                                filename,
                                file_bytes,
                            )

                            result = normalize_single_result(raw_result)

                    else:
                        result = analyze_zip(file_bytes)

                    st.session_state["supervised_result"] = result

                    st.session_state["supervised_file_hash"] = current_hash

                except requests.exceptions.ConnectionError:
                    st.error(
                        "FastAPI 서버에 연결할 수 없습니다. "
                        "`python -m uvicorn backend.api.main:app --reload` 실행 여부를 확인해주세요."
                    )

                    return
                except requests.exceptions.Timeout:
                    st.error("로그 분석 요청 시간이 초과되었습니다.")
                    return

                except (
                    requests.RequestException,
                    RuntimeError,
                    ValueError,
                    KeyError,
                    OSError,
                    BadZipFile,
                ) as exc:
                    st.error(f"분석 실패 · {exc}")
                    return

    has_result = (
        "supervised_result" in st.session_state
        and st.session_state.get("supervised_file_hash") == current_hash
    )

    # =========================================================
    # 결과 Dashboard
    # =========================================================

    if has_result:
        result = st.session_state["supervised_result"]
        policy = result["score_policy"]
        threshold = policy["threshold"]
        p95, p99 = policy["p95"], policy["p99"]
        score_max = safe_float(result.get("score_max"))

        score_mean = safe_float(result.get("score_mean"))

        highest = result.get("highest_window") or {}

        mode_text = (
            "ZIP 다중 로그" if result.get("analysis_mode") == "zip" else "단일 로그"
        )

        upload_period = uploaded_period_text(result)
        ai_period = analysis_period_text(result)

        # PDF
        pdf_col1, pdf_col2 = st.columns([4, 1])

        with pdf_col1:
            st.caption(
                f"{mode_text} · {result['file_count']}개 파일 · {upload_period}　/　절삭 기록 {ai_period}"
            )
            st.caption(
                f"정상 Validation 참고선　P95 {p95:.5f}　·　P99 {p99:.5f}　 /　합성 이상 기준 ≥ {threshold:g}"
            )

        with pdf_col2:
            try:
                pdf_bytes = make_pdf_report(result)

                st.download_button(
                    "PDF 보고서",
                    data=pdf_bytes,
                    file_name="mct_supervised_report.pdf",
                    mime="application/pdf",
                    width="stretch",
                )

            except (RuntimeError, ValueError, OSError) as exc:
                st.caption(str(exc))
            except Exception:
                # A renderer failure must not prevent access to the analysis tabs.
                logging.getLogger(__name__).exception("PDF rendering failed")
                st.caption("PDF 생성에 실패했습니다. 분석 결과는 아래에서 확인할 수 있습니다.")

        tab1, tab2, tab3, tab4 = st.tabs(
            [
                "점수 추이",
                "구간 상세",
                "가공 데이터 현황",
                "판정 기준",
            ]
        )

        # =====================================================
        # ① 이상 점수 추이
        # =====================================================

        with tab1:
            scores = pd.Series(
                [row["anomaly_score"] for row in result["window_details"]], dtype=float
            )
            positive = int(scores.ge(threshold).sum())
            observed = int((scores.ge(p95) & scores.lt(threshold)).sum())
            unsupported = result["unsupported_windows"]
            short = result["insufficient_windows"]
            kpi_row(
                [
                    {
                        "label": "최고 점수",
                        "value": f"{score_max:.4f}" if score_max is not None else "—",
                        "sub": f"평균 {score_mean:.4f}"
                        if score_mean is not None
                        else "점수 없음",
                    },
                    {
                        "label": "일반 범위",
                        "value": f"{int(scores.lt(min(threshold, p95)).sum()):,}",
                        "unit": "개",
                        "dot": T["good"],
                        "sub": "관찰 기준 미만",
                    },
                    {
                        "label": "주의 · 관찰",
                        "value": f"{observed:,}",
                        "unit": "개",
                        "dot": T["warn"],
                        "sub": "P95 이상 · 이상 기준 미만",
                    },
                    {
                        "label": "이상 판정",
                        "value": f"{positive:,}",
                        "unit": "개",
                        "dot": T["critical"],
                        "sub": f"점수 {threshold:g} 이상",
                    },
                    {
                        "label": "분석 제외",
                        "value": f"{unsupported + short:,}",
                        "unit": "개",
                        "dot": T["muted"],
                        "sub": f"기준 없음 {unsupported:,} · 표본 부족 {short:,}",
                    },
                ]
            )
            if highest:
                st.caption(
                    f"최고 점수 구간　{format_dt(highest['window_start'])}　·　공구 T{int(highest['current_tool']):02d}　·　분석 가능 {len(scores):,}개"
                )
            score_df = pd.DataFrame(
                result.get(
                    "score_series",
                    [],
                )
            )

            if not score_df.empty and "window_start" in score_df.columns:
                score_df["window_start"] = pd.to_datetime(
                    score_df["window_start"],
                    errors="coerce",
                )

                score_df = score_df.dropna(
                    subset=[
                        "window_start",
                        "anomaly_score",
                    ]
                ).sort_values("window_start")

            if go is None:
                st.warning("추이 그래프를 표시하려면 plotly가 필요합니다.")

            elif score_df.empty:
                st.info(
                    "점수를 계산할 수 있는 구간이 없습니다. 절삭 표본 수와 공구별 정상 기준을 확인하세요."
                )

            else:
                fig = go.Figure()

                fig.add_trace(
                    go.Scatter(
                        x=score_df["window_start"],
                        y=score_df["anomaly_score"],
                        mode="markers"
                        if result.get("analysis_mode") == "zip"
                        else "lines+markers",
                        marker={
                            "size": 7,
                            "color": [
                                T["critical"]
                                if n >= threshold
                                else T["warn"]
                                if n >= p95
                                else T["good"]
                                for n in score_df.anomaly_score
                            ],
                        },
                        name="이상 패턴 점수",
                        line={
                            "color": T["blue"],
                            "width": 1.6,
                        },
                        hovertemplate=(
                            "%{x|%Y-%m-%d %H:%M:%S}<br>Score %{y:.6f}<extra></extra>"
                        ),
                    )
                )

                fig.add_hline(
                    y=p95,
                    line_dash="dash",
                    line_color=T["yellow"],
                    annotation_text=(f"P95 {p95:.5f}"),
                    annotation_position="top left",
                )

                fig.add_hline(
                    y=p99,
                    line_dash="dot",
                    line_color=T["orange"],
                    annotation_text=(f"P99 {p99:.5f}"),
                    annotation_position="top right",
                )

                fig.add_hline(
                    y=threshold,
                    line_color=T["red"],
                    annotation_text=f"이상 기준 {threshold:g}",
                )
                zoom = st.toggle(
                    "정상 참고선 주변 확대",
                    help="낮은 점수 구간을 확대합니다. 범위 밖 이상 점수는 전체 보기에서 확인하세요.",
                )
                fig.update_yaxes(
                    range=[0, max(p99 * 1.65, 1e-6) if zoom else 1.06],
                    title="이상 패턴 점수",
                )

                style(
                    fig,
                    height=360,
                    legend=False,
                    top=20,
                )

                st.plotly_chart(
                    fig,
                    width="stretch",
                    config=NOBAR,
                )
            st.caption(
                "P95와 P99는 합성 Validation 정상 구간의 분포입니다. P99 초과만으로 이상을 판정하지 않습니다."
            )

            # ZIP의 경우 일별 최고점
            if result.get("analysis_mode") == "zip":
                section(
                    "DAILY",
                    "일별 최고 Anomaly Score",
                    "ZIP 분석에서 어느 날짜에 상대적으로 높은 Score가 나타났는지 확인합니다.",
                )

                daily_rows = []

                for item in result.get(
                    "daily_results",
                    [],
                ):
                    high = item.get("highest_window") or {}

                    daily_rows.append(
                        {
                            "날짜": format_dt(high.get("window_start"))[:10],
                            "파일": item.get("filename", "-"),
                            "최대 Score": safe_float(item.get("score_max")),
                            "평균 Score": safe_float(item.get("score_mean")),
                            "공구": (
                                f"Tool {high.get('current_tool')}" if high else "-"
                            ),
                        }
                    )

                daily_df = pd.DataFrame(daily_rows).dropna(subset=["최대 Score"])

                if go is not None and not daily_df.empty:
                    daily_df["날짜"] = pd.to_datetime(
                        daily_df["날짜"],
                        errors="coerce",
                    )

                    daily_df = (
                        daily_df.sort_values("최대 Score")
                        .drop_duplicates("날짜", keep="last")
                        .sort_values("날짜")
                    )
                    daily_fig = go.Figure()

                    daily_fig.add_trace(
                        go.Bar(
                            x=daily_df["날짜"],
                            y=daily_df["최대 Score"],
                            name="일별 최대 Score",
                            marker_color=T["blue"],
                            hovertemplate=(
                                "%{x|%m/%d}<br>최대 %{y:.6f}<extra></extra>"
                            ),
                        )
                    )

                    daily_fig.add_hline(
                        y=p95,
                        line_dash="dash",
                        line_color=T["yellow"],
                    )

                    daily_fig.add_hline(
                        y=p99,
                        line_dash="dot",
                        line_color=T["red"],
                    )
                    daily_fig.add_hline(y=threshold, line_color=T["red"])
                    style(
                        daily_fig,
                        height=350,
                    )

                    st.plotly_chart(
                        daily_fig,
                        width="stretch",
                        config=NOBAR,
                    )

                st.dataframe(
                    daily_df.sort_values(
                        "최대 Score",
                        ascending=False,
                    ),
                    width="stretch",
                    hide_index=True,
                )

        # =====================================================
        # 구간 상세
        # =====================================================

        with tab2:
            section(
                "WINDOW REVIEW",
                "확인이 필요한 시간대",
                "AI 분석이 완료된 모든 공구와 모든 1분 구간을 조회할 수 있습니다. 높은 점수부터 확인하되 실제 작업 상황을 함께 보세요.",
            )

            detail_df = pd.DataFrame(
                result.get(
                    "window_details",
                    [],
                )
            )

            all_used_tools = sorted(
                int(tool)
                for tool in result.get(
                    "used_tools",
                    [],
                )
            )

            supported_tools = {
                int(tool)
                for tool in result.get(
                    "supported_tools",
                    [],
                )
            }

            unsupported_tools = {
                int(tool)
                for tool in result.get(
                    "unsupported_tools",
                    [],
                )
            }

            if detail_df.empty:
                st.info("AI 분석이 완료된 1분 구간이 없습니다.")

            else:
                detail_df["window_start_dt"] = pd.to_datetime(
                    detail_df["window_start"],
                    errors="coerce",
                )
                detail_df["window_end_dt"] = pd.to_datetime(
                    detail_df["window_end"],
                    errors="coerce",
                )
                detail_df["current_tool"] = pd.to_numeric(
                    detail_df["current_tool"],
                    errors="coerce",
                ).astype("Int64")
                detail_df["anomaly_score"] = pd.to_numeric(
                    detail_df["anomaly_score"],
                    errors="coerce",
                )
                detail_df = detail_df.dropna(
                    subset=["window_start_dt", "current_tool", "anomaly_score"]
                ).copy()

                total_ai = len(detail_df)
                p95_count = int((detail_df["anomaly_score"] >= p95).sum())
                p99_count = int((detail_df["anomaly_score"] >= p99).sum())
                positive_count = int((detail_df["anomaly_score"] >= threshold).sum())

                kpi_row(
                    [
                        {
                            "label": "AI 분석 완료 구간",
                            "value": f"{total_ai:,}개",
                            "sub": "1분 단위 절삭 구간",
                        },
                        {
                            "label": "평소보다 높은 구간",
                            "value": f"{p95_count:,}개",
                            "dot": T["yellow"],
                            "sub": "상위 5% 참고선 이상",
                        },
                        {
                            "label": "P99 이상 구간",
                            "value": f"{p99_count:,}개",
                            "dot": T["warn"],
                            "sub": "상위 1% 참고선 이상",
                        },
                        {
                            "label": f"점수 {threshold:g} 이상",
                            "value": f"{positive_count:,}개",
                            "sub": "우선 확인 · 합성 이상 판정",
                        },
                        {
                            "label": "사용 공구 / AI 분석 가능",
                            "value": f"{len(all_used_tools)}종 / {len(supported_tools)}종",
                            "sub": "전체 사용 공구를 필터에서 확인 가능",
                        },
                    ]
                )

                st.markdown(
                    """
                    <div class="panel">
                    <div class="panel-title">화면을 이렇게 보면 됩니다</div>
                    <div class="panel-text">
                    <b>우선 확인</b>은 Validation에서 선정한 이상 기준 이상입니다.
                    먼저 해당 시각에 공구 교체·공정 전환·절삭 종료가 있었는지 확인하고,
                    그런 정상 변화가 아니라면 평소 대비 부하·RPM 흔들림·RPM 오차를 살펴보세요.
                    </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                # ---------------- Filters ----------------
                date_values = sorted(
                    detail_df["window_start_dt"].dt.date.unique().tolist()
                )

                col_date, col_tool, col_state = st.columns([1, 1, 1.35])

                with col_date:
                    selected_date = st.selectbox(
                        "날짜",
                        options=["전체"] + date_values,
                        format_func=lambda value: (
                            "전체 날짜"
                            if value == "전체"
                            else value.strftime("%Y-%m-%d")
                        ),
                    )

                with col_tool:
                    selected_tool = st.selectbox(
                        "공구",
                        options=["전체"] + all_used_tools,
                        format_func=lambda value: (
                            "전체 공구"
                            if value == "전체"
                            else (
                                f"Tool {value} · AI 분석 가능"
                                if value in supported_tools
                                else f"Tool {value} · 정상 기준 없음"
                            )
                        ),
                    )

                with col_state:
                    selected_state = st.selectbox(
                        "AI 분석 상태",
                        options=[
                            f"이상 판정 ({threshold:g} 이상)",
                            "관찰 포함 · P95 이상 또는 이상 판정",
                            "전체 분석 구간",
                        ],
                    )

                filtered = detail_df.copy()

                if selected_date != "전체":
                    filtered = filtered[
                        filtered["window_start_dt"].dt.date == selected_date
                    ]

                if selected_tool != "전체":
                    if selected_tool in unsupported_tools:
                        st.warning(
                            f"Tool {selected_tool}은 실제 절삭 데이터에는 존재하지만 "
                            "학습용 정상 기준(Baseline)이 없어 XGBoost 상세 분석에서 제외되었습니다. "
                            "공구 사용 현황은 가공 데이터 현황에서 확인할 수 있습니다."
                        )
                        filtered = filtered.iloc[0:0]
                    else:
                        filtered = filtered[
                            filtered["current_tool"].astype(int) == int(selected_tool)
                        ]

                if selected_state.startswith("이상 판정"):
                    filtered = filtered[filtered["anomaly_score"] >= threshold]
                elif selected_state.startswith("관찰 포함"):
                    filtered = filtered[
                        filtered["anomaly_score"] >= min(p95, threshold)
                    ]

                filtered = filtered.sort_values(
                    "anomaly_score",
                    ascending=False,
                )

                st.caption(
                    f"현재 조건에 해당하는 구간: {len(filtered):,}개 · 점수가 높은 순으로 최대 300개를 표에 표시합니다."
                )

                if filtered.empty:
                    if not (
                        selected_tool != "전체" and selected_tool in unsupported_tools
                    ):
                        st.info("선택한 조건에 해당하는 분석 구간이 없습니다.")
                else:
                    display_source = filtered.head(300).copy()

                    display = pd.DataFrame(
                        {
                            "시작 시간": display_source["window_start_dt"].dt.strftime(
                                "%Y-%m-%d %H:%M:%S"
                            ),
                            "종료 시간": display_source["window_end_dt"].dt.strftime(
                                "%H:%M:%S"
                            ),
                            "공구": "Tool "
                            + display_source["current_tool"].astype(int).astype(str),
                            "이상 패턴 점수": display_source["anomaly_score"].round(6),
                            "평소 대비 부하": display_source["load_vs_normal"].map(
                                percent_change_text
                            ),
                            "RPM 흔들림": display_source["rpm_std_vs_normal"].map(
                                multiple_text
                            ),
                            "RPM 오차": display_source["rpm_error_vs_normal"].map(
                                multiple_text
                            ),
                            "AI 분석 상태": display_source["anomaly_score"].map(
                                lambda score: status_label(score, policy)
                            ),
                        }
                    )

                    st.dataframe(
                        display,
                        width="stretch",
                        hide_index=True,
                    )

                    st.markdown("##### 선택 구간 쉽게 보기")

                    labels = []

                    for idx, row in filtered.head(300).iterrows():
                        labels.append(
                            (
                                idx,
                                (
                                    f"{format_dt(row['window_start'])} · "
                                    f"Tool {int(row['current_tool'])} · "
                                    f"이상 패턴 점수 {row['anomaly_score']:.6f}"
                                ),
                            )
                        )

                    selected_label = st.selectbox(
                        "상세 구간",
                        options=[label for _, label in labels],
                        label_visibility="collapsed",
                    )

                    selected_index = next(
                        idx for idx, label in labels if label == selected_label
                    )

                    row = filtered.loc[selected_index]
                    selected_score = safe_float(row["anomaly_score"])
                    selected_status = status_label(selected_score, policy)
                    selected_color = {
                        "우선 확인": T["critical"],
                        "관찰": T["warn"],
                        "일반 범위": T["good"],
                    }.get(selected_status, T["muted"])

                    kpi_row(
                        [
                            {
                                "label": "AI 분석 상태",
                                "value": selected_status,
                                "dot": selected_color,
                            },
                            {
                                "label": "공구",
                                "value": f"T{int(row['current_tool']):02d}",
                            },
                            {
                                "label": "이상 패턴 점수",
                                "value": f"{selected_score:.6f}",
                                "sub": "실제 고장 확률이 아님",
                            },
                            {
                                "label": "평소 대비 부하",
                                "value": percent_change_text(row.get("load_vs_normal")),
                                "sub": "해당 공구의 평소 기준 대비",
                            },
                            {
                                "label": "RPM 흔들림",
                                "value": multiple_text(row.get("rpm_std_vs_normal")),
                                "sub": "평소 변동성 대비",
                            },
                            {
                                "label": "RPM 오차",
                                "value": multiple_text(row.get("rpm_error_vs_normal")),
                                "sub": "평소 허용 기준 대비",
                            },
                        ]
                    )

                    explanation_lines = selected_window_explanation(row)
                    explanation_html = "".join(
                        f"<li>{html.escape(line)}</li>" for line in explanation_lines
                    )

                    if selected_status == "우선 확인":
                        intro = (
                            "<b>이 시간대는 우선 확인을 권장합니다.</b> "
                            "다만 공구 교체나 공정 전환이었다면 정상적인 작업 변화일 수 있습니다."
                        )
                    elif selected_status == "관찰":
                        intro = (
                            "<b>평소보다 높은 패턴이 관찰되었습니다.</b> "
                            "전후 작업 상황과 함께 확인하는 것이 좋습니다."
                        )
                    else:
                        intro = (
                            "<b>합성 정상 기준에서 일반 범위에 가까운 구간입니다.</b> "
                            "파일 내부 비교를 위해 상세 값을 제공합니다."
                        )

                    st.markdown(
                        f"""
                        <div class="warning-panel">
                        <div class="panel-title">그래서 이 시간대는 어떻게 보면 되나요?</div>
                        <div class="panel-text">{intro}</div>
                        <ul>{explanation_html}</ul>
                        <div class="small-note">
                        이상 패턴 점수는 XGBoost가 학습한 가상 이상 패턴과의 유사도이며 실제 고장 확률이 아닙니다.
                        </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            # 전체 최고점은 XGBoost Feature Contribution까지 계산되어 있으므로 별도 표시
            if highest:
                section(
                    "MODEL EXPLANATION",
                    "전체 데이터에서 가장 높은 점수의 판단 근거",
                    "가장 높은 점수 구간에 대해서는 XGBoost 내부 기여 Feature까지 함께 보여줍니다.",
                )

                reasons = build_reason_lines(
                    highest,
                    result.get(
                        "top_contributions",
                        [],
                    ),
                )

                left, right = st.columns([1.15, 1])

                with left:
                    reason_html = "".join(
                        f"<li>{html.escape(line)}</li>" for line in reasons
                    )

                    st.markdown(
                        f"""
                        <div class="warning-panel">
                        <div class="panel-title">
                        Tool {highest.get("current_tool", "-")} · {format_dt(highest.get("window_start"))}
                        </div>
                        <ul>{reason_html}</ul>
                        <div class="small-note">
                        모델 내부의 판단 근거이며 실제 고장 원인을 확정한 결과는 아닙니다.
                        </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                with right:
                    contributions = result.get(
                        "top_contributions",
                        [],
                    )

                    if contributions:
                        contribution_df = pd.DataFrame(contributions)
                        contribution_df["AI가 본 주요 변화"] = contribution_df[
                            "feature"
                        ].map(lambda x: FEATURE_NAME_MAP.get(x, x))
                        contribution_df["모델 기여도"] = contribution_df[
                            "contribution"
                        ].round(4)

                        st.dataframe(
                            contribution_df[["AI가 본 주요 변화", "모델 기여도"]],
                            width="stretch",
                            hide_index=True,
                        )

                    st.markdown(
                        """
                        <div class="good-panel">
                        <div class="panel-title">현장에서는 이것부터 확인하세요</div>
                        <div class="panel-text">
                        ① 해당 시각의 공구 교체·공정 전환 여부<br>
                        ② 해당 공구의 마모·파손·체결 상태<br>
                        ③ Spindle 부하와 명령/실제 RPM의 순간 변화
                        </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        # =====================================================
        # ③ 업로드 데이터 분석
        # =====================================================

        with tab3:
            section(
                "DATA PROFILE",
                "가공 데이터 현황",
                "AI 결과와 별개로 업로드한 로그에 어떤 공구와 절삭 작업이 있었는지 확인합니다.",
            )

            interval_mean = safe_float(result.get("sampling_interval_mean"))

            kpi_row(
                [
                    {
                        "label": "분석 파일",
                        "value": f"{int(result.get('file_count', 1))}개",
                        "sub": mode_text,
                    },
                    {
                        "label": "전체 측정 데이터",
                        "value": f"{int(result.get('clean_rows', 0)):,}",
                        "sub": "파싱·정제 후 행",
                    },
                    {
                        "label": "실제 절삭 데이터",
                        "value": f"{int(result.get('cutting_rows', 0)):,}",
                        "sub": f"전체의 {safe_float(result.get('cutting_ratio')) * 100:.1f}%"
                        if safe_float(result.get("cutting_ratio")) is not None
                        else "-",
                    },
                    {
                        "label": "사용 공구",
                        "value": f"{int(result.get('used_tool_count', 0))}종",
                        "sub": f"AI 분석 가능 {len(result.get('supported_tools', []))}종",
                    },
                    {
                        "label": "연속 절삭 구간",
                        "value": f"{int(result.get('segment_count', 0))}개",
                    },
                    {
                        "label": "추정 수집 간격",
                        "value": f"{interval_mean:.2f}초"
                        if interval_mean is not None
                        else "-",
                        "sub": "절삭 Window 기반 추정",
                    },
                ]
            )

            tool_summary = pd.DataFrame(
                result.get(
                    "tool_summary",
                    [],
                )
            )

            if not tool_summary.empty:
                section(
                    "TOOL USAGE",
                    "공구별 사용 현황",
                    "공구별 절삭 데이터량과 대표 운전 수준을 비교합니다.",
                )

                tool_summary["공구"] = "Tool " + tool_summary["tool"].astype(
                    int
                ).astype(str)

                tool_summary["절삭 비율(%)"] = (
                    tool_summary["cutting_ratio"] * 100
                ).round(1)

                tool_summary["대표 RPM"] = pd.to_numeric(
                    tool_summary["rpm_median"],
                    errors="coerce",
                ).round(0)

                tool_summary["대표 LOAD"] = pd.to_numeric(
                    tool_summary["load_median"],
                    errors="coerce",
                ).round(1)

                left, right = st.columns([1.2, 1])

                with left:
                    st.dataframe(
                        tool_summary[
                            [
                                "공구",
                                "cutting_rows",
                                "절삭 비율(%)",
                                "대표 RPM",
                                "대표 LOAD",
                            ]
                        ].rename(
                            columns={
                                "cutting_rows": "절삭 데이터 수",
                            }
                        ),
                        width="stretch",
                        hide_index=True,
                    )

                    if result.get("analysis_mode") == "zip":
                        st.caption(
                            "ZIP의 대표 RPM/LOAD는 일별 대표값을 절삭 데이터 수로 가중한 참고값입니다."
                        )

                with right:
                    if go is not None:
                        fig = go.Figure(
                            go.Bar(
                                x=tool_summary["공구"],
                                y=tool_summary["cutting_rows"],
                                marker_color=T["blue"],
                                hovertemplate=(
                                    "%{x}<br>절삭 데이터 %{y:,}<extra></extra>"
                                ),
                            )
                        )

                        style(
                            fig,
                            height=340,
                            legend=False,
                        )

                        fig.update_layout(
                            xaxis_title="공구",
                            yaxis_title="절삭 데이터 수",
                        )

                        st.plotly_chart(
                            fig,
                            width="stretch",
                            config=NOBAR,
                        )

            # ZIP이면 날짜별 공정 흐름 선택
            segments = pd.DataFrame(
                result.get(
                    "cutting_segments",
                    [],
                )
            )

            if not segments.empty:
                section(
                    "PROCESS TIMELINE",
                    "절삭 작업 흐름",
                    "시간대별로 어떤 공구가 절삭 작업에 사용되었는지 확인합니다.",
                )

                segments["start_dt"] = pd.to_datetime(
                    segments["start"],
                    errors="coerce",
                )

                segments["end_dt"] = pd.to_datetime(
                    segments["end"],
                    errors="coerce",
                )

                segments = segments.dropna(
                    subset=[
                        "start_dt",
                        "end_dt",
                    ]
                )

                timeline_df = segments.copy()

                if result.get("analysis_mode") == "zip" and not segments.empty:
                    available_dates = sorted(segments["start_dt"].dt.date.unique())

                    selected_date = st.selectbox(
                        "Timeline 날짜",
                        options=available_dates,
                        format_func=lambda d: d.strftime("%Y-%m-%d"),
                    )

                    timeline_df = segments[
                        segments["start_dt"].dt.date == selected_date
                    ].copy()

                if go is not None and not timeline_df.empty:
                    fig = go.Figure()

                    for _, row in timeline_df.iterrows():
                        tool = int(row["tool"])

                        duration_ms = (
                            row["end_dt"] - row["start_dt"]
                        ).total_seconds() * 1000

                        fig.add_trace(
                            go.Bar(
                                x=[duration_ms],
                                y=[f"Tool {tool}"],
                                base=[row["start_dt"]],
                                orientation="h",
                                name=f"Tool {tool}",
                                hovertemplate=(
                                    f"Tool {tool}<br>"
                                    f"{row['start_dt']:%H:%M:%S}"
                                    " - "
                                    f"{row['end_dt']:%H:%M:%S}"
                                    "<extra></extra>"
                                ),
                                showlegend=False,
                                marker_color=T["blue"],
                            )
                        )

                    fig.update_xaxes(
                        type="date",
                        tickformat="%H:%M",
                    )

                    style(
                        fig,
                        height=max(
                            230,
                            70 * timeline_df["tool"].nunique(),
                        ),
                        legend=False,
                    )

                    fig.update_layout(
                        barmode="overlay",
                        xaxis_title="시간",
                        yaxis_title="공구",
                    )

                    st.plotly_chart(
                        fig,
                        width="stretch",
                        config=NOBAR,
                    )

                with st.expander("절삭 구간 목록 보기"):
                    segment_display = timeline_df[
                        [
                            "start",
                            "end",
                            "tool",
                            "duration_minutes",
                            "cutting_rows",
                        ]
                    ].copy()

                    segment_display["tool"] = "Tool " + segment_display["tool"].astype(
                        int
                    ).astype(str)

                    st.dataframe(
                        segment_display.rename(
                            columns={
                                "start": "시작",
                                "end": "종료",
                                "tool": "공구",
                                "duration_minutes": "지속 시간(분)",
                                "cutting_rows": "절삭 데이터 수",
                            }
                        ),
                        width="stretch",
                        hide_index=True,
                    )

            section(
                "DATA COVERAGE",
                "AI 분석 가능 범위",
                "실제 모델 분석에 사용된 Window와 제외된 Window를 구분합니다.",
            )

            kpi_row(
                [
                    {
                        "label": "AI 분석 가능",
                        "value": f"{int(result.get('supported_windows', 0)):,}",
                        "dot": T["green"],
                        "sub": "정상 Baseline + 충분한 표본",
                    },
                    {
                        "label": "정상 기준 없음",
                        "value": f"{int(result.get('unsupported_windows', 0)):,}",
                        "dot": T["yellow"],
                        "sub": "Train 정상 Baseline 없음",
                    },
                    {
                        "label": "측정값 부족",
                        "value": f"{int(result.get('insufficient_windows', 0)):,}",
                        "dot": T["yellow"],
                        "sub": "1분 Window 표본 수 부족",
                    },
                ]
            )

            st.caption(
                "실제 절삭 데이터 = STATUS_RUN & Spindle RPM > 0 & Feed Rate > 0. "
                "수집 간격은 절삭 Window에서 추정한 참고값입니다."
            )

        # =====================================================
        # ④ 분석 방법과 신뢰성
        # =====================================================

        with tab4:
            section(
                "METHOD",
                "이 AI는 어떤 기준으로 분석하나요?",
                "합성 절삭 Window에 주입된 이상 표본이 하나라도 있으면 양성으로 학습했습니다.",
            )
            render_model_results("XGBoost")
