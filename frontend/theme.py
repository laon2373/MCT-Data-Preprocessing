"""Shared dashboard typography, states, KPI tiles and Plotly defaults."""

from base64 import b64encode
from html import escape
from pathlib import Path

import streamlit as st

T = {
    "blue": "#62AEFF",
    "aqua": "#30D5C2",
    "good": "#38D9AC",
    "critical": "#FF7585",
    "warn": "#FFBE61",
    "orange": "#F9985B",
    "ink": "#F1F6FC",
    "ink2": "#BED0E1",
    "muted": "#93AAC1",
    "surface": "#122235",
    "grid": "#22364B",
    "axis": "#33495F",
    "band": "rgba(98,174,255,.13)",
}
T.update(red=T["critical"], yellow=T["warn"], green=T["good"])
STATES = {
    "정상": T["good"],
    "이상": T["critical"],
    "미등록 운전 조건": T["warn"],
    "분석 대상 제외": T["muted"],
}
FONT = '"Malgun Gothic", "Apple SD Gothic Neo", "Segoe UI", sans-serif'
NOBAR = {"displayModeBar": False, "responsive": True}


def icon_image(path, color, size=24):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'fill="none" stroke="{color}" stroke-width="2.3" stroke-linejoin="round">'
        f'<path d="{path}"/></svg>'
    )
    data = b64encode(svg.encode()).decode()
    return f'<img alt="" src="data:image/svg+xml;base64,{data}">'


def apply_theme():
    css = Path(__file__).with_name("dashboard.css").read_text(encoding="utf-8")
    st.html(f"<style>{css}</style>")


def section(kicker, title, subtitle=""):
    st.markdown(
        f'<div class="eyebrow">{escape(kicker)}</div><div class="section-title">{escape(title)}</div>',
        unsafe_allow_html=True,
    )
    if subtitle:
        st.caption(subtitle)


def kpi_row(items):
    cards = []
    for item in items:
        label, value, unit, sub = (
            escape(str(item.get(k, ""))) for k in ("label", "value", "unit", "sub")
        )
        color = item.get("dot", T["ink"])
        size = "compact" if item.get("small") or len(value) > 10 else ""
        cards.append(
            f'<div class="kpi"><div class="kpi-label">{label}</div>'
            f'<div class="kpi-value {size}" style="color:{color}">{value}<small>{unit}</small></div>'
            f'<div class="kpi-sub">{sub}</div></div>'
        )
    st.html('<div class="kpi-row">' + "".join(cards) + "</div>")


def style(fig, height=420, legend=True, top=48):
    """공통 차트 스타일 — 투명 배경, 헤어라인 그리드, 우상단 가로 범례."""
    fig.update_layout(
        height=height,
        margin={"l": 8, "r": 12, "t": top, "b": 8},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": FONT, "size": 12.5, "color": T["ink2"]},
        hovermode="x unified",
        hoverlabel={
            "bgcolor": T["surface"],
            "bordercolor": "rgba(255,255,255,.15)",
            "font": {"family": FONT, "size": 12, "color": T["ink"]},
        },
        showlegend=legend,
        legend={
            "orientation": "h",
            "x": 1,
            "xanchor": "right",
            "y": 1.0,
            "yanchor": "bottom",
            "bgcolor": "rgba(0,0,0,0)",
            "font": {"size": 11.5, "color": T["ink2"]},
            "itemwidth": 30,
        },
    )
    fig.update_xaxes(
        gridcolor=T["grid"],
        linecolor=T["axis"],
        zeroline=False,
        tickfont={"size": 11, "color": T["muted"]},
    )
    fig.update_yaxes(
        gridcolor=T["grid"],
        linecolor=T["axis"],
        zeroline=False,
        tickfont={"size": 11, "color": T["muted"]},
    )
    # 서브플롯 제목(가운데 정렬로 생성됨) → 좌측 정렬 소제목
    for a in fig.layout.annotations:
        if a.xref == "paper" and a.x == 0.5 and a.xanchor == "center":
            a.update(
                x=0, xanchor="left", font={"size": 13, "color": T["ink"], "family": FONT}
            )
    return fig
