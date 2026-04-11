# 🎾 Padel Analytics — Machine Learning Project

> End-to-end Machine Learning pipeline applied to professional Padel (WPT) match data — featuring classification, regression, clustering, and time-series forecasting, deployed via a Streamlit dashboard and integrated into Power BI.

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Project Structure](#-project-structure)
- [Notebooks](#-notebooks)
- [Streamlit App](#-streamlit-app)
- [Power BI Integration](#-power-bi-integration)
- [Installation](#-installation)
- [Usage](#-usage)
- [Tech Stack](#-tech-stack)
- [Results Summary](#-results-summary)

---

## 🌍 Overview

This project applies machine learning to the **`dw_padel_analytics`** data warehouse (MySQL / phpMyAdmin) built around professional Padel WPT match data.

The project covers the full ML lifecycle:

1. **Data Preparation** — Feature engineering from a star-schema DW
2. **Classification** — Predicting the match winner (no data leakage)
3. **Regression** — Predicting the winner's prize money
4. **Clustering** — Segmenting players into performance profiles
5. **Time Series** — Forecasting monthly match volume

Results are deployed as an interactive **Streamlit web app** and integrated into **Power BI** for business dashboarding.

---

## 📁 Project Structure

```
padel_analytics_app/
│
├── app.py                        # Streamlit entry point (home page)
├── requirements.txt
│
├── pages/
│   ├── 1_Classification.py       # Match winner prediction
│   ├── 2_Regression.py           # Prize money prediction
│   ├── 3_Clustering.py           # Player segmentation
│   └── 4_TimeSeries.py           # Monthly match forecasting
│
├── models/                       # Trained & serialized models (.pkl)
│   ├── clf_random_forest.pkl
│   ├── clf_logistic_regression.pkl
│   ├── clf_imputer.pkl
│   ├── clf_features.pkl
│   ├── reg_random_forest.pkl
│   ├── reg_ridge.pkl
│   ├── reg_imputer.pkl
│   ├── reg_features.pkl
│   ├── cluster_kmeans.pkl
│   ├── cluster_scaler.pkl
│   ├── cluster_imputer.pkl
│   ├── cluster_features.pkl
│   ├── ts_prophet.pkl
│   ├── ts_sarima.pkl
│   └── ts_data.csv
│
└── notebooks/
    ├── 01_data_preparation.ipynb
    ├── 02_classification_BC_.ipynb
    ├── 03_regression_D.ipynb
    ├── 04_clustering_E.ipynb
    └── 05_timeseries_F.ipynb
```

---

## 📓 Notebooks

### `01_data_preparation.ipynb` — Data Preparation & Feature Engineering
- Connection to MySQL (`dw_padel_analytics` via SQLAlchemy)
- Loading star-schema tables: `fact_performance`, `dim_player_ofc`, `dim_date`, `dim_gender`, `dim_type_match`
- Feature engineering: ranking stats, win/loss ratios, date features
- Dataset export for downstream ML tasks

### `02_classification_BC_.ipynb` — Match Winner Classification
| | |
|---|---|
| **Target** | `target` — Team A wins (1) or loses (0) |
| **Key fix** | Random 50/50 A/B assignment to eliminate positional bias & data leakage |
| **Models** | Logistic Regression (GridSearchCV) · Random Forest (RandomizedSearchCV) |
| **CV** | Stratified 5-Fold |
| **Metric** | ROC-AUC |

**Features:** `Pts_A/B`, `Pos_A/B`, `Move_A/B`, `Level_A/B`, `rank_diff`, `pts_diff`, `Year`, `Month`, `Quarter`, `IsWeekend`, `Gender`, `Match_type`

### `03_regression_D.ipynb` — Prize Money Regression
| | |
|---|---|
| **Target** | `Prize__Winner` (€) → log-transformed (`log1p`) |
| **Models** | Ridge Regression (GridSearchCV) · Random Forest Regressor (RandomizedSearchCV) |
| **CV** | KFold 5-Fold |
| **Metric** | R² |

**Key insight:** Random Forest outperforms Ridge because prize money varies non-linearly by match phase (group stage vs final).

### `04_clustering_E.ipynb` — Player Segmentation
| | |
|---|---|
| **Task** | Unsupervised clustering of WPT players |
| **Models** | K-Means · DBSCAN |
| **Optimal K** | Elbow method + Silhouette Score + Davies-Bouldin Index |
| **Preprocessing** | Median imputation + StandardScaler + PCA (2D visualization) |

**Features:** `Points`, `Position`, `Move`, `total_wins`, `total_loss`, `total_matchs`, `win_rate`, `Level`, `Genre`

### `05_timeseries_F.ipynb` — Monthly Match Forecasting
| | |
|---|---|
| **Task** | Forecast monthly padel match volume |
| **Models** | SARIMA(1,1,1)(1,0,1,S) · Prophet (Meta) |
| **Tests** | ADF + KPSS stationarity · ACF/PACF · Seasonal decomposition |
| **Metric** | RMSE · MAE · MAPE% |
| **Horizon** | 6-month forward forecast with 95% confidence intervals |

---

## 🚀 Streamlit App

The app exposes all 4 ML modules through an interactive multi-page interface.

### Pages

| Page | Description |
|------|-------------|
| 🏆 Classification | Input match features → predict winning team + probability |
| 💰 Regression | Input match context → predict prize money in € |
| 👥 Clustering | Input player stats → identify performance profile cluster |
| 📈 Time Series | Choose forecast horizon → visualize SARIMA & Prophet predictions |

### Run locally

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/padel-analytics-ml.git
cd padel-analytics-ml

# 2. Install dependencies
pip install -r requirements.txt

# 3. Export models from notebooks (run all cells in each notebook first)

# 4. Launch the app
streamlit run app.py
```

App will be available at **http://localhost:8501**

### Deploy on Streamlit Cloud

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repo → select `app.py` → click **Deploy**

> ⚠️ **Database note:** The app requires a running MySQL instance. For cloud deployment, migrate `dw_padel_analytics` to a cloud MySQL provider (e.g. [Railway](https://railway.app), [PlanetScale](https://planetscale.com)) or use pre-exported CSVs.

---

## 📊 Power BI Integration

Two integration strategies are supported:

### Option A — Static CSV Export (recommended for quick setup)
Export predictions from notebooks as CSV and import directly into Power BI:

```python
# Add to end of any notebook after training
results_df.to_csv("ml_predictions_classification.csv", index=False)
```

Then in Power BI: **Home → Get Data → CSV**

### Option B — REST API (FastAPI)
Run `api.py` alongside your Streamlit app to expose a live prediction endpoint:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

In Power BI Power Query → **New Source → Python Script:**

```python
import requests, pandas as pd
resp = requests.post("http://localhost:8000/predict/winner", json={...})
df = pd.DataFrame([resp.json()])
```

---

## ⚙️ Installation

### Prerequisites
- Python 3.9+
- XAMPP (MySQL running on `localhost:3306`)
- Database: `dw_padel_analytics` loaded in phpMyAdmin

### Install dependencies

```bash
pip install -r requirements.txt
```

### `requirements.txt`

```
streamlit>=1.35
pandas
numpy
scikit-learn
joblib
sqlalchemy
mysql-connector-python
prophet
statsmodels
pmdarima
matplotlib
seaborn
plotly
fastapi
uvicorn
```

---

## 🧪 Usage

### Step 1 — Train & export models
Open and run all cells in each notebook **in order**:
```
01 → 02 → 03 → 04 → 05
```
Each notebook saves its trained models to the `models/` directory.

### Step 2 — Launch Streamlit
```bash
streamlit run app.py
```

### Step 3 — Make predictions
Navigate between pages using the left sidebar. Each page provides an input form and returns model predictions with visualizations.

---

## 🛠️ Tech Stack

| Category | Tools |
|----------|-------|
| **Data** | MySQL · phpMyAdmin · SQLAlchemy · Pandas |
| **ML** | Scikit-learn · Prophet · Statsmodels |
| **Visualization** | Plotly · Matplotlib · Seaborn |
| **App** | Streamlit |
| **API** | FastAPI · Uvicorn |
| **BI** | Power BI Desktop |
| **Serialization** | Joblib · Pickle |

---

## 📈 Results Summary

| Module | Best Model | Key Metric |
|--------|-----------|------------|
| 🏆 Classification | Random Forest | ROC-AUC < 1.0 ✅ (no leakage) |
| 💰 Regression | Random Forest Regressor | R² on test set |
| 👥 Clustering | K-Means | Silhouette Score |
| 📈 Time Series | Prophet | MAPE% on test set |

> All classification results below 1.0 AUC confirm the **absence of data leakage** — a deliberate design choice fixed in v2 of the classification notebook.

---

## 👤 Author

**[Your Name]**
- GitHub: [@YOUR_USERNAME](https://github.com/YOUR_USERNAME)
- LinkedIn: [your-linkedin](https://linkedin.com/in/your-linkedin)

---

## 📄 License

This project is for academic and portfolio purposes.

---

*Built with ❤️ using Python, Scikit-learn, Prophet, and Streamlit*