import pandas as pd
import numpy as np
from statsmodels.stats.proportion import proportion_confint
import logging
from .config import RANDOM_SEED

np.random.seed(RANDOM_SEED)
logging.basicConfig(level=logging.INFO)

def segment_performance(df, segment_cols, min_n=50):
    """Compute performance metrics by segment."""
    results = []
    df = df.copy()
    for col in segment_cols:
        if col not in df.columns:
            continue
        # Fill missing with 'Unknown'
        df[col] = df[col].fillna('Unknown')
        grouped = df.groupby(col)
        for segment, group in grouped:
            n_mql = len(group)
            n_engaged = group['stage_engaged'].sum()
            n_won = group['stage_won'].sum()
            engaged_rate = n_engaged / n_mql if n_mql > 0 else 0
            win_rate = n_won / n_mql if n_mql > 0 else 0
            engaged_ci = proportion_confint(n_engaged, n_mql, method='wilson')
            win_ci = proportion_confint(n_won, n_mql, method='wilson')
            # Time to win
            won_group = group[group['stage_won']]
            if not won_group.empty:
                won_group = won_group.copy()
                won_group['days_to_win'] = (pd.to_datetime(won_group['won_date']) - pd.to_datetime(won_group['first_contact_date'])).dt.days
                median_time = won_group['days_to_win'].median()
                p75_time = won_group['days_to_win'].quantile(0.75)
            else:
                median_time = np.nan
                p75_time = np.nan
            results.append({
                'segment_col': col,
                'segment': segment,
                'n_mql': n_mql,
                'n_engaged': n_engaged,
                'n_won': n_won,
                'engaged_rate': engaged_rate,
                'engaged_ci_lower': engaged_ci[0],
                'engaged_ci_upper': engaged_ci[1],
                'win_rate': win_rate,
                'win_ci_lower': win_ci[0],
                'win_ci_upper': win_ci[1],
                'median_time_to_win': median_time,
                'p75_time_to_win': p75_time
            })
    return pd.DataFrame(results)

def cross_segment_matrix(df, row_seg, col_seg, metric, min_n=30):
    """Create cross-segment matrix for heatmap."""
    if row_seg not in df.columns or col_seg not in df.columns:
        return pd.DataFrame()
    # Filter groups with min_n
    df_filtered = df.groupby([row_seg, col_seg]).filter(lambda x: len(x) >= min_n)
    if df_filtered.empty:
        return pd.DataFrame()
    pivot = df_filtered.groupby([row_seg, col_seg]).agg(
        count=('mql_id', 'count'),
        **{metric: (metric, 'mean')}
    ).reset_index()
    return pivot

def rep_performance(df, rep_col, min_n=50):
    """Compute rep performance metrics."""
    if rep_col not in df.columns:
        return pd.DataFrame()
    grouped = df.groupby(rep_col).filter(lambda x: len(x) >= min_n)
    results = []
    for rep, group in grouped.groupby(rep_col):
        n_mql = len(group)
        engaged_rate = group['stage_engaged'].mean()
        win_rate = group['stage_won'].mean()
        engaged_ci = proportion_confint(engaged_rate * n_mql, n_mql, method='wilson')
        win_ci = proportion_confint(win_rate * n_mql, n_mql, method='wilson')
        results.append({
            'rep': rep,
            'n_mql': n_mql,
            'engaged_rate': engaged_rate,
            'engaged_ci_lower': engaged_ci[0],
            'engaged_ci_upper': engaged_ci[1],
            'win_rate': win_rate,
            'win_ci_lower': win_ci[0],
            'win_ci_upper': win_ci[1]
        })
    return pd.DataFrame(results)

def routing_opportunity(df, rep_col, segment_col, min_n=30):
    """Estimate routing opportunities."""
    if rep_col not in df.columns or segment_col not in df.columns:
        return pd.DataFrame()
    # Filter
    df_filtered = df.groupby([rep_col, segment_col]).filter(lambda x: len(x) >= min_n)
    if df_filtered.empty:
        return pd.DataFrame()
    # Compute win rates by rep and segment
    rates = df_filtered.groupby([rep_col, segment_col]).agg(
        n=('mql_id', 'count'),
        win_rate=('stage_won', 'mean')
    ).reset_index()
    # For each segment, find best rep and avg
    results = []
    for seg in rates[segment_col].unique():
        seg_rates = rates[rates[segment_col] == seg]
        if len(seg_rates) < 2:
            continue
        best_rate = seg_rates['win_rate'].max()
        avg_rate = seg_rates['win_rate'].mean()
        best_rep = seg_rates.loc[seg_rates['win_rate'].idxmax(), rep_col]
        lift = best_rate - avg_rate
        n_total = seg_rates['n'].sum()
        results.append({
            'segment': seg,
            'best_rep': best_rep,
            'best_win_rate': best_rate,
            'avg_win_rate': avg_rate,
            'estimated_lift': lift,
            'n': n_total
        })
    return pd.DataFrame(results)

def time_analysis(df, date_col='first_contact_date'):
    """Monthly cohort analysis."""
    if date_col not in df.columns:
        return pd.DataFrame()
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    df['month'] = df[date_col].dt.to_period('M')
    monthly = df.groupby('month').agg(
        mql_count=('mql_id', 'count'),
        engaged_rate=('stage_engaged', 'mean'),
        win_rate=('stage_won', 'mean'),
        median_time_to_win=('days_to_win', 'median')  # Assuming days_to_win is precomputed
    ).reset_index()
    # Add CI for rates
    for metric in ['engaged_rate', 'win_rate']:
        monthly[f'{metric}_ci_lower'], monthly[f'{metric}_ci_upper'] = zip(*monthly.apply(
            lambda row: proportion_confint(row[metric] * row['mql_count'], row['mql_count'], method='wilson'), axis=1
        ))
    return monthly

def follow_on_quality_checks(df):
    """Basic quality checks."""
    checks = {}
    # Outliers in time to win
    if 'days_to_win' in df.columns:
        won_df = df[df['stage_won'] & df['days_to_win'].notna()]
        if not won_df.empty:
            q1 = won_df['days_to_win'].quantile(0.25)
            q3 = won_df['days_to_win'].quantile(0.75)
            iqr = q3 - q1
            outliers = won_df[(won_df['days_to_win'] < q1 - 1.5*iqr) | (won_df['days_to_win'] > q3 + 1.5*iqr)]
            checks['time_to_win_outliers'] = len(outliers)
    # Tiny segments
    segment_cols = ['origin', 'business_segment', 'lead_type', 'lead_behaviour_profile']
    for col in segment_cols:
        if col in df.columns:
            counts = df[col].value_counts()
            tiny = counts[counts < 50]
            checks[f'tiny_segments_{col}'] = len(tiny)
    # Date anomalies
    df['first_contact_date'] = pd.to_datetime(df['first_contact_date'])
    future_dates = df[df['first_contact_date'] > pd.Timestamp.now()]
    checks['future_dates'] = len(future_dates)
    return checks

def leakage_decomposition(df):
    """Decompose funnel leakage."""
    funnel = [
        ('MQL Created', 'stage_mql'),
        ('Sales Engaged', 'stage_engaged'),
        ('Won', 'stage_won')
    ]
    results = []
    prev_count = None
    for name, col in funnel:
        count = df[col].sum()
        if prev_count is not None:
            drop = prev_count - count
            drop_rate = drop / prev_count if prev_count > 0 else 0
            results.append({
                'stage': name,
                'count': count,
                'drop_volume': drop,
                'drop_rate': drop_rate
            })
        else:
            results.append({
                'stage': name,
                'count': count,
                'drop_volume': 0,
                'drop_rate': 0
            })
        prev_count = count
    return pd.DataFrame(results)