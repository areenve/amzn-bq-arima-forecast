# AMZN 7-Day Return Forecast (ARIMA + BigQuery)

**Data source:** local_csv  
**Model:** ARIMA(1, 0, 0) on daily log returns  
**Forecast horizon:** 7 days  

## Evaluation (next 7 days after train split)
- ARIMA MAE: **0.027691**
- ARIMA RMSE: **0.029753**
- Baseline (0 return) MAE: **0.027508**
- Baseline (0 return) RMSE: **0.029552**
- Verdict: ARIMA **does NOT beat** the baseline on RMSE for this split.

## Notes
- This is a baseline project. Equity returns are noisy; strong predictability is not expected.
- The main deliverable is a reproducible pipeline: ingest → BigQuery → SQL features → model → report.

![Forecast plot](forecast.png)
