# Tableau Build Guide

This guide describes how to build a BI dashboard in Tableau using the curated datasets in `reports/dashboard_ready/`.

---

## 1. Connect Data
- Go to **Data > New Data Source > Text File**
- Load all CSVs from `reports/dashboard_ready/`
- Confirm all tables are loaded with correct column types

## 2. Data Relationships
- Use **Data > Relationships** to relate tables by primary keys:
  - `mql_id` for lead-level tables
  - `month` for cohort tables
  - `segment_col`, `segment` for segment tables
- Reference `bi_model_tables_manifest.csv` for recommended relationships

## 3. Calculated Fields
- **Observed Win Rate:**
  ```Tableau
  SUM([n_won]) / SUM([n_mql])
  ```
- **Engaged Rate:**
  ```Tableau
  SUM([n_engaged]) / SUM([n_mql])
  ```
- **Weighted Win Rate (optional):**
  ```Tableau
  WINDOW_SUM([n_won] * [weight]) / WINDOW_SUM([n_mql] * [weight])
  ```

## 4. Dashboard Assembly
- **Funnel Page:** KPI cards, funnel/bar chart, limitation callout
- **Segment Page:** Bar charts (win_rate by segment), table with n_mql, win_rate, CI
- **Trends Page:** Line chart (win_rate over time), bar (volume)
- **Rep Page:** Scatter (rep volume vs win_rate), matrix/heatmap (routing)
- **Lead Scoring:** Histogram (score), decile lift chart, table (score_band)
- **Filters:** origin, business_segment, lead_type, lead_behaviour_profile, month, score_band
- **Top N:** Use sorting/filtering to show top segments by volume

## 5. Error Bars / CI Bands
- Tableau supports reference lines and bands; add CI columns as reference bands or show in tables

## 6. Export
- Use **File > Export as PDF** and **Dashboard > Export Image** for portfolio evidence
- Save screenshots to `outputs/bi_exports/tableau_dashboard_screenshots/`
- Save exported PDF to `outputs/bi_exports/exported_pdf/`

---

## Portfolio Tips
- Reference limitation callouts and observed win rate in your dashboard narrative
- Use consistent color and layout for recruiter readability
- Document relationships and measures in your portfolio
