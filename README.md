# AMZN Daily Return Forecast (ARIMA) — Local + BigQuery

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
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/00_download_prices.py
python src/02_train_arima.py
python src/03_make_report.py

