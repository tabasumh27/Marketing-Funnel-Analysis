import pandas as pd
import logging
from .config import DATA_RAW, DATA_PROCESSED, MQL_FILE, CLOSED_DEALS_FILE, OUTPUTS_TABLES

logging.basicConfig(level=logging.INFO)

def parse_dates(df):
    """Parse date columns in the DataFrame."""
    date_cols = [col for col in df.columns if 'date' in col.lower()]
    for col in date_cols:
        df[col] = pd.to_datetime(df[col], errors='coerce')
    return df

def build_dataset():
    """Build processed datasets."""
    # Load raw
    mql_df = pd.read_csv(DATA_RAW / MQL_FILE)
    closed_df = pd.read_csv(DATA_RAW / CLOSED_DEALS_FILE)

    # Parse dates
    mql_df = parse_dates(mql_df)
    closed_df = parse_dates(closed_df)

    # Deduplicate closed deals: if multiple per mql_id, keep earliest won_date
    if closed_df['mql_id'].duplicated().any():
        closed_df = closed_df.sort_values('won_date').drop_duplicates('mql_id', keep='first')
        logging.info("Deduplicated closed deals by keeping earliest won_date per mql_id")

    # Save cleaned individual datasets
    mql_df.to_parquet(DATA_PROCESSED / 'mql_clean.parquet', index=False)
    mql_df.to_csv(DATA_PROCESSED / 'mql_clean.csv', index=False)
    closed_df.to_parquet(DATA_PROCESSED / 'closed_deals_clean.parquet', index=False)
    closed_df.to_csv(DATA_PROCESSED / 'closed_deals_clean.csv', index=False)

    # Merge to analysis base: left join MQL to closed deals
    analysis_base = mql_df.merge(closed_df, on='mql_id', how='left')

    # Save analysis base
    analysis_base.to_parquet(DATA_PROCESSED / 'analysis_base.parquet', index=False)
    analysis_base.to_csv(DATA_PROCESSED / 'analysis_base.csv', index=False)

    # Schema summary for analysis base
    from .data_quality import get_schema_summary
    base_schema = get_schema_summary(analysis_base, 'Analysis Base')
    base_schema.to_csv(OUTPUTS_TABLES / 'analysis_base_schema_summary.csv', index=False)

    logging.info("Dataset build completed.")

if __name__ == "__main__":
    build_dataset()