import streamlit as st
import pandas as pd
import numpy as np
import pickle
import plotly.graph_objects as go
import warnings
warnings.filterwarnings("ignore")

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.style import (
    apply_global_style, render_sidebar, page_header,
    section_label, metric_row, result_card, info_box,
    page_footer, PLOTLY_LAYOUT
)

st.set_page_config(
    page_title="Time Series · Padel ML",
    page_icon="📈", layout="wide",
    initial_sidebar_state="expanded"
)
apply_global_style()
render_sidebar(active="timeseries")

page_header(
    module="timeseries",
    title="Monthly Match Forecast",
    subtitle="Forecasts the number of padel matches played per month using Prophet and SARIMA models.",
    tags=["Prophet (Meta)", "SARIMA", "MAPE", "95% confidence interval"]
)

# ─── Load models ─────────────────────────────────────────────────────────────
@st.cache_resource
def load_models():
    errors, prophet_model, sarima_fit, ts_data = [], None, None, None
    try:
        with open("models/ts_prophet.pkl", "rb") as f:
            prophet_model = pickle.load(f)
    except FileNotFoundError:
        errors.append(("error", "Prophet model not found — <code>models/ts_prophet.pkl</code> missing."))
    try:
        from statsmodels.tsa.statespace.sarimax import SARIMAXResults
        sarima_fit = SARIMAXResults.load("models/ts_sarima.pkl")
    except Exception:
        errors.append(("warning", "SARIMA model not loaded (optional)."))
    try:
        ts_data = pd.read_csv("models/ts_data.csv", parse_dates=["ds"])
    except FileNotFoundError:
        errors.append(("error", "Historical data not found — <code>models/ts_data.csv</code> missing."))
    return prophet_model, sarima_fit, ts_data, errors

prophet_model, sarima_fit, ts_data, load_errors = load_models()
for lvl, msg in load_errors:
    (st.error if lvl == "error" else st.warning)(msg)

# ─── Settings ─────────────────────────────────────────────────────────────────
section_label("Forecast settings")
col_s1, col_s2, col_s3 = st.columns(3)
with col_s1:
    horizon = st.slider("Forecast horizon (months)", 1, 24, 6)
with col_s2:
    opts = ["Prophet", "SARIMA", "Both"] if sarima_fit else ["Prophet"]
    model_choice = st.selectbox("Model", opts)
with col_s3:
    show_ci = st.checkbox("Show confidence interval", value=True)

# ─── Historical overview ──────────────────────────────────────────────────────
if ts_data is not None:
    section_label("Historical data")
    metric_row([
        {"label": "Total matches",    "value": f"{ts_data['nb_matchs'].sum():,}"},
        {"label": "Months covered",   "value": str(len(ts_data))},
        {"label": "Monthly average",  "value": f"{ts_data['nb_matchs'].mean():.0f}"},
        {"label": "Peak month",       "value": f"{ts_data['nb_matchs'].max():,}"},
    ])

    fig_h = go.Figure()
    fig_h.add_trace(go.Scatter(
        x=ts_data["ds"], y=ts_data["nb_matchs"],
        mode="lines+markers", name="Historical",
        line=dict(color="#d85a30", width=2),
        marker=dict(size=4, color="#d85a30"),
        fill="tozeroy", fillcolor="rgba(216,90,48,0.06)",
    ))
    lh = dict(**PLOTLY_LAYOUT)
    lh.update(
        title="Monthly match volume — historical",
        yaxis=dict(**PLOTLY_LAYOUT["yaxis"], title="Matches"),
        height=280, showlegend=False, hovermode="x unified"
    )
    fig_h.update_layout(**lh)
    st.plotly_chart(fig_h, use_container_width=True)

# ─── Forecast ─────────────────────────────────────────────────────────────────
st.markdown('<hr style="border:none;border-top:1px solid #1a1a2a;margin:1.5rem 0;">', unsafe_allow_html=True)
run = st.button("Run forecast", type="primary", use_container_width=True)

