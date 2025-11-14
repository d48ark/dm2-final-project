# src/report_plots.py

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

from src.config import GOLD_DIR


def load_fact_orders():
    path = GOLD_DIR / "fact_orders.parquet"
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Run the pipeline first.")
    df = pd.read_parquet(path)
    return df


def plot_aov_by_store(df: pd.DataFrame, output_dir: Path):
    aov_by_store = (
        df.groupby("store_name")["order_total"]
        .mean()
        .reset_index(name="avg_order_value")
        .sort_values("avg_order_value", ascending=False)
    )

    plt.figure(figsize=(8, 5))
    plt.bar(aov_by_store["store_name"], aov_by_store["avg_order_value"])
    plt.xlabel("Store")
    plt.ylabel("Average Order Value")
    plt.title("Average Order Value by Store")
    plt.tight_layout()

    output_path = output_dir / "aov_by_store.png"
    plt.savefig(output_path)
    plt.close()
    print(f"Saved: {output_path}")


def plot_daily_revenue(df: pd.DataFrame, output_dir: Path):
    df = df.copy()
    df["ordered_at"] = pd.to_datetime(df["ordered_at"], errors="coerce")
    df["order_date"] = df["ordered_at"].dt.date

    daily_rev = (
        df.groupby("order_date")["order_total"]
        .sum()
        .reset_index(name="daily_revenue")
        .sort_values("order_date")
    )

    plt.figure(figsize=(10, 4))
    plt.plot(daily_rev["order_date"], daily_rev["daily_revenue"])
    plt.xlabel("Date")
    plt.ylabel("Daily Revenue")
    plt.title("Daily Revenue Over Time")
    plt.xticks(rotation=45)
    plt.tight_layout()

    output_path = output_dir / "daily_revenue.png"
    plt.savefig(output_path)
    plt.close()
    print(f"Saved: {output_path}")


def plot_order_total_distribution(df: pd.DataFrame, output_dir: Path):
    plt.figure(figsize=(8, 5))
    plt.hist(df["order_total"], bins=30)
    plt.xlabel("Order Total")
    plt.ylabel("Number of Orders")
    plt.title("Distribution of Order Totals")
    plt.tight_layout()

    output_path = output_dir / "order_total_distribution.png"
    plt.savefig(output_path)
    plt.close()
    print(f"Saved: {output_path}")


def main():
    base_dir = Path(__file__).resolve().parents[1]
    reports_dir = base_dir / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    df = load_fact_orders()

    plot_aov_by_store(df, reports_dir)
    plot_daily_revenue(df, reports_dir)
    plot_order_total_distribution(df, reports_dir)


if __name__ == "__main__":
    main()
