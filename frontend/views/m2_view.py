import hashlib
import time
from zipfile import BadZipFile

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
from plotly.subplots import make_subplots

from backend.config import ARTIFACT_PATH, DEMO, GUIDE
from backend.inference.m2.tables import make_daily_table
from backend.services.m2_summary import longest_run_summary
from frontend.client import api_predict_m2
from frontend.theme import NOBAR, STATES, T, kpi_row, style
from frontend.views.comparison_view import render_model_results


@st.cache_data(show_spinner="합성 Test ZIP 분석 중…", ttl=300)
def load_demo(path, data_version, model_version):
    return api_predict_m2(path.name, path.read_bytes())


WD = "월화수목금토일"


def render_m2_view():

    # ── M2* 업로드 분석 ──────────────────────────────────────────────────────────

    with st.container(border=True, key="inputs"):
        upload_col, reset_col = st.columns([4, 1], vertical_alignment="center")

        m2_uploaded = upload_col.file_uploader(
            "M2* 분석 로그",
            type=["log", "zip"],
            key=f"m2_uploader_{st.session_state.get('upload_no', 0)}",
            label_visibility="collapsed",
        )

        with reset_col:
            if st.button(
                "합성 예시로 복귀", width="stretch", disabled=m2_uploaded is None
            ):
                st.session_state.pop("m2_upload_result", None)
                st.session_state.pop("m2_upload_hash", None)
                st.session_state["upload_no"] = st.session_state.get("upload_no", 0) + 1
                st.rerun()

        if m2_uploaded is not None:
            m2_bytes = m2_uploaded.getvalue()
            m2_hash = (m2_uploaded.name, hashlib.sha256(m2_bytes).hexdigest())

            if st.button("M2* 분석 시작", type="primary", width="stretch"):
                st.session_state.pop("m2_upload_result", None)
                try:
                    with st.spinner(
                        "FastAPI로 로그 전송 → 공통 전처리 → M2* 추론 → 결과 수신 중..."
                    ):
                        m2_result = api_predict_m2(
                            m2_uploaded.name,
                            m2_bytes,
                        )

                    st.session_state["m2_upload_result"] = m2_result
                    st.session_state["m2_upload_hash"] = m2_hash

                except requests.exceptions.ConnectionError:
                    st.error(
                        "통합 FastAPI 서버에 연결할 수 없습니다. "
                        "프로젝트 루트에서 `python run_app.py`로 실행해주세요."
                    )

                    return
                except requests.exceptions.Timeout:
                    st.error("M2* 분석 시간이 초과되었습니다.")
                    return

                except (
                    requests.RequestException,
                    RuntimeError,
                    ValueError,
                    KeyError,
                    OSError,
                    BadZipFile,
                ) as exc:
                    st.error(f"M2* 분석 실패 · {exc}")
                    return

    # 업로드 분석 결과가 현재 선택한 파일과 같을 때만 대시보드 데이터로 사용
    use_uploaded_m2 = False

    if m2_uploaded is not None:
        use_uploaded_m2 = (
            "m2_upload_result" in st.session_state
            and st.session_state.get("m2_upload_hash") == m2_hash
        )

    if use_uploaded_m2:
        m2_result = st.session_state["m2_upload_result"]
        data_source_text = "업로드 로그 · M2* 추론"
    elif m2_uploaded is not None:
        st.info("선택한 파일의 분석을 시작하세요.")
        return
    else:
        try:
            m2_result = load_demo(
                DEMO, DEMO.stat().st_mtime_ns, ARTIFACT_PATH.stat().st_mtime_ns
            )
        except (OSError, RuntimeError, ValueError):
            st.warning(f"합성 예시 분석 불가 · {GUIDE}")
            return
        data_source_text = "합성 Test · 이상 주입 ZIP"

    df = m2_result["df"]
    alarms = m2_result["alarms"]
    novel = m2_result["novel"]
    events = m2_result["events"]
    daily = m2_result["daily"]
    meta = m2_result["meta"]
    if df.empty:
        st.info("표시할 측정 기록이 없습니다.")
        return
    if df.machine.nunique() > 1:
        machine = st.selectbox("분석 설비", df.machine.unique())
        df = df.loc[df.machine.eq(machine)]
        alarms = alarms.loc[alarms.machine.eq(machine)]
        novel = novel.loc[novel.machine.eq(machine)]
        events = events.loc[events.machine.eq(machine)]
        daily = make_daily_table(df, alarms, novel)
        daily["date"] = pd.to_datetime(daily["date"])
    known = df[df.analysis_status.isin(["정상", "이상"])]
    context = known.groupby(["tool", "band"]).size().reset_index(name="측정 수")
    st.caption(
        f"{df.machine.iloc[0]}　 /　 분석 가능 조건 {len(context):,}종　 /　 {len(known):,}개 판정 가능"
    )
    counts = df.analysis_status.value_counts()
    kpi_row(
        [
            {
                "label": name,
                "value": f"{counts.get(name, 0):,}",
                "unit": "건",
                "dot": color,
                "sub": detail,
            }
            for name, color, detail in [
                ("정상", STATES["정상"], "등록 조건 내 정상 판정"),
                ("이상", STATES["이상"], f"알람 {len(alarms):,}건"),
                (
                    "미등록 운전 조건",
                    STATES["미등록 운전 조건"],
                    "신규 패턴 · 판단 보류",
                ),
                (
                    "분석 대상 제외",
                    STATES["분석 대상 제외"],
                    f"RPM 과도 상태 {df.state.eq('transient').sum():,}건 포함",
                ),
            ]
        ]
    )
    with st.expander("공구별 분석 가능 조건 및 측정 기록"):
        if context.empty:
            st.info("등록 조건의 정상 운전 구간이 없습니다.")
        else:
            st.dataframe(
                context.rename(columns={"tool": "공구", "band": "RPM 대역 (천 rpm)"}),
                hide_index=True,
            )
        st.dataframe(
            df[["ts", "machine", "state", "analysis_status", "rpm", "srate", "tool"]],
            hide_index=True,
        )

    DATES = sorted(df.ts.dt.date.unique())

    period_start = pd.Timestamp(df.ts.min()).date()
    period_end = pd.Timestamp(df.ts.max()).date()
    period_days = (period_end - period_start).days + 1

    st.markdown(
        '<div class="chips">'
        f'<span class="chip">분석 기간 {period_start:%Y-%m-%d} – {period_end:%Y-%m-%d} ({period_days}일)</span>'
        f'<span class="chip">수집 데이터 {len(df):,} 사이클</span>'
        f'<span class="chip">정상 기준 학습 {str(meta.get("train_range", "-")).replace("~", "–")}</span>'
        f'<span class="chip">{data_source_text}</span>'
        "</div>",
        unsafe_allow_html=True,
    )

    tab2, tab1, tab3, tab4 = st.tabs(
        [
            "이상 알람",
            "측정 리플레이",
            "운영 리포트",
            "판정 기준",
        ]
    )

    # ──────────────────────────────── ① 실시간 관제 ────────────────────────────────
    STATE_KR = {
        "steady": ("가공 중", T["good"]),
        "transient": ("RPM 과도 상태", T["warn"]),
        "ready": ("대기", T["muted"]),
        "error": ("알람", T["critical"]),
    }

    def monitor_figure(day_df, t_cur, win_min=30, alarm_spans=None):
        w = day_df[
            (day_df.ts <= t_cur) & (day_df.ts > t_cur - pd.Timedelta(minutes=win_min))
        ]
        fig = make_subplots(
            rows=2,
            cols=1,
            shared_xaxes=True,
            row_heights=[0.55, 0.45],
            vertical_spacing=0.10,
            subplot_titles=("스핀들 부하 (%)", "스핀들 회전수 (rpm)"),
        )
        sd = w[w.analysis_status.isin(["정상", "이상"])]
        if len(sd):  # 기대 부하 밴드 (컨텍스트 기대치 학습 임계값) — 은은한 워시
            fig.add_trace(
                go.Scatter(
                    x=sd.ts,
                    y=(sd.ms + meta["thr_z"] * sd.ss),
                    line={"width": 0},
                    showlegend=False,
                    hoverinfo="skip",
                ),
                1,
                1,
            )
            fig.add_trace(
                go.Scatter(
                    x=sd.ts,
                    y=(sd.ms - meta["thr_z"] * sd.ss).clip(lower=0),
                    fill="tonexty",
                    fillcolor=T["band"],
                    line={"width": 0},
                    name="기대 범위",
                    hoverinfo="skip",
                ),
                1,
                1,
            )
        fig.add_trace(
            go.Scatter(
                x=w.ts,
                y=w.sload,
                name="부하",
                line={"color": T["blue"], "width": 2, "shape": "spline", "smoothing": 0.4},
                hovertemplate="부하 %{y:.0f}%<extra></extra>",
            ),
            1,
            1,
        )
        tr_ = w[w.state == "transient"]
        if len(tr_):
            fig.add_trace(
                go.Scatter(
                    x=tr_.ts,
                    y=tr_.sload,
                    mode="markers",
                    name="RPM 과도 상태",
                    marker={
                        "color": T["yellow"],
                        "size": 7,
                        "symbol": "diamond",
                        "line": {"color": "#0d0d0d", "width": 1},
                    },
                    hovertemplate="RPM 과도 상태 %{y:.0f}%<extra></extra>",
                ),
                1,
                1,
            )
        fig.add_trace(
            go.Scatter(
                x=w.ts,
                y=w.rpm,
                name="실제 rpm",
                line={"color": T["aqua"], "width": 2},
                hovertemplate="실제 %{y:,.0f} rpm<extra></extra>",
            ),
            2,
            1,
        )
        fig.add_trace(
            go.Scatter(
                x=w.ts,
                y=w.srate,
                name="지령 rpm",
                line={"color": T["muted"], "width": 1.2, "dash": "dot"},
                hovertemplate="지령 %{y:,.0f} rpm<extra></extra>",
            ),
            2,
            1,
        )
        # 알람 구간: 시작 세로선 + 지속 구간 워시
        spans = (
            alarm_spans
            if alarm_spans is not None
            else alarms[
                (alarms.시작 <= t_cur)
                & (alarms.종료 >= t_cur - pd.Timedelta(minutes=win_min))
            ]
        )
        for _, a in spans.iterrows():
            fig.add_vrect(
                x0=a.시작, x1=a.종료, fillcolor="rgba(208,59,59,0.14)", line_width=0
            )
            fig.add_vline(
                x=a.시작, line_color=T["critical"], line_width=1.5, line_dash="dash"
            )
        fig.update_xaxes(tickformat="%H:%M")
        fig.update_yaxes(rangemode="tozero")
        return style(fig, 440, top=56)

    with tab1:
        left, right = st.columns([1, 3], gap="large")
        with left:
            day = st.selectbox(
                "날짜",
                DATES,
                index=0,
                format_func=lambda d: f"{d:%m월 %d일} ({WD[d.weekday()]})",
                key="mon_day",
            )
            day_df = df[df.ts.dt.date == day]
            timeline = day_df.ts.drop_duplicates().tolist()
            if len(timeline) > 1:
                t0 = st.select_slider(
                    "시작 시각",
                    options=timeline,
                    value=timeline[min(60, len(timeline) - 1)],
                    format_func=lambda t: t.strftime("%H:%M:%S"),
                    key=f"mon_time_{day}_{df.machine.iloc[0]}",
                )
            else:
                t0 = timeline[0]
            speed = st.select_slider(
                "재생 속도", ["느리게", "보통", "빠르게"], value="보통"
            )
            play = st.toggle("▶ 리플레이 재생", key="play")
            st.caption(
                "선택한 기록을 관제 화면처럼 재생합니다. 빨간 점선·음영이 알람 지점과 지속 구간."
            )
        ph = right.empty()

        def draw(t_cur):
            with ph.container():
                upto = day_df[day_df.ts <= t_cur]
                cur = upto.iloc[-1] if len(upto) else day_df.iloc[0]
                run_pct = (upto.status == "STATUS_RUN").mean() * 100 if len(upto) else 0
                label = STATE_KR[cur.state][0]
                kpi_row(
                    [
                        {
                            "label": label,
                            "value": cur.analysis_status,
                            "dot": STATES[cur.analysis_status],
                            "small": True,
                        },
                        {"label": "현재 공구", "value": f"T{int(cur.tool):02d}"},
                        {
                            "label": "스핀들 회전수", "value": f"{cur.rpm:,.0f}", "unit": "rpm"
                        },
                        {"label": "스핀들 부하", "value": f"{cur.sload:.0f}", "unit": "%"},
                        {
                            "label": "금일 가동률",
                            "value": f"{run_pct:.1f}",
                            "unit": "%",
                            "sub": "선택일 측정 기준",
                        },
                    ]
                )
                st.plotly_chart(
                    monitor_figure(day_df, t_cur),
                    width="stretch",
                    config=NOBAR,
                    key=f"replay_{t_cur.value}",
                )

        if play:
            delay = {"느리게": 1.0, "보통": 0.5, "빠르게": 0.15}[speed]
            frames = day_df.loc[day_df.ts >= t0, "ts"]
            for t_cur in frames.groupby(frames.dt.floor("min")).first():
                draw(t_cur)
                time.sleep(delay)
            if frames.iloc[-1] != t_cur:
                draw(frames.iloc[-1])
        else:
            draw(t0)

    # ──────────────────────────────── ② 이상탐지 ────────────────────────────────
    with tab2:
        with st.container(border=True):
            st.markdown("##### 분석 기간 전체 이상 점수 추이")
            st.caption(
                "운전조건별 부하 이탈의 5분 최대치입니다. 순간 채널은 6회 연속 초과, 드리프트는 EWMA 기준을 적용합니다."
            )
            sd_all = df[df.analysis_status.isin(["정상", "이상"])].set_index("ts")
            z5 = sd_all.zload.abs().resample("5min").max()
            e5 = sd_all.ewma.abs().resample("5min").max()
            ymax = float(max(meta["thr_z"], meta["thr_ew"], z5.max(), e5.max()) * 1.02)
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=z5.index,
                    y=z5.values,
                    mode="lines+markers",
                    marker_size=4,
                    name=f"순간 변동 (기준 {meta['thr_z']:.1f})",
                    line={"color": T["blue"], "width": 1.3},
                    hovertemplate="%{y:.1f}<extra>순간 변동</extra>",
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=e5.index,
                    y=e5.values,
                    mode="lines+markers",
                    marker_size=4,
                    name=f"점진적 변화 (기준 {meta['thr_ew']:.1f})",
                    line={"color": T["aqua"], "width": 1.3},
                    hovertemplate="%{y:.1f}<extra>점진적 변화</extra>",
                )
            )
            fig.add_hline(
                y=meta["thr_z"], line_dash="dash", line_color=T["blue"], line_width=1
            )
            fig.add_hline(
                y=meta["thr_ew"], line_dash="dash", line_color=T["aqua"], line_width=1
            )
            if len(alarms):
                fig.add_trace(
                    go.Scatter(
                        x=alarms.시작,
                        y=[ymax * 1.06] * len(alarms),
                        mode="markers",
                        name=f"알람 ({len(alarms)}건)",
                        marker={
                            "color": T["critical"], "symbol": "triangle-down", "size": 9
                        },
                        customdata=alarms.설명,
                        hovertemplate="%{customdata}<extra></extra>",
                    )
                )
            fig.update_yaxes(range=[0, ymax * 1.14], title=None)
            fig.update_xaxes(tickformat="%m/%d<br>%H:%M")
            st.plotly_chart(style(fig, 330), width="stretch", config=NOBAR)

        st.markdown(f"##### 이상 알람 내역 — 총 {len(alarms)}건")
        st.caption(
            "순간: 부하가 기준을 크게 벗어난 상태가 6회 연속 관측 · 드리프트: 평소 수준에서 서서히 멀어지는 변화"
        )
        ch = st.multiselect(
            "알람 유형", ["순간", "드리프트"], default=["순간", "드리프트"]
        )
        st.caption(
            "지속 시간은 첫·마지막 감지 시각 차이에 해당 설비의 대표 수집 주기를 더한 추정치입니다."
        )
        view = alarms.loc[
            alarms.채널.apply(lambda s: any(c in s for c in ch)).astype(bool)
        ]
        st.dataframe(
            view[
                [
                    "machine",
                    "시작",
                    "지속초",
                    "채널",
                    "공구",
                    "RPM대역",
                    "기대부하",
                    "실측",
                    "최대z",
                    "설명",
                ]
            ],
            width="stretch",
            hide_index=True,
            height=min(423, 35 * (len(view) + 1) + 3),
            column_config={
                "시작": st.column_config.DatetimeColumn(
                    "시작", format="MM-DD HH:mm:ss", width="medium"
                ),
                "지속초": st.column_config.NumberColumn("지속(초)", width="small"),
                "채널": st.column_config.TextColumn("유형", width="small"),
                "기대부하": st.column_config.NumberColumn(
                    "평소 부하(%)", format="%.1f", width="small"
                ),
                "최대z": st.column_config.NumberColumn(
                    "이탈 크기",
                    format="%.1f",
                    width="small",
                    help="평소 대비 벗어난 정도 (z점수)",
                ),
                "설명": st.column_config.TextColumn("설명", width="large"),
            },
        )

        if len(view):
            pick = st.selectbox(
                "알람 상세 보기",
                view.index,
                format_func=lambda i: (
                    f"{view.loc[i, '시작']:%m-%d %H:%M} · {view.loc[i, '설명']}"
                ),
            )
            a = view.loc[pick]
            with st.container(border=True):
                kpi_row(
                    [
                        {
                            "label": "알람 유형",
                            "value": a.채널,
                            "dot": T["critical"],
                            "small": True,
                        },
                        {
                            "label": "운전 조건",
                            "value": f"{a.공구} · {a.RPM대역}",
                            "unit": "rpm",
                            "small": True,
                        },
                        {"label": "평소 부하", "value": f"{a.기대부하:.0f}", "unit": "%"},
                        {"label": "실측 부하", "value": a.실측, "small": True},
                        {"label": "지속 시간", "value": f"{a.지속초:,}", "unit": "초"},
                        {
                            "label": "이탈 크기",
                            "value": f"{a.최대z:.1f}",
                            "sub": "평소 대비 벗어난 정도",
                        },
                    ]
                )
                around = df[
                    (df.ts >= a.시작 - pd.Timedelta("10min"))
                    & (df.ts <= a.종료 + pd.Timedelta("10min"))
                ]
                span_min = (around.ts.max() - around.ts.min()).total_seconds() / 60 + 1
                st.plotly_chart(
                    monitor_figure(
                        around,
                        around.ts.max(),
                        win_min=span_min,
                        alarm_spans=view.loc[[pick]],
                    ),
                    width="stretch",
                    config=NOBAR,
                )

        dt_cfg = {
            c: st.column_config.DatetimeColumn(c, format="MM-DD HH:mm:ss")
            for c in ["시작", "종료", "시각"]
        }
        c1, c2 = st.columns(2)
        with c1.expander(
            f"새로운 운전조건 감지 {len(novel)}건 — 학습 기간에 없던 작업 조건 (고장 신호 아님)"
        ):
            st.dataframe(novel, width="stretch", hide_index=True, column_config=dt_cfg)
        with c2.expander(
            f"설비 컨트롤러 이벤트 {len(events)}건 — 기계가 직접 남긴 알람·비상신호 원본"
        ):
            st.dataframe(events, width="stretch", hide_index=True, column_config=dt_cfg)

    # ──────────────────────────────── 운영 리포트 ────────────────────────────────

    longest_run_hours, longest_run_period = longest_run_summary(df)

    with tab3:
        kpi_row(
            [
                {
                    "label": "기간 평균 가동률",
                    "value": f"{daily.가동률.mean():.1f}",
                    "unit": "%",
                },
                {
                    "label": "최장 연속가동",
                    "value": f"{longest_run_hours:.1f}",
                    "unit": "시간",
                    "sub": longest_run_period,
                },
                {
                    "label": "이상 알람", "value": f"{int(daily.이상알람.sum())}", "unit": "건"
                },
                {
                    "label": "RPM 과도 구간 사이클",
                    "value": f"{(df.state == 'transient').sum():,}",
                    "sub": "M2* 이상 판정과 분리해 관리",
                },
            ]
        )

        with st.container(border=True):
            st.markdown("##### 일자별 가동률과 이상 알람")
            fig = make_subplots(
                rows=2,
                cols=1,
                shared_xaxes=True,
                row_heights=[0.72, 0.28],
                vertical_spacing=0.14,
                subplot_titles=("가동률 (%)", "이상 알람 (건)"),
            )
            fig.add_trace(
                go.Bar(
                    x=daily.date,
                    y=daily.가동률,
                    marker_color=T["blue"],
                    marker={"cornerradius": 4},
                    width=0.62 * 86400000,
                    hovertemplate="%{y:.1f}%<extra>가동률</extra>",
                ),
                1,
                1,
            )
            al_d = daily[daily.이상알람 > 0]
            fig.add_trace(
                go.Bar(
                    x=al_d.date,
                    y=al_d.이상알람,
                    marker_color=T["critical"],
                    marker={"cornerradius": 2},
                    width=0.62 * 86400000,
                    hovertemplate="%{y}건<extra>이상 알람</extra>",
                ),
                2,
                1,
            )
            fig.update_xaxes(tickformat="%m/%d")
            fig.update_yaxes(range=[0, 105], row=1)
            fig.update_yaxes(dtick=2, rangemode="tozero", row=2)
            st.plotly_chart(
                style(fig, 380, legend=False, top=40), width="stretch", config=NOBAR
            )

        c1, c2 = st.columns(2)
        with c1, st.container(border=True):
            st.markdown("##### 시간대별 평균 가동률 (%)")
            st.caption("업로드한 분석 기간의 시간대별 STATUS_RUN 비율을 보여줍니다.")
            hourly = (
                df.assign(h=df.ts.dt.hour)
                .groupby("h")
                .status.apply(lambda s: (s == "STATUS_RUN").mean() * 100)
            )
            f1 = go.Figure(
                go.Scatter(
                    x=hourly.index,
                    y=hourly.values,
                    fill="tozeroy",
                    fillcolor=T["band"],
                    line={"color": T["blue"], "width": 2},
                    hovertemplate="%{x}시 · %{y:.0f}%<extra></extra>",
                )
            )
            f1.update_xaxes(dtick=3, ticksuffix="시", range=[0, 23])
            f1.update_yaxes(rangemode="tozero")
            st.plotly_chart(
                style(f1, 250, legend=False, top=16), width="stretch", config=NOBAR
            )
        with c2, st.container(border=True):
            st.markdown("##### 공구 사용 분포")
            st.caption("실제 가공에 사용된 사이클 수 기준입니다.")
            cutting_for_tools = df[
                (df.status == "STATUS_RUN") & (df.rpm > 0) & (df.feed > 0)
            ]
            tools = cutting_for_tools.tool.value_counts().sort_index()
            f2 = go.Figure(
                go.Bar(
                    x=[f"T{t:02d}" for t in tools.index],
                    y=tools.values,
                    marker_color=T["blue"],
                    marker={"cornerradius": 3},
                    hovertemplate="%{x} · %{y:,} 사이클<extra></extra>",
                )
            )
            f2.update_yaxes(tickformat="~s")
            st.plotly_chart(
                style(f2, 250, legend=False, top=16), width="stretch", config=NOBAR
            )

    with tab4:
        st.write(
            f"부하 이탈 절댓값이 {meta['thr_z']:.4f}를 6회 연속 초과하거나 "
            f"EWMA 절댓값이 {meta['thr_ew']:.4f}를 넘으면 이상입니다. "
            "Isolation Forest는 보조 채널이며 단독 알람을 생성하지 않습니다."
        )
        st.caption(
            "미등록 조건은 정상 기준이 없습니다. RPM 이상은 steady 조건 밖에서 탐지되지 않을 수 있습니다."
        )
        render_model_results("M2")
