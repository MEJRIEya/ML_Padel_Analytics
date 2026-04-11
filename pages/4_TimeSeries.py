import streamlit as st
import pandas as pd
import numpy as np
import pickle
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings("ignore")

st.set_page_config(page_title="📈 Séries Temporelles", page_icon="📈", layout="wide")

st.title("📈 Prévision du Nombre de Matchs par Mois")
st.markdown("Prévision du **nombre de matchs de padel** joués par mois — modèles SARIMA et Prophet.")

# ─── Chargement des modèles & données ────────────────────────────────────────
@st.cache_resource
def load_models():
    errors = []
    prophet_model = None
    sarima_fit    = None
    ts_data       = None

    try:
        with open("models/ts_prophet.pkl", "rb") as f:
            prophet_model = pickle.load(f)
    except FileNotFoundError:
        errors.append("❌ Prophet : `models/ts_prophet.pkl` introuvable")

    try:
        from statsmodels.tsa.statespace.sarimax import SARIMAXResults
        sarima_fit = SARIMAXResults.load("models/ts_sarima.pkl")
    except Exception:
        errors.append("⚠️ SARIMA : modèle non chargé (optionnel)")

    try:
        ts_data = pd.read_csv("models/ts_data.csv", parse_dates=["ds"])
    except FileNotFoundError:
        errors.append("❌ Données : `models/ts_data.csv` introuvable")

    return prophet_model, sarima_fit, ts_data, errors

prophet_model, sarima_fit, ts_data, load_errors = load_models()

if load_errors:
    for err in load_errors:
        if err.startswith("❌"):
            st.error(err)
        else:
            st.warning(err)

# ─── Paramètres de prévision ─────────────────────────────────────────────────
st.subheader("⚙️ Paramètres de prévision")

col1, col2, col3 = st.columns(3)
with col1:
    horizon = st.slider("Horizon de prévision (mois)", min_value=1, max_value=24, value=6)
with col2:
    model_choice = st.selectbox(
        "Modèle à utiliser",
        options=["Prophet", "SARIMA", "Les deux"] if sarima_fit else ["Prophet"],
        index=0
    )
with col3:
    show_interval = st.checkbox("Afficher l'intervalle de confiance", value=True)

st.divider()

# ─── Visualisation des données historiques ───────────────────────────────────
if ts_data is not None:
    st.subheader("📊 Données historiques")

    fig_hist = go.Figure()
    fig_hist.add_trace(go.Scatter(
        x=ts_data["ds"],
        y=ts_data["nb_matchs"],
        mode="lines+markers",
        name="Matchs historiques",
        line=dict(color="#3498db", width=2),
        marker=dict(size=5)
    ))
    fig_hist.update_layout(
        title="Nombre de matchs de padel par mois (historique)",
        xaxis_title="Date",
        yaxis_title="Nombre de matchs",
        height=300,
        hovermode="x unified"
    )
    st.plotly_chart(fig_hist, use_container_width=True)

    col_s1, col_s2, col_s3 = st.columns(3)
    col_s1.metric("Total matchs historiques", f"{ts_data['nb_matchs'].sum():,}")
    col_s2.metric("Mois couverts", len(ts_data))
    col_s3.metric("Moyenne mensuelle", f"{ts_data['nb_matchs'].mean():.0f}")

# ─── Prévisions ───────────────────────────────────────────────────────────────
st.subheader(f"🔮 Prévisions — {horizon} prochains mois")

run_prophet = (model_choice in ["Prophet", "Les deux"]) and prophet_model is not None
run_sarima  = (model_choice in ["SARIMA", "Les deux"])  and sarima_fit is not None

if not run_prophet and not run_sarima:
    st.warning("Aucun modèle disponible. Vérifiez que les fichiers .pkl sont bien dans `models/`.")
    st.stop()

fig_forecast = go.Figure()

# Historique
if ts_data is not None:
    fig_forecast.add_trace(go.Scatter(
        x=ts_data["ds"], y=ts_data["nb_matchs"],
        mode="lines", name="Historique",
        line=dict(color="#3498db", width=2)
    ))

# ── Prophet ──────────────────────────────────────────────────────────────────
prophet_future_df = None
if run_prophet:
    with st.spinner("⏳ Calcul Prophet en cours..."):
        try:
            last_date = ts_data["ds"].max() if ts_data is not None else pd.Timestamp.now()
            future = prophet_model.make_future_dataframe(
                periods=horizon, freq="MS", include_history=True
            )
            forecast = prophet_model.predict(future)
            future_only = forecast[forecast["ds"] > last_date].head(horizon)
            future_only = future_only.copy()
            future_only["yhat"]       = future_only["yhat"].clip(lower=0).round(0).astype(int)
            future_only["yhat_lower"] = future_only["yhat_lower"].clip(lower=0).round(0).astype(int)
            future_only["yhat_upper"] = future_only["yhat_upper"].clip(lower=0).round(0).astype(int)
            prophet_future_df = future_only[["ds", "yhat", "yhat_lower", "yhat_upper"]]

            # Intervalle de confiance
            if show_interval:
                fig_forecast.add_trace(go.Scatter(
                    x=pd.concat([future_only["ds"], future_only["ds"][::-1]]),
                    y=pd.concat([future_only["yhat_upper"], future_only["yhat_lower"][::-1]]),
                    fill="toself", fillcolor="rgba(231,76,60,0.15)",
                    line=dict(color="rgba(255,255,255,0)"),
                    name="IC Prophet 95%", showlegend=True
                ))

            fig_forecast.add_trace(go.Scatter(
                x=future_only["ds"], y=future_only["yhat"],
                mode="lines+markers", name="Prévision Prophet",
                line=dict(color="#e74c3c", width=2.5, dash="dot"),
                marker=dict(size=8, symbol="diamond")
            ))
        except Exception as e:
            st.error(f"Erreur Prophet : {e}")

