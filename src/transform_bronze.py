# src/transform_bronze.py

from pathlib import Path
import pandas as pd

from src.config import BRONZE_DIR
from src.ingestion import load_csvs, load_tickets


def write_bronze_tables():
    """
    Load raw data (CSVs + optional tickets.jsonl) and
    write them into the bronze layer as Parquet files.
    """
    BRONZE_DIR.mkdir(parents=True, exist_ok=True)

    print("=== Loading raw CSVs ===")
    dfs = load_csvs()

    print("\n=== Writing bronze Parquet files ===")
    for name, df in dfs.items():
        output_path = BRONZE_DIR / f"{name}.parquet"
        df.to_parquet(output_path, index=False)
        print(f"  Wrote {name} -> {output_path}")

    # Tickets (optional, only if we have the file)
    tickets_df = load_tickets()
    if tickets_df is not None:
        tickets_path = BRONZE_DIR / "tickets.parquet"
        tickets_df.to_parquet(tickets_path, index=False)
        print(f"  Wrote tickets -> {tickets_path}")
    else:
        print(" No tickets data available yet. Skipping tickets parquet.")

    print("\nBronze layer written successfully.")


if __name__ == "__main__":
    write_bronze_tables()
