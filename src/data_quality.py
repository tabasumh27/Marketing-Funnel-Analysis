import pandas as pd
import logging
from .config import DATA_RAW, MQL_FILE, CLOSED_DEALS_FILE, OUTPUTS_TABLES, REPORTS

logging.basicConfig(level=logging.INFO)

def load_raw_data():
    """Load raw CSV files into DataFrames."""
    mql_df = pd.read_csv(DATA_RAW / MQL_FILE)
    closed_df = pd.read_csv(DATA_RAW / CLOSED_DEALS_FILE)
    return mql_df, closed_df

def get_schema_summary(df, name):
    """Generate schema summary DataFrame."""
    summary = pd.DataFrame({
        'column': df.columns,
        'dtype': df.dtypes.astype(str),
        'non_null_count': df.notnull().sum(),
        'null_count': df.isnull().sum(),
        'null_pct': (df.isnull().sum() / len(df) * 100).round(2)
    })
    return summary

def check_duplicates(mql_df, closed_df):
    """Check for duplicates in key columns."""
    mql_dups = mql_df['mql_id'].duplicated().sum()
    closed_dups = closed_df['mql_id'].duplicated().sum()
    seller_dups = closed_df['seller_id'].duplicated().sum() if 'seller_id' in closed_df.columns else 0
    return mql_dups, closed_dups, seller_dups

def check_join_integrity(mql_df, closed_df):
    """Check join integrity between MQL and closed deals."""
    merged = mql_df.merge(closed_df, on='mql_id', how='left', indicator=True)
    matched_pct = (merged['_merge'] == 'both').sum() / len(merged) * 100
    unmatched_closed = len(closed_df) - (merged['_merge'] == 'both').sum()
    return matched_pct, unmatched_closed

def check_dates(df, name):
    """Check date columns for parsing and coverage."""
    date_cols = [col for col in df.columns if 'date' in col.lower()]
    results = {}
    for col in date_cols:
        try:
            parsed = pd.to_datetime(df[col], errors='coerce')
            min_d = parsed.min()
            max_d = parsed.max()
            results[col] = {'status': 'OK', 'min': min_d, 'max': max_d}
        except Exception as e:
            results[col] = {'status': str(e), 'min': None, 'max': None}
    return results

def data_dictionary(mql_df, closed_df):
    """Create a basic data dictionary."""
    mql_cols = pd.DataFrame({'column_name': mql_df.columns, 'dataset': 'MQL'})
    closed_cols = pd.DataFrame({'column_name': closed_df.columns, 'dataset': 'Closed Deals'})
    all_cols = pd.concat([mql_cols, closed_cols], ignore_index=True)
    all_cols['dtype'] = all_cols.apply(
        lambda row: str(mql_df[row['column_name']].dtype) if row['dataset'] == 'MQL' else str(closed_df[row['column_name']].dtype),
        axis=1
    )
    def describe(col):
        if 'id' in col.lower():
            return 'Identifier'
        elif 'date' in col.lower():
            return 'Date field'
        elif 'segment' in col.lower():
            return 'Business segment'
        else:
            return 'Other attribute'
    all_cols['description'] = all_cols['column_name'].apply(describe)
    all_cols['notes'] = ''
    return all_cols

def audit():
    """Run full data audit and generate reports."""
    mql_df, closed_df = load_raw_data()

    # Schema summaries
    mql_schema = get_schema_summary(mql_df, 'MQL')
    closed_schema = get_schema_summary(closed_df, 'Closed Deals')
    mql_schema.to_csv(OUTPUTS_TABLES / 'mql_schema_summary.csv', index=False)
    closed_schema.to_csv(OUTPUTS_TABLES / 'closed_deals_schema_summary.csv', index=False)

    # Missingness summary (top 20)
    missing = pd.concat([
        mql_schema[['column', 'null_pct']].assign(dataset='MQL'),
        closed_schema[['column', 'null_pct']].assign(dataset='Closed Deals')
    ])
    missing = missing.sort_values('null_pct', ascending=False).head(20)
    missing.to_csv(OUTPUTS_TABLES / 'missingness_summary.csv', index=False)

    # Duplicates
    mql_dups, closed_dups, seller_dups = check_duplicates(mql_df, closed_df)

    # Join integrity
    matched_pct, unmatched_closed = check_join_integrity(mql_df, closed_df)
    join_summary = pd.DataFrame({
        'metric': ['% MQLs with closed deal', 'Closed deals without MQL'],
        'value': [round(matched_pct, 2), unmatched_closed]
    })
    join_summary.to_csv(OUTPUTS_TABLES / 'join_summary.csv', index=False)

    # Dates
    mql_dates = check_dates(mql_df, 'MQL')
    closed_dates = check_dates(closed_df, 'Closed Deals')

    # Data dictionary
    data_dict = data_dictionary(mql_df, closed_df)
    data_dict.to_csv(OUTPUTS_TABLES / 'data_dictionary.csv', index=False)

    # Write markdown report
    with open(REPORTS / 'data_audit.md', 'w') as f:
        f.write("# Data Audit Report\n\n")
        f.write("## Row Counts\n")
        f.write(f"- MQL: {len(mql_df)}\n")
        f.write(f"- Closed Deals: {len(closed_df)}\n\n")
        f.write("## Column Lists with Inferred Types\n")
        f.write("### MQL\n")
        for col, dtype in zip(mql_df.columns, mql_df.dtypes):
            f.write(f"- {col}: {dtype}\n")
        f.write("\n### Closed Deals\n")
        for col, dtype in zip(closed_df.columns, closed_df.dtypes):
            f.write(f"- {col}: {dtype}\n")
        f.write("\n## Missing Values % (Top 20)\n")
        f.write(missing.to_markdown(index=False))
        f.write("\n\n## Duplicate Checks\n")
        f.write(f"- Duplicate mql_id in MQL: {mql_dups}\n")
        f.write(f"- Duplicate mql_id in Closed Deals: {closed_dups}\n")
        f.write(f"- Duplicate seller_id in Closed Deals: {seller_dups}\n\n")
        f.write("## Join Integrity\n")
        f.write(f"- % of MQLs that match a closed deal: {matched_pct:.2f}%\n")
        f.write(f"- Number of closed deals without MQL: {unmatched_closed}\n\n")
        f.write("## Date Coverage\n")
        f.write("### MQL Dates\n")
        for col, res in mql_dates.items():
            f.write(f"- {col}: min={res['min']}, max={res['max']}, parse_status={res['status']}\n")
        f.write("\n### Closed Deals Dates\n")
        for col, res in closed_dates.items():
            f.write(f"- {col}: min={res['min']}, max={res['max']}, parse_status={res['status']}\n")
        f.write("\n## Data Dictionary\n")
        f.write(data_dict.to_markdown(index=False))

    logging.info("Audit completed.")

if __name__ == "__main__":
    audit()