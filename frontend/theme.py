import streamlit as st

# ── 디자인 토큰 (다크 서피스 기준 검증 팔레트) ────────────────────────────────
T = dict(
    blue="#3987e5",
    orange="#d95926",
    aqua="#199e70",
    yellow="#c98500",
    critical="#d03b3b",
    warn="#fab219",
    good="#0ca30c",
    ink="#ffffff",
    ink2="#c3c2b7",
    muted="#898781",
    grid="#232322",
    axis="#383835",
    band="rgba(57,135,229,0.16)",
    surface="#1a1a19",
)
FONT = '"Malgun Gothic", "Segoe UI", system-ui, sans-serif'
NOBAR = {"displayModeBar": False}


def apply_theme():
    st.markdown(
        f"""
    <style>
    .block-container {{ padding-top: 2.4rem; max-width: 1240px; }}
    h1 {{ font-size: 1.7rem !important; letter-spacing: -0.01em; }}
    .chips {{ display:flex; gap:8px; flex-wrap:wrap; margin: 2px 0 6px; }}
    .chip {{ font-size:.78rem; color:{T["ink2"]}; background:{T["surface"]};
            border:1px solid rgba(255,255,255,.08); border-radius:999px; padding:3px 11px; }}
    .kpi-row {{ display:flex; gap:12px; flex-wrap:wrap; margin-bottom: 4px; }}
    .kpi {{ flex:1 1 0; min-width:118px; background:{T["surface"]};
           border:1px solid rgba(255,255,255,.08); border-radius:12px; padding:12px 14px 10px; }}
    .kpi-label {{ font-size:.79rem; color:{T["ink2"]}; margin-bottom:5px; }}
    .kpi-value {{ font-size:1.62rem; font-weight:600; color:{T["ink"]};
                 line-height:1.15; display:flex; align-items:baseline; gap:7px; white-space:nowrap; }}
    .kpi-unit {{ font-size:.95rem; font-weight:500; color:{T["ink2"]}; }}
    .kpi-sub {{ font-size:.74rem; color:{T["muted"]}; margin-top:5px; }}
    .dot {{ width:11px; height:11px; border-radius:50%; display:inline-block; align-self:center; }}
    [data-testid="stDataFrame"] * {{ font-variant-numeric: tabular-nums; }}

    /* ── 상단 분석 모델 선택 ───────────────────────────────────────────── */
    div[data-testid="stRadio"] {{
        margin-top: .35rem;
        margin-bottom: .35rem;
    }}

    div[data-testid="stRadio"] > div {{
        gap: 12px;
    }}

    div[data-testid="stRadio"] label {{
        flex: 1 1 0;
        min-width: 180px;
        background: {T["surface"]};
        border: 1px solid rgba(255,255,255,.10);
        border-radius: 12px;
        padding: 12px 16px !important;
        transition: border-color .15s ease, background .15s ease, transform .15s ease;
    }}

    div[data-testid="stRadio"] label:hover {{
        border-color: rgba(57,135,229,.70);
        background: rgba(57,135,229,.06);
    }}

    div[data-testid="stRadio"] label:has(input:checked) {{
        border-color: {T["blue"]};
        background: rgba(57,135,229,.14);
        box-shadow: inset 0 0 0 1px rgba(57,135,229,.16);
    }}

    div[data-testid="stRadio"] label:has(input:checked) p {{
        color: {T["ink"]} !important;
        font-weight: 700 !important;
    }}

    div[data-testid="stRadio"] label p {{
        font-size: .92rem !important;
        color: {T["ink2"]} !important;
        margin: 0 !important;
    }}

    .model-nav-kicker {{
        margin-top: .45rem;
        color: {T["muted"]};
        font-size: .75rem;
        font-weight: 700;
        letter-spacing: .08em;
    }}

    .model-nav-desc {{
        color: {T["ink2"]};
        font-size: .82rem;
        margin: .2rem 0 .75rem;
        line-height: 1.55;
    }}

    .model-nav-divider {{
        border-top: 1px solid rgba(255,255,255,.08);
        margin: .55rem 0 1rem;
    }}
    </style>
    """,
        unsafe_allow_html=True,
    )