# ── SARIMA ────────────────────────────────────────────────────────────────────
sarima_future_df = None
if run_sarima:
    with st.spinner("⏳ Calcul SARIMA en cours..."):
        try:
            sarima_forecast = sarima_fit.forecast(steps=horizon)
            sarima_forecast = np.maximum(sarima_forecast, 0)

            last_date = ts_data["ds"].max() if ts_data is not None else pd.Timestamp.now()
            future_dates = pd.date_range(
                start=last_date + pd.DateOffset(months=1),
                periods=horizon, freq="MS"
            )
            sarima_future_df = pd.DataFrame({
                "ds":   future_dates,
                "yhat": sarima_forecast.round(0).astype(int)
            })

            fig_forecast.add_trace(go.Scatter(
                x=sarima_future_df["ds"], y=sarima_future_df["yhat"],
                mode="lines+markers", name="Prévision SARIMA",
                line=dict(color="#f39c12", width=2.5, dash="dot"),
                marker=dict(size=8, symbol="square")
            ))
        except Exception as e:
            st.error(f"Erreur SARIMA : {e}")

fig_forecast.update_layout(
    title=f"Prévision — {horizon} prochains mois",
    xaxis_title="Date",
    yaxis_title="Nombre de matchs",
    height=420,
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)
st.plotly_chart(fig_forecast, use_container_width=True)

# ─── Tableau des prévisions ───────────────────────────────────────────────────
st.subheader("📋 Tableau des prévisions")

dfs = []
if prophet_future_df is not None:
    df_p = prophet_future_df.copy()
    df_p.columns = ["Date", "Prophet (prévu)", "IC Bas", "IC Haut"]
    df_p["Date"] = df_p["Date"].dt.strftime("%Y-%m")
    dfs.append(df_p.set_index("Date"))

if sarima_future_df is not None:
    df_s = sarima_future_df.copy()
    df_s.columns = ["Date", "SARIMA (prévu)"]
    df_s["Date"] = df_s["Date"].dt.strftime("%Y-%m")
    dfs.append(df_s.set_index("Date"))

if dfs:
    combined = pd.concat(dfs, axis=1)
    st.dataframe(combined, use_container_width=True)

    # Export CSV
    csv = combined.reset_index().to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Télécharger les prévisions (CSV)",
        data=csv,
        file_name=f"previsions_matchs_{horizon}mois.csv",
        mime="text/csv"
    )

# ─── Décomposition saisonnière (si données disponibles) ──────────────────────
if ts_data is not None and len(ts_data) >= 12:
    with st.expander("🔬 Analyse de la saisonnalité (Prophet)"):
        if run_prophet and prophet_model is not None:
            try:
                future_full = prophet_model.make_future_dataframe(periods=0, freq="MS")
                forecast_full = prophet_model.predict(future_full)

                # Tendance
                fig_trend = px.line(
                    forecast_full, x="ds", y="trend",
                    title="Tendance long terme (Prophet)",
                    labels={"ds": "Date", "trend": "Tendance"}
                )
                fig_trend.update_traces(line_color="#9b59b6")
                st.plotly_chart(fig_trend, use_container_width=True)

                # Saisonnalité annuelle
                if "yearly" in forecast_full.columns:
                    fig_seasonal = px.line(
                        forecast_full.head(12), x="ds", y="yearly",
                        title="Saisonnalité annuelle",
                        labels={"ds": "Date", "yearly": "Effet saisonnier"}
                    )
                    fig_seasonal.update_traces(line_color="#1abc9c")
                    st.plotly_chart(fig_seasonal, use_container_width=True)
            except Exception as e:
                st.warning(f"Décomposition non disponible : {e}")

# ─── Informations sur les modèles ─────────────────────────────────────────────
with st.expander("ℹ️ Informations sur les modèles"):
    st.markdown("""
    | Modèle | Caractéristiques | Meilleur pour |
    |--------|-----------------|---------------|
    | **Prophet** (Meta) | Gère automatiquement saisonnalité, jours fériés, tendances | Séries longues, saisonnalité complexe |
    | **SARIMA** | Modèle statistique autorégressif saisonnier | Séries courtes, interprétabilité statistique |
    
    **Variable cible :** Nombre de matchs de padel agrégés par mois
    
    **Source des données :** `fact_performance` jointure `dim_date` → agrégation mensuelle
    
    **Métriques d'évaluation :** RMSE, MAE, MAPE (%) sur le test set (20% des données)
    
    **Conclusion :** Prophet est recommandé car il fournit des intervalles de confiance 
    et gère mieux la saisonnalité irrégulière du calendrier WPT.
    """)