# Restaurant Operations Data Pipeline — Prefect Orchestration with Bronze/Silver/Gold Modeling

## Introduction

This project implements an end-to-end data engineering workflow for restaurant operations.
The solution covers ingestion, storage, transformation, orchestration, analytical modeling, and testing.
It processes multiple operational datasets orders, order items, products, stores, suppliers, customers as well as support tickets retrieved from Azure Blob Storage via a SAS URL.

---

## Architectural Approach
### 1. Bronze Layer

Stores raw datasets in Parquet format.
No transformations are applied. The purpose is to create an immutable snapshot of the incoming data.

### 2. Silver Layer

Applies cleaning, renaming, type standardization, and consistency checks.
The data becomes reliable and query-ready.

### 3. Gold Layer

Generates analytical models used by business stakeholders, including:

* Fact table for orders
* Dimension tables for customers, stores, suppliers, and products
* Aggregations for average order value, revenue, ticket volumes, and other KPIs

This separation ensures clarity, lineage, and maintainability.

---

## Data Sources Processed

### Local CSV Inputs

All operational datasets were provided in CSV format:

* raw_orders.csv
* raw_items.csv
* raw_products.csv
* raw_customers.csv
* raw_stores.csv
* raw_supplies.csv

### Azure Support Tickets

Support tickets were expected to be retrieved from an Azure Blob container through a SAS URL.

Initially, the SAS URL provided for the support tickets data was invalid and always returned HTTP 403 (AuthenticationFailed).
After receiving a corrected SAS URL that directly pointed to support_tickets.jsonl, I updated my .env (AZURE_SAS_FULL_URL + USE_SAS_DOWNLOAD=true), reran the ingestion step, and successfully downloaded tickets.jsonl into data/raw/.
The same Bronze–Silver–Gold pipeline then automatically incorporated ticket counts into the Gold fact_orders table, updating my analytics (average tickets per order, max tickets, etc.) without requiring any code changes.

---

## Technologies Used

* Prefect (flow orchestration and pipeline automation)
* Python (data handling)
* Pandas (cleaning and transformation)
* Matplotlib (reporting visuals)
* PyTest (data quality validation)
* Azure Blob Storage (external data source)
* Parquet format (intermediate and modeled storage)

---

## Pipeline Execution Flow

The entire workflow is triggered through a single command:

```
python -m src.flow
```

This runs the following stages in sequence:

1. Download support tickets (if enabled and valid)
2. Load all raw CSV files
3. Write Bronze data (Parquet)
4. Build Silver normalized versions
5. Construct Gold analytical tables
6. Produce KPI summaries

All logs and intermediate steps are displayed clearly in the terminal.

---

## Analytical Outputs (Gold Layer)

The final Gold layer contains structured, analysis-ready tables such as:

* `fact_orders.parquet`
* `dim_products.parquet`
* `dim_customers.parquet`
* `dim_stores.parquet`
* `dim_suppliers.parquet`

In addition, summary metrics are printed at the end of the flow, such as:

* Overall average order value
* Store-wise revenue efficiency
* Ticket volume per order
* Distribution of ticket frequencies

After the SAS key started working, ticket-level metrics were fully included—for example:

```
Average tickets per order: 6.33
Maximum tickets for a single order: 21
```

This indicates the pipeline is successfully incorporating the external JSONL dataset.

---

## Visual Reporting

A separate reporting script (`src/report_plots.py`) generates figures and stores them in a `reports/` directory.
This includes:

* Revenue distribution
* Ticket frequency patterns
* Order volume over time

These visual summaries help validate the transformed data and support business interpretation.

Run reporting:

```
python -m src.report_plots
```

---

## Project Structure

```
dm2-final-project/
│
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   └── gold/
│
├── src/
│   ├── config.py
│   ├── ingestion.py
│   ├── transform_bronze.py
│   ├── transform_silver.py
│   ├── transform_gold.py
│   ├── analytics.py
│   ├── report_plots.py
│   └── flow.py
│
├── tests/
│   └── test_fact_orders.py
│
├── notebooks/
│   └── exploration.ipynb
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## How to Run the Project

### 1. Install dependencies

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment variables

Copy the example file:

```
cp .env.example .env
```

Insert the SAS URL in:

```
AZURE_SAS_FULL_URL=
USE_SAS_DOWNLOAD=true
```

### 3. Execute the pipeline end-to-end

```
python -m src.flow
```

### 4. Run quality tests

```
pytest
```

### 5. Generate plots

```
python -m src.report_plots
```

---

## Key Analytical Models Implemented

### 1. Average Order Value (AOV)

The pipeline computes the revenue efficiency of each store by aggregating order totals and dividing by the number of completed transactions.
This helps identify stores with comparatively higher customer spending patterns.

### 2. Ticket Volume per Order

Support tickets are grouped by `order_id` to calculate how many customer service interactions were associated with each transaction.
This metric is useful for assessing operational friction and customer satisfaction patterns.

### 3. Store-Level Operational Metrics

A consolidated metrics table is produced for each store, combining all key operational indicators:

| Metric              | Description                                           |
| ------------------- | ----------------------------------------------------- |
| **total_revenue**   | Sum of order totals for the store                     |
| **total_orders**    | Number of completed orders                            |
| **total_tickets**   | Total customer support tickets mapped to store orders |
| **avg_order_value** | Revenue per transaction                               |

---

## Example Analytical Outputs

### Average Order Value (AOV) by Store

```
store_name      avg_order_value
Philadelphia    1059.02
Brooklyn        1021.55
```

Average tickets per order: 6.3394
Max tickets for a single order: 21

### Combined Store Metrics

```
store_name     total_revenue   total_orders      avg_order_value
Brooklyn       22,822,628      22,341                  1021.56
Philadelphia   43,215,565      40,807                  1059.02
```

---

## Conclusion

* This project demonstrates how operational restaurant data and customer support data can be unified into a structured analytical system.
* The pipeline handles ingestion from multiple formats, external cloud storage retrieval, multi-layer modeling, automated flows, data quality checks, and visual reporting—representing a complete end-to-end data engineering workflow.
* The implementation emphasizes maintainability, modularity, and real-world engineering patterns.
* Every layer is saved in Parquet format to make inspection easy.
* Prefect provides execution transparency through detailed logs.
* Test cases verify the integrity of the final fact table.



