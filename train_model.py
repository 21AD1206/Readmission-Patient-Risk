"""
Model Training for Patient Readmission Risk Prediction
Trains RandomForest and XGBoost, compares metrics, saves best model
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, roc_auc_score,
    classification_report, confusion_matrix
)
import joblib
import warnings
warnings.filterwarnings('ignore')

# Try to import XGBoost, use RandomForest if not available
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    print("XGBoost not available. Using RandomForest only.")
    XGBOOST_AVAILABLE = False

def load_preprocessed_data():
    """Load preprocessed training and test data"""
    print("Loading preprocessed data...")
    X_train = pd.read_csv('X_train.csv')
    X_test = pd.read_csv('X_test.csv')
    y_train = pd.read_csv('y_train.csv').values.ravel()
    y_test = pd.read_csv('y_test.csv').values.ravel()
    
    print(f"Train set: {X_train.shape}, Test set: {X_test.shape}")
    return X_train, X_test, y_train, y_test

def train_random_forest(X_train, y_train, X_test, y_test):
    """Train RandomForest classifier"""
    print("\n" + "="*50)
    print("Training RandomForest Classifier...")
    print("="*50)
    
    rf = RandomForestClassifier(
        n_estimators=100,
        max_depth=15,
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1,
        class_weight='balanced'
    )
    
    rf.fit(X_train, y_train)
    
    # Predictions
    y_pred = rf.predict(X_test)
    y_pred_proba = rf.predict_proba(X_test)[:, 1]
    
    # Metrics
    metrics = {
        'model': 'RandomForest',
        'accuracy': accuracy_score(y_test, y_pred),
        'precision': precision_score(y_test, y_pred, zero_division=0),
        'recall': recall_score(y_test, y_pred, zero_division=0),
        'f1': f1_score(y_test, y_pred, zero_division=0),
        'roc_auc': roc_auc_score(y_test, y_pred_proba) if len(np.unique(y_test)) > 1 else 0.0
    }
    
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"Precision: {metrics['precision']:.4f}")
    print(f"Recall: {metrics['recall']:.4f}")
    print(f"F1-Score: {metrics['f1']:.4f}")
    print(f"ROC-AUC: {metrics['roc_auc']:.4f}")
    
    return rf, metrics

def train_xgboost(X_train, y_train, X_test, y_test):
    """Train XGBoost classifier"""
    if not XGBOOST_AVAILABLE:
        return None, None
    
    print("\n" + "="*50)
    print("Training XGBoost Classifier...")
    print("="*50)
    
    xgb_model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        eval_metric='logloss',
        scale_pos_weight=(y_train == 0).sum() / (y_train == 1).sum() if (y_train == 1).sum() > 0 else 1
    )
    
    xgb_model.fit(X_train, y_train)
    
    # Predictions
    y_pred = xgb_model.predict(X_test)
    y_pred_proba = xgb_model.predict_proba(X_test)[:, 1]
    
    # Metrics
    metrics = {
        'model': 'XGBoost',
        'accuracy': accuracy_score(y_test, y_pred),
        'precision': precision_score(y_test, y_pred, zero_division=0),
        'recall': recall_score(y_test, y_pred, zero_division=0),
        'f1': f1_score(y_test, y_pred, zero_division=0),
        'roc_auc': roc_auc_score(y_test, y_pred_proba) if len(np.unique(y_test)) > 1 else 0.0
    }
    
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"Precision: {metrics['precision']:.4f}")
    print(f"Recall: {metrics['recall']:.4f}")
    print(f"F1-Score: {metrics['f1']:.4f}")
    print(f"ROC-AUC: {metrics['roc_auc']:.4f}")
    
    return xgb_model, metrics

def compare_models(metrics_list):
    """Compare models and select the best one"""
    print("\n" + "="*50)
    print("Model Comparison")
    print("="*50)
    
    # Filter out None metrics
    valid_metrics = [m for m in metrics_list if m is not None]
    
    if not valid_metrics:
        print("No valid models to compare.")
        return None
    
    # Create comparison DataFrame
    comparison = pd.DataFrame(valid_metrics)
    print(comparison.to_string(index=False))
    
    # Select best model based on ROC-AUC and F1-Score (weighted)
    comparison['combined_score'] = 0.6 * comparison['roc_auc'] + 0.4 * comparison['f1']
    best_idx = comparison['combined_score'].idxmax()
    best_model_name = comparison.loc[best_idx, 'model']
    
    print(f"\nBest Model: {best_model_name}")
    print(f"Combined Score (0.6*ROC-AUC + 0.4*F1): {comparison.loc[best_idx, 'combined_score']:.4f}")
    
    return best_model_name

if __name__ == '__main__':
    # Load data
    X_train, X_test, y_train, y_test = load_preprocessed_data()
    
    # Train models
    rf_model, rf_metrics = train_random_forest(X_train, y_train, X_test, y_test)
    xgb_model, xgb_metrics = train_xgboost(X_train, y_train, X_test, y_test)
    
    # Compare models
    metrics_list = [rf_metrics, xgb_metrics]
    best_model_name = compare_models(metrics_list)
    
    # Save best model and feature names
    if best_model_name == 'RandomForest':
        joblib.dump(rf_model, 'model.joblib')
        print("\nSaved: model.joblib (RandomForest)")
    elif best_model_name == 'XGBoost' and xgb_model is not None:
        joblib.dump(xgb_model, 'model.joblib')
        print("\nSaved: model.joblib (XGBoost)")
    else:
        # Fallback to RandomForest
        joblib.dump(rf_model, 'model.joblib')
        print("\nSaved: model.joblib (RandomForest - fallback)")
    
    # Save feature names for inference
    feature_names = X_train.columns.tolist()
    joblib.dump(feature_names, 'feature_names.joblib')
    print("Saved: feature_names.joblib")
    
    print("\nTraining complete!")

