import pandas as pd
import numpy as np
import logging
from pathlib import Path
from .config import DATA_PROCESSED, OUTPUTS_TABLES

logging.basicConfig(level=logging.INFO)

def infer_funnel_columns(df):
    """Detect available columns for funnel logic."""
    available = {}
    available['won_date'] = 'won_date' in df.columns and df['won_date'].notna().any()
    available['sdr_id'] = 'sdr_id' in df.columns and df['sdr_id'].notna().any()
    available['sr_id'] = 'sr_id' in df.columns and df['sr_id'].notna().any()
    available['business_segment'] = 'business_segment' in df.columns and df['business_segment'].notna().any()
    available['origin'] = 'origin' in df.columns and df['origin'].notna().any()
    available['lead_type'] = 'lead_type' in df.columns and df['lead_type'].notna().any()
    available['lead_behaviour_profile'] = 'lead_behaviour_profile' in df.columns and df['lead_behaviour_profile'].notna().any()
    available['sdr_id'] = 'sdr_id' in df.columns and df['sdr_id'].notna().any()
    available['sr_id'] = 'sr_id' in df.columns and df['sr_id'].notna().any()
    return available

def assign_funnel_stages(df, config):
    """Assign boolean flags for funnel stages."""
    df = df.copy()
    # Stage 1: MQL Created - all rows
    df['stage_mql'] = True
    # Stage 2: Engaged - has SDR or SR assigned
    df['stage_engaged'] = df['sdr_id'].notna() | df['sr_id'].notna()
    # Stage 3: Won - has won_date
    df['stage_won'] = df['won_date'].notna()
    # Note: No reliable lost indicator in dataset. Only MQL, Engaged, and Won are supported.
    return df

def compute_funnel_table(df):
    """Compute funnel overview table."""
    stages = ['stage_mql', 'stage_engaged', 'stage_won']
    stage_names = ['MQL Created', 'Sales Engaged', 'Won']
    counts = [df[stage].sum() for stage in stages]
    prev_counts = [counts[0]] + counts[:-1]
    conversion_from_prev = [100.0] + [(c / p * 100) if p > 0 else 0 for c, p in zip(counts[1:], prev_counts[1:])]
    conversion_from_stage1 = [(c / counts[0] * 100) if counts[0] > 0 else 0 for c in counts]
    table = pd.DataFrame({
        'stage_name': stage_names,
        'count': counts,
        'conversion_from_prev_pct': conversion_from_prev,
        'conversion_from_stage1_pct': conversion_from_stage1
    })
    return table

def compute_time_to_convert(df):
    """Compute time-to-convert summaries."""
    df = df.copy()
    df['first_contact_date'] = pd.to_datetime(df['first_contact_date'])
    df['won_date'] = pd.to_datetime(df['won_date'])
    # Time to win
    won_df = df[df['stage_won']].copy()
    won_df['days_to_win'] = (won_df['won_date'] - won_df['first_contact_date']).dt.days
    # Time to engage (if we had engage date, but we don't)
    # For now, only time to win
    summary = {}
    if not won_df.empty:
        summary['mql_to_won_median_days'] = won_df['days_to_win'].median()
        summary['mql_to_won_p75_days'] = won_df['days_to_win'].quantile(0.75)
        summary['mql_to_won_mean_days'] = won_df['days_to_win'].mean()
    else:
        summary['mql_to_won_median_days'] = None
    # Engaged to won
    engaged_won_df = won_df[won_df['stage_engaged']].copy()
    if not engaged_won_df.empty:
        summary['engaged_to_won_median_days'] = engaged_won_df['days_to_win'].median()
        summary['engaged_to_won_p75_days'] = engaged_won_df['days_to_win'].quantile(0.75)
    else:
        summary['engaged_to_won_median_days'] = None
    return pd.DataFrame(list(summary.items()), columns=['metric', 'value'])

def compute_funnel_by_segment(df, segment_col, min_n=50):
    """Compute funnel metrics by segment."""
    if segment_col not in df.columns:
        return pd.DataFrame()
    grouped = df.groupby(segment_col).filter(lambda x: len(x) >= min_n)
    if grouped.empty:
        return pd.DataFrame()
    results = []
    for segment, group in grouped.groupby(segment_col):
        table = compute_funnel_table(group)
        table['segment'] = segment
        table['segment_col'] = segment_col
        results.append(table)
    if results:
        return pd.concat(results, ignore_index=True)
    return pd.DataFrame()