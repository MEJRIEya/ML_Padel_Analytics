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
    page_title="Classification · Padel ML",
    page_icon="🏆", layout="wide",
    initial_sidebar_state="expanded"
)
apply_global_style()
render_sidebar(active="classification")

page_header(
    module="classification",
    title="Match Winner Prediction",
    subtitle="Predicts which team wins a padel match using pre-match ranking data — no data leakage.",
    tags=["Random Forest", "Logistic Regression", "ROC-AUC", "No Data Leakage"]
)

# ─── Load models ─────────────────────────────────────────────────────────────
@st.cache_resource
def load_models():
    try:
        rf       = joblib.load("models/clf_random_forest.pkl")
        lr       = joblib.load("models/clf_logistic_regression.pkl")
        imputer  = joblib.load("models/clf_imputer.pkl")
        features = joblib.load("models/clf_features.pkl")
        return rf, lr, imputer, features
    except FileNotFoundError as e:
        st.error(f"Model not found: {e} — run notebook `02_classification_BC_.ipynb` first.")
        st.stop()

rf, lr, imputer, features = load_models()

# ─── Input form ───────────────────────────────────────────────────────────────
section_label("Match parameters")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown('<div style="background:#0d0d1a;border:1px solid #1e1e2e;border-top:2px solid #1d9e75;border-radius:12px;padding:1rem 1rem .6rem;margin-bottom:.4rem;"><b style="font-family:Syne,sans-serif;font-size:.75rem;color:#1d9e75;text-transform:uppercase;letter-spacing:1.5px;">Team A</b>', unsafe_allow_html=True)
    pts_a   = st.number_input("Points A",   value=1000, step=50,  key="pts_a")
    pos_a   = st.number_input("Position A", value=10,   step=1,   key="pos_a")
    move_a  = st.number_input("Move A",     value=2,    step=1,   key="move_a", help="Ranking variation (+ = up)")
    level_a = st.selectbox("Level A", [1, 2, 3, 4],              key="level_a")
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div style="background:#0d0d1a;border:1px solid #1e1e2e;border-top:2px solid #d85a30;border-radius:12px;padding:1rem 1rem .6rem;margin-bottom:.4rem;"><b style="font-family:Syne,sans-serif;font-size:.75rem;color:#d85a30;text-transform:uppercase;letter-spacing:1.5px;">Team B</b>', unsafe_allow_html=True)
    pts_b   = st.number_input("Points B",   value=900,  step=50,  key="pts_b")
    pos_b   = st.number_input("Position B", value=15,   step=1,   key="pos_b")
    move_b  = st.number_input("Move B",     value=-1,   step=1,   key="move_b")
    level_b = st.selectbox("Level B", [1, 2, 3, 4],              key="level_b")
    st.markdown('</div>', unsafe_allow_html=True)

with col3:
    st.markdown('<div style="background:#0d0d1a;border:1px solid #1e1e2e;border-top:2px solid #55556a;border-radius:12px;padding:1rem 1rem .6rem;margin-bottom:.4rem;"><b style="font-family:Syne,sans-serif;font-size:.75rem;color:#55556a;text-transform:uppercase;letter-spacing:1.5px;">Match context</b>', unsafe_allow_html=True)
    year       = st.number_input("Year",  value=2024, min_value=2018, max_value=2030, key="year_clf")
    month      = st.slider("Month", 1, 12, 6, key="month_clf")
    quarter    = (month - 1) // 3 + 1
    is_weekend = st.checkbox("Weekend match?", key="weekend_clf")
    gender     = st.selectbox("Gender", ["M", "F"],                  key="gender_clf")
    match_type = st.selectbox("Match type", ["Eliminatoire", "Demi-finale", "Finale"], key="mtype_clf")
    st.markdown('</div>', unsafe_allow_html=True)

# ─── Computed stats ───────────────────────────────────────────────────────────
rank_diff = pos_a - pos_b
pts_diff  = pts_a - pts_b
metric_row([
    {"label": "Rank difference", "value": f"{rank_diff:+}", "sub": "A − B"},
    {"label": "Points difference", "value": f"{pts_diff:+}", "sub": "A − B"},
    {"label": "Match type", "value": match_type},
    {"label": "Gender / Month", "value": f"{gender} · M{month:02d}"},
])

# ─── Predict button ───────────────────────────────────────────────────────────
st.markdown('<hr style="border:none;border-top:1px solid #1a1a2a;margin:1.5rem 0;">', unsafe_allow_html=True)
predict = st.button("Run prediction", type="primary", use_container_width=True)

