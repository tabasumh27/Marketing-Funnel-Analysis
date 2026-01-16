# Power BI Build Guide

This guide describes how to build a BI dashboard in Power BI using the curated datasets in `reports/dashboard_ready/`.

---

## 1. Load Data
- Go to **Home > Get Data > Text/CSV**
- Load all CSVs from `reports/dashboard_ready/`
- Confirm all tables are loaded with correct column types

## 2. Relationship Diagram
- If needed, relate tables using primary keys:
  - `mql_id` for lead-level tables
  - `month` for cohort tables
  - `segment_col`, `segment` for segment tables
- Use `bi_model_tables_manifest.csv` for recommended relationships

## 3. Measures to Create (DAX)
- **Observed Win Rate:**
  ```DAX
  observed_win_rate = DIVIDE(SUM(n_won), SUM(n_mql))
  ```
- **Engaged Rate:**
  ```DAX
  engaged_rate = DIVIDE(SUM(n_engaged), SUM(n_mql))
  ```
- **Weighted Win Rate (optional):**
  ```DAX
  weighted_win_rate = SUMX(Table, Table[n_won] * Table[weight]) / SUM(Table[n_mql] * Table[weight])
  ```

## 4. Visual Setup
- **Funnel Page:** KPI cards, funnel/bar chart, limitation callout
- **Segment Page:** Bar charts (win_rate by segment), table with n_mql, win_rate, CI
- **Trends Page:** Line chart (win_rate over time), bar (volume)
- **Rep Page:** Scatter (rep volume vs win_rate), matrix/heatmap (routing)
- **Lead Scoring:** Histogram (score), decile lift chart, table (score_band)
- **Filters:** origin, business_segment, lead_type, lead_behaviour_profile, month, score_band
- **Top N:** Use sorting/filtering to show top segments by volume

## 5. Error Bars / CI Bands
- Power BI does not natively support error bars for bar charts; workaround:
  - Add CI columns as additional series or use custom visuals
  - Alternatively, show CI in table visuals

## 6. Export
- Use **File > Export > PDF** and **File > Export > PowerPoint** for portfolio evidence
- Save screenshots to `outputs/bi_exports/powerbi_dashboard_screenshots/`
- Save exported PDF to `outputs/bi_exports/exported_pdf/`

---

## Portfolio Tips
- Reference limitation callouts and observed win rate in your dashboard narrative
- Use consistent color and layout for recruiter readability
- Document relationships and measures in your portfolio
