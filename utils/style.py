"""
utils/style.py  ·  Shared styling helpers for Padel Analytics ML
Uses native Streamlit components wherever possible to avoid HTML rendering issues.
"""
import streamlit as st

# ─── Plotly shared layout ─────────────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans, sans-serif", color="#8888a0", size=12),
    title=dict(font=dict(family="Syne, sans-serif", color="#e2e2e8", size=14), x=0),
    xaxis=dict(gridcolor="#1a1a2a", linecolor="#1a1a2a", tickfont=dict(color="#55556a")),
    yaxis=dict(gridcolor="#1a1a2a", linecolor="#1a1a2a", tickfont=dict(color="#55556a")),
    margin=dict(l=10, r=10, t=40, b=10),
)

MODULE_COLORS = {
    "classification": ("#1d9e75", "rgba(29,158,117,.12)"),
    "regression":     ("#378add", "rgba(55,138,221,.12)"),
    "clustering":     ("#ef9f27", "rgba(239,159,39,.12)"),
    "timeseries":     ("#d85a30", "rgba(216,90,48,.12)"),
}

_CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2.5rem 3rem !important; max-width: 1180px; }

[data-testid="stSidebar"] { background: #07070f !important; border-right: 1px solid #1a1a2a; }
[data-testid="stSidebar"] * { color: #e2e2e8 !important; }

/* Native metric override */
[data-testid="stMetric"] {
    background: #0d0d1a;
    border: 1px solid #1a1a2a;
    border-radius: 10px;
    padding: 0.75rem 1rem !important;
}
[data-testid="stMetricLabel"] p {
    font-size: 10px !important;
    font-weight: 600 !important;
    color: #44445a !important;
    text-transform: uppercase;
    letter-spacing: 1.2px;
}
[data-testid="stMetricValue"] {
    font-family: 'Syne', sans-serif !important;
    font-size: 1.15rem !important;
    font-weight: 700 !important;
    color: #e2e2e8 !important;
}
[data-testid="stMetricDelta"] { font-size: 11px !important; }

/* st.success / info / warning override */
.stAlert { border-radius: 12px !important; }

/* Inputs */
.stNumberInput input, .stSelectbox select, .stTextInput input {
    background: #0d0d1a !important;
    border: 1px solid #1e1e2e !important;
    color: #e2e2e8 !important;
    border-radius: 8px !important;
}

/* Button primary */
.stButton > button[kind="primary"] {
    background: #1d9e75 !important;
    border: none !important;
    color: #fff !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    border-radius: 10px !important;
    padding: .65rem 1.5rem !important;
    letter-spacing: .5px;
}
.stButton > button[kind="primary"]:hover {
    background: #17825f !important;
}

/* Expander */
.streamlit-expanderHeader {
    background: #0d0d1a !important;
    border: 1px solid #1a1a2a !important;
    border-radius: 10px !important;
    color: #8888a0 !important;
}

/* Divider */
hr { border: none !important; border-top: 1px solid #1a1a2a !important; margin: 1.2rem 0 !important; }
</style>"""


def apply_global_style():
    st.markdown(_CSS, unsafe_allow_html=True)


def render_sidebar(active: str = ""):
    with st.sidebar:
        st.markdown(
            '<div style="padding:1.4rem 0 .5rem;">'
            '<span style="font-family:Syne,sans-serif;font-size:1.15rem;font-weight:800;color:#fff;">🎾 Padel</span>'
            '<span style="font-family:Syne,sans-serif;font-size:1.15rem;font-weight:800;color:#1d9e75;">ML</span>'
            '<div style="font-size:10px;color:#44445a;text-transform:uppercase;letter-spacing:1.8px;margin-top:3px;">Analytics Dashboard</div>'
            '</div>',
            unsafe_allow_html=True
        )
        st.divider()
        st.caption("NAVIGATION")


def page_header(module: str, title: str, subtitle: str, tags: list[str]):
    color, bg = MODULE_COLORS.get(module, ("#888780", "rgba(136,135,128,.1)"))
    # Use native Streamlit for title, caption for subtitle
    st.markdown(
        f'<div style="background:linear-gradient(135deg,#08080f,{bg.replace(".12","0.07")});"'
        f' class="pheader"></div>',
        unsafe_allow_html=True
    )
    # Badge
    st.markdown(
        f'<span style="display:inline-block;background:{bg};color:{color};'
        f'border-radius:50px;padding:3px 14px;font-size:10px;font-weight:700;'
        f'letter-spacing:1.8px;text-transform:uppercase;">{module.upper()}</span>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div style="font-family:Syne,sans-serif;font-size:1.9rem;font-weight:800;'
        f'color:#fff;line-height:1.15;margin:.3rem 0 .5rem;">{title}</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div style="font-size:.9rem;color:#7777a0;line-height:1.6;margin-bottom:1rem;">{subtitle}</div>',
        unsafe_allow_html=True
    )
    # Tags as native badges via markdown
    tag_html = ""
    for i, t in enumerate(tags):
        if i == 0:
            tag_html += f'<span style="display:inline-block;background:{bg};color:{color};border-radius:50px;padding:3px 12px;font-size:10px;font-weight:700;letter-spacing:.5px;text-transform:uppercase;margin-right:5px;">{t}</span>'
        else:
            tag_html += f'<span style="display:inline-block;background:rgba(136,135,128,.12);color:#888780;border-radius:50px;padding:3px 12px;font-size:10px;font-weight:600;letter-spacing:.5px;text-transform:uppercase;margin-right:5px;">{t}</span>'
    st.markdown(f'<div style="margin-bottom:1.5rem;">{tag_html}</div>', unsafe_allow_html=True)
    st.markdown(f'<hr style="border:none;border-top:1px solid {color}33;margin:0 0 1.5rem;">', unsafe_allow_html=True)


def section_label(text: str):
    st.markdown(
        f'<p style="font-family:Syne,sans-serif;font-size:.72rem;font-weight:700;'
        f'color:#44445a;text-transform:uppercase;letter-spacing:2.5px;margin:1.8rem 0 .8rem 0;">'
        f'{text}</p>',
        unsafe_allow_html=True
    )


def metric_row(metrics: list[dict]):
    """Uses native st.metric — renders correctly in all Streamlit versions."""
    cols = st.columns(len(metrics))
    for col, m in zip(cols, metrics):
        delta = m.get("sub", None)
        col.metric(
            label=m["label"],
            value=m["value"],
            delta=delta,
            delta_color="off" if delta else "normal",
        )


def result_card(html: str, variant: str = "info"):
    _bg = {"success": "rgba(29,158,117,.09)", "warning": "rgba(216,90,48,.09)", "info": "rgba(55,138,221,.09)"}
    _br = {"success": "rgba(29,158,117,.3)",  "warning": "rgba(216,90,48,.3)",  "info": "rgba(55,138,221,.3)"}
    bg     = _bg.get(variant, _bg["info"])
    border = _br.get(variant, _br["info"])
    st.markdown(
        f'<div style="background:{bg};border:1px solid {border};border-radius:14px;'
        f'padding:1.4rem 1.6rem;margin-bottom:1.5rem;">{html}</div>',
        unsafe_allow_html=True
    )


def info_box(html: str):
    st.markdown(
        f'<div style="background:rgba(55,138,221,.06);border:1px solid rgba(55,138,221,.2);'
        f'border-radius:12px;padding:1.1rem 1.4rem;font-size:13px;color:#7777a0;line-height:1.7;">'
        f'{html}</div>',
        unsafe_allow_html=True
    )


def page_footer():
    st.divider()
    st.caption("Padel Analytics ML · Built with Streamlit · dw_padel_analytics")
