from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent

DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
OUTPUTS_TABLES = PROJECT_ROOT / "outputs" / "tables"
OUTPUTS_FIGURES = PROJECT_ROOT / "outputs" / "figures"
REPORTS = PROJECT_ROOT / "reports"

RANDOM_SEED = 42

# Source data paths
SOURCE_DATA_DIR = Path("/Users/thamdard/Desktop/Marketing Analysis/archive")
MQL_FILE = "olist_marketing_qualified_leads_dataset.csv"
CLOSED_DEALS_FILE = "olist_closed_deals_dataset.csv"