if run:
    run_prophet = model_choice in ["Prophet", "Both"] and prophet_model is not None
    run_sarima  = model_choice in ["SARIMA", "Both"]  and sarima_fit  is not None

    if not run_prophet and not run_sarima:
        st.warning("No model available — check that .pkl files are in `models/`.")
        st.stop()

    fig_f = go.Figure()
    last_date = ts_data["ds"].max() if ts_data is not None else pd.Timestamp.now()

    # Historical
    if ts_data is not None:
        fig_f.add_trace(go.Scatter(
            x=ts_data["ds"], y=ts_data["nb_matchs"],
            mode="lines", name="Historical",
            line=dict(color="#8888a0", width=1.5),
        ))

    prophet_df, sarima_df = None, None

    # ── Prophet ──────────────────────────────────────────────────────────────
    if run_prophet:
        with st.spinner("Computing Prophet forecast..."):
            try:
                future   = prophet_model.make_future_dataframe(periods=horizon, freq="MS", include_history=True)
                forecast = prophet_model.predict(future)
                fut      = forecast[forecast["ds"] > last_date].head(horizon).copy()
                for col in ["yhat", "yhat_lower", "yhat_upper"]:
                    fut[col] = fut[col].clip(lower=0).round(0).astype(int)
                prophet_df = fut[["ds", "yhat", "yhat_lower", "yhat_upper"]]

                if show_ci:
                    fig_f.add_trace(go.Scatter(
                        x=pd.concat([fut["ds"], fut["ds"][::-1]]),
                        y=pd.concat([fut["yhat_upper"], fut["yhat_lower"][::-1]]),
                        fill="toself", fillcolor="rgba(216,90,48,0.1)",
                        line=dict(color="rgba(0,0,0,0)"),
                        name="Prophet 95% CI", showlegend=True,
                    ))
                fig_f.add_trace(go.Scatter(
                    x=fut["ds"], y=fut["yhat"],
                    mode="lines+markers", name="Prophet forecast",
                    line=dict(color="#d85a30", width=2.5, dash="dot"),
                    marker=dict(size=8, symbol="diamond", color="#d85a30"),
                ))
            except Exception as e:
                st.error(f"Prophet error: {e}")

    # ── SARIMA ────────────────────────────────────────────────────────────────
    if run_sarima:
        with st.spinner("Computing SARIMA forecast..."):
            try:
                fc_vals = np.maximum(sarima_fit.forecast(steps=horizon), 0)
                dates   = pd.date_range(start=last_date + pd.DateOffset(months=1), periods=horizon, freq="MS")
                sarima_df = pd.DataFrame({"ds": dates, "yhat": fc_vals.round(0).astype(int)})
                fig_f.add_trace(go.Scatter(
                    x=sarima_df["ds"], y=sarima_df["yhat"],
                    mode="lines+markers", name="SARIMA forecast",
                    line=dict(color="#ef9f27", width=2.5, dash="dot"),
                    marker=dict(size=8, symbol="square", color="#ef9f27"),
                ))
            except Exception as e:
                st.error(f"SARIMA error: {e}")

    lf = dict(**PLOTLY_LAYOUT)
    lf.update(
        title=f"Forecast — next {horizon} months",
        yaxis=dict(**PLOTLY_LAYOUT["yaxis"], title="Matches"),
        height=400, hovermode="x unified",
        legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=1.08, x=0),
    )
    fig_f.update_layout(**lf)

    section_label("Forecast chart")
    st.plotly_chart(fig_f, use_container_width=True)

    # ── Forecast table ────────────────────────────────────────────────────────
    section_label("Forecast table")
    dfs = []
    if prophet_df is not None:
        dp = prophet_df.copy()
        dp.columns = ["Date", "Prophet", "IC Low", "IC High"]
        dp["Date"] = dp["Date"].dt.strftime("%Y-%m")
        dfs.append(dp.set_index("Date"))
    if sarima_df is not None:
        ds_ = sarima_df.copy()
        ds_.columns = ["Date", "SARIMA"]
        ds_["Date"] = ds_["Date"].dt.strftime("%Y-%m")
        dfs.append(ds_.set_index("Date"))

    if dfs:
        combined = pd.concat(dfs, axis=1)
        st.dataframe(combined, use_container_width=True)

        csv = combined.reset_index().to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇ Download CSV",
            data=csv,
            file_name=f"forecast_{horizon}months.csv",
            mime="text/csv",
        )

    # ── Result summary ────────────────────────────────────────────────────────
    if prophet_df is not None:
        avg_p = prophet_df["yhat"].mean()
        result_card(f"""
            <div style="font-family:'Syne',sans-serif;font-size:1.4rem;font-weight:800;color:#d85a30;">
                ~{avg_p:.0f} matches / month
            </div>
            <div style="margin-top:0.4rem;font-size:13px;color:#55556a;">
                Prophet average over next {horizon} months · 95% confidence interval included
            </div>
        """, variant="warning")

# ─── Seasonality decomposition ────────────────────────────────────────────────
if ts_data is not None and len(ts_data) >= 12 and prophet_model is not None:
    with st.expander("Seasonality decomposition (Prophet)"):
        try:
            fc_full  = prophet_model.predict(
                prophet_model.make_future_dataframe(periods=0, freq="MS")
            )
            fig_tr = go.Figure(go.Scatter(
                x=fc_full["ds"], y=fc_full["trend"],
                mode="lines", line=dict(color="#9b59b6", width=2),
            ))
            lt = dict(**PLOTLY_LAYOUT)
            lt.update(title="Long-term trend (Prophet)", height=250, showlegend=False)
            fig_tr.update_layout(**lt)
            st.plotly_chart(fig_tr, use_container_width=True)
        except Exception as e:
            st.warning(f"Decomposition unavailable: {e}")

with st.expander("Model details"):
    info_box("""
    <strong>Prophet (Meta)</strong> — Handles seasonality, holidays, trend changes automatically.
    Best for long series with irregular seasonal patterns.<br>
    <strong>SARIMA(1,1,1)(1,0,1,S)</strong> — Seasonal autoregressive model.
    Best for short, well-structured series; more statistically interpretable.<br><br>
    <strong>Tests applied:</strong> ADF + KPSS stationarity · ACF/PACF · Seasonal decomposition<br>
    <strong>Evaluation:</strong> RMSE · MAE · MAPE% on last 20% of time series (test set)<br>
    <strong>Conclusion:</strong> Prophet is recommended — it provides confidence intervals
    and handles irregular WPT calendar seasonality better than SARIMA.
    """)

page_footer()