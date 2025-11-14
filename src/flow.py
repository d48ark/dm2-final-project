from prefect import flow, task

from src.ingestion import download_tickets_jsonl
from src.transform_bronze import write_bronze_tables
from src.transform_silver import build_silver_layer
from src.transform_gold import build_gold_layer
from src.analytics import run_analytics


@task
def task_download_tickets():
    download_tickets_jsonl()


@task
def task_bronze():
    write_bronze_tables()


@task
def task_silver():
    build_silver_layer()


@task
def task_gold():
    build_gold_layer()


@task
def task_analytics():
    run_analytics()


@flow(name="restaurant_orders_pipeline")
def restaurant_pipeline_flow():
    """
    End-to-end pipeline:

    1) Try to download tickets via SAS (non-fatal if fails)
    2) Build bronze (parquet from raw CSVs)
    3) Build silver (typed/clean)
    4) Build gold (fact + dims)
    5) Run analytics (KPIs)
    """
    task_download_tickets()
    task_bronze()
    task_silver()
    task_gold()
    task_analytics()


if __name__ == "__main__":
    restaurant_pipeline_flow()
