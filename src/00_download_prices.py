from __future__ import annotations
import pandas as pd
import yfinance as yf
from utils import ROOT, load_config, ensure_dir

def main():
    cfg = load_config()
    ticker = cfg["ticker"]
    start = cfg["start_date"]
    end = cfg["end_date"]

    ensure_dir(ROOT / "data/raw")

    df = yf.download(ticker, start=start, end=end, interval="1d", auto_adjust=False, group_by="column")
    # yfinance sometimes returns MultiIndex columns (e.g., ('Close','AMZN'))
    # Flatten to single-level columns so CSV doesn't get a second header row.
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0] for c in df.columns]

    if df.empty:
        raise RuntimeError("No data returned. Try again later (data source may be rate-limiting).")

    df = df.reset_index()
    df = df.rename(columns={
        "Date": "date",
        "Close": "close",
        "Adj Close": "adj_close",
        "Volume": "volume",
    })
    df = df[["date", "close", "adj_close", "volume"]].copy()
    df["date"] = pd.to_datetime(df["date"]).dt.date

    out_full = ROOT / "data/raw/amzn.csv"
    df.to_csv(out_full, index=False)

    sample = df.tail(400)
    out_sample = ROOT / "data/raw/amzn_sample.csv"
    sample.to_csv(out_sample, index=False)

    print(f"Saved full:   {out_full} ({len(df)} rows)")
    print(f"Saved sample: {out_sample} ({len(sample)} rows)")

if __name__ == "__main__":
    main()

