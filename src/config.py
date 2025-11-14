
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file

load_dotenv()

# Base directories

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
BRONZE_DIR = DATA_DIR / "bronze"
SILVER_DIR = DATA_DIR / "silver"
GOLD_DIR = DATA_DIR / "gold"

# Make sure the folders exist
RAW_DIR.mkdir(parents=True, exist_ok=True)
BRONZE_DIR.mkdir(parents=True, exist_ok=True)
SILVER_DIR.mkdir(parents=True, exist_ok=True)
GOLD_DIR.mkdir(parents=True, exist_ok=True)

# CSV input paths (your actual file names)

ORDERS_CSV = RAW_DIR / "raw_orders.csv"
ORDER_ITEMS_CSV = RAW_DIR / "raw_items.csv"
PRODUCTS_CSV = RAW_DIR / "raw_products.csv"
CUSTOMERS_CSV = RAW_DIR / "raw_customers.csv"
STORES_CSV = RAW_DIR / "raw_stores.csv"
SUPPLIERS_CSV = RAW_DIR / "raw_supplies.csv"

# Tickets JSONL (local saved copy)

TICKETS_JSONL_LOCAL = RAW_DIR / "tickets.jsonl"

# SAS URL + Toggle (loaded from .env)

# Example inside .env:
# AZURE_SAS_FULL_URL="https://....."
# USE_SAS_DOWNLOAD=true

AZURE_SAS_FULL_URL = os.getenv("AZURE_SAS_FULL_URL", "").strip()
USE_SAS_DOWNLOAD = os.getenv("USE_SAS_DOWNLOAD", "false").lower() == "true"

# Azure Storage paths 

AZURE_STORAGE_ACCOUNT = os.getenv("AZURE_STORAGE_ACCOUNT", "jafshop")
AZURE_CONTAINER = os.getenv("AZURE_CONTAINER", "jafshop-tickets-jsonl")
AZURE_BLOB_NAME = os.getenv("AZURE_BLOB_NAME", "support_tickets.jsonl")
