import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import (
    roc_auc_score, average_precision_score, accuracy_score,
    precision_score, recall_score, f1_score, roc_curve, precision_recall_curve
)
from sklearn.calibration import calibration_curve
import matplotlib.pyplot as plt
import logging
from .config import RANDOM_SEED, OUTPUTS_FIGURES

logging.basicConfig(level=logging.INFO)

LEAKAGE_COLUMNS = ['won_date']  # Add others if any

def build_model_dataset(df, target_col='stage_won', feature_config=None):
    """Build dataset for modeling, excluding leakage."""
    df = df.copy()
    # Drop leakage columns
    drop_cols = [col for col in LEAKAGE_COLUMNS if col in df.columns]
    df = df.drop(columns=drop_cols)
    logging.info(f"Dropped leakage columns: {drop_cols}")

    # Target
    y = df[target_col].astype(int)

    # Features: only pre-engagement available
    feature_cols = ['origin']  # Only origin is available at MQL stage
    # Exclude rep ids for now
    X = df[feature_cols].copy()

    # Handle missing
    X = X.fillna('unknown')

    # One-hot encode
    X = pd.get_dummies(X, drop_first=True)

    # Metadata
    metadata = {
        'n_features': X.shape[1],
        'feature_names': list(X.columns),
        'n_samples': len(X),
        'target_prevalence': y.mean()
    }

    return X, y, metadata

def split_data(X, y, df, strategy='time_based'):
    """Split data."""
    if strategy == 'time_based' and 'first_contact_date' in df.columns:
        df = df.copy()
        df['month'] = pd.to_datetime(df['first_contact_date']).dt.to_period('M')
        months = sorted(df['month'].unique())
        split_idx = int(0.7 * len(months))
        train_months = months[:split_idx]
        test_months = months[split_idx:]
        train_mask = df['month'].isin(train_months)
        test_mask = df['month'].isin(test_months)
        logging.info(f"Time-based split: train {len(train_months)} months, test {len(test_months)} months")
    else:
        train_mask, test_mask = train_test_split(
            np.arange(len(X)), test_size=0.3, random_state=RANDOM_SEED, stratify=y
        )
        logging.info("Stratified random split")

    X_train, X_test = X[train_mask], X[test_mask]
    y_train, y_test = y[train_mask], y[test_mask]

    return X_train, X_test, y_train, y_test

def train_baseline_logistic_regression(X_train, y_train):
    """Train baseline logistic regression."""
    model = LogisticRegression(class_weight='balanced', random_state=RANDOM_SEED, max_iter=1000)
    model.fit(X_train, y_train)
    return model

def train_stronger_model(X_train, y_train):
    """Train stronger model."""
    model = HistGradientBoostingClassifier(random_state=RANDOM_SEED, max_iter=100)
    model.fit(X_train, y_train)
    return model

def evaluate_model(model, X_test, y_test, model_name):
    """Evaluate model."""
    y_pred_prob = model.predict_proba(X_test)[:, 1]
    y_pred = model.predict(X_test)

    # Baseline positive rate
    baseline_rate = np.mean(y_test)

    # Precision@K and Recall@K (top 10%, 20%)
    test_df = pd.DataFrame({'y': y_test, 'prob': y_pred_prob})
    test_df = test_df.sort_values('prob', ascending=False)
    test_df['score_rank'] = test_df['prob'].rank(method='first', pct=True)
    test_df['decile'] = np.ceil(test_df['score_rank'] * 10).astype(int).clip(1, 10)
    # Top 10%
    top10 = test_df[test_df['score_rank'] <= 0.10]
    precision_at_10 = top10['y'].mean() if len(top10) > 0 else np.nan
    recall_at_10 = top10['y'].sum() / test_df['y'].sum() if test_df['y'].sum() > 0 else np.nan
    # Top 20%
    top20 = test_df[test_df['score_rank'] <= 0.20]
    precision_at_20 = top20['y'].mean() if len(top20) > 0 else np.nan
    recall_at_20 = top20['y'].sum() / test_df['y'].sum() if test_df['y'].sum() > 0 else np.nan

    metrics = {
        'model': model_name,
        'roc_auc': roc_auc_score(y_test, y_pred_prob),
        'pr_auc': average_precision_score(y_test, y_pred_prob),
        'baseline_positive_rate': baseline_rate,
        'precision_at_10pct': precision_at_10,
        'recall_at_10pct': recall_at_10,
        'precision_at_20pct': precision_at_20,
        'recall_at_20pct': recall_at_20
    }

    # Lift table (10 bins)
    lift_table = test_df.groupby('decile').agg(
        count=('y', 'count'),
        actual_rate=('y', 'mean'),
        avg_prob=('prob', 'mean')
    ).reset_index()

    # Curves
    fpr, tpr, _ = roc_curve(y_test, y_pred_prob)
    precision, recall, _ = precision_recall_curve(y_test, y_pred_prob)
    prob_true, prob_pred = calibration_curve(y_test, y_pred_prob, n_bins=10)

    return metrics, lift_table, (fpr, tpr), (precision, recall), (prob_true, prob_pred)

def explain_model(model, feature_names, model_type):
    """Explain model."""
    if model_type == 'logistic':
        coef = model.coef_[0]
        importance = pd.DataFrame({'feature': feature_names, 'coef': coef})
        importance['abs_coef'] = importance['coef'].abs()
        importance = importance.sort_values('abs_coef', ascending=False)
    elif model_type == 'boosting':
        importance = pd.DataFrame({'feature': feature_names, 'importance': model.feature_importances_})
        importance = importance.sort_values('importance', ascending=False)
    return importance