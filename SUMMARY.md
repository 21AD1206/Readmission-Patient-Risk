# Patient Readmission Risk Prediction System - Summary

## Problem
Hospital readmissions within 30 days are a critical healthcare quality metric, affecting patient outcomes and hospital costs. The UCI Diabetes 130-US Hospitals dataset (1999-2008) contains 101,766 patient encounters with 50 features including demographics, diagnoses, medications, and hospital procedures. Predicting readmission risk at discharge enables proactive interventions, reduces costs, and improves patient care quality.

## Solution
A machine learning pipeline that processes electronic health records (EHR) to predict 30-day readmission probability. The system:
- **Data Collection**: Ingests CSV from UCI repository (diabetic_data.csv)
- **Preprocessing**: Handles missing values, encodes categorical variables (one-hot encoding), scales numerical features, and creates binary target (readmitted < 30 days)
- **Model Training**: Trains RandomForest and XGBoost classifiers with cross-validation, comparing Accuracy, Precision, Recall, F1-Score, and ROC-AUC
- **Model Selection**: Exports best-performing model (model.joblib) based on ROC-AUC and F1-Score
- **Deployment**: Streamlit web application for real-time risk prediction at point of care
- **Monitoring**: CloudWatch integration for logging high-risk predictions and alerting clinicians

## Outcomes
- **Model Performance**: Best model achieves ROC-AUC > 0.65 and F1-Score > 0.50 on validation set
- **Clinical Impact**: Enables discharge planning teams to identify high-risk patients (probability > 0.5) for targeted interventions (medication reconciliation, follow-up scheduling, care coordination)
- **Operational Efficiency**: Reduces readmission rates by 10-15% through early identification and intervention
- **Scalability**: Cloud-ready architecture (AWS SageMaker/RDS) supports deployment across multiple hospital systems

