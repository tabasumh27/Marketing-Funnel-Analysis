import pandas as pd
from pathlib import Path

SRC = Path('outputs/tables')
DST = Path('reports/dashboard_ready')
DST.mkdir(parents=True, exist_ok=True)

# Funnel overview
funnel = pd.read_csv(SRC / 'funnel_overview.csv')
funnel.columns = [c.lower().replace(' ', '_') for c in funnel.columns]
funnel.to_csv(DST / 'bi_funnel_overview.csv', index=False)

# Funnel by segment
segments = ['origin', 'business_segment', 'lead_type', 'lead_behaviour_profile']
seg_frames = []
for seg in segments:
    df = pd.read_csv(SRC / f'segment_summary_{seg}.csv')
    df.columns = [c.lower().replace(' ', '_') for c in df.columns]
    seg_frames.append(df)
seg_all = pd.concat(seg_frames, ignore_index=True)
seg_all.to_csv(DST / 'bi_funnel_by_segment.csv', index=False)

# Cohort summary
cohort = pd.read_csv(SRC / 'cohort_monthly_summary.csv')
cohort.columns = [c.lower().replace(' ', '_') for c in cohort.columns]
cohort.to_csv(DST / 'bi_cohort_summary.csv', index=False)

# Rep summary
if (SRC / 'rep_summary_sdr.csv').exists():
    rep = pd.read_csv(SRC / 'rep_summary_sdr.csv')
    rep.columns = [c.lower().replace(' ', '_') for c in rep.columns]
    rep.to_csv(DST / 'bi_rep_summary.csv', index=False)

# Routing opportunity
routing_path = SRC / 'routing_opportunity_sdr_x_segment.csv'
if routing_path.exists() and routing_path.stat().st_size > 0:
    try:
        routing = pd.read_csv(routing_path)
        routing.columns = [c.lower().replace(' ', '_') for c in routing.columns]
        routing.to_csv(DST / 'bi_routing_opportunity.csv', index=False)
    except pd.errors.EmptyDataError:
        pass

# Lead scores
lead_scores = pd.read_csv(SRC / 'lead_scores.csv')
lead_scores.columns = [c.lower().replace(' ', '_') for c in lead_scores.columns]
lead_scores.to_csv(DST / 'bi_lead_scores.csv', index=False)
