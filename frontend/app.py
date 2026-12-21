"""Navigation, API readiness and synthetic service overview."""

import streamlit as st

from backend.config import GUIDE
from frontend.client import model_health
from frontend.theme import T, apply_theme, icon_image
from frontend.views.comparison_view import render_comparison_view
from frontend.views.home import render_home
from frontend.views.m2_view import render_m2_view
from frontend.views.xgb_view import render_xgb_view

st.set_page_config(
    page_title="MCT Monitor", page_icon=":material/monitoring:", layout="wide"
)
apply_theme()

pages = {
    "home": st.Page(
        render_home, title="분석 개요", icon=":material/grid_view:", default=True
    ),
    "m2": st.Page(
        render_m2_view,
        title="M2* 운전 분석",
        icon=":material/vital_signs:",
        url_path="m2",
    ),
    "xgboost": st.Page(
        render_xgb_view,
        title="XGBoost 패턴 분석",
        icon=":material/query_stats:",
        url_path="xgboost",
    ),
    "comparison": st.Page(
        render_comparison_view,
        title="모델 비교",
        icon=":material/bar_chart:",
        url_path="comparison",
    ),
}
active = st.navigation(list(pages.values()), position="hidden")
key = active.url_path or "home"
models = model_health()

with st.sidebar:
    logo = icon_image(
        "M20 2 36 11v18L20 38 4 29V11Z M10 22h5l4-10 4 16 3-8h5", T["aqua"], 40
    )
    st.html(f"""<div class="brand">{logo}<span>MCT <b>Monitor</b></span></div>
    <div class="nav-label">WORKSPACE</div>""")
    for route, page in pages.items():
        with st.container(key="nav_active" if route == key else f"nav_{route}"):
            st.page_link(page, width="stretch")
    st.divider()
    st.html('<div class="nav-label">MODEL STATUS</div>')
    for name, label in [("m2", "M2*"), ("xgboost", "XGBoost")]:
        state = models.get(name)
        text, color = {
            "ready": ("준비 완료", T["good"]),
            "unavailable": ("미준비", T["warn"]),
        }.get(state, ("연결 불가", T["critical"]))
        st.html(
            f'<div class="status">{label}<span class="badge" style="--state:{color}">{text}</span></div>'
        )
    st.button("상태 새로고침", icon=":material/refresh:", width="stretch")
    st.caption("페이지를 열거나 새로고침할 때 API에서 모델 상태를 확인합니다.")

headings = {
    "home": (
        "OVERVIEW",
        "설비 상태 분석",
        "가공 로그에서 부하와 회전수 변화를 추적하고 점검할 구간을 찾습니다.",
    ),
    "m2": (
        "M2*  /  UNSUPERVISED",
        "운전 조건별 이상 탐지",
        "공구와 RPM 대역별 정상 부하에서 벗어난 순간과 지속적인 변화를 확인합니다.",
    ),
    "xgboost": (
        "XGBOOST  /  SUPERVISED",
        "절삭 패턴 분석",
        "1분 단위 이상 패턴 점수를 분석합니다. 점수는 실제 설비 고장 확률이 아닙니다.",
    ),
    "comparison": (
        "BENCHMARK",
        "모델 성능 비교",
        "독립 합성 세션의 1분 구간을 기준으로 후보 모델의 탐지 성능과 분석 범위를 비교합니다.",
    ),
}
tag, title, description = headings[key]
st.html(f"""<div class="heading"><div><div class="eyebrow">{tag}</div>
<h1>{title}</h1><div class="lead">{description}</div></div>
<span class="badge" style="--state:{T["aqua"]}">합성 데이터 환경</span></div>""")
if key in ("m2", "xgboost") and models.get(key) != "ready":
    st.warning(
        GUIDE
        if models
        else "FastAPI 연결을 확인하세요. 프로젝트 루트에서 python run_app.py로 시작할 수 있습니다."
    )
elif key == "home":
    render_home(pages, models)
else:
    active.run()
