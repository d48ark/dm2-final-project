This directory contains all components of the data pipeline, organized into modular Python scripts.
Each file is responsible for a distinct stage of the workflow, following the Bronze–Silver–Gold architecture and Prefect orchestration design.

---

## File Descriptions

### **1. `config.py`**

Defines all project-level configuration variables, including:

* Directory paths for raw, bronze, silver, and gold data
* File references for CSV and JSONL datasets
* Azure SAS URL settings
  This file centralizes configuration so that other modules do not require hard-coded paths.

---

### **2. `ingestion.py`**

Handles data ingestion for all sources:

* Loads all raw CSV files into dataframes
* Attempts to download support tickets from Azure via SAS URL
* Writes the Bronze Parquet files
  This script forms the entry point for external data entry into the pipeline.

---

### **3. `transform_bronze.py`**

Converts raw datasets into Bronze-layer Parquet files.
This layer stores the raw schema with no transformations, ensuring reproducibility and data lineage.

---

### **4. `transform_silver.py`**

Contains transformation logic for cleaning, normalizing, and standardizing data.
Silver outputs ensure:

* Consistent naming
* Correct data types
* Removal of invalid records
* Joining of related tables where necessary

---

### **5. `transform_gold.py`**

Produces final analytical models used by business stakeholders.
Creates:

* Fact table for orders
* Dimensions for products, stores, customers, and suppliers
* Ticket counts per order (when available)
  This is where business logic and aggregations are applied.

---

### **6. `analytics.py`**

Runs summary calculations on Gold tables, such as:

* Average order value
* Ticket distribution
* Store-wise performance metrics
  Used for validating the end-to-end pipeline results.

---

### **7. `report_plots.py`**

Generates visual reporting outputs using Matplotlib.
Outputs include:

* Revenue trends
* Order distributions
* Ticket patterns
  All charts are saved in the `reports/` directory.

---

### **8. `flow.py`**

Defines the orchestration of the entire pipeline using Prefect.
This file controls the step-by-step execution of:

1. Ingestion
2. Bronze transformations
3. Silver transformations
4. Gold modeling
5. Analytics
   It represents the main reproducible workflow.

---

### **9. `__init__.py`**

Enables the `/src` directory to function as a Python package.

---

## How This Folder Supports the Project

The structure ensures:

* Clear separation of responsibilities
* Reusable modules
* Maintainable code
* Logical alignment with modern data engineering practices
* Easier debugging and testing

Each file plays a specific role within the pipeline, ensuring that the full process—from raw ingestion to analytics—is transparent and extensible.


