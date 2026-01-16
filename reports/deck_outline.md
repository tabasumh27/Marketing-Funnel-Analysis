# Slide Deck Outline

---
## 1. Title & Context
- Objective: Introduce the project, business problem, and dataset
- Visuals: outputs/figures/dashboard_title.png (optional)
- Bullets:
  - Brazilian e-commerce marketing funnel analysis
  - 8,000 MQLs, multi-stage sales process
  - Goal: diagnose conversion drivers, optimize lead scoring
  - Data: raw CSVs, processed tables, reproducible pipeline
- Speaker Notes:
  - Welcome, this deck summarizes a full-funnel analytics project for B2B e-commerce
  - The dataset covers 8,000 marketing qualified leads and their journey through sales
  - All analysis is code-driven and reproducible

---
## 2. Funnel Definition
- Objective: Clarify funnel stages, rules, and time windows
- Visuals: outputs/figures/stage_counts.png, outputs/tables/funnel_overview.csv
- Bullets:
  - Stages: MQL Created, Sales Engaged, Won, Lost
  - Counting: unique mql_id, sequential progression
  - Time windows: 30/60/90-day conversion
  - Attribution: earliest won per MQL, left join
- Speaker Notes:
  - Funnel stages are defined using actual columns, with robust join logic
  - Time windows reflect typical sales cycles
  - Attribution and duplicates handled per audit

---
## 3. Baseline Funnel Performance
- Objective: Show conversion rates and leakage points
- Visuals: outputs/figures/conversion_rates.png, outputs/tables/leakage_decomposition.csv
- Bullets:
  - 89.5% drop-off at engagement stage
  - Overall win rate: 10.5%
  - Largest leakage: MQL to Engaged
  - Drop-off decomposition by stage
- Speaker Notes:
  - The biggest loss occurs before sales engagement
  - Conversion rates are calculated sequentially
  - Leakage decomposition quantifies volume and rate

---
## 4. Segment Insights
- Objective: Highlight best/worst performing segments
- Visuals: outputs/figures/win_rate_by_origin.png, outputs/figures/win_rate_by_business_segment.png
- Bullets:
  - Segment win rates vary widely
  - Top origins: unknown (16.3%), paid_search (12.3%), organic_search (11.8%)
  - Top business segments: 100% win rate for some, but small N
  - Min_n filtering applied for reliability
- Speaker Notes:
  - Segment analysis reveals actionable differences
  - Only segments with sufficient N are shown
  - Segment tables and charts support targeting

---
## 5. Time/Cohort Trend View
- Objective: Show conversion trends over time
- Visuals: outputs/figures/cohort_win_rate_over_time.png, outputs/tables/cohort_monthly_summary.csv
- Bullets:
  - Win rates stable, some monthly variation
  - Volume peaks in certain months
  - Cohort analysis supports forecasting
- Speaker Notes:
  - Cohort analysis tracks conversion by MQL creation month
  - Trends inform capacity planning and seasonality

---
## 6. Rep & Routing Insights
- Objective: Show rep performance and routing opportunity
- Visuals: outputs/figures/rep_volume_vs_win_rate.png, outputs/figures/routing_lift_by_segment.png
- Bullets:
  - SDR win rate variability
  - Routing optimization could yield 2–5% lift
  - Top reps identified by segment
- Speaker Notes:
  - Rep-level analysis supports targeted coaching and routing
  - Routing lift is estimated from historical performance

---
## 7. Predictive Model Summary
- Objective: Summarize model, metrics, and limitations
- Visuals: outputs/figures/roc_curve.png, outputs/figures/pr_curve.png, outputs/figures/feature_importance.png
- Bullets:
  - Baseline logistic regression, PR AUC ~0.168
  - Only early-stage features used (origin)
  - Model for ranking/prioritization, not absolute prediction
  - Feature importance: origin most predictive
- Speaker Notes:
  - Model is intentionally conservative to prevent leakage
  - PR AUC reflects limited signal; model is for prioritization
  - Feature importance guides targeting

---
## 8. Lead Scoring Operationalization
- Objective: Show how scores/bands are used
- Visuals: outputs/figures/lift_chart.png, outputs/tables/lead_scores.csv
- Bullets:
  - Scores assigned to all leads
  - Bands: High/Med/Low via quantiles
  - Top decile conversion rate shown
  - Used for prioritization and routing
- Speaker Notes:
  - Lead scores are exported for all MQLs
  - Score bands enable operational targeting
  - Lift chart shows value of ranking

---
## 9. Recommendations
- Objective: Present prioritized action plan
- Visuals: outputs/tables/segment_summary_origin.csv, outputs/tables/routing_opportunity_sdr_x_segment.csv
- Bullets:
  - Target MQL-to-Engaged conversion
  - Optimize SDR routing by segment
  - Focus on high-converting origins
  - Each rec includes impact, effort, measurement
- Speaker Notes:
  - Recommendations are data-driven and prioritized
  - Each action is linked to a measurement plan

---
## 10. Limitations & Next Steps
- Objective: Address caveats and future work
- Visuals: outputs/figures/calibration_curve.png (optional)
- Bullets:
  - Limited engagement/lost reason data
  - Model bias risk, monitor drift
  - Next: predictive modeling, A/B tests, CRM integration
- Speaker Notes:
  - Limitations are transparent; next steps are actionable
  - Future work includes model refinement and operational pilots
