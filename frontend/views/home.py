"""Model entry points and a replay of one synthetic test session."""

import json

import plotly.graph_objects as go
import streamlit as st

from backend.config import DATA_DIR, GUIDE
from frontend.client import api_predict_m2
from frontend.theme import NOBAR, T, icon_image, kpi_row, style


def sample_path(group):
    manifest = json.loads((DATA_DIR / "manifest.json").read_text(encoding="utf-8"))
    folder = (DATA_DIR / "test" / group).resolve()
    for session in manifest["sessions"]:
        path = (DATA_DIR / session["path"]).resolve()
        if (
            session["split"] == "test"
            and path.parent == folder
            and path.suffix.lower() == ".log"
            and path.is_file()
        ):
            return path
    raise FileNotFoundError(group)


def render_home(pages, models):
    cards = [
        (
            "m2",
            "M2*",
            "비지도학습",
            "M2 13h5l3-9 5 17 3-8h5",
            T["aqua"],
            "평소 부하와 다른 가공 구간 탐지",
            "측정별 판정 · 운전 리플레이 · 알람 이력",
        ),
        (
            "xgboost",
            "XGBoost",
            "지도학습",
            "M3 20V4M3 20h19M7 15l4-6 4 3 6-8",
            T["blue"],
            "합성 이상 패턴과 유사한 절삭 구간 탐색",
            "1분 단위 점수 · 주요 영향 변수 · PDF 보고서",
        ),
    ]
    for col, (key, name, family, icon, color, title, detail) in zip(
        st.columns(2), cards
    ):
        with col, st.container(border=True, key=f"card_{key}"):
            st.html(f"""<div class="model {"alt" if key == "xgboost" else ""}">
            <div class="model-name">{icon_image(icon, color)}{name}</div>
            <span class="chip">{family}</span></div>
            <div class="model-note">{title}</div><div class="model-meta">{detail}</div>""")
            st.page_link(
                pages[key],
                label=f"{name} 로그 분석",
                icon=":material/arrow_forward:",
                width="stretch",
            )

    if not models:
        st.warning(
            "분석 API에 연결할 수 없습니다. FastAPI 실행 후 상태를 새로고침하세요."
        )
    elif any(models.get(k) != "ready" for k in ("m2", "xgboost")):
        st.warning(GUIDE)
    if models.get("m2") != "ready":
        return

    with st.container(border=True, key="preview"):
        left, right = st.columns([3, 2], vertical_alignment="center")
        left.markdown("##### 스핀들 부하 추이")
        group = right.segmented_control(
            "합성 Test 세션",
            ["정상 로그", "이상 주입 로그"],
            default="이상 주입 로그",
            label_visibility="collapsed",
        )
        if not group:
            st.info("미리 볼 합성 로그를 선택하세요.")
            return
        try:
            file = sample_path("normal" if group == "정상 로그" else "anomaly")
            result = api_predict_m2(file.name, file.read_bytes())
        except (OSError, ValueError, RuntimeError, KeyError, TypeError):
            st.info("합성 Test 예시를 불러올 수 없습니다. " + GUIDE)
            return
        df = result["df"]
        if df.empty:
            st.info("미리 볼 측정값이 없습니다.")
            return
        st.caption(
            f"M2* 합성 Test 예시　 /　 {file.name}　 /　 {df.machine.iloc[0]}　 /　 {df.ts.min():%Y.%m.%d}"
        )
        alarms = df.loc[df.analysis_status.eq("이상")]
        kpi_row(
            [
                {"label": "측정 표본", "value": f"{len(df):,}", "unit": "건"},
                {"label": "최대 부하", "value": f"{df.sload.max():g}", "unit": "%"},
                {"label": "최대 회전수", "value": f"{df.rpm.max():,.0f}", "unit": "rpm"},
                {
                    "label": "이상 판정",
                    "value": f"{len(alarms):,}",
                    "unit": "건",
                    "dot": T["critical"] if len(alarms) else T["muted"],
                },
            ]
        )
        fig = go.Figure(
            go.Scatter(
                x=df.ts,
                y=df.sload,
                name="부하",
                mode="lines",
                line={"color": T["aqua"], "width": 2.4},
                fill="tozeroy",
                fillcolor="rgba(48,213,194,.09)",
                hovertemplate="%{y:.1f}%",
            )
        )
        if len(alarms):
            fig.add_scatter(
                x=alarms.ts,
                y=alarms.sload,
                mode="markers",
                name="이상",
                marker={"color": T["critical"], "size": 6},
                hovertemplate="%{y:.1f}%",
            )
        fig.update_xaxes(tickformat="%H:%M")
        fig.update_yaxes(ticksuffix="%", rangemode="tozero")
        st.plotly_chart(style(fig, 265, top=34), config=NOBAR, width="stretch")
