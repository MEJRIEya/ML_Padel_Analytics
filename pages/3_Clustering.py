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
    page_title="Clustering · Padel ML",
    page_icon="👥", layout="wide",
    initial_sidebar_state="expanded"
)
apply_global_style()
render_sidebar(active="clustering")

page_header(
    module="clustering",
    title="Player Segmentation",
    subtitle="Identifies a player's performance profile using WPT ranking stats and match history.",
    tags=["K-Means", "DBSCAN", "Silhouette Score", "PCA 2D"]
)

# ─── Load models ─────────────────────────────────────────────────────────────
@st.cache_resource
def load_models():
    try:
        kmeans   = joblib.load("models/cluster_kmeans.pkl")
        scaler   = joblib.load("models/cluster_scaler.pkl")
        imputer  = joblib.load("models/cluster_imputer.pkl")
        features = joblib.load("models/cluster_features.pkl")
        return kmeans, scaler, imputer, features
    except FileNotFoundError as e:
        st.error(f"Model not found: {e} — run notebook `04_clustering_E.ipynb` first.")
        st.stop()

kmeans, scaler, imputer, features = load_models()
n_clusters = kmeans.n_clusters

# ─── Cluster label definitions (adapt after running your notebook) ─────────
CLUSTER_LABELS = {
    0: ("Elite",        "Top-ranked, high win rate (>70%), many matches",  "#1d9e75"),
    1: ("Rising",       "Mid-level, upward trajectory in ranking",         "#378add"),
    2: ("Amateur",      "Low points, few matches, early-stage player",     "#ef9f27"),
    3: ("Established",  "Stable mid-ranking, consistent win/loss ratio",   "#d85a30"),
    4: ("Inconsistent", "Irregular profile, high variance win/loss",       "#9b59b6"),
}

# ─── Input form ───────────────────────────────────────────────────────────────
section_label("Player statistics")

col1, col2 = st.columns(2)

with col1:
    st.markdown('<div style="background:#0d0d1a;border:1px solid #1e1e2e;border-top:2px solid #ef9f27;border-radius:12px;padding:1rem 1rem .6rem;margin-bottom:.4rem;"><b style="font-family:Syne,sans-serif;font-size:.75rem;color:#ef9f27;text-transform:uppercase;letter-spacing:1.5px;">WPT Ranking</b>', unsafe_allow_html=True)
    points   = st.number_input("WPT Points",     min_value=0,  value=1000, step=50)
    position = st.number_input("Ranking position", min_value=1, value=25,  step=1)
    move     = st.number_input("Move (rank change)", value=0, step=1,
                               help="Positive = climbed, negative = dropped")
    level    = st.selectbox("Level", [1, 2, 3, 4], index=1,
                            help="1=Open  2=P1  3=P2  4=Master")
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div style="background:#0d0d1a;border:1px solid #1e1e2e;border-top:2px solid #55556a;border-radius:12px;padding:1rem 1rem .6rem;margin-bottom:.4rem;"><b style="font-family:Syne,sans-serif;font-size:.75rem;color:#55556a;text-transform:uppercase;letter-spacing:1.5px;">Performance stats</b>', unsafe_allow_html=True)
    total_wins = st.number_input("Wins",   min_value=0, value=20, step=1)
    total_loss = st.number_input("Losses", min_value=0, value=10, step=1)
    total_matchs = total_wins + total_loss
    win_rate     = total_wins / total_matchs if total_matchs > 0 else 0.0
    genre_sel    = st.selectbox("Gender", ["M", "F"])
    genre_enc    = 0 if genre_sel == "M" else 1
    st.markdown('</div>', unsafe_allow_html=True)

metric_row([
    {"label": "Total matches",  "value": str(total_matchs)},
    {"label": "Win rate",       "value": f"{win_rate:.1%}"},
    {"label": "Ranking",        "value": f"#{position}", "sub": f"Move {move:+}"},
    {"label": "Points",         "value": f"{points:,}"},
])

# ─── Predict ─────────────────────────────────────────────────────────────────
st.markdown('<hr style="border:none;border-top:1px solid #1a1a2a;margin:1.5rem 0;">', unsafe_allow_html=True)
predict = st.button("Identify player profile", type="primary", use_container_width=True)

if predict:
    input_dict = {
        'Points': points, 'Position': position, 'Move': move,
        'total_wins': total_wins, 'total_loss': total_loss,
        'total_matchs': total_matchs, 'win_rate': win_rate,
        'Level': level, 'Genre': genre_enc,
    }
    inp          = pd.DataFrame([{k: input_dict.get(k, 0) for k in features}])
    inp_imp      = imputer.transform(inp)
    inp_scaled   = scaler.transform(inp_imp)
    cluster_id   = int(kmeans.predict(inp_scaled)[0])
    distances    = kmeans.transform(inp_scaled)[0]
    confidence   = 1 - (distances[cluster_id] / distances.sum())

    lbl, desc, color = CLUSTER_LABELS.get(cluster_id, (f"Cluster {cluster_id}", "", "#888780"))

    # ── Main result ───────────────────────────────────────────────────────────
    section_label("Profile identified")
    result_card(f"""
        <div style="display:flex;align-items:center;gap:1rem;flex-wrap:wrap;">
            <div style="font-family:'Syne',sans-serif;font-size:1.6rem;font-weight:800;color:{color};">
                {lbl}
            </div>
            <span class="tag" style="background:{color}22;color:{color};font-size:12px;padding:5px 14px;">
                Cluster #{cluster_id}
            </span>
            <span class="tag tag-gray">{confidence:.1%} confidence</span>
        </div>
        <div style="margin-top:0.5rem;font-size:13px;color:#55556a;">{desc}</div>
    """, variant="warning")

    # ── Charts ────────────────────────────────────────────────────────────────
    section_label("Cluster analysis")
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        # Distance bar chart
        labels = [CLUSTER_LABELS.get(i, (f"Cluster {i}", "", "#888"))[0] for i in range(n_clusters)]
        bar_colors = [
            color if i == cluster_id else "#1e1e2e"
            for i in range(n_clusters)
        ]
        fig_d = go.Figure(go.Bar(
            x=labels, y=distances,
            marker_color=bar_colors,
            text=[f"{d:.2f}" for d in distances],
            textposition="outside",
            textfont=dict(color="#8888a0", size=11),
        ))
        ld = dict(**PLOTLY_LAYOUT)
        ld.update(
            title="Distance to cluster centres",
            yaxis=dict(**PLOTLY_LAYOUT["yaxis"], title="Distance (norm.)"),
            height=300, showlegend=False
        )
        fig_d.update_layout(**ld)
        st.plotly_chart(fig_d, use_container_width=True)

    with col_g2:
        # Radar chart
        radar_f = [f for f in ['Points', 'Position', 'total_wins', 'win_rate'] if f in features]
        refs    = {'Points': 3000, 'Position': 100, 'total_wins': 100, 'win_rate': 1.0}
        vals    = [input_dict.get(f, 0) for f in radar_f]
        v_norm  = [min(v / refs.get(f, max(abs(v), 1)), 1.0) for v, f in zip(vals, radar_f)]

        # Convert hex color to rgba for Plotly compatibility
        def hex_to_rgba(hex_color, alpha=0.2):
            h = hex_color.lstrip('#')
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            return f"rgba({r},{g},{b},{alpha})"

        fig_r = go.Figure(go.Scatterpolar(
            r=v_norm + [v_norm[0]],
            theta=radar_f + [radar_f[0]],
            fill='toself',
            line_color=color,
            fillcolor=hex_to_rgba(color, 0.2),
            name="Player",
        ))
        fig_r.update_layout(
            polar=dict(
                bgcolor="#0f0f1a",
                radialaxis=dict(visible=True, range=[0, 1], gridcolor="#1e1e2e", tickfont=dict(color="#55556a")),
                angularaxis=dict(gridcolor="#1e1e2e", tickfont=dict(color="#8888a0")),
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="DM Sans", color="#8888a0"),
            title=dict(text="Player profile (normalised)", font=dict(family="Syne", color="#e2e2e8", size=14)),
            height=300,
            showlegend=False,
        )
        st.plotly_chart(fig_r, use_container_width=True)

    # ── All profiles table ────────────────────────────────────────────────────
    section_label("All cluster profiles")
    rows = []
    for cid in range(n_clusters):
        l, d, c = CLUSTER_LABELS.get(cid, (f"Cluster {cid}", "-", "#888"))
        rows.append({
            "Cluster": f"#{cid}",
            "Profile": l,
            "Description": d,
            "Selected": "✓" if cid == cluster_id else "",
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

with st.expander("Model details"):
    info_box(f"""
    <strong>K-Means</strong> — K={n_clusters} (optimal via Elbow + Silhouette + Davies-Bouldin).<br>
    <strong>DBSCAN</strong> — tested but K-Means retained (fewer noise points on this dataset).<br>
    <strong>Preprocessing:</strong> Median imputation → StandardScaler → PCA 2D for visualisation.<br>
    <strong>Features:</strong> <code>Points</code>, <code>Position</code>, <code>Move</code>,
    <code>total_wins</code>, <code>total_loss</code>, <code>total_matchs</code>,
    <code>win_rate</code>, <code>Level</code>, <code>Genre</code>
    """)

page_footer()