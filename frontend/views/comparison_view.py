import pandas as pd
import streamlit as st

try:
    import plotly.graph_objects as go
except ImportError:
    go = None


from backend import config as cfg
from backend.services.experiment import settings
from frontend.theme import NOBAR, T, kpi_row, style

NAMES = {
    "M2": "M2*",
    "Logistic": "Logistic Regression",
    "RF": "Random Forest",
    "GlobalIF": "Global Isolation Forest",
    "ContextIF": "Context Isolation Forest",
}


def rows(folder, split, filename):
    table = pd.read_csv(folder / filename)
    data = table.loc[table.split.eq(split) & table.unit.eq("window")].copy()
    if (
        data.empty
        or data.duplicated(
            ["model"] + (["kind"] if filename == "by_type.csv" else [])
        ).any()
    ):
        raise ValueError("평가 행 누락 또는 중복")
    return data


def render_model_results(model):
    st.markdown("##### 독립 합성 실험 · 기본 Test")
    try:
        data = rows(cfg.RUN_DIR, "test", "metrics.csv").set_index("model")
        st.dataframe(
            data.loc[
                [model], ["supported", "total", "coverage", "f1", "overall_recall"]
            ]
        )
        st.caption(
            "F1은 분석 가능 Window 기준이며 overall_recall은 전체 양성 중 탐지 비율입니다."
        )
    except (KeyError, ValueError, OSError):
        st.info("Test 결과를 읽을 수 없습니다. " + cfg.GUIDE)


def render_split(folder, split):
    guide = (
        f"python -m backend.training.stress --run {cfg.RUN_DIR.name}"
        if split == "stress"
        else cfg.GUIDE
    )
    try:
        scores = rows(folder, split, "metrics.csv").set_index("model")
        if split == "stress" and "XGBoost" in scores.index:
            xgb = scores.loc["XGBoost"]
            st.info(
                f"XGBoost 독립 강건성 평가 · F1 {xgb.f1:.4f} · 전체 양성 {xgb.positives:.0f}개 중 {xgb.hits:.0f}개 탐지"
            )
        if go:
            fig = go.Figure()
            view = st.segmented_control(
                "지표",
                ["분류 성능", "분석 범위"],
                default="분류 성능",
                key=f"metric_{split}",
                label_visibility="collapsed",
            )
            measures = [
                ("precision", "Precision", "blue"),
                ("recall", "Recall", "warn"),
                ("f1", "F1", "aqua"),
            ]
            if view == "분석 범위":
                measures = [
                    ("coverage", "분석 가능 비율", "blue"),
                    ("overall_recall", "전체 양성 탐지율", "aqua"),
                ]
            for col, label, color in measures:
                fig.add_bar(
                    x=scores.index, y=scores[col], name=label, marker_color=T[color]
                )
            fig.update_yaxes(tickformat=".0%", range=[0, 1.08])
            fig.update_layout(bargap=0.28, bargroupgap=0.12)
            st.plotly_chart(style(fig, 360), config=NOBAR, key=f"comparison_{split}")
        first = ["precision", "recall", "f1", "coverage", "overall_recall"]
        st.dataframe(
            scores.rename(index=NAMES),
            width="stretch",
            column_order=first + [col for col in scores if col not in first],
            column_config={
                col: st.column_config.NumberColumn(col, format="%.4f") for col in first
            },
        )
        st.markdown("##### 이상 유형별 탐지")
        types = rows(folder, split, "by_type.csv")
        st.caption(
            "positive_supported가 0이면 해당 유형은 전부 분석 대상에서 제외되었습니다. 지연은 탐지된 이벤트 기준입니다."
        )
        st.dataframe(types.replace({"model": NAMES}), hide_index=True, width="stretch")
    except (KeyError, ValueError, OSError):
        st.warning(f"{split} 평가 파일을 확인하세요. {guide}")


def render_comparison_view():

    try:
        config, selection = settings()
        winners = selection["winners"]
        validation = rows(cfg.RUN_DIR, "validation", "metrics.csv").set_index("model")
        kpi_row(
            [
                {
                    "label": label,
                    "value": NAMES.get(winners[group], winners[group]),
                    "sub": f"Validation F1 {validation.loc[winners[group], 'f1']:.4f}",
                    "dot": T["aqua"] if group == "unsupervised" else T["blue"],
                }
                for group, label in [
                    ("unsupervised", "Validation 비지도 선정"),
                    ("supervised", "Validation 지도 선정"),
                ]
            ]
        )
        st.caption(
            f"Seed {config['seed']} · Train / Validation / Test 반복 {config['cycles']} · Validation F1 중심 선정, 동률 시 설명 가능성 등 고려"
        )
    except (KeyError, TypeError, ValueError, OSError):
        st.warning(cfg.GUIDE)
    st.write(
        "같은 1분 Window에서 주입 표본이 하나라도 있으면 양성입니다. "
        "F1은 각 모델의 분석 가능 범위에서 계산합니다. coverage는 전체 중 분석 가능 비율, "
        "overall_recall은 제외된 양성까지 포함한 전체 양성 중 탐지 비율입니다."
    )
    for tab, split in zip(
        st.tabs(["Validation", "Test", "Stress Test · 강건성"]),
        ("validation", "test", "stress"),
    ):
        with tab:
            render_split(cfg.STRESS if split == "stress" else cfg.RUN_DIR, split)
    st.markdown("##### 서비스에서 두 모델을 사용하는 이유")
    st.write(
        "M2*는 정상 학습 자료만으로 부하 이탈과 지속 시간을 설명합니다. XGBoost는 합성 이상 패턴에 점수를 매기고 주요 변수를 보여줍니다. 두 기능은 Validation에서 선정한 모델과 별도로 제공합니다."
    )
    st.markdown("""##### 모델별 강점과 한계
- SPC는 관리 기준이 단순하지만 복합 변화를 놓칠 수 있습니다. PCA는 센서 간 관계를 요약하며 선형 관계에 의존합니다.
- Global IF는 전체 분포에서 드문 패턴을 찾지만 조건별 차이를 놓칠 수 있습니다. Context IF는 조건별 비교가 가능하며 조건별 정상 표본이 필요합니다.
- M2*는 급격한 RPM 변화를 transient로 분류해 판정에서 제외할 수 있습니다.
- Logistic Regression은 계수 해석이 쉽지만 비선형 표현이 제한됩니다. Random Forest와 XGBoost는 변수 간 상호작용을 학습하지만 주입 패턴에 과적합할 수 있습니다.
- 지도 모델은 정상 기준이 없는 공구를 지원하지 않습니다. 합성 평가 결과는 실제 고장 예측 정확도를 보장하지 않습니다.
""")
