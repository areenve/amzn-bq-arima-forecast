from __future__ import annotations
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from utils import ROOT

def main():
    with open(ROOT / "reports/metrics.json", "r", encoding="utf-8") as f:
        m = json.load(f)

    df = pd.read_csv(ROOT / "data/processed/returns.csv")
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")

    horizon = int(m["horizon_days"])
    fc = np.array(m["forecast"], dtype=float)

    target_dates = pd.to_datetime(m["forecast_target_dates"])
    split_date = target_dates.min()

    # Zoom around the forecast start so the 7-day line is visible
    window_days = 120
    tail = df[(df["date"] >= split_date - pd.Timedelta(days=window_days)) &
          (df["date"] <= split_date + pd.Timedelta(days=window_days))].copy()

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(tail["date"], tail["log_return"], label="Log return (actual)")
    ax.plot(target_dates, fc[:horizon], label="ARIMA forecast")

    # Make the zero line subtle so it doesn't look like the axis
    ax.axhline(0.0, linestyle="--", linewidth=1, alpha=0.6, zorder=0)
    ax.axvline(split_date, linestyle=":", linewidth=1, alpha=0.7)


    ax.set_title("AMZN daily log returns: recent history + 7-day forecast")
    ax.set_xlabel("Date")
    ax.set_ylabel("Log return")

    # Better date ticks (no overlap)
    locator = mdates.AutoDateLocator(minticks=4, maxticks=8)
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
    fig.autofmt_xdate()

    ax.legend()
    fig.tight_layout()
    fig.savefig(ROOT / "reports/forecast.png", dpi=200)
    plt.close(fig)

    metrics = m["metrics"]
    beat_baseline = (metrics["rmse"] < metrics["baseline_rmse"])
    verdict = "beats" if beat_baseline else "does NOT beat"

    order = m["selected_order"]

    report = f"""# AMZN 7-Day Return Forecast (ARIMA + BigQuery)

**Data source:** {m["data_source"]}  
**Model:** ARIMA{tuple(order)} on daily log returns  
**Forecast horizon:** {horizon} days  

## Evaluation (next {horizon} days after train split)
- ARIMA MAE: **{metrics["mae"]:.6f}**
- ARIMA RMSE: **{metrics["rmse"]:.6f}**
- Baseline (0 return) MAE: **{metrics["baseline_mae"]:.6f}**
- Baseline (0 return) RMSE: **{metrics["baseline_rmse"]:.6f}**
- Verdict: ARIMA **{verdict}** the baseline on RMSE for this split.

## Notes
- This is a baseline project. Equity returns are noisy; strong predictability is not expected.
- The main deliverable is a reproducible pipeline: ingest → BigQuery → SQL features → model → report.

![Forecast plot](forecast.png)
"""
    with open(ROOT / "reports/report.md", "w", encoding="utf-8") as f:
        f.write(report)

    print("Saved reports/forecast.png and reports/report.md")

if __name__ == "__main__":
    main()

