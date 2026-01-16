# Interview Talking Points

## 1. Defining Funnel & Preventing Metric Ambiguity (STAR)
- Situation: Faced a complex B2B marketing funnel with ambiguous stage definitions
- Task: Needed to create defensible, reproducible funnel metrics
- Action: Audited raw data, defined stages using actual columns, documented rules and time windows
- Result: Delivered clear funnel metrics, enabling reliable conversion analysis and stakeholder trust

## 2. Diagnosing Conversion Drivers with Uncertainty Controls
- Situation: Conversion rates varied widely across segments and reps
- Task: Identify strongest drivers and quantify uncertainty
- Action: Built segment and rep analyses with min_n filtering and Wilson confidence intervals
- Result: Pinpointed actionable segments and routing opportunities, with robust statistical support

## 3. Building a Model Responsibly Despite Weak Signal
- Situation: Early-stage features limited predictive power (PR AUC ~0.168)
- Task: Develop a lead scoring model without leakage
- Action: Excluded outcome-defining columns, used time-based split, evaluated with PR AUC and lift
- Result: Produced a ranking model for prioritization, communicated limitations and ethical caveats

## 4. Translating Insights into Action Plan & Measurement
- Situation: Needed to move from analysis to business impact
- Task: Create prioritized recommendations with measurement plans
- Action: Linked each recommendation to a stage, segment, impact estimate, and metric
- Result: Enabled targeted interventions and ongoing measurement for sales and marketing teams
