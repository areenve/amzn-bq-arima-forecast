from __future__ import annotations

from google.cloud import bigquery

from utils import load_config


def main():
    cfg = load_config()
    bq_cfg = cfg["bigquery"]

    client = bigquery.Client()
    project_id = client.project
    dataset_id = bq_cfg["dataset"]
    raw_table = bq_cfg["table_raw"]
    returns_table = bq_cfg["table_returns"]

    sql = f"""
    CREATE OR REPLACE TABLE `{project_id}.{dataset_id}.{returns_table}`
    PARTITION BY date AS
    WITH base AS (
      SELECT
        date,
        COALESCE(adj_close, close) AS px
      FROM `{project_id}.{dataset_id}.{raw_table}`
    ),
    lagged AS (
      SELECT
        date,
        px,
        LAG(px) OVER (ORDER BY date) AS px_lag
      FROM base
    )
    SELECT
      date,
      SAFE.LOG(px) - SAFE.LOG(px_lag) AS log_return,
      SAFE_DIVIDE(px - px_lag, px_lag) AS simple_return
    FROM lagged
    WHERE px_lag IS NOT NULL;
    """

    job = client.query(sql)
    job.result()

    print(f"Built returns table: {project_id}.{dataset_id}.{returns_table}")


if __name__ == "__main__":
    main()