if predict:
    input_data = {
        'Pts_A': pts_a, 'Pos_A': pos_a, 'Move_A': move_a, 'Level_A': level_a,
        'Pts_B': pts_b, 'Pos_B': pos_b, 'Move_B': move_b, 'Level_B': level_b,
        'rank_diff': rank_diff, 'pts_diff': pts_diff,
        'Year': year, 'Month': month, 'Quarter': quarter,
        'IsWeekend': int(is_weekend),
        'Gender': 0 if gender == "M" else 1,
        'Match_type': ["Eliminatoire", "Demi-finale", "Finale"].index(match_type)
    }
    X = pd.DataFrame([input_data])[features]
    X = pd.DataFrame(imputer.transform(X), columns=features)

    pred_rf = rf.predict(X)[0]
    prob_rf = rf.predict_proba(X)[0]
    pred_lr = lr.predict(X)[0]
    prob_lr = lr.predict_proba(X)[0]

    winner     = "Team A" if pred_rf == 1 else "Team B"
    winner_col = "#1d9e75" if pred_rf == 1 else "#d85a30"
    conf       = prob_rf[pred_rf] * 100

    # ── Main result ──────────────────────────────────────────────────────────
    section_label("Prediction result")
    result_card(f"""
        <div style="display:flex;align-items:center;gap:1rem;flex-wrap:wrap;">
            <div style="font-family:'Syne',sans-serif;font-size:1.6rem;font-weight:800;color:{winner_col};">
                {winner} wins
            </div>
            <span class="tag" style="background:{winner_col}22;color:{winner_col};font-size:13px;padding:5px 14px;">
                {conf:.1f}% confidence
            </span>
        </div>
        <div style="margin-top:0.5rem;font-size:13px;color:#55556a;">
            Random Forest · {match_type} · {'Weekend' if is_weekend else 'Weekday'} · {gender}
        </div>
    """, variant="success" if pred_rf == 1 else "warning")

    # ── Probability gauges ────────────────────────────────────────────────────
    section_label("Win probability — both models")
    col_r1, col_r2 = st.columns(2)

    for col, name, probs, pred in [
        (col_r1, "Random Forest", prob_rf, pred_rf),
        (col_r2, "Logistic Regression", prob_lr, pred_lr),
    ]:
        with col:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=["Team A", "Team B"],
                y=[probs[1] * 100, probs[0] * 100],
                marker_color=["#1d9e75" if probs[1] >= probs[0] else "#2e2e4e",
                              "#d85a30" if probs[0] > probs[1] else "#2e2e4e"],
                text=[f"{probs[1]*100:.1f}%", f"{probs[0]*100:.1f}%"],
                textposition="outside",
                textfont=dict(color="#e2e2e8", size=13, family="Syne, sans-serif"),
            ))
            layout = dict(**PLOTLY_LAYOUT)
            layout.update(
                title=name,
                yaxis=dict(**PLOTLY_LAYOUT["yaxis"], range=[0, 115], ticksuffix="%"),
                height=300, showlegend=False
            )
            fig.update_layout(**layout)
            st.plotly_chart(fig, use_container_width=True)

    # ── Feature importance ────────────────────────────────────────────────────
    section_label("Feature importance — Random Forest")
    rf_step = rf.named_steps.get("rf") or rf.steps[-1][1]
    imp_series = pd.Series(rf_step.feature_importances_, index=features).sort_values()

    fig_imp = go.Figure(go.Bar(
        x=imp_series.values,
        y=imp_series.index,
        orientation="h",
        marker=dict(
            color=imp_series.values,
            colorscale=[[0, "#1e1e2e"], [1, "#1d9e75"]],
            showscale=False
        ),
    ))
    layout_imp = dict(**PLOTLY_LAYOUT)
    layout_imp.update(height=360, xaxis=dict(**PLOTLY_LAYOUT["xaxis"], title="Importance (Gini)"))
    fig_imp.update_layout(**layout_imp)
    st.plotly_chart(fig_imp, use_container_width=True)

# ─── Model info ───────────────────────────────────────────────────────────────
with st.expander("Model details"):
    info_box("""
    <strong>Random Forest</strong> — Ensemble of decision trees (RandomizedSearchCV, 5-fold Stratified CV).<br>
    <strong>Logistic Regression</strong> — L2-regularized (GridSearchCV, 5-fold Stratified CV).<br><br>
    <strong>Key design:</strong> 50/50 random A/B assignment per row eliminates positional bias and data leakage.
    ROC-AUC &lt; 1.0 confirms the absence of leakage — the model reflects genuine match uncertainty.
    <br><br>
    <strong>Features:</strong> <code>Pts_A/B</code>, <code>Pos_A/B</code>, <code>Move_A/B</code>,
    <code>Level_A/B</code>, <code>rank_diff</code>, <code>pts_diff</code>,
    <code>Year</code>, <code>Month</code>, <code>Quarter</code>, <code>IsWeekend</code>,
    <code>Gender</code>, <code>Match_type</code>
    """)

page_footer()