import pandas as pd
import streamlit as st
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

DATA_DIR = Path('outputs/tables')
FIG_DIR = Path('outputs/figures')
BI_DIR = Path('reports/dashboard_ready')

st.set_page_config(page_title="Marketing Funnel Portfolio Dashboard", layout="wide")
st.title("Marketing Funnel Portfolio Dashboard")

# Sidebar controls
st.sidebar.header("Controls")
min_n = st.sidebar.slider("Minimum N for segment display", min_value=1, max_value=200, value=50)

def safe_read_csv(path):
    try:
        return pd.read_csv(path)
    except (pd.errors.EmptyDataError, FileNotFoundError):
        return pd.DataFrame()

st.header("1. Funnel Overview")
st.markdown("""
<div style='background-color:#fff3cd;border-left:6px solid #ffecb5;padding:12px;margin-bottom:16px;'>
<b>Data availability warning:</b> <br>
The Olist closed_deals dataset contains only WON outcomes (842 rows). Losses are not present. SDR/SR assignment is only observed for won deals in this dataset. <br>
<b>Therefore, Engaged→Won conversion is not meaningful and should not be interpreted as 100%.</b>
</div>
""", unsafe_allow_html=True)

# Show only MQL, Closed Won, observed win rate with 95% CI
funnel = safe_read_csv(DATA_DIR / 'funnel_overview.csv')
if not funnel.empty:
    mql_count = funnel.loc[funnel['stage_name'] == 'MQL Created', 'count'].values[0]
    won_count = funnel.loc[funnel['stage_name'] == 'Won', 'count'].values[0]
    win_rate = won_count / mql_count if mql_count > 0 else 0
    from statsmodels.stats.proportion import proportion_confint
    ci_low, ci_up = proportion_confint(won_count, mql_count, method='wilson')
    funnel_table = pd.DataFrame({
        'Metric': ['MQLs', 'Closed Won', 'Observed Win Rate', '95% CI'],
        'Value': [mql_count, won_count, f"{win_rate:.2%}", f"[{ci_low:.2%}, {ci_up:.2%}]"]
    })
    st.subheader("Funnel Summary")
    st.dataframe(funnel_table)
    st.markdown("*Observed win rate is among all MQLs. Losses and true Engaged→Won conversion are not available in this dataset.*")
if (FIG_DIR / 'stage_counts.png').exists():
    st.image(str(FIG_DIR / 'stage_counts.png'))

with st.expander("Stage Definitions"):
    st.write("""
    - **MQLs**: All marketing qualified leads (MQLs).
    - **Closed Won**: MQLs with a closed deal (won_date present).
    - **Engaged**: Not shown; only observed for won deals, not meaningful for conversion.
    - **Lost**: Not present; dataset does not contain reliable lost indicator.
    """)

# Segment Diagnostics
st.header("2. Segment Diagnostics")
for seg in ['origin', 'business_segment', 'lead_type', 'lead_behaviour_profile']:
    st.subheader(f"Segment: {seg}")
    seg_df = safe_read_csv(DATA_DIR / f'segment_summary_{seg}.csv')
    if not seg_df.empty:
        seg_df = seg_df.replace({None: "Unknown", pd.NA: "Unknown"}).fillna("Unknown")
        seg_df = seg_df[seg_df.get('n_mql', 0) >= min_n] if 'n_mql' in seg_df else seg_df
        st.dataframe(seg_df)
        st.markdown("*Caveat: win_rate is observed win among MQLs; dataset includes only wins, not losses.*")
    fig_path = FIG_DIR / f'win_rate_by_{seg}.png'
    if fig_path.exists():
        st.image(str(fig_path))

# Rep & Routing Insights
st.header("3. Rep & Routing Insights")
sdr_df = safe_read_csv(DATA_DIR / 'rep_summary_sdr.csv')
if not sdr_df.empty:
    st.subheader("SDR Summary")
    st.dataframe(sdr_df)
routing_df = safe_read_csv(DATA_DIR / 'routing_opportunity_sdr_x_segment.csv')
if not routing_df.empty:
    st.subheader("Routing Opportunity by Segment")
    st.dataframe(routing_df)
    if (FIG_DIR / 'routing_lift_by_segment.png').exists():
        st.image(str(FIG_DIR / 'routing_lift_by_segment.png'))

# Lead Scoring
st.header("4. Lead Scoring")
lift = safe_read_csv(DATA_DIR / 'decile_lift_table.csv')
st.dataframe(lift)
st.subheader("Scoring Table (filter by segment)")
lead_scores = safe_read_csv(DATA_DIR / 'lead_scores.csv')
lead_scores = lead_scores.replace({None: "Unknown", pd.NA: "Unknown"}).fillna("Unknown")
st.subheader("Score Distribution")
if not lead_scores.empty and 'score' in lead_scores:
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.histplot(lead_scores['score'], bins=30, ax=ax)
    st.pyplot(fig)
else:
    st.warning("No lead scores available.")
st.subheader("Top Decile Performance")
lift = safe_read_csv(DATA_DIR / 'decile_lift_table.csv')
lift = lift.replace({None: "Unknown", pd.NA: "Unknown"}).fillna("Unknown")
st.dataframe(lift)
st.subheader("Scoring Table (filter by segment)")
if not lead_scores.empty and 'origin' in lead_scores:
    origins = lead_scores['origin'].dropna().astype(str).unique()
    origins_str = sorted(origins)
    seg_filter = st.selectbox("Filter by origin", ['All'] + origins_str)
    if seg_filter != 'All':
        st.dataframe(lead_scores[lead_scores['origin'].astype(str) == seg_filter])
    else:
        st.dataframe(lead_scores)
else:
    st.warning("No lead scores or origin data available.")

# Model Summary
st.header("5. Model Summary")
metrics = safe_read_csv(DATA_DIR / 'model_metrics.csv')
metrics = metrics.replace({None: "Unknown", pd.NA: "Unknown"}).fillna("Unknown")
st.subheader("Key Metrics")
st.dataframe(metrics)
st.write("**PR AUC, ROC AUC, Precision@K, Recall@K, and baseline positive rate are shown. Precision/recall at default threshold omitted to avoid misleading results.**")
if (FIG_DIR / 'roc_curve.png').exists():
    st.image(str(FIG_DIR / 'roc_curve.png'))
if (FIG_DIR / 'pr_curve.png').exists():
    st.image(str(FIG_DIR / 'pr_curve.png'))
if (FIG_DIR / 'calibration_curve.png').exists():
    st.image(str(FIG_DIR / 'calibration_curve.png'))
if (FIG_DIR / 'lift_chart.png').exists():
    st.image(str(FIG_DIR / 'lift_chart.png'))
if (FIG_DIR / 'feature_importance.png').exists():
    st.image(str(FIG_DIR / 'feature_importance.png'))

st.markdown("---")
st.write("Portfolio dashboard generated from reproducible outputs. For details, see memos in /reports.")
st.markdown("*Data limitations: No lost outcomes; only MQLs and closed wins are observed. Model limitations: Early-stage features only; scores are for ranking, not absolute probability. All missing values shown as 'Unknown'.*")