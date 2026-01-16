# CHANGELOG

## 2026-01-15: Dashboard Correctness Fixes

### What was wrong
- Dashboard showed impossible results: Sales Engaged = Won, Lost = 0; segment win rates = 1.0; decile table had <10 bins; model metrics misleading (precision=0 for stronger model); None/NaN values shown.
- Funnel logic included a Lost stage not supported by the data.
- Segment tables used incorrect denominators and dropped missing values.
- Model metrics penalized stronger model due to thresholding.
- Decile binning did not produce 10 bins.
- Dashboard and docs did not explain data limitations.

### What was fixed
- Removed Lost stage from funnel logic, tables, plots, and dashboard.
- Updated segment performance to use full MQL denominator, always show n_mql/n_engaged/n_won, and fill missing with 'Unknown'.
- Model metrics now report ROC AUC, PR AUC, Precision@K, Recall@K, and baseline positive rate.
- Decile binning uses rank-based approach to ensure 10 bins.
- Dashboard replaces None/NaN with 'Unknown' and adds footnotes for data/model limitations.
- Updated funnel_spec.md and README.md to clarify stage definitions and limitations.

### How to verify
- Run: `make build && make funnel && make diagnostics && make model && make dashboard`
- Confirm:
  - Funnel stages are MQL, Engaged, Won (no Lost)
  - Segment win rates are plausible and denominators correct
  - Decile table has 10 bins
  - Dashboard shows 'Unknown' for missing
  - Model summary emphasizes PR AUC, ROC AUC, Precision@K, Recall@K
  - Docs explain data limitations
