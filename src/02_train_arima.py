from __future__ import annotations
import json
import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from google.cloud import bigquery
from utils import ROOT, load_config, ensure_dir
import warnings
from statsmodels.tools.sm_exceptions import ConvergenceWarning

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=ConvergenceWarning)


def compute_returns_local(df_prices: pd.DataFrame) -> pd.DataFrame:
    df = df_prices.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")
    print(f"Using data_source={source} | rows={len(df)} | range={df['date'].min().date()} -> {df['date'].max().date()}")
    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    df["adj_close"] = pd.to_numeric(df["adj_close"], errors="coerce")
    px = df["adj_close"].fillna(df["close"])

    df["log_return"] = np.log(px).diff()
    df = df.dropna(subset=["log_return"])
    return df[["date", "log_return"]].reset_index(drop=True)

def load_returns_bigquery(cfg) -> pd.DataFrame | None:
    try:
        client = bigquery.Client()
    except Exception:
        return None

    project_id = client.project
    ds = cfg["bigquery"]["dataset"]
    table = cfg["bigquery"]["table_returns"]

    sql = f"""
    SELECT date, log_return
    FROM `{project_id}.{ds}.{table}`
    WHERE log_return IS NOT NULL
    ORDER BY date
    """
    try:
        df = client.query(sql).to_dataframe()
        df["date"] = pd.to_datetime(df["date"])
        return df
    except Exception:
        return None

def pick_arima_order(y: np.ndarray, p_max: int, d_values: list[int], q_max: int):
    best = {"aic": float("inf"), "order": None}
    for d in d_values:
        for p in range(p_max + 1):
            for q in range(q_max + 1):
                if p == 0 and q == 0:
                    continue
                try:
                    res = ARIMA(y, order=(p, d, q)).fit()
                    if np.isfinite(res.aic) and res.aic < best["aic"]:
                        best = {"aic": float(res.aic), "order": (p, d, q)}
                except Exception:
                    continue
    if best["order"] is None:
        best["order"] = (1, 0, 1)
        best["aic"] = float("nan")
    return best

def forecast_and_score(y_train: np.ndarray, y_test: np.ndarray, order, horizon: int):
    model = ARIMA(y_train, order=order).fit()
    fc = model.forecast(steps=horizon)

    baseline = np.zeros(horizon)
    actual = y_test[:horizon]

    mae = float(np.mean(np.abs(actual - fc)))
    rmse = float(np.sqrt(np.mean((actual - fc) ** 2)))

    b_mae = float(np.mean(np.abs(actual - baseline)))
    b_rmse = float(np.sqrt(np.mean((actual - baseline) ** 2)))

    return fc, {"mae": mae, "rmse": rmse, "baseline_mae": b_mae, "baseline_rmse": b_rmse}

def main():
    cfg = load_config()
    ensure_dir(ROOT / "reports")
    ensure_dir(ROOT / "data/processed")

    horizon = int(cfg["model"]["horizon_days"])
    test_days = int(cfg["model"]["test_days"])
    p_max = int(cfg["model"]["arima"]["p_max"])
    q_max = int(cfg["model"]["arima"]["q_max"])
    d_values = list(cfg["model"]["arima"]["d_values"])

    df = load_returns_bigquery(cfg)
    source = "bigquery"
    if df is None or df.empty:
        source = "local_csv"
        prices = pd.read_csv(ROOT / "data/raw/amzn_sample.csv")
        df = compute_returns_local(prices)

    df = df.sort_values("date").reset_index(drop=True)
    y = df["log_return"].astype(float).to_numpy()

    min_needed = horizon + 30
    if len(y) < min_needed:
        raise RuntimeError(f"Not enough rows for a meaningful run. Need >= {min_needed}, have {len(y)}.")

    # Auto-shrink test window if retention is short (e.g., 60 days)
    max_test = max(10, len(y) - (horizon + 10))
    if test_days > max_test:
        print(f"Warning: only {len(y)} rows available; shrinking test_days from {test_days} to {max_test}.")
        test_days = max_test

    split = len(y) - test_days
    y_train = y[:split]
    y_test = y[split:]

    best = pick_arima_order(y_train, p_max=p_max, d_values=d_values, q_max=q_max)
    order = best["order"]

    fc, metrics = forecast_and_score(y_train, y_test, order=order, horizon=horizon)

    df.to_csv(ROOT / "data/processed/returns.csv", index=False)

    out = {
        "data_source": source,
        "n_obs": int(len(y)),
        "train_obs": int(len(y_train)),
        "test_obs": int(len(y_test)),
        "horizon_days": horizon,
        "selected_order": order,
        "selected_aic": best["aic"],
        "metrics": metrics,
        "forecast": fc.tolist(),
        "forecast_start_date": str(df["date"].iloc[split]),
        "forecast_target_dates": [str(d.date()) for d in df["date"].iloc[split:split+horizon]],
    }

    with open(ROOT / "reports/metrics.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("Saved reports/metrics.json")
    print("Selected ARIMA order:", out["selected_order"])
    print("Metrics:", out["metrics"])

if __name__ == "__main__":
    main()

