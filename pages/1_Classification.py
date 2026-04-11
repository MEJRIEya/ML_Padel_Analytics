import streamlit as st
import pandas as pd
import numpy as np
import joblib

st.title("🏆 Prédiction du Gagnant")

# Charger les modèles
@st.cache_resource
def load_models():
    rf  = joblib.load("models/clf_random_forest.pkl")
    lr  = joblib.load("models/clf_logistic_regression.pkl")
    imp = joblib.load("models/clf_imputer.pkl")
    features = joblib.load("models/clf_features.pkl")
    return rf, lr, imp, features

rf, lr, imp, features = load_models()

st.subheader("Entrer les données du match")
col1, col2 = st.columns(2)

with col1:
    st.markdown("**🔵 Équipe A**")
    pts_a  = st.number_input("Points A",  value=1000)
    pos_a  = st.number_input("Position A", value=10)
    move_a = st.number_input("Move A",     value=2)
    level_a= st.selectbox("Level A", [1, 2, 3, 4])

with col2:
    st.markdown("**🔴 Équipe B**")
    pts_b  = st.number_input("Points B",  value=900)
    pos_b  = st.number_input("Position B", value=15)
    move_b = st.number_input("Move B",     value=-1)
    level_b= st.selectbox("Level B", [1, 2, 3, 4])

year    = st.number_input("Année", value=2024)
month   = st.slider("Mois", 1, 12, 6)
quarter = (month - 1) // 3 + 1
is_weekend = st.checkbox("Week-end ?")
gender  = st.selectbox("Genre", ["M", "F"])
match_type = st.selectbox("Type de match", ["Eliminatoire", "Demi-finale", "Finale"])

if st.button("🎯 Prédire le gagnant", type="primary"):
    input_data = {
        'Pts_A': pts_a, 'Pos_A': pos_a, 'Move_A': move_a, 'Level_A': level_a,
        'Pts_B': pts_b, 'Pos_B': pos_b, 'Move_B': move_b, 'Level_B': level_b,
        'rank_diff': pos_a - pos_b, 'pts_diff': pts_a - pts_b,
        'Year': year, 'Month': month, 'Quarter': quarter,
        'IsWeekend': int(is_weekend),
        'Gender': 0 if gender == "M" else 1,
        'Match_type': ["Eliminatoire","Demi-finale","Finale"].index(match_type)
    }
    X_input = pd.DataFrame([input_data])[features]
    X_input = pd.DataFrame(imp.transform(X_input), columns=features)

    pred_rf = rf.predict(X_input)[0]
    prob_rf = rf.predict_proba(X_input)[0]

    st.success(f"**{'🔵 Équipe A gagne' if pred_rf == 1 else '🔴 Équipe B gagne'}**")
    st.metric("Probabilité Équipe A", f"{prob_rf[1]*100:.1f}%")
    st.metric("Probabilité Équipe B", f"{prob_rf[0]*100:.1f}%")