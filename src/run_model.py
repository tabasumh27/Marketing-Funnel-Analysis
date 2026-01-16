import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import logging
from .config import DATA_PROCESSED, OUTPUTS_TABLES, REPORTS, OUTPUTS_FIGURES
from .funnel import assign_funnel_stages
from .modeling import (
    build_model_dataset, split_data, train_baseline_logistic_regression,
    train_stronger_model, evaluate_model, explain_model
)

logging.basicConfig(level=logging.INFO)

def run_model():
    """Run full modeling pipeline."""
    # Load data
    df = pd.read_parquet(DATA_PROCESSED / 'analysis_base.parquet')
    logging.info(f"Loaded {len(df)} rows")

    # Assign stages
    df = assign_funnel_stages(df, {})

    # Build model dataset
    X, y, metadata = build_model_dataset(df)
    logging.info(f"Model dataset: {metadata}")

    # Split
    X_train, X_test, y_train, y_test = split_data(X, y, df, strategy='time_based')

    # Train models
    baseline = train_baseline_logistic_regression(X_train, y_train)
    stronger = train_stronger_model(X_train, y_train)

    # Evaluate
    baseline_metrics, baseline_lift, baseline_roc, baseline_pr, baseline_cal = evaluate_model(
        baseline, X_test, y_test, 'Baseline Logistic'
    )
    stronger_metrics, stronger_lift, stronger_roc, stronger_pr, stronger_cal = evaluate_model(
        stronger, X_test, y_test, 'HistGradientBoosting'
    )

    # Select best: prefer PR AUC and lift
    if stronger_metrics['pr_auc'] > baseline_metrics['pr_auc']:
        best_model = stronger
        best_metrics = stronger_metrics
        best_lift = stronger_lift
        best_name = 'HistGradientBoosting'
        best_type = 'boosting'
    else:
        best_model = baseline
        best_metrics = baseline_metrics
        best_lift = baseline_lift
        best_name = 'Baseline Logistic'
        best_type = 'logistic'

    logging.info(f"Selected model: {best_name}")

    # Explain
    importance = explain_model(best_model, metadata['feature_names'], best_type)

    # Generate lead scores for all
    all_pred_prob = best_model.predict_proba(X)[:, 1]
    scores_df = df[['mql_id', 'origin', 'business_segment', 'lead_type', 'lead_behaviour_profile', 'stage_mql', 'stage_engaged', 'stage_won']].copy()
    scores_df['score'] = all_pred_prob
    # Bands: High (top 33%), Med (middle), Low (bottom)
    quantiles = scores_df['score'].quantile([0.33, 0.67])
    scores_df['score_band'] = pd.cut(scores_df['score'], bins=[-np.inf, quantiles[0.33], quantiles[0.67], np.inf], labels=['Low', 'Med', 'High'])

    # Save outputs
    # Metrics (include new metrics)
    metrics_df = pd.DataFrame([baseline_metrics, stronger_metrics])
    metrics_df.to_csv(OUTPUTS_TABLES / 'model_metrics.csv', index=False)

    # Lift (10 bins)
    best_lift.to_csv(OUTPUTS_TABLES / 'decile_lift_table.csv', index=False)

    # Scores
    scores_df.to_csv(OUTPUTS_TABLES / 'lead_scores.csv', index=False)

    # Importance
    importance.to_csv(OUTPUTS_TABLES / 'feature_importance.csv', index=False)

    # Figures
    plot_curves(baseline_roc, stronger_roc, baseline_pr, stronger_pr, baseline_cal, stronger_cal, best_name)
    plot_lift(best_lift)
    plot_importance(importance)

    # Memo
    write_model_memo(metadata, baseline_metrics, stronger_metrics, best_metrics, best_lift, importance)

    logging.info("Modeling completed")

def plot_curves(baseline_roc, stronger_roc, baseline_pr, stronger_pr, baseline_cal, stronger_cal, best_name):
    """Plot evaluation curves."""
    # ROC
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(baseline_roc[0], baseline_roc[1], label='Baseline')
    ax.plot(stronger_roc[0], stronger_roc[1], label='Stronger')
    ax.plot([0, 1], [0, 1], 'k--')
    ax.set_title('ROC Curve')
    ax.legend()
    fig.savefig(OUTPUTS_FIGURES / 'roc_curve.png')
    plt.close()

    # PR
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(baseline_pr[1], baseline_pr[0], label='Baseline')
    ax.plot(stronger_pr[1], stronger_pr[0], label='Stronger')
    ax.set_title('Precision-Recall Curve')
    ax.legend()
    fig.savefig(OUTPUTS_FIGURES / 'pr_curve.png')
    plt.close()

    # Calibration
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(baseline_cal[1], baseline_cal[0], label='Baseline')
    ax.plot(stronger_cal[1], stronger_cal[0], label='Stronger')
    ax.plot([0, 1], [0, 1], 'k--')
    ax.set_title('Calibration Curve')
    ax.legend()
    fig.savefig(OUTPUTS_FIGURES / 'calibration_curve.png')
    plt.close()

def plot_lift(lift_table):
    """Plot lift chart."""
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.bar(lift_table['decile'], lift_table['actual_rate'])
    ax.set_title('Conversion Rate by Predicted Decile')
    ax.set_xlabel('Decile')
    ax.set_ylabel('Actual Conversion Rate')
    fig.savefig(OUTPUTS_FIGURES / 'lift_chart.png')
    plt.close()

def plot_importance(importance):
    """Plot feature importance."""
    fig, ax = plt.subplots(figsize=(10, 6))
    top10 = importance.head(10)
    ax.barh(top10['feature'], top10.iloc[:, 1])
    ax.set_title('Top 10 Feature Importance')
    fig.savefig(OUTPUTS_FIGURES / 'feature_importance.png')
    plt.close()

def write_model_memo(metadata, baseline_metrics, stronger_metrics, best_metrics, best_lift, importance):
    """Write model memo."""
    with open(REPORTS / 'model_memo.md', 'w') as f:
        f.write("# Model Memo: Lead Scoring for Closing Prediction\n\n")
        f.write("## Objective\n")
        f.write("Predict the probability of an MQL converting to a closed deal, enabling lead prioritization and routing optimization.\n\n")
        f.write("## Target Definition\n")
        f.write("Target: 1 if won_date is not null (closed deal), 0 otherwise.\n\n")
        f.write("## Feature Engineering\n")
        f.write(f"- Features used: {metadata['feature_names']}\n")
        f.write("- Leakage controls: Excluded 'won_date' and any outcome-defining columns.\n")
        f.write("- Only pre-engagement features included.\n\n")
        f.write("## Data Split\n")
        f.write("Time-based split: Train on earlier months, test on later months to simulate real-world deployment.\n\n")
        f.write("## Model Comparison\n")
        f.write("| Model | ROC AUC | PR AUC | Baseline Rate | Prec@10% | Rec@10% | Prec@20% | Rec@20% |\n")
        f.write("|-------|---------|--------|--------------|----------|---------|----------|---------|\n")
        f.write(f"| Baseline Logistic | {baseline_metrics['roc_auc']:.3f} | {baseline_metrics['pr_auc']:.3f} | {baseline_metrics['baseline_positive_rate']:.3f} | {baseline_metrics['precision_at_10pct']:.3f} | {baseline_metrics['recall_at_10pct']:.3f} | {baseline_metrics['precision_at_20pct']:.3f} | {baseline_metrics['recall_at_20pct']:.3f} |\n")
        f.write(f"| HistGradientBoosting | {stronger_metrics['roc_auc']:.3f} | {stronger_metrics['pr_auc']:.3f} | {stronger_metrics['baseline_positive_rate']:.3f} | {stronger_metrics['precision_at_10pct']:.3f} | {stronger_metrics['recall_at_10pct']:.3f} | {stronger_metrics['precision_at_20pct']:.3f} | {stronger_metrics['recall_at_20pct']:.3f} |\n\n")
        f.write("## Selected Model\n")
        f.write(f"Selected: {best_metrics['model']} (higher PR AUC and lift).\n")
        f.write(f"Final PR AUC: {best_metrics['pr_auc']:.3f}\n\n")
        f.write("## Business Use Cases\n")
        f.write("- Lead prioritization: Focus sales efforts on high-score leads.\n")
        f.write("- Routing: Assign top reps to high-potential leads.\n")
        f.write("- Capacity planning: Forecast conversion volumes.\n\n")
        f.write("## Feature Importance\n")
        top5 = importance.head(5)
        for _, row in top5.iterrows():
            f.write(f"- {row['feature']}: {row.iloc[1]:.3f}\n")
        f.write("\n## Caveats\n")
        f.write("- Model may have bias if training data is not representative.\n")
        f.write("- Rep IDs excluded to avoid leakage; use for post-model analysis.\n")
        f.write("- Monitor for drift in production.\n")

if __name__ == "__main__":
    run_model()