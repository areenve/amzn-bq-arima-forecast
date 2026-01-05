from __future__ import annotations

from google.cloud import bigquery
import pandas as pd

from utils import ROOT, load_config


def main():
    cfg = load_config()
    bq_cfg = cfg["bigquery"]

    client = bigquery.Client()
    project_id = client.project
    dataset_id = bq_cfg["dataset"]
    location = bq_cfg.get("location", "US")
    table_raw = bq_cfg["table_raw"]

    # Create dataset if missing
    dataset_ref = bigquery.Dataset(f"{project_id}.{dataset_id}")
    dataset_ref.location = location
    client.create_dataset(dataset_ref, exists_ok=True)

    table_id = f"{project_id}.{dataset_id}.{table_raw}"
    csv_path = ROOT / "data/raw/amzn.csv"

    # (Optional) local sanity check
    df = pd.read_csv(csv_path)
    print(f"Local CSV rows: {len(df)} | min date: {df['date'].min()} | max date: {df['date'].max()}")

    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE",
        schema=[
            bigquery.SchemaField("date", "DATE", mode="REQUIRED"),
            bigquery.SchemaField("close", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("adj_close", "FLOAT", mode="NULLABLE"),
            bigquery.SchemaField("volume", "INTEGER", mode="NULLABLE"),
        ],
        skip_leading_rows=1,
        source_format=bigquery.SourceFormat.CSV,
        allow_quoted_newlines=True,
        time_partitioning=bigquery.TimePartitioning(field="date"),
    )

    with open(csv_path, "rb") as f:
        job = client.load_table_from_file(f, table_id, job_config=job_config)
    job.result()

    # Verify row count directly from BigQuery
    out = client.query(f"SELECT COUNT(*) AS n, MIN(date) AS min_d, MAX(date) AS max_d FROM `{table_id}`").to_dataframe()
    print(out)
    print(f"Loaded into {table_id}")


if __name__ == "__main__":
    main()

