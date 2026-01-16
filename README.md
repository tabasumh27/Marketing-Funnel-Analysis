# Marketing Funnel Analysis

## Overview
This repository contains a comprehensive analysis of the marketing-to-sales funnel using Brazilian e-commerce data. The project follows a structured analytics workflow from data ingestion to diagnostics and recommendations.

## Project Structure
- `data/raw/`: Raw CSV files
- `data/processed/`: Cleaned and merged datasets
- `src/`: Python modules for analysis
- `outputs/tables/`: Analysis results in CSV format
- `outputs/figures/`: Visualizations
- `reports/`: Documentation and memos

## Setup
```bash
make setup
make ingest
make audit
make build
make funnel
make diagnostics
```

## Phase 3: Diagnostics & Recommendations
### Key Insights

- **Funnel Stages**: Only MQLs, Sales Engaged, and Won are present. Lost outcomes are not observed in the dataset.
- **Data Limitation**: No lost date/status; all non-won leads are simply not observed as lost. Segment rates use full MQL denominator and missing values are shown as 'Unknown'.

### Recommendations
1. **Target MQL-to-Engaged Conversion**: Focus on improving sales engagement processes
2. **Optimize SDR Routing**: Assign top-performing SDRs to high-value business segments
3. **Segment-Specific Strategies**: Tailor lead nurturing by origin and behavior profile

See `reports/funnel_diagnostics_memo.md` for detailed analysis and `outputs/tables/` for dashboard-ready data.

## Phase 4: Closing Prediction Model
### Key Metrics
- Selected Model: Baseline Logistic Regression
- PR AUC: 0.168 (time-based split)
- Features: Origin (one-hot encoded, 9 features)
- Leakage Controls: Excluded outcome-defining columns; only pre-engagement features

### How to Run
```bash
make model
```

### Outputs
- `outputs/tables/lead_scores.csv`: Scores and bands for all leads
- `outputs/tables/model_metrics.csv`: Model performance comparison
- `outputs/figures/roc_curve.png`: Evaluation curves
- `reports/model_memo.md`: Detailed model documentation

## How to Review This Project
- Fastest path: run `make dashboard` and open the Streamlit dashboard in your browser
- All curated BI datasets are in `reports/dashboard_ready/`
- Key memos: see `reports/model_memo.md` and `reports/funnel_diagnostics_memo.md`
- All outputs and figures are in `outputs/tables/` and `outputs/figures/`
- For screenshots, see `outputs/figures/dashboard_*.png` (if generated)

## BI Dashboard
- BI tool: Power BI or Tableau (see docs/powerbi_build_guide.md and docs/tableau_build_guide.md)
- Data source: curated CSVs in reports/dashboard_ready/
- To reproduce: follow build guide for your tool, load all BI-ready CSVs, and assemble visuals per dashboard spec
- Exported screenshots and PDF: see outputs/bi_exports/
- Portfolio evidence: dashboard pack enables fast, recruiter-friendly review

## Portfolio Artifacts
- To generate a portable, static HTML report for review:

```bash
make portfolio-html
```
- Open `reports/portfolio_dashboard.html` in any browser (no server required).
- All tables and plots are embedded; no localhost references.
- Funnel section is defensible and cannot be misread as 100% Engaged→Won.

## Key Takeaways
- Funnel leakage is concentrated at the engagement stage (89.5% drop-off)
- Segment and rep routing optimization can yield measurable lift (2–5%)
- Lead scoring model achieves PR AUC ~0.168 using only early-stage features
- All analysis is reproducible and code-driven; no proprietary BI tools required
- Dashboard and curated datasets are ready for direct review by hiring managers