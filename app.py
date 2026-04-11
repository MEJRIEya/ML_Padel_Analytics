import streamlit as st

st.set_page_config(
    page_title="🎾 Padel Analytics ML",
    page_icon="🎾",
    layout="wide"
)

st.title("🎾 Padel Analytics — Machine Learning Dashboard")
st.markdown("""
Bienvenue sur l'application de Machine Learning du projet Padel Analytics.

| Module | Description |
|--------|-------------|
| 🏆 Classification | Prédire le gagnant d'un match |
| 💰 Régression | Prédire le Prize Money |
| 👥 Clustering | Segmentation des joueurs |
| 📈 Séries Temporelles | Prévision du nombre de matchs |
""")