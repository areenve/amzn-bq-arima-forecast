# AMZN Daily Return Forecast (ARIMA) — Local + BigQuery

![Forecast](reports/forecast.png)


Small portfolio project that demonstrates an end-to-end time-series workflow:

1) Download AMZN daily prices (Yahoo Finance via `yfinance`)
2) Compute daily returns (local or BigQuery SQL)
3) Train a baseline ARIMA model on **daily log returns**
4) Forecast the next 7 trading days
5) Generate a report (metrics + plot)

This project is intentionally a **baseline**: equity returns are noisy, so strong predictability is not expected. The goal is to show a clean, reproducible pipeline and honest evaluation vs a naive baseline.

---

## Repo structure

- `src/00_download_prices.py` — download prices and save CSV
- `src/01_load_to_bigquery.py` — upload prices to BigQuery
- `src/01b_build_returns_bigquery.py` — build returns in BigQuery (window functions)
- `src/02_train_arima.py` — fit ARIMA + evaluate vs baseline
- `src/03_make_report.py` — create `reports/report.md` + `reports/forecast.png`

---

## Quickstart (local mode — recommended)
```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/00_download_prices.py
python src/02_train_arima.py
python src/03_make_report.py
```
## Outputs
- `reports/metrics.json`
- `reports/forecast.png`
- `reports/report.md`

## BigQuery mode (cloud demo)
### Prereqs

`gcloud` installed

Logged in:

  `gcloud auth login`

  `gcloud auth application-default login`

A GCP project with BigQuery enabled

### Run

```
python src/01_load_to_bigquery.py
python src/01b_build_returns_bigquery.py
python src/02_train_arima.py
python src/03_make_report.py
```

## Data retention note (BigQuery)

Some GCP projects enforce automatic partition expiration (e.g., ~60 days).
In that case, BigQuery tables will only retain a recent window, and `src/02_train_arima.py` automatically shrinks the test split to fit the available data.

Local mode always works with full history (saved to `data/raw/amzn.csv`).

## Model notes

Target: daily log returns

Baseline: predict 0 return

Model selection: simple AIC-based grid search over ARIMA(p,0,q)

## Example result
Latest run (`bigquery`, 38 observations due to BigQuery retention window):
- Model: **ARIMA(1,0,0)** on daily log returns
- Horizon: **7 days**
- RMSE: **0.01029** (baseline: **0.01041**) → ARIMA **beats** baseline
- MAE: **0.00909** (baseline: **0.00916**)

Full details: `reports/metrics.json` (includes forecast values + dates).

## Skills demonstrated
BigQuery ingestion + SQL window functions, time-series modeling (ARIMA), reproducible scripting, and baseline-aware evaluation.


