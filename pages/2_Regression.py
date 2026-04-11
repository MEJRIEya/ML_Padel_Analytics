import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(page_title="💰 Régression — Prize Money", page_icon="💰", layout="wide")

st.title("💰 Prédiction du Prize Money du Gagnant")
st.markdown("Prédire le **Prize Money (€)** d'un match de padel à partir des caractéristiques du match et des joueurs.")

# ─── Chargement des modèles ───────────────────────────────────────────────────
@st.cache_resource
def load_models():
    try:
        rfr      = joblib.load("models/reg_random_forest.pkl")
        ridge    = joblib.load("models/reg_ridge.pkl")
        imputer  = joblib.load("models/reg_imputer.pkl")
        features = joblib.load("models/reg_features.pkl")
        return rfr, ridge, imputer, features
    except FileNotFoundError as e:
        st.error(f"❌ Modèle introuvable : {e}\n\nVeuillez d'abord exporter les modèles depuis le notebook `03_regression_D.ipynb`.")
        st.stop()

rfr, ridge, imputer, features = load_models()

# ─── Formulaire de saisie ─────────────────────────────────────────────────────
st.subheader("📝 Paramètres du match")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**🏅 Joueur Gagnant**")
    pts_winner   = st.number_input("Points Gagnant",    min_value=0,   value=1500, step=50)
    pts_w1       = st.number_input("Points_W1 (dim_player)", min_value=0, value=1500, step=50)
    pos_w1       = st.number_input("Position_W1",       min_value=1,   value=8,    step=1)
    level_w1     = st.selectbox("Level W1", options=[1, 2, 3, 4], index=1)

with col2:
    st.markdown("**❌ Joueur Perdant**")
    pts_loser    = st.number_input("Points Perdant",    min_value=0,   value=1200, step=50)
    nb_sets      = st.selectbox("Nombre de sets joués", options=[2, 3], index=0)
    is_3sets     = 1 if nb_sets == 3 else 0
    points_diff  = pts_winner - pts_loser

    st.metric("Différence de points calculée", f"{points_diff:+}")

with col3:
    st.markdown("**📅 Contexte du match**")
    year       = st.number_input("Année",   value=2024, min_value=2018, max_value=2030)
    month      = st.slider("Mois", 1, 12, 6)
    quarter    = int((month - 1) // 3 + 1)
    is_weekend = st.checkbox("Match en week-end ?", value=True)
    gender     = st.selectbox("Genre", ["M", "F"])
    match_type = st.selectbox("Type de match", ["Eliminatoire", "Demi-finale", "Finale"])

    gender_enc     = 0 if gender == "M" else 1
    match_type_enc = ["Eliminatoire", "Demi-finale", "Finale"].index(match_type)

# ─── Prédiction ───────────────────────────────────────────────────────────────
st.divider()

if st.button("💰 Prédire le Prize Money", type="primary", use_container_width=True):

    input_dict = {
        'Points__Winner': pts_winner,
        'Points__Loser':  pts_loser,
        'Points_W1':      pts_w1,
        'Position_W1':    pos_w1,
        'points_diff':    points_diff,
        'nb_sets':        nb_sets,
        'is_3sets':       is_3sets,
        'Year':           year,
        'Month':          month,
        'Quarter':        quarter,
        'IsWeekend':      int(is_weekend),
        'Gender':         gender_enc,
        'Match_type':     match_type_enc,
        'Level_W1':       level_w1,
    }

    # Garder seulement les features connues du modèle
    input_df = pd.DataFrame([{k: input_dict.get(k, 0) for k in features}])
    input_df = pd.DataFrame(imputer.transform(input_df), columns=features)

    # Prédictions (en log → reverser avec expm1)
    pred_rfr_log   = rfr.predict(input_df)[0]
    pred_ridge_log = ridge.predict(input_df)[0]
    pred_rfr_eur   = float(np.expm1(pred_rfr_log))
    pred_ridge_eur = float(np.expm1(pred_ridge_log))

    # ─── Affichage résultats ──────────────────────────────────────────────────
    col_r1, col_r2 = st.columns(2)

    with col_r1:
        st.success("**🌲 Random Forest Regressor** (meilleur modèle)")
        st.metric("Prize Money prédit", f"{pred_rfr_eur:,.2f} €")

    with col_r2:
        st.info("**📏 Ridge Regression**")
        st.metric("Prize Money prédit", f"{pred_ridge_eur:,.2f} €")

    # ─── Graphique comparatif ─────────────────────────────────────────────────
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=["Random Forest", "Ridge Regression"],
        y=[pred_rfr_eur, pred_ridge_eur],
        marker_color=["#2ecc71", "#3498db"],
        text=[f"{pred_rfr_eur:,.0f} €", f"{pred_ridge_eur:,.0f} €"],
        textposition="outside"
    ))
    fig.update_layout(
        title="Comparaison des prédictions de Prize Money",
        yaxis_title="Prize Money (€)",
        xaxis_title="Modèle",
        height=350,
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)

    # ─── Contexte métier ──────────────────────────────────────────────────────
    st.info(f"""
    **📌 Interprétation :**
    - Match de type **{match_type}** en **{'week-end' if is_weekend else 'semaine'}** ({'Genre ' + gender})
    - Différence de classement : **{points_diff:+} points**
    - Le Random Forest est plus précis car le prize money varie non-linéairement 
      selon le type de match (éliminatoire vs finale).
    """)

# ─── Section informations modèle ─────────────────────────────────────────────
with st.expander("ℹ️ Informations sur les modèles"):
    st.markdown("""
    | Modèle | Description | Points forts |
    |--------|-------------|--------------|
    | **Random Forest Regressor** | Ensemble d'arbres de décision | Gère la non-linéarité, robuste |
    | **Ridge Regression** | Régression linéaire régularisée (L2) | Interprétable, stable |
    
    **Variable cible :** `Prize__Winner` transformée en `log(Prize + 1)` pour normaliser la distribution.
    
    **Features utilisées :**
    - Points/classement du gagnant et du perdant
    - Type de match, genre, période de l'année
    - Nombre de sets, écart de points
    """)