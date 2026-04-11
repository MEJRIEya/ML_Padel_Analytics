import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px
import plotly.graph_objects as go
from sklearn.decomposition import PCA

st.set_page_config(page_title="👥 Clustering — Profils Joueurs", page_icon="👥", layout="wide")

st.title("👥 Segmentation des Joueurs de Padel")
st.markdown("Identifiez le **profil de cluster** d'un joueur selon ses statistiques de classement et de performance.")

# ─── Chargement des modèles ───────────────────────────────────────────────────
@st.cache_resource
def load_models():
    try:
        kmeans   = joblib.load("models/cluster_kmeans.pkl")
        scaler   = joblib.load("models/cluster_scaler.pkl")
        imputer  = joblib.load("models/cluster_imputer.pkl")
        features = joblib.load("models/cluster_features.pkl")
        return kmeans, scaler, imputer, features
    except FileNotFoundError as e:
        st.error(f"❌ Modèle introuvable : {e}\n\nVeuillez d'abord exporter les modèles depuis le notebook `04_clustering_E.ipynb`.")
        st.stop()

kmeans, scaler, imputer, features = load_models()
n_clusters = kmeans.n_clusters

# ─── Labels descriptifs des clusters (à adapter selon vos résultats) ─────────
CLUSTER_LABELS = {
    0: ("🥇 Elite", "Top joueurs — points élevés, win rate > 70%", "#e74c3c"),
    1: ("📈 En progression", "Joueurs mid-level en montée de classement", "#3498db"),
    2: ("🌱 Débutant/Amateur", "Peu de matchs, classement bas", "#2ecc71"),
    3: ("⚖️ Confirmé stable", "Joueurs réguliers, classement moyen stable", "#f39c12"),
    4: ("🔄 Variable", "Profil irrégulier, fort écart win/loss", "#9b59b6"),
}

# ─── Formulaire de saisie ─────────────────────────────────────────────────────
st.subheader("📝 Données du joueur à classifier")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**📊 Classement WPT**")
    points   = st.number_input("Points WPT",     min_value=0,    value=1000, step=50)
    position = st.number_input("Position au classement", min_value=1, value=25, step=1)
    move     = st.number_input("Move (variation rang)", value=0, step=1,
                               help="Positif = progression, négatif = régression")
    level    = st.selectbox("Niveau (Level)", options=[1, 2, 3, 4], index=1,
                            help="1=Open, 2=P1, 3=P2, 4=Master")

with col2:
    st.markdown("**🏆 Statistiques de performance**")
    total_wins   = st.number_input("Nombre de victoires",   min_value=0, value=20, step=1)
    total_loss   = st.number_input("Nombre de défaites",    min_value=0, value=10, step=1)
    total_matchs = total_wins + total_loss
    win_rate     = total_wins / total_matchs if total_matchs > 0 else 0.0
    genre_sel    = st.selectbox("Genre", ["M", "F"])
    genre_enc    = 0 if genre_sel == "M" else 1

    st.metric("Total matchs calculé", total_matchs)
    st.metric("Win Rate calculé", f"{win_rate:.1%}")

# ─── Prédiction du cluster ────────────────────────────────────────────────────
st.divider()

if st.button("🔍 Identifier le profil du joueur", type="primary", use_container_width=True):

    input_dict = {
        'Points':       points,
        'Position':     position,
        'Move':         move,
        'total_wins':   total_wins,
        'total_loss':   total_loss,
        'total_matchs': total_matchs,
        'win_rate':     win_rate,
        'Level':        level,
        'Genre':        genre_enc,
    }

    # Aligner sur les features du modèle
    input_df = pd.DataFrame([{k: input_dict.get(k, 0) for k in features}])
    input_imputed = imputer.transform(input_df)
    input_scaled  = scaler.transform(input_imputed)

    cluster_id = int(kmeans.predict(input_scaled)[0])

    # Distance aux centres de tous les clusters
    distances = kmeans.transform(input_scaled)[0]
    confidence = 1 - (distances[cluster_id] / distances.sum())

    # ─── Résultat principal ───────────────────────────────────────────────────
    label, desc, color = CLUSTER_LABELS.get(cluster_id, (f"Cluster {cluster_id}", "Profil identifié", "#95a5a6"))

    st.markdown(f"""
    <div style="background-color:{color}22; border-left: 5px solid {color}; 
                padding: 20px; border-radius: 8px; margin-bottom: 20px;">
        <h2 style="color:{color}; margin:0;">{label}</h2>
        <p style="font-size:16px; margin:8px 0 0 0;">{desc}</p>
        <p style="color:gray; margin:4px 0 0 0;">Cluster #{cluster_id} | Confiance : {confidence:.1%}</p>
    </div>
    """, unsafe_allow_html=True)

    # ─── Distances à chaque cluster ──────────────────────────────────────────
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        dist_labels = [CLUSTER_LABELS.get(i, (f"Cluster {i}", "", "#gray"))[0] for i in range(n_clusters)]
        colors_bar  = [CLUSTER_LABELS.get(i, ("", "", "#95a5a6"))[2] for i in range(n_clusters)]
        colors_bar[cluster_id] = color

        fig_dist = go.Figure(go.Bar(
            x=dist_labels,
            y=distances,
            marker_color=colors_bar,
            text=[f"{d:.2f}" for d in distances],
            textposition="outside"
        ))
        fig_dist.update_layout(
            title="Distance aux centres des clusters<br><sup>Plus c'est petit = plus proche du cluster</sup>",
            yaxis_title="Distance (espace normalisé)",
            height=350,
            showlegend=False
        )
        st.plotly_chart(fig_dist, use_container_width=True)

    with col_g2:
        # Radar chart du profil joueur vs moyenne cluster
        radar_features = ['Points', 'Position', 'total_wins', 'win_rate']
        radar_features = [f for f in radar_features if f in features]

        # Normaliser entre 0 et 1 pour le radar
        vals = [input_dict.get(f, 0) for f in radar_features]
        # Valeurs de référence approximatives pour normalisation
        refs = {'Points': 3000, 'Position': 100, 'total_wins': 100, 'win_rate': 1.0}
        vals_norm = [min(v / refs.get(f, max(v, 1)), 1.0) for v, f in zip(vals, radar_features)]

        fig_radar = go.Figure(go.Scatterpolar(
            r=vals_norm + [vals_norm[0]],
            theta=radar_features + [radar_features[0]],
            fill='toself',
            line_color=color,
            fillcolor=color + "44",
            name="Joueur"
        ))
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
            title="Profil du joueur (normalisé)",
            height=350,
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    # ─── Tableau de tous les profils ─────────────────────────────────────────
    st.subheader("📋 Description de tous les profils")
    profiles_data = []
    for cid in range(n_clusters):
        lbl, dsc, clr = CLUSTER_LABELS.get(cid, (f"Cluster {cid}", "-", "#gray"))
        profiles_data.append({
            "Cluster": f"#{cid}",
            "Profil": lbl,
            "Description": dsc,
            "Sélectionné": "✅" if cid == cluster_id else ""
        })
    st.dataframe(pd.DataFrame(profiles_data), use_container_width=True, hide_index=True)

# ─── Infos sur le modèle ─────────────────────────────────────────────────────
with st.expander("ℹ️ Informations sur le modèle de clustering"):
    st.markdown(f"""
    **Algorithme :** K-Means avec K={n_clusters} clusters (optimal selon méthode du coude + Silhouette Score)
    
    **Features utilisées :** {', '.join(features)}
    
    **Prétraitement :**
    - Imputation des valeurs manquantes (médiane)
    - Normalisation StandardScaler
    
    **Comparaison avec DBSCAN :**
    K-Means a été retenu car DBSCAN génère trop de points de bruit sur ce dataset de joueurs de padel.
    
    **⚠️ Note :** Les labels des clusters ("Elite", "En progression"...) sont basés sur l'interprétation 
    des profils moyens de chaque groupe. Adaptez-les selon vos résultats réels des notebooks.
    """)