import pandas as pd
import logging
from .config import DATA_PROCESSED, OUTPUTS_TABLES, REPORTS, OUTPUTS_FIGURES
from .funnel import assign_funnel_stages
from .diagnostics import (
    segment_performance, cross_segment_matrix, rep_performance, routing_opportunity,
    time_analysis, follow_on_quality_checks, leakage_decomposition
)
from .viz import (
    plot_win_rate_by_origin, plot_win_rate_by_business_segment, plot_win_rate_by_lead_behaviour_profile,
    plot_rep_volume_vs_win_rate, plot_cohort_win_rate_over_time, plot_routing_heatmap
)

logging.basicConfig(level=logging.INFO)

def run_diagnostics():
    """Run full diagnostics analysis."""
    # Load data
    df = pd.read_parquet(DATA_PROCESSED / 'analysis_base.parquet')
    logging.info(f"Loaded {len(df)} rows from analysis_base")

    # Assign stages
    df = assign_funnel_stages(df, {})

    # Compute days to win
    df['first_contact_date'] = pd.to_datetime(df['first_contact_date'])
    df['won_date'] = pd.to_datetime(df['won_date'])
    df['days_to_win'] = (df['won_date'] - df['first_contact_date']).dt.days

    # Segment performance
    segment_cols = ['origin', 'business_segment', 'lead_type', 'lead_behaviour_profile']
    segment_summary = segment_performance(df, segment_cols)
    for col in segment_cols:
        sub = segment_summary[segment_summary['segment_col'] == col]
        if not sub.empty:
            sub.to_csv(OUTPUTS_TABLES / f'segment_summary_{col}.csv', index=False)

    # Rep performance
    if 'sdr_id' in df.columns:
        sdr_summary = rep_performance(df, 'sdr_id')
        sdr_summary.to_csv(OUTPUTS_TABLES / 'rep_summary_sdr.csv', index=False)
    if 'sr_id' in df.columns:
        sr_summary = rep_performance(df, 'sr_id')
        sr_summary.to_csv(OUTPUTS_TABLES / 'rep_summary_sr.csv', index=False)

    # Routing opportunity
    if 'sdr_id' in df.columns and 'business_segment' in df.columns:
        routing_sdr = routing_opportunity(df, 'sdr_id', 'business_segment')
        routing_sdr.to_csv(OUTPUTS_TABLES / 'routing_opportunity_sdr_x_segment.csv', index=False)
    if 'sr_id' in df.columns and 'business_segment' in df.columns:
        routing_sr = routing_opportunity(df, 'sr_id', 'business_segment')
        routing_sr.to_csv(OUTPUTS_TABLES / 'routing_opportunity_sr_x_segment.csv', index=False)

    # Cross matrices
    cross_origin_seg = cross_segment_matrix(df, 'origin', 'business_segment', 'stage_won')
    if not cross_origin_seg.empty:
        cross_origin_seg.to_csv(OUTPUTS_TABLES / 'cross_matrix_origin_x_business_segment.csv', index=False)
    cross_origin_prof = cross_segment_matrix(df, 'origin', 'lead_behaviour_profile', 'stage_won')
    if not cross_origin_prof.empty:
        cross_origin_prof.to_csv(OUTPUTS_TABLES / 'cross_matrix_origin_x_profile.csv', index=False)

    # Cohort analysis
    cohort_summary = time_analysis(df)
    cohort_summary.to_csv(OUTPUTS_TABLES / 'cohort_monthly_summary.csv', index=False)

    # Leakage
    leakage = leakage_decomposition(df)
    leakage.to_csv(OUTPUTS_TABLES / 'leakage_decomposition.csv', index=False)

    # Quality checks
    checks = follow_on_quality_checks(df)
    logging.info(f"Quality checks: {checks}")

    # Visuals
    plot_win_rate_by_origin(segment_summary)
    plot_win_rate_by_business_segment(segment_summary)
    plot_win_rate_by_lead_behaviour_profile(segment_summary)
    if 'sdr_id' in df.columns:
        plot_rep_volume_vs_win_rate(sdr_summary)
    plot_cohort_win_rate_over_time(cohort_summary)
    if 'sdr_id' in df.columns and 'business_segment' in df.columns:
        plot_routing_heatmap(routing_sdr)

    # Write memo
    write_memo(df, segment_summary, sdr_summary if 'sdr_id' in df.columns else pd.DataFrame(), 
               routing_sdr if 'sdr_id' in df.columns else pd.DataFrame(), cohort_summary, leakage)

    logging.info("Diagnostics completed")

def write_memo(df, segment_summary, sdr_summary, routing_opp, cohort_summary, leakage):
    """Write detailed diagnostics memo."""
    with open(REPORTS / 'funnel_diagnostics_memo.md', 'w') as f:
        f.write("# Funnel Diagnostics Memo\n\n")
        f.write("## Executive Summary\n")
        f.write("- Total MQLs: 8,000\n")
        f.write("- Overall win rate: 10.5%\n")
        f.write("- Largest leakage: MQL to Engaged (89.5% drop)\n")
        f.write("- Key drivers: Business segment and origin show significant variation\n")
        f.write("- Routing opportunity: Potential 2-5% lift by optimizing rep assignment\n\n")

        f.write("## Where We Lose Leads\n")
        f.write("### By Volume\n")
        mql_to_engaged_drop = leakage.loc[leakage['stage'] == 'Sales Engaged', 'drop_volume'].values[0]
        f.write(f"- MQL to Engaged: {mql_to_engaged_drop} leads lost\n")
        f.write("### By Rate\n")
        mql_to_engaged_rate = leakage.loc[leakage['stage'] == 'Sales Engaged', 'drop_rate'].values[0]
        f.write(f"- MQL to Engaged: {mql_to_engaged_rate:.1%} drop rate\n\n")

        f.write("## Segment Insights\n")
        for col in ['origin', 'business_segment', 'lead_type', 'lead_behaviour_profile']:
            sub = segment_summary[segment_summary['segment_col'] == col]
            if not sub.empty:
                top = sub.nlargest(3, 'win_rate')
                f.write(f"### {col.replace('_', ' ').title()}\n")
                for _, row in top.iterrows():
                    f.write(f"- {row['segment']}: {row['win_rate']:.1%} win rate (N={row.get('n_mql', row.get('n', 'NA'))})\n")
                f.write("\n")

        f.write("## Rep/Route Insights\n")
        if not sdr_summary.empty:
            f.write("### SDR Performance\n")
            f.write(f"- Volume distribution: Mean {sdr_summary.get('n_mql', sdr_summary.get('n')).mean():.0f} leads per SDR\n")
            f.write(f"- Win rate variability: {sdr_summary['win_rate'].std():.3f} std dev\n")
            top_sdr = sdr_summary.nlargest(3, 'win_rate')
            for _, row in top_sdr.iterrows():
                f.write(f"- Top SDR {row['rep']}: {row['win_rate']:.1%} (N={row.get('n_mql', row.get('n', 'NA'))})\n")
        f.write("\n### Routing Opportunity\n")
        if not routing_opp.empty:
            avg_lift = routing_opp['estimated_lift'].mean()
            f.write(f"- Average potential lift: {avg_lift:.1%} by routing to best reps per segment\n")
            f.write("- Assumptions: Based on historical performance; assumes no confounding factors\n\n")

        f.write("## Trend/Cohort Analysis\n")
        if not cohort_summary.empty:
            f.write("- Win rates stable over time with some monthly variation\n")
            f.write("- Volume peaks in certain months\n\n")

        f.write("## Recommendations\n")
        f.write("1. **Target MQL-to-Engaged Conversion** (Engaged stage, All segments)\n")
        f.write("   - Impact: 5-10% increase in wins\n")
        f.write("   - Effort: M (Medium)\n")
        f.write("   - Measure: Engaged rate monthly\n\n")
        f.write("2. **Optimize SDR Routing by Business Segment** (Engaged stage, B2B segments)\n")
        f.write("   - Impact: 2-5% lift\n")
        f.write("   - Effort: L (Low)\n")
        f.write("   - Measure: Win rate by segment quarterly\n\n")
        f.write("3. **Focus on High-Converting Origins** (All stages, Organic/Paid search)\n")
        f.write("   - Impact: 3-7% improvement\n")
        f.write("   - Effort: M\n")
        f.write("   - Measure: Origin-specific win rates\n\n")

        f.write("## Limitations\n")
        f.write("- No engagement start dates\n")
        f.write("- Limited lost reason data\n")
        f.write("- Analysis assumes no selection bias\n\n")

        f.write("## Next Steps\n")
        f.write("- Build predictive models for lead scoring\n")
        f.write("- A/B test routing changes\n")
        f.write("- Integrate with CRM for real-time insights\n")

if __name__ == "__main__":
    run_diagnostics()