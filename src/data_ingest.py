import shutil
from .config import SOURCE_DATA_DIR, DATA_RAW, MQL_FILE, CLOSED_DEALS_FILE

def ingest_data():
    """Copy raw CSV files from source directory to data/raw/"""
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    shutil.copy(SOURCE_DATA_DIR / MQL_FILE, DATA_RAW / MQL_FILE)
    shutil.copy(SOURCE_DATA_DIR / CLOSED_DEALS_FILE, DATA_RAW / CLOSED_DEALS_FILE)
    print("Data ingested successfully.")

if __name__ == "__main__":
    ingest_data()