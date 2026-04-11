"""
utils/style.py  ·  Shared styling helpers for Padel Analytics ML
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

# ─── Colour palette ───────────────────────────────────────────────────────────
MODULE_COLORS = {
    "classification": ("#1d9e75", "rgba(29,158,117,.12)"),
    "regression":     ("#378add", "rgba(55,138,221,.12)"),
    "clustering":     ("#ef9f27", "rgba(239,159,39,.12)"),
    "timeseries":     ("#d85a30", "rgba(216,90,48,.12)"),
}

_GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2.5rem 3rem !important; max-width: 1180px; }

[data-testid="stSidebar"]           { background: #07070f; border-right: 1px solid #1a1a2a; }
[data-testid="stSidebar"] *         { color: #e2e2e8 !important; }

/* ── Typography ── */
.section-label {
    font-family:'Syne',sans-serif; font-size:.75rem; font-weight:600;
    color:#44445a; text-transform:uppercase; letter-spacing:2.5px;
    margin: 2rem 0 .9rem;
}
.dark-divider { border:none; border-top:1px solid #1a1a2a; margin:1.5rem 0; }

/* ── Metric row ── */
.metric-row {
    display:flex; gap:1rem; flex-wrap:wrap;
    background:#0d0d1a; border:1px solid #1a1a2a;
    border-radius:12px; padding:1rem 1.4rem;
    margin-bottom:1rem;
}
.metric-cell { display:flex; flex-direction:column; gap:2px; flex:1; min-width:100px; }
.metric-value { font-family:'Syne',sans-serif; font-size:1.15rem; font-weight:700; color:#e2e2e8; }
.metric-label { font-size:10px; color:#44445a; text-transform:uppercase; letter-spacing:1px; }
.metric-sub   { font-size:11px; color:#55556a; }

/* ── Result card ── */
.result-card {
    border-radius:14px; padding:1.4rem 1.5rem;
    margin-bottom:1.5rem;
}
.result-card.success { background:rgba(29,158,117,.08); border:1px solid rgba(29,158,117,.22); }
.result-card.warning { background:rgba(216,90,48,.08);  border:1px solid rgba(216,90,48,.22); }
.result-card.info    { background:rgba(55,138,221,.08); border:1px solid rgba(55,138,221,.22); }

/* ── Info box ── */
.info-box {
    background:rgba(55,138,221,.05); border:1px solid rgba(55,138,221,.18);
    border-radius:12px; padding:1.1rem 1.4rem;
    font-size:13px; color:#7777a0; line-height:1.65;
}
.info-box strong { color:#378add; }

/* ── Input panels ── */
.input-panel {
    background:#0d0d1a; border:1px solid #1a1a2a; border-radius:14px;
    padding:1.25rem; margin-bottom:1rem;
}
.input-panel-title {
    font-family:'Syne',sans-serif; font-size:.8rem; font-weight:700;
    text-transform:uppercase; letter-spacing:1.5px;
    margin-bottom:.75rem;
}

/* ── Tags ── */
.tag {
    display:inline-block; font-size:10px; font-weight:600;
    letter-spacing:.5px; text-transform:uppercase;
    padding:3px 10px; border-radius:50px;
}
.tag-gray { background:rgba(136,135,128,.1); color:#888780; }

/* ── Page header ── */
.page-header {
    border-radius:16px; padding:2rem 2.5rem 1.5rem;
    margin-bottom:2rem; position:relative; overflow:hidden;
}
.page-header-badge {
    display:inline-block; border-radius:50px; padding:4px 14px;
    font-size:10px; font-weight:600; letter-spacing:1.8px;
    text-transform:uppercase; margin-bottom:.75rem;
}
.page-header-title {
    font-family:'Syne',sans-serif; font-size:1.9rem; font-weight:800;
    color:#fff; margin:0 0 .5rem; line-height:1.15;
}
.page-header-sub { font-size:.9rem; color:#7777a0; line-height:1.6; margin:0 0 1rem; }
.page-header-tags { display:flex; flex-wrap:wrap; gap:6px; }

/* ── Footer ── */
.page-footer { text-align:center; padding:3rem 0 .5rem; color:#2a2a3a; font-size:11px; letter-spacing:.5px; }
</style>
"""

# ─── Public helpers ───────────────────────────────────────────────────────────

def apply_global_style():
    st.markdown(_GLOBAL_CSS, unsafe_allow_html=True)


def render_sidebar(active: str = ""):
    with st.sidebar:
        st.markdown("""
        <div style="padding:1.5rem 0 1rem">
            <div style="font-family:'Syne',sans-serif;font-size:1.15rem;font-weight:800;color:#fff;letter-spacing:-.5px;">
                🎾 Padel<span style="color:#1d9e75;">ML</span>
            </div>
            <div style="font-size:10px;color:#44445a;text-transform:uppercase;letter-spacing:1.8px;margin-top:3px;">
                Analytics Dashboard
            </div>
        </div>
        <hr style="border:none;border-top:1px solid #1a1a2a;margin:0 0 .75rem">
        <div style="font-size:10px;color:#44445a;text-transform:uppercase;letter-spacing:1.8px;padding:0 0 .5rem">
            Navigation
        </div>
        """, unsafe_allow_html=True)


def page_header(module: str, title: str, subtitle: str, tags: list[str]):
    color, bg = MODULE_COLORS.get(module, ("#888780", "rgba(136,135,128,.1)"))
    tags_html = "".join(
        f'<span class="tag" style="background:{bg};color:{color};">{t}</span>'
        if i == 0 else
        f'<span class="tag tag-gray">{t}</span>'
        for i, t in enumerate(tags)
    )
    st.markdown(f"""
    <div class="page-header" style="background:linear-gradient(135deg,#08080f 0%,{bg.replace('.12','0.06')} 100%);
        border:1px solid {color}22;">
        <span class="page-header-badge" style="background:{bg};color:{color};">{module.upper()}</span>
        <div class="page-header-title">{title}</div>
        <div class="page-header-sub">{subtitle}</div>
        <div class="page-header-tags">{tags_html}</div>
    </div>
    """, unsafe_allow_html=True)


def section_label(text: str):
    st.markdown(f'<div class="section-label">{text}</div>', unsafe_allow_html=True)


def metric_row(metrics: list[dict]):
    """metrics = [{"label": str, "value": str, "sub": str (optional)}, ...]"""
    cells = ""
    for m in metrics:
        sub = f'<div class="metric-sub">{m["sub"]}</div>' if m.get("sub") else ""
        cells += f"""
        <div class="metric-cell">
            <div class="metric-label">{m['label']}</div>
            <div class="metric-value">{m['value']}</div>
            {sub}
        </div>"""
    st.markdown(f'<div class="metric-row">{cells}</div>', unsafe_allow_html=True)


def result_card(html: str, variant: str = "info"):
    st.markdown(f'<div class="result-card {variant}">{html}</div>', unsafe_allow_html=True)


def info_box(html: str):
    st.markdown(f'<div class="info-box">{html}</div>', unsafe_allow_html=True)


def page_footer():
    st.markdown('<div class="page-footer">Padel Analytics ML · Built with Streamlit · dw_padel_analytics</div>',
                unsafe_allow_html=True)
