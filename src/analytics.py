
import pandas as pd
from pathlib import Path

from src.config import GOLD_DIR


def run_analytics():
    path = GOLD_DIR / "fact_orders.parquet"
    if not path.exists():
        raise FileNotFoundError(f"fact_orders.parquet not found at {path}. Run transform_gold first.")

    fact_orders = pd.read_parquet(path)
    print(f"Loaded fact_orders with shape {fact_orders.shape}")

    # --- 1) Overall Average Order Value ---
    overall_aov = fact_orders["order_total"].mean()
    print(f"\n Overall average order value (AOV): {overall_aov:.2f}")

    # --- 2) Average Order Value per Store ---
    if "store_name" in fact_orders.columns:
        aov_by_store = (
            fact_orders
            .groupby("store_name")["order_total"]
            .mean()
            .reset_index(name="avg_order_value")
            .sort_values("avg_order_value", ascending=False)
        )
        print("\n Average order value by store:")
        print(aov_by_store.to_string(index=False))
    else:
        print("\n Column 'store_name' not found in fact_orders.")

    # --- 3) Tickets per Order (will be >0 once tickets integrated) ---
    if "ticket_count" in fact_orders.columns:
        avg_tickets_per_order = fact_orders["ticket_count"].mean()
        max_tickets = fact_orders["ticket_count"].max()
        print(f"\n Average tickets per order: {avg_tickets_per_order:.4f}")
        print(f" Max tickets for a single order: {max_tickets}")

        # Distribution table
        tickets_dist = (
            fact_orders["ticket_count"]
            .value_counts()
            .sort_index()
            .reset_index()
        )
        tickets_dist.columns = ["ticket_count", "num_orders"]
        print("\nTicket count distribution (ticket_count → num_orders):")
        print(tickets_dist.to_string(index=False))
    else:
        print("\n⚠️ Column 'ticket_count' not found in fact_orders.")


if __name__ == "__main__":
    run_analytics()
