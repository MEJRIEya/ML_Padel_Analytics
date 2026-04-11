import streamlit as st

st.set_page_config(
    page_title="Padel Analytics ML",
    page_icon="🎾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* ── Google Font ── */
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;500;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* ── Hide default Streamlit chrome ── */
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding: 0 2.5rem 2rem !important; max-width: 1200px; }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: #0a0a0f;
        border-right: 1px solid #1e1e2e;
    }
    [data-testid="stSidebar"] * { color: #e2e2e8 !important; }
    [data-testid="stSidebarNav"] a {
        border-radius: 10px;
        padding: 0.5rem 1rem;
        transition: background 0.2s;
    }
    [data-testid="stSidebarNav"] a:hover { background: #1e1e2e !important; }

    /* ── Hero section ── */
    .hero-wrapper {
        background: linear-gradient(135deg, #0a0a0f 0%, #0f1929 50%, #0a1a0f 100%);
        border-radius: 20px;
        padding: 3.5rem 3rem;
        margin: 1.5rem 0 2.5rem;
        position: relative;
        overflow: hidden;
        border: 1px solid #1e2e1e;
    }
    .hero-wrapper::before {
        content: '';
        position: absolute;
        top: -60px; right: -60px;
        width: 300px; height: 300px;
        background: radial-gradient(circle, rgba(29,158,117,0.15) 0%, transparent 70%);
        pointer-events: none;
    }
    .hero-wrapper::after {
        content: '';
        position: absolute;
        bottom: -80px; left: -40px;
        width: 250px; height: 250px;
        background: radial-gradient(circle, rgba(55,138,221,0.1) 0%, transparent 70%);
        pointer-events: none;
    }
    .hero-badge {
        display: inline-block;
        background: rgba(29,158,117,0.15);
        color: #1d9e75;
        border: 1px solid rgba(29,158,117,0.3);
        border-radius: 50px;
        padding: 4px 16px;
        font-size: 12px;
        font-weight: 500;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 1rem;
    }
    .hero-title {
        font-family: 'Syne', sans-serif;
        font-size: 3rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.1;
        margin: 0 0 1rem;
    }
    .hero-title span { color: #1d9e75; }
    .hero-subtitle {
        font-size: 1.05rem;
        color: #8888a0;
        max-width: 560px;
        line-height: 1.7;
        margin: 0;
        font-weight: 300;
    }

    /* ── Stats bar ── */
    .stats-bar {
        display: flex;
        gap: 2rem;
        margin-top: 2rem;
        padding-top: 2rem;
        border-top: 1px solid rgba(255,255,255,0.06);
    }
    .stat-item { display: flex; flex-direction: column; gap: 2px; }
    .stat-number {
        font-family: 'Syne', sans-serif;
        font-size: 1.5rem;
        font-weight: 700;
        color: #ffffff;
    }
    .stat-label { font-size: 11px; color: #55556a; text-transform: uppercase; letter-spacing: 1px; }

    /* ── Section title ── */
    .section-title {
        font-family: 'Syne', sans-serif;
        font-size: 1rem;
        font-weight: 600;
        color: #55556a;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin: 2rem 0 1rem;
    }

    /* ── Module cards ── */
    .modules-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 1rem;
        margin-bottom: 2rem;
    }
    .module-card {
        background: #0f0f1a;
        border: 1px solid #1e1e2e;
        border-radius: 16px;
        padding: 1.5rem;
        transition: all 0.25s ease;
        cursor: pointer;
        text-decoration: none;
        display: block;
        position: relative;
        overflow: hidden;
    }
    .module-card::before {
        content: '';
        position: absolute;
        inset: 0;
        border-radius: 16px;
        opacity: 0;
        transition: opacity 0.25s;
    }
    .module-card:hover { border-color: #2e2e4e; transform: translateY(-2px); }
    .module-card:hover::before { opacity: 1; }

    .module-card.green { border-top: 3px solid #1d9e75; }
    .module-card.blue  { border-top: 3px solid #378add; }
    .module-card.amber { border-top: 3px solid #ef9f27; }
    .module-card.coral { border-top: 3px solid #d85a30; }

    .card-icon {
        width: 44px; height: 44px;
        border-radius: 12px;
        display: flex; align-items: center; justify-content: center;
        font-size: 20px;
        margin-bottom: 1rem;
    }
    .icon-green { background: rgba(29,158,117,0.12); }
    .icon-blue  { background: rgba(55,138,221,0.12); }
    .icon-amber { background: rgba(239,159,39,0.12); }
    .icon-coral { background: rgba(216,90,48,0.12); }

    .card-title {
        font-family: 'Syne', sans-serif;
        font-size: 1rem;
        font-weight: 700;
        color: #e2e2e8;
        margin: 0 0 0.3rem;
    }
    .card-desc {
        font-size: 13px;
        color: #55556a;
        line-height: 1.5;
        margin: 0 0 1rem;
    }
    .card-tags {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
    }
    .tag {
        font-size: 10px;
        font-weight: 500;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        padding: 3px 10px;
        border-radius: 50px;
    }
    .tag-green { background: rgba(29,158,117,0.1); color: #1d9e75; }
    .tag-blue  { background: rgba(55,138,221,0.1);  color: #378add; }
    .tag-amber { background: rgba(239,159,39,0.1);  color: #ef9f27; }
    .tag-coral { background: rgba(216,90,48,0.1);   color: #d85a30; }
    .tag-gray  { background: rgba(136,135,128,0.1); color: #888780; }

    .card-arrow {
        position: absolute;
        top: 1.5rem; right: 1.5rem;
        color: #2e2e4e;
        font-size: 18px;
        transition: color 0.2s, transform 0.2s;
    }
    .module-card:hover .card-arrow { color: #55556a; transform: translate(2px, -2px); }

    /* ── Pipeline section ── */
    .pipeline-row {
        display: flex;
        align-items: center;
        gap: 0;
        margin-bottom: 2rem;
        background: #0f0f1a;
        border: 1px solid #1e1e2e;
        border-radius: 14px;
        padding: 1.25rem 1.5rem;
        overflow-x: auto;
    }
    .pipeline-step {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 6px;
        min-width: 90px;
        text-align: center;
    }
    .pipeline-dot {
        width: 34px; height: 34px;
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 14px;
        font-weight: 700;
        font-family: 'Syne', sans-serif;
    }
    .pipeline-step-label { font-size: 11px; color: #55556a; text-transform: uppercase; letter-spacing: 0.5px; }
    .pipeline-arrow { color: #2e2e4e; font-size: 18px; margin: 0 8px; flex-shrink: 0; padding-bottom: 18px; }

    /* ── Tech stack ── */
    .tech-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-bottom: 2rem;
    }
    .tech-pill {
        background: #0f0f1a;
        border: 1px solid #1e1e2e;
        border-radius: 8px;
        padding: 6px 14px;
        font-size: 12px;
        color: #8888a0;
        font-weight: 500;
    }

    /* ── Info box ── */
    .info-box {
        background: rgba(55,138,221,0.05);
        border: 1px solid rgba(55,138,221,0.2);
        border-radius: 12px;
        padding: 1rem 1.25rem;
        font-size: 13px;
        color: #8888a0;
        line-height: 1.6;
    }
    .info-box strong { color: #378add; }
</style>
""", unsafe_allow_html=True)


# ─── Sidebar branding ─────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding: 1.5rem 0 1rem;">
        <div style="font-family:'Syne',sans-serif; font-size:1.2rem; font-weight:800; color:#fff; letter-spacing:-0.5px;">
            🎾 Padel<span style="color:#1d9e75;">ML</span>
        </div>
        <div style="font-size:11px; color:#55556a; text-transform:uppercase; letter-spacing:1.5px; margin-top:2px;">
            Analytics Dashboard
        </div>
    </div>
    <hr style="border:none; border-top:1px solid #1e1e2e; margin:0 0 1rem;">
    """, unsafe_allow_html=True)

    st.markdown('<div style="font-size:10px;color:#55556a;text-transform:uppercase;letter-spacing:1.5px;padding:0 0 0.5rem;">Navigation</div>', unsafe_allow_html=True)


# ─── Hero ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-wrapper">
    <div class="hero-badge">WPT · dw_padel_analytics</div>
    <h1 class="hero-title">Padel <span>Analytics</span><br>Machine Learning</h1>
    <p class="hero-subtitle">
        End-to-end ML pipeline applied to professional Padel match data —
        classification, regression, clustering and time-series forecasting
        powered by a MySQL data warehouse.
    </p>
    <div class="stats-bar">
        <div class="stat-item">
            <span class="stat-number">5</span>
            <span class="stat-label">Notebooks</span>
        </div>
        <div class="stat-item">
            <span class="stat-number">4</span>
            <span class="stat-label">ML Modules</span>
        </div>
        <div class="stat-item">
            <span class="stat-number">8+</span>
            <span class="stat-label">Models trained</span>
        </div>
        <div class="stat-item">
            <span class="stat-number">MySQL</span>
            <span class="stat-label">Data source</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# ─── ML Modules ───────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">ML Modules</div>', unsafe_allow_html=True)

st.markdown("""
<div class="modules-grid">

    <a class="module-card green" href="/Classification">
        <span class="card-arrow">↗</span>
        <div class="card-icon icon-green">🏆</div>
        <div class="card-title">Match Winner Prediction</div>
        <div class="card-desc">
            Predict which team wins a match before it's played,
            using pre-match ranking data with zero data leakage.
        </div>
        <div class="card-tags">
            <span class="tag tag-green">Classification</span>
            <span class="tag tag-gray">Random Forest</span>
            <span class="tag tag-gray">Logistic Reg.</span>
        </div>
    </a>

    <a class="module-card blue" href="/Regression">
        <span class="card-arrow">↗</span>
        <div class="card-icon icon-blue">💰</div>
        <div class="card-title">Prize Money Prediction</div>
        <div class="card-desc">
            Estimate the winner's prize money (€) from match 
            context, player stats and tournament round features.
        </div>
        <div class="card-tags">
            <span class="tag tag-blue">Regression</span>
            <span class="tag tag-gray">Ridge</span>
            <span class="tag tag-gray">RF Regressor</span>
        </div>
    </a>

    <a class="module-card amber" href="/Clustering">
        <span class="card-arrow">↗</span>
        <div class="card-icon icon-amber">👥</div>
        <div class="card-title">Player Segmentation</div>
        <div class="card-desc">
            Segment WPT players into performance profiles based 
            on ranking, win rate and match history.
        </div>
        <div class="card-tags">
            <span class="tag tag-amber">Clustering</span>
            <span class="tag tag-gray">K-Means</span>
            <span class="tag tag-gray">DBSCAN</span>
        </div>
    </a>

    <a class="module-card coral" href="/TimeSeries">
        <span class="card-arrow">↗</span>
        <div class="card-icon icon-coral">📈</div>
        <div class="card-title">Match Volume Forecast</div>
        <div class="card-desc">
            Forecast the number of matches played per month 
            up to 24 months ahead with confidence intervals.
        </div>
        <div class="card-tags">
            <span class="tag tag-coral">Time Series</span>
            <span class="tag tag-gray">Prophet</span>
            <span class="tag tag-gray">SARIMA</span>
        </div>
    </a>

</div>
""", unsafe_allow_html=True)


# ─── Pipeline ─────────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Project pipeline</div>', unsafe_allow_html=True)

st.markdown("""
<div class="pipeline-row">

    <div class="pipeline-step">
        <div class="pipeline-dot" style="background:rgba(29,158,117,0.12);color:#1d9e75;">01</div>
        <div class="pipeline-step-label">Data Prep</div>
    </div>
    <div class="pipeline-arrow">→</div>

    <div class="pipeline-step">
        <div class="pipeline-dot" style="background:rgba(29,158,117,0.12);color:#1d9e75;">02</div>
        <div class="pipeline-step-label">Classification</div>
    </div>
    <div class="pipeline-arrow">→</div>

    <div class="pipeline-step">
        <div class="pipeline-dot" style="background:rgba(55,138,221,0.12);color:#378add;">03</div>
        <div class="pipeline-step-label">Regression</div>
    </div>
    <div class="pipeline-arrow">→</div>

    <div class="pipeline-step">
        <div class="pipeline-dot" style="background:rgba(239,159,39,0.12);color:#ef9f27;">04</div>
        <div class="pipeline-step-label">Clustering</div>
    </div>
    <div class="pipeline-arrow">→</div>

    <div class="pipeline-step">
        <div class="pipeline-dot" style="background:rgba(216,90,48,0.12);color:#d85a30;">05</div>
        <div class="pipeline-step-label">Time Series</div>
    </div>
    <div class="pipeline-arrow">→</div>

    <div class="pipeline-step">
        <div class="pipeline-dot" style="background:rgba(136,135,128,0.12);color:#888780;">06</div>
        <div class="pipeline-step-label">Streamlit App</div>
    </div>
    <div class="pipeline-arrow">→</div>

    <div class="pipeline-step">
        <div class="pipeline-dot" style="background:rgba(136,135,128,0.12);color:#888780;">07</div>
        <div class="pipeline-step-label">Power BI</div>
    </div>

</div>
""", unsafe_allow_html=True)


# ─── Tech Stack ───────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Tech stack</div>', unsafe_allow_html=True)

st.markdown("""
<div class="tech-grid">
    <span class="tech-pill">Python 3.10+</span>
    <span class="tech-pill">Scikit-learn</span>
    <span class="tech-pill">Prophet (Meta)</span>
    <span class="tech-pill">Statsmodels</span>
    <span class="tech-pill">Pandas · NumPy</span>
    <span class="tech-pill">Plotly</span>
    <span class="tech-pill">SQLAlchemy</span>
    <span class="tech-pill">MySQL · phpMyAdmin</span>
    <span class="tech-pill">Streamlit</span>
    <span class="tech-pill">FastAPI</span>
    <span class="tech-pill">Power BI</span>
    <span class="tech-pill">Joblib</span>
</div>
""", unsafe_allow_html=True)


# ─── Info / Quick start ───────────────────────────────────────────────────────
st.markdown('<div class="section-title">Quick start</div>', unsafe_allow_html=True)

st.markdown("""
<div class="info-box">
    <strong>Prerequisites:</strong> Make sure XAMPP is running with MySQL active and the 
    <code>dw_padel_analytics</code> database is loaded.<br><br>
    <strong>Step 1 —</strong> Run notebooks <code>01</code> through <code>05</code> in order 
    to train all models and export <code>.pkl</code> files to the <code>models/</code> folder.<br>
    <strong>Step 2 —</strong> Navigate to any module using the sidebar on the left.<br>
    <strong>Step 3 —</strong> Fill in the input form and click <em>Predict</em> to get results.
</div>
""", unsafe_allow_html=True)

# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding: 3rem 0 1rem; color: #2e2e3e; font-size: 12px; letter-spacing: 0.5px;">
    Padel Analytics ML · Built with Streamlit · dw_padel_analytics
</div>
""", unsafe_allow_html=True)