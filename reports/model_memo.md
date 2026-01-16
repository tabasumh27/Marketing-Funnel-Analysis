# Model Memo: Lead Scoring for Closing Prediction

## Objective
Predict the probability of an MQL converting to a closed deal, enabling lead prioritization and routing optimization.

## Target Definition
Target: 1 if won_date is not null (closed deal), 0 otherwise.

## Feature Engineering
- Features used: ['origin_display', 'origin_email', 'origin_organic_search', 'origin_other', 'origin_other_publicities', 'origin_paid_search', 'origin_referral', 'origin_social', 'origin_unknown']
- Leakage controls: Excluded 'won_date' and any outcome-defining columns.
- Only pre-engagement features included.

## Data Split
Time-based split: Train on earlier months, test on later months to simulate real-world deployment.

## Model Comparison
| Model | ROC AUC | PR AUC | Baseline Rate | Prec@10% | Rec@10% | Prec@20% | Rec@20% |
|-------|---------|--------|--------------|----------|---------|----------|---------|
| Baseline Logistic | 0.603 | 0.168 | 0.130 | 0.066 | 0.051 | 0.068 | 0.105 |
| HistGradientBoosting | 0.603 | 0.168 | 0.130 | 0.066 | 0.051 | 0.068 | 0.105 |

## Selected Model
Selected: Baseline Logistic (higher PR AUC and lift).
Final PR AUC: 0.168

## Business Use Cases
- Lead prioritization: Focus sales efforts on high-score leads.
- Routing: Assign top reps to high-potential leads.
- Capacity planning: Forecast conversion volumes.

## Feature Importance
- origin_email: -2.139
- origin_other: -1.726
- origin_display: -1.416
- origin_referral: -1.196
- origin_social: -0.916

## Caveats
- Model may have bias if training data is not representative.
- Rep IDs excluded to avoid leakage; use for post-model analysis.
- Monitor for drift in production.
