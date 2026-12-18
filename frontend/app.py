"""모델 선택과 페이지 공통 설정."""

import streamlit as st
from frontend.theme import apply_theme

st.set_page_config(page_title="MCT 3호 예지보전 PoC", page_icon="🛠️", layout="wide")
apply_theme()
st.title("MCT 3호 예지보전 PoC 대시보드")

st.markdown(
    '<div class="model-nav-kicker">ANALYSIS MODE</div>'
    '<div class="model-nav-desc">분석 목적에 따라 모델 화면을 선택하세요.</div>',
    unsafe_allow_html=True,
)

# ── 최종 통합 화면용 모델 선택 ───────────────────────────────────────────────
selected_model = st.radio(
    "분석 모델",
    ["비지도학습 M2*", "지도학습 XGBoost", "모델 비교"],
    horizontal=True,
    label_visibility="collapsed",
)

model_descriptions = {
    "비지도학습 M2*": "운전조건별 정상 기준에서 벗어나는 변화와 지속적인 이상 징후를 확인합니다.",
    "지도학습 XGBoost": "가상 이상 시나리오와 유사한 1분 절삭 패턴을 분석하고 주요 Feature 영향을 확인합니다.",
    "모델 비교": "공통 전처리 기준의 실제 로그 반응과 동일 합성 이상 실험 결과를 비교합니다.",
}

st.markdown(
    f'<div class="model-nav-desc">{model_descriptions[selected_model]}</div>'
    '<div class="model-nav-divider"></div>',
    unsafe_allow_html=True,
)

if selected_model == "지도학습 XGBoost":
    from frontend.views.xgb_view import render_xgb_view

    render_xgb_view()
    st.stop()

if selected_model == "모델 비교":
    from frontend.views.comparison_view import render_comparison_view

    render_comparison_view()
    st.stop()

from frontend.views.m2_view import render_m2_view

render_m2_view()
