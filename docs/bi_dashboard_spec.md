# BI Dashboard Spec

This spec describes the recommended dashboard structure for Power BI or Tableau using the curated datasets in `reports/dashboard_ready/`.

---

## Page 1: Funnel Overview
- **Visuals:**
  - KPI cards: Total MQLs, Observed Wins, Observed Win Rate, 95% CI
  - Funnel chart (MQL → Observed Wins) or bar chart
  - Drop-off decomposition (optional)
  - Limitation callout: losses not observed
- **Filters:** month, origin, business_segment, lead_type, lead_behaviour_profile

## Page 2: Segment Diagnostics
- **Visuals:**
  - Bar charts: win_rate by origin (top N by volume), business_segment, lead_type, behaviour_profile
  - Table: segments with n_mql, win_rate, CI
- **Filters:** origin, business_segment, lead_type, lead_behaviour_profile, month

## Page 3: Trends / Cohorts
- **Visuals:**
  - Line chart: observed win rate over time (monthly)
  - Bar chart: volume over time
- **Filters:** month, origin, business_segment, lead_type, lead_behaviour_profile

## Page 4: Rep & Routing (optional)
- **Visuals:**
  - Scatter: rep volume vs win_rate (min_n filter)
  - Matrix/heatmap: routing opportunity by rep x segment (if readable)
- **Filters:** rep, segment, month

## Page 5: Lead Scoring (Model Output)
- **Visuals:**
  - Histogram: score distribution
  - Decile lift chart (10 bins)
  - Table: leads with score_band filters
- **Filters:** score_band, origin, business_segment, lead_type, lead_behaviour_profile, month

---

## Global Slicers/Filters
- origin, business_segment, lead_type, lead_behaviour_profile, month, score_band

---

## Visual/Field Mapping
- All rates use full MQL denominator
- All segmentation fields use "Unknown" for missing/nulls
- All date columns are ISO format (YYYY-MM-DD)
- Decile bins are 1–10
- win_rate is "observed win among MQLs" (not true conversion)
- Limitation callout should be visible on Funnel page

---

## Portfolio Evidence
- Export dashboard screenshots and PDF to outputs/bi_exports/
- Reference these in README and portfolio guides
