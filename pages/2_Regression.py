import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.graph_objects as go

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.style import (
    apply_global_style, render_sidebar, page_header,
    section_label, metric_row, result_card, info_box,
    page_footer, PLOTLY_LAYOUT
)

st.set_page_config(
    page_title="Regression · Padel ML",
    page_icon="💰", layout="wide",
    initial_sidebar_state="expanded"
)
apply_global_style()
render_sidebar(active="regression")

page_header(
    module="regression",
    title="Prize Money Prediction",
    subtitle="Estimates the winner's prize (€) from match context, player ranking and tournament round.",
    tags=["Random Forest Regressor", "Ridge Regression", "R²", "log1p transform"]
)

# ─── Load models ─────────────────────────────────────────────────────────────
@st.cache_resource
def load_models():
    try:
        rfr      = joblib.load("models/reg_random_forest.pkl")
        ridge    = joblib.load("models/reg_ridge.pkl")
        imputer  = joblib.load("models/reg_imputer.pkl")
        features = joblib.load("models/reg_features.pkl")
        return rfr, ridge, imputer, features
    except FileNotFoundError as e:
        st.error(f"Model not found: {e} — run notebook `03_regression_D.ipynb` first.")
        st.stop()

rfr, ridge, imputer, features = load_models()

# ─── Input form ───────────────────────────────────────────────────────────────
section_label("Match parameters")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown('<div style="background:#0d0d1a;border:1px solid #1e1e2e;border-top:2px solid #378add;border-radius:12px;padding:1rem 1rem .6rem;margin-bottom:.4rem;"><b style="font-family:Syne,sans-serif;font-size:.75rem;color:#378add;text-transform:uppercase;letter-spacing:1.5px;">Winner stats</b>', unsafe_allow_html=True)
    pts_winner = st.number_input("Points (Winner)",        min_value=0, value=1500, step=50)
    pts_w1     = st.number_input("Points W1 (dim_player)", min_value=0, value=1500, step=50)
    pos_w1     = st.number_input("Position W1",            min_value=1, value=8,    step=1)
    level_w1   = st.selectbox("Level W1", [1, 2, 3, 4], index=1)
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div style="background:#0d0d1a;border:1px solid #1e1e2e;border-top:2px solid #55556a;border-radius:12px;padding:1rem 1rem .6rem;margin-bottom:.4rem;"><b style="font-family:Syne,sans-serif;font-size:.75rem;color:#55556a;text-transform:uppercase;letter-spacing:1.5px;">Match details</b>', unsafe_allow_html=True)
    pts_loser   = st.number_input("Points (Loser)", min_value=0, value=1200, step=50)
    nb_sets     = st.selectbox("Sets played", [2, 3])
    is_3sets    = 1 if nb_sets == 3 else 0
    points_diff = pts_winner - pts_loser
    st.markdown(
        f'<div style="margin-top:8px;font-size:13px;color:#55556a;">Points diff: '
        f'<span style="color:#e2e2e8;font-weight:500;">{points_diff:+}</span></div>',
        unsafe_allow_html=True
    )
    st.markdown('</div>', unsafe_allow_html=True)

with col3:
    st.markdown('<div style="background:#0d0d1a;border:1px solid #1e1e2e;border-top:2px solid #55556a;border-radius:12px;padding:1rem 1rem .6rem;margin-bottom:.4rem;"><b style="font-family:Syne,sans-serif;font-size:.75rem;color:#55556a;text-transform:uppercase;letter-spacing:1.5px;">Context</b>', unsafe_allow_html=True)
    year       = st.number_input("Year",  value=2024, min_value=2018, max_value=2030)
    month      = st.slider("Month", 1, 12, 6, key="month_reg")
    quarter    = int((month - 1) // 3 + 1)
    is_weekend = st.checkbox("Weekend?", value=True)
    gender     = st.selectbox("Gender", ["M", "F"], key="gender_reg")
    match_type = st.selectbox("Match type", ["Eliminatoire", "Demi-finale", "Finale"])
    gender_enc     = 0 if gender == "M" else 1
    match_type_enc = ["Eliminatoire", "Demi-finale", "Finale"].index(match_type)
    st.markdown('</div>', unsafe_allow_html=True)

metric_row([
    {"label": "Points diff", "value": f"{points_diff:+}"},
    {"label": "Sets",        "value": str(nb_sets)},
    {"label": "Round",       "value": match_type},
    {"label": "Season",      "value": f"Q{quarter} · {gender}"},
])

# ─── Predict ─────────────────────────────────────────────────────────────────
st.markdown('<hr style="border:none;border-top:1px solid #1a1a2a;margin:1.5rem 0;">', unsafe_allow_html=True)
predict = st.button("Run prediction", type="primary", use_container_width=True)

if predict:
    input_dict = {
        'Points__Winner': pts_winner, 'Points__Loser': pts_loser,
        'Points_W1': pts_w1, 'Position_W1': pos_w1,
        'points_diff': points_diff, 'nb_sets': nb_sets, 'is_3sets': is_3sets,
        'Year': year, 'Month': month, 'Quarter': quarter,
        'IsWeekend': int(is_weekend), 'Gender': gender_enc,
        'Match_type': match_type_enc, 'Level_W1': level_w1,
    }
    inp = pd.DataFrame([{k: input_dict.get(k, 0) for k in features}])
    inp = pd.DataFrame(imputer.transform(inp), columns=features)

    rfr_eur   = float(np.expm1(rfr.predict(inp)[0]))
    ridge_eur = float(np.expm1(ridge.predict(inp)[0]))

    # ── Main result ───────────────────────────────────────────────────────────
    section_label("Predicted prize money")
    result_card(f"""
        <div style="display:flex;align-items:baseline;gap:1rem;flex-wrap:wrap;">
            <div style="font-family:'Syne',sans-serif;font-size:2rem;font-weight:800;color:#378add;">
                {rfr_eur:,.2f} €
            </div>
            <span style="font-size:13px;color:#55556a;">Random Forest (best model)</span>
        </div>
        <div style="margin-top:0.4rem;font-size:13px;color:#55556a;">
            Ridge estimate: <strong style="color:#e2e2e8;">{ridge_eur:,.2f} €</strong>
            &nbsp;·&nbsp; {match_type} · {'Weekend' if is_weekend else 'Weekday'} · {gender}
        </div>
    """, variant="info")

    # ── Comparison chart ──────────────────────────────────────────────────────
    section_label("Model comparison")
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=["Random Forest", "Ridge Regression"],
        y=[rfr_eur, ridge_eur],
        marker_color=["#378add", "#2e3e5e"],
        text=[f"{rfr_eur:,.0f} €", f"{ridge_eur:,.0f} €"],
        textposition="outside",
        textfont=dict(color="#e2e2e8", size=13, family="Syne, sans-serif"),
        width=0.45,
    ))
    layout = dict(**PLOTLY_LAYOUT)
    layout.update(
        height=300, showlegend=False,
        yaxis=dict(**PLOTLY_LAYOUT["yaxis"], title="Prize Money (€)", tickprefix="€"),
    )
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True)

    # ── Feature importance ────────────────────────────────────────────────────
    section_label("Feature importance — Random Forest")
    rfr_step = rfr.named_steps.get("rfr") or rfr.steps[-1][1]
    imp_s = pd.Series(rfr_step.feature_importances_, index=features).sort_values()
    fig_imp = go.Figure(go.Bar(
        x=imp_s.values, y=imp_s.index, orientation="h",
        marker=dict(color=imp_s.values, colorscale=[[0,"#1e1e2e"],[1,"#378add"]], showscale=False),
    ))
    li = dict(**PLOTLY_LAYOUT)
    li.update(height=340, xaxis=dict(**PLOTLY_LAYOUT["xaxis"], title="Importance"))
    fig_imp.update_layout(**li)
    st.plotly_chart(fig_imp, use_container_width=True)

    info_box(f"""
    <strong>Interpretation:</strong> Target <code>Prize__Winner</code> was log-transformed
    (<code>log1p</code>) to normalize distribution — predictions are reversed with <code>expm1</code>.<br>
    Random Forest outperforms Ridge because prize money varies <em>non-linearly</em> with round:
    a <strong>{match_type}</strong> has a structurally different prize pool than group-stage matches.
    """)

with st.expander("Model details"):
    info_box("""
    <strong>RF Regressor</strong> — RandomizedSearchCV (20 iters), KFold 5, R² metric.<br>
    <strong>Ridge</strong> — GridSearchCV over alpha [0.01→500], KFold 5, R² metric.<br>
    <strong>Features:</strong> <code>Points__Winner/Loser</code>, <code>Points_W1</code>,
    <code>Position_W1</code>, <code>points_diff</code>, <code>nb_sets</code>, <code>is_3sets</code>,
    <code>Year/Month/Quarter/IsWeekend</code>, <code>Gender</code>, <code>Match_type</code>, <code>Level_W1</code>
    """)

page_footer()