import streamlit as st

st.set_page_config(
    page_title="Padel Analytics ML",
    page_icon="🎾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Global CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2.5rem 3rem !important; max-width: 1180px; }

[data-testid="stSidebar"] { background: #07070f; border-right: 1px solid #1a1a2a; }
[data-testid="stSidebar"] * { color: #e2e2e8 !important; }

/* Hero */
.hero {
    background: linear-gradient(135deg, #08080f 0%, #0d1a28 55%, #081a10 100%);
    border: 1px solid #1a2a1a;
    border-radius: 20px;
    padding: 3.5rem 3rem 2.5rem;
    margin-bottom: 2.5rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content:''; position:absolute; top:-80px; right:-80px;
    width:320px; height:320px;
    background: radial-gradient(circle, rgba(29,158,117,.18) 0%, transparent 65%);
    pointer-events:none;
}
.hero::after {
    content:''; position:absolute; bottom:-80px; left:-40px;
    width:280px; height:280px;
    background: radial-gradient(circle, rgba(55,138,221,.12) 0%, transparent 65%);
    pointer-events:none;
}
.hero-badge {
    display:inline-block;
    background: rgba(29,158,117,.12);
    color:#1d9e75; border:1px solid rgba(29,158,117,.28);
    border-radius:50px; padding:4px 16px;
    font-size:11px; font-weight:500; letter-spacing:1.8px; text-transform:uppercase;
    margin-bottom:1.1rem;
}
.hero-title {
    font-family:'Syne',sans-serif; font-size:2.8rem; font-weight:800;
    color:#fff; line-height:1.1; margin:0 0 1rem;
}
.hero-title span { color:#1d9e75; }
.hero-sub { font-size:1rem; color:#7777a0; max-width:540px; line-height:1.75; margin:0; font-weight:300; }
.stats-bar { display:flex; gap:2.5rem; margin-top:2rem; padding-top:2rem; border-top:1px solid rgba(255,255,255,.05); }
.stat-item { display:flex; flex-direction:column; gap:2px; }
.stat-num { font-family:'Syne',sans-serif; font-size:1.4rem; font-weight:700; color:#fff; }
.stat-lbl { font-size:10px; color:#44445a; text-transform:uppercase; letter-spacing:1.2px; }

/* Section label */
.section-label {
    font-family:'Syne',sans-serif; font-size:.78rem; font-weight:600;
    color:#44445a; text-transform:uppercase; letter-spacing:2.5px;
    margin:2.2rem 0 1.1rem;
}

/* Pipeline */
.pipeline {
    display:flex; align-items:center; flex-wrap:wrap; gap:0;
    background:#0d0d1a; border:1px solid #1a1a2a; border-radius:14px;
    padding:1.25rem 1.5rem; margin-bottom:2rem; overflow-x:auto;
}
.pip-step { display:flex; flex-direction:column; align-items:center; gap:5px; min-width:88px; text-align:center; }
.pip-dot {
    width:38px; height:38px; border-radius:10px;
    display:flex; align-items:center; justify-content:center;
    font-family:'Syne',sans-serif; font-size:12px; font-weight:700;
}
.pip-lbl { font-size:11px; color:#55556a; letter-spacing:.5px; }
.pip-arrow { color:#2a2a3a; font-size:16px; padding:0 6px; margin-bottom:14px; flex-shrink:0; }

/* Tech pills */
.tech-wrap { display:flex; flex-wrap:wrap; gap:8px; margin-bottom:2rem; }
.tech-pill {
    background:#0d0d1a; border:1px solid #1e1e2e; color:#7777a0;
    border-radius:50px; padding:5px 14px; font-size:12px;
}

/* Info box */
.info-box {
    background:rgba(55,138,221,.05); border:1px solid rgba(55,138,221,.18);
    border-radius:12px; padding:1.1rem 1.4rem; font-size:13px; color:#7777a0; line-height:1.65;
}
.info-box strong { color:#378add; }

/* Footer */
.footer { text-align:center; padding:2.5rem 0 .5rem; color:#2a2a3a; font-size:11px; letter-spacing:.5px; }
</style>
""", unsafe_allow_html=True)

# ─── Sidebar ──────────────────────────────────────────────────────────────────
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

# ─── Hero ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-badge">WPT · dw_padel_analytics</div>
    <h1 class="hero-title">Padel <span>Analytics</span><br>Machine Learning</h1>
    <p class="hero-sub">
        End-to-end ML pipeline applied to professional Padel match data —
        classification, regression, clustering and time-series forecasting
        powered by a MySQL data warehouse.
    </p>
    <div class="stats-bar">
        <div class="stat-item"><span class="stat-num">5</span><span class="stat-lbl">Notebooks</span></div>
        <div class="stat-item"><span class="stat-num">4</span><span class="stat-lbl">ML Modules</span></div>
        <div class="stat-item"><span class="stat-num">8+</span><span class="stat-lbl">Models trained</span></div>
        <div class="stat-item"><span class="stat-num">MySQL</span><span class="stat-lbl">Data source</span></div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── ML Modules (Streamlit native buttons) ────────────────────────────────────
st.markdown('<div class="section-label">ML Modules</div>', unsafe_allow_html=True)

MODULES = [
    {
        "icon": "🏆", "color": "#1d9e75", "bg": "rgba(29,158,117,.1)",
        "title": "Match Winner Prediction",
        "desc": "Predict which team wins a match before it's played, using pre-match ranking data with zero data leakage.",
        "tags": ["Classification", "Random Forest", "Logistic Reg."],
        "tag_color": "#1d9e75",
        "page": "pages/1_Classification.py",
    },
    {
        "icon": "💰", "color": "#378add", "bg": "rgba(55,138,221,.1)",
        "title": "Prize Money Prediction",
        "desc": "Estimate the winner's prize money (€) from match context, player stats and tournament round features.",
        "tags": ["Regression", "Ridge", "RF Regressor"],
        "tag_color": "#378add",
        "page": "pages/2_Regression.py",
    },
    {
        "icon": "👥", "color": "#ef9f27", "bg": "rgba(239,159,39,.1)",
        "title": "Player Segmentation",
        "desc": "Segment WPT players into performance profiles based on ranking, win rate and match history.",
        "tags": ["Clustering", "K-Means", "DBSCAN"],
        "tag_color": "#ef9f27",
        "page": "pages/3_Clustering.py",
    },
    {
        "icon": "📈", "color": "#d85a30", "bg": "rgba(216,90,48,.1)",
        "title": "Match Volume Forecast",
        "desc": "Forecast the number of matches played per month up to 24 months ahead with confidence intervals.",
        "tags": ["Time Series", "Prophet", "SARIMA"],
        "tag_color": "#d85a30",
        "page": "pages/4_TimeSeries.py",
    },
]

cols = st.columns(2, gap="medium")
for i, m in enumerate(MODULES):
    with cols[i % 2]:
        # Card container
        st.markdown(f"""
        <div style="
            background:#0d0d1a; border:1px solid #1a1a2a;
            border-top:3px solid {m['color']};
            border-radius:16px; padding:1.5rem 1.5rem 1.2rem;
            margin-bottom:1rem;
        ">
            <div style="
                width:44px;height:44px;border-radius:12px;
                background:{m['bg']};
                display:inline-flex;align-items:center;justify-content:center;
                font-size:20px;margin-bottom:.9rem;">
                {m['icon']}
            </div>
            <div style="font-family:'Syne',sans-serif;font-size:1rem;font-weight:700;color:#e2e2e8;margin-bottom:.35rem;">
                {m['title']}
            </div>
            <div style="font-size:13px;color:#55556a;line-height:1.55;margin-bottom:1rem;">
                {m['desc']}
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:1rem;">
                <span style="background:{m['bg']};color:{m['color']};font-size:10px;font-weight:600;letter-spacing:.5px;text-transform:uppercase;padding:3px 10px;border-radius:50px;">
                    {m['tags'][0]}
                </span>
                {"".join(f'<span style="background:rgba(136,135,128,.1);color:#888780;font-size:10px;font-weight:500;letter-spacing:.5px;text-transform:uppercase;padding:3px 10px;border-radius:50px;">{t}</span>' for t in m['tags'][1:])}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ↗ button below the card (native Streamlit = clickable navigation)
        nav_page = m["page"].replace("pages/", "").replace(".py", "").replace("_", " ")
        # Extract just the page name for st.page_link
        if st.button(f"Open → {m['title']}", key=f"btn_{i}", use_container_width=True):
            st.switch_page(m["page"])

# ─── Pipeline ─────────────────────────────────────────────────────────────────
st.markdown('<div class="section-label">Project pipeline</div>', unsafe_allow_html=True)

STEPS = [
    ("01", "#1d9e75", "rgba(29,158,117,.12)", "Data Prep"),
    ("02", "#1d9e75", "rgba(29,158,117,.12)", "Classification"),
    ("03", "#378add", "rgba(55,138,221,.12)", "Regression"),
    ("04", "#ef9f27", "rgba(239,159,39,.12)",  "Clustering"),
    ("05", "#d85a30", "rgba(216,90,48,.12)",   "Time Series"),
    ("06", "#888780", "rgba(136,135,128,.12)", "Streamlit App"),
    ("07", "#888780", "rgba(136,135,128,.12)", "Power BI"),
]

dots_html = ""
for idx, (num, col, bg, label) in enumerate(STEPS):
    dots_html += f"""
    <div class="pip-step">
        <div class="pip-dot" style="background:{bg};color:{col};">{num}</div>
        <div class="pip-lbl">{label}</div>
    </div>"""
    if idx < len(STEPS) - 1:
        dots_html += '<div class="pip-arrow">→</div>'

st.markdown(f'<div class="pipeline">{dots_html}</div>', unsafe_allow_html=True)

# ─── Tech stack ───────────────────────────────────────────────────────────────
st.markdown('<div class="section-label">Tech stack</div>', unsafe_allow_html=True)

TECH = ["Python 3.10+","Scikit-learn","Prophet (Meta)","Statsmodels",
        "Pandas · NumPy","Plotly","SQLAlchemy","MySQL · phpMyAdmin",
        "Streamlit","FastAPI","Power BI","Joblib"]

pills = "".join(f'<span class="tech-pill">{t}</span>' for t in TECH)
st.markdown(f'<div class="tech-wrap">{pills}</div>', unsafe_allow_html=True)

# ─── Quick start ──────────────────────────────────────────────────────────────
st.markdown('<div class="section-label">Quick start</div>', unsafe_allow_html=True)
st.markdown("""
<div class="info-box">
    <strong>Prerequisites:</strong> Make sure XAMPP is running with MySQL active and the
    <code>dw_padel_analytics</code> database is loaded.<br><br>
    <strong>Step 1 —</strong> Run notebooks <code>01</code> through <code>05</code> in order
    to train all models and export <code>.pkl</code> files to the <code>models/</code> folder.<br>
    <strong>Step 2 —</strong> Navigate to any module using the sidebar or the buttons above.<br>
    <strong>Step 3 —</strong> Fill in the input form and click <em>Predict</em> to get results.
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="footer">Padel Analytics ML · Built with Streamlit · dw_padel_analytics</div>', unsafe_allow_html=True)
