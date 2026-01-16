import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from .config import OUTPUTS_FIGURES

def plot_stage_counts(funnel_table):
    """Bar chart of stage counts."""
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.bar(funnel_table['stage_name'], funnel_table['count'])
    ax.set_title('Funnel Stage Counts')
    ax.set_ylabel('Count')
    ax.set_xlabel('Stage')
    plt.xticks(rotation=45)
    plt.tight_layout()
    fig.savefig(OUTPUTS_FIGURES / 'stage_counts.png')
    plt.close()

def plot_conversion_rates(funnel_table):
    """Bar chart of conversion rates from previous stage."""
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.bar(funnel_table['stage_name'], funnel_table['conversion_from_prev_pct'])
    ax.set_title('Conversion Rates from Previous Stage')
    ax.set_ylabel('Conversion %')
    ax.set_xlabel('Stage')
    plt.xticks(rotation=45)
    plt.tight_layout()
    fig.savefig(OUTPUTS_FIGURES / 'conversion_rates.png')
    plt.close()

def plot_time_to_convert(df):
    """Histogram of time to win."""
    won_df = df[df['stage_won']].copy()
    if won_df.empty:
        return
    won_df['first_contact_date'] = pd.to_datetime(won_df['first_contact_date'])
    won_df['won_date'] = pd.to_datetime(won_df['won_date'])
    won_df['days_to_win'] = (won_df['won_date'] - won_df['first_contact_date']).dt.days
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.hist(won_df['days_to_win'], bins=30, edgecolor='black')
    ax.set_title('Time to Win (Days)')
    ax.set_xlabel('Days')
    ax.set_ylabel('Frequency')
    plt.tight_layout()
    fig.savefig(OUTPUTS_FIGURES / 'time_to_convert.png')
    plt.close()

def plot_win_rate_by_origin(segment_summary):
    """Bar chart of win rates by origin."""
    if segment_summary.empty:
        return
    origin_data = segment_summary[segment_summary['segment_col'] == 'origin'].nlargest(10, 'n_mql')
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(origin_data['segment'], origin_data['win_rate'])
    yerr_lower = np.maximum(0, origin_data['win_rate'] - origin_data['win_ci_lower'])
    yerr_upper = np.maximum(0, origin_data['win_ci_upper'] - origin_data['win_rate'])
    ax.errorbar(origin_data['segment'], origin_data['win_rate'], 
                yerr=[yerr_lower, yerr_upper], 
                fmt='none', ecolor='red', capsize=3)
    ax.set_title('Win Rate by Origin (Top 10 by Volume)')
    ax.set_ylabel('Win Rate')
    ax.set_xlabel('Origin')
    plt.xticks(rotation=45)
    plt.tight_layout()
    fig.savefig(OUTPUTS_FIGURES / 'win_rate_by_origin.png')
    plt.close()

def plot_win_rate_by_business_segment(segment_summary):
    """Bar chart of win rates by business segment."""
    if segment_summary.empty:
        return
    seg_data = segment_summary[segment_summary['segment_col'] == 'business_segment']
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.bar(seg_data['segment'], seg_data['win_rate'])
    yerr_lower = np.maximum(0, seg_data['win_rate'] - seg_data['win_ci_lower'])
    yerr_upper = np.maximum(0, seg_data['win_ci_upper'] - seg_data['win_rate'])
    ax.errorbar(seg_data['segment'], seg_data['win_rate'], 
                yerr=[yerr_lower, yerr_upper], 
                fmt='none', ecolor='red', capsize=3)
    ax.set_title('Win Rate by Business Segment')
    ax.set_ylabel('Win Rate')
    ax.set_xlabel('Business Segment')
    plt.xticks(rotation=45)
    plt.tight_layout()
    fig.savefig(OUTPUTS_FIGURES / 'win_rate_by_business_segment.png')
    plt.close()

def plot_win_rate_by_lead_behaviour_profile(segment_summary):
    """Bar chart of win rates by lead behaviour profile."""
    if segment_summary.empty:
        return
    prof_data = segment_summary[segment_summary['segment_col'] == 'lead_behaviour_profile']
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.bar(prof_data['segment'], prof_data['win_rate'])
    yerr_lower = np.maximum(0, prof_data['win_rate'] - prof_data['win_ci_lower'])
    yerr_upper = np.maximum(0, prof_data['win_ci_upper'] - prof_data['win_rate'])
    ax.errorbar(prof_data['segment'], prof_data['win_rate'], 
                yerr=[yerr_lower, yerr_upper], 
                fmt='none', ecolor='red', capsize=3)
    ax.set_title('Win Rate by Lead Behaviour Profile')
    ax.set_ylabel('Win Rate')
    ax.set_xlabel('Lead Behaviour Profile')
    plt.xticks(rotation=45)
    plt.tight_layout()
    fig.savefig(OUTPUTS_FIGURES / 'win_rate_by_lead_behaviour_profile.png')
    plt.close()

def plot_rep_volume_vs_win_rate(rep_summary):
    """Scatter plot of rep volume vs win rate."""
    if rep_summary.empty:
        return
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(rep_summary['n_mql'], rep_summary['win_rate'])
    for i, row in rep_summary.iterrows():
        ax.annotate(str(row['rep'])[:10], (row['n_mql'], row['win_rate']), fontsize=8)  # Truncate long names
    ax.set_title('Rep Volume vs Win Rate')
    ax.set_xlabel('Volume (N)')
    ax.set_ylabel('Win Rate')
    plt.tight_layout()
    fig.savefig(OUTPUTS_FIGURES / 'rep_volume_vs_win_rate.png')
    plt.close()

def plot_cohort_win_rate_over_time(cohort_summary):
    """Line chart of win rate over time."""
    if cohort_summary.empty:
        return
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(cohort_summary['month'].astype(str), cohort_summary['win_rate'], marker='o')
    ax.fill_between(cohort_summary['month'].astype(str), 
                    cohort_summary['win_rate_ci_lower'], 
                    cohort_summary['win_rate_ci_upper'], alpha=0.3)
    ax.set_title('Win Rate by Monthly Cohort')
    ax.set_ylabel('Win Rate')
    ax.set_xlabel('Month')
    plt.xticks(rotation=45)
    plt.tight_layout()
    fig.savefig(OUTPUTS_FIGURES / 'cohort_win_rate_over_time.png')
    plt.close()

def plot_routing_heatmap(routing_opp):
    """Bar chart of routing opportunities."""
    if routing_opp.empty:
        return
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(routing_opp['segment'], routing_opp['estimated_lift'])
    ax.set_title('Estimated Routing Lift by Segment')
    ax.set_ylabel('Lift')
    ax.set_xlabel('Segment')
    plt.xticks(rotation=45)
    plt.tight_layout()
    fig.savefig(OUTPUTS_FIGURES / 'routing_lift_by_segment.png')
    plt.close()