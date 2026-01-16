# BI Data Dictionary

This document describes the curated BI datasets in `reports/dashboard_ready/` for use in Power BI or Tableau.

---

## bi_funnel_overview.csv
- **Grain:** One row per funnel stage
- **Primary Keys:** stage_name
- **Columns:**
  - stage_name: Funnel stage (MQL Created, Sales Engaged, Won)
  - count: Number of leads at this stage
  - conversion_from_prev_pct: % conversion from previous stage
  - conversion_from_stage1_pct: % conversion from MQLs
- **Caveats:** Losses not observed; Engaged→Won conversion not meaningful
- **Refresh:** Regenerated with each pipeline run

## bi_funnel_by_segment.csv
- **Grain:** One row per segment per segment_col
- **Primary Keys:** segment_col, segment
- **Columns:**
  - n_mql: Number of MQLs in segment
  - n_engaged: Number engaged
  - n_won: Number won
  - engaged_rate: n_engaged / n_mql
  - win_rate: n_won / n_mql
  - engaged_ci_lower, engaged_ci_upper: 95% CI for engaged_rate
  - win_ci_lower, win_ci_upper: 95% CI for win_rate
  - median_time_to_win, p75_time_to_win: Days to win
- **Caveats:** win_rate is observed win among MQLs; losses not present
- **Refresh:** Regenerated with each pipeline run

## bi_lead_scores.csv
- **Grain:** One row per MQL
- **Primary Keys:** mql_id
- **Columns:**
  - mql_id: Lead ID
  - origin, business_segment, lead_type, lead_behaviour_profile: Segmentation fields ("Unknown" if missing)
  - stage_mql, stage_engaged, stage_won: Boolean flags
  - score: Model score
  - score_band: Low/Med/High
- **Caveats:** Only wins observed; losses not present
- **Refresh:** Regenerated with each pipeline run

## bi_rep_summary.csv
- **Grain:** One row per rep
- **Primary Keys:** rep
- **Columns:**
  - n_mql: Number of MQLs assigned
  - engaged_rate: n_engaged / n_mql
  - win_rate: n_won / n_mql
  - engaged_ci_lower, engaged_ci_upper: 95% CI for engaged_rate
  - win_ci_lower, win_ci_upper: 95% CI for win_rate
- **Caveats:** Only wins observed; losses not present
- **Refresh:** Regenerated with each pipeline run

## bi_cohort_summary.csv
- **Grain:** One row per month
- **Primary Keys:** month
- **Columns:**
  - mql_count: Number of MQLs in month
  - engaged_rate, win_rate: Rates for month
  - median_time_to_win: Days to win
  - engaged_rate_ci_lower, engaged_rate_ci_upper: 95% CI for engaged_rate
  - win_rate_ci_lower, win_rate_ci_upper: 95% CI for win_rate
- **Caveats:** Only wins observed; losses not present
- **Refresh:** Regenerated with each pipeline run

---

**General Notes:**
- All segmentation fields use "Unknown" for missing/nulls
- All date columns are ISO format (YYYY-MM-DD)
- All rates are computed using full MQL denominator
- Decile bins in lift tables are 1–10
