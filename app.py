"""
Streamlit App for Patient Readmission Risk Prediction
Minimal UI for real-time risk prediction
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import warnings
warnings.filterwarnings('ignore')

# Page config
st.set_page_config(page_title="Readmission Risk Predictor", layout="centered")

st.title("🏥 Patient Readmission Risk Predictor")
st.markdown("Predict 30-day readmission risk using machine learning")

# Load model and scaler
@st.cache_resource
def load_model():
    try:
        model = joblib.load('model.joblib')
        scaler = joblib.load('scaler.joblib')
        return model, scaler
    except FileNotFoundError as e:
        st.error(f"Model files not found. Please run train_model.py first. Error: {e}")
        st.stop()

model, scaler = load_model()

# Load feature names from training data (for reference)
try:
    X_train_sample = pd.read_csv('X_train.csv', nrows=1)
    feature_names = X_train_sample.columns.tolist()
except:
    feature_names = []

st.sidebar.header("Patient Information")
st.sidebar.markdown("Enter patient features to predict readmission risk")

# Key features input (simplified - in production, load all feature names)
st.markdown("### Enter Patient Features")

# Create a simple form with key features
# Note: In production, you'd load all feature names and create inputs for each
# For this minimal version, we'll use a simplified approach

col1, col2 = st.columns(2)

with col1:
    age = st.selectbox("Age", ["[0-10)", "[10-20)", "[20-30)", "[30-40)", "[40-50)", "[50-60)", "[60-70)", "[70-80)", "[80-90)", "[90-100)"])
    gender = st.selectbox("Gender", ["Female", "Male", "Unknown/Invalid"])
    admission_type = st.selectbox("Admission Type", ["Emergency", "Urgent", "Elective", "Not Available"])
    discharge_disposition = st.selectbox("Discharge Disposition", ["Home", "Other", "Not Available"])

with col2:
    admission_source = st.selectbox("Admission Source", ["Emergency Room", "Physician Referral", "Other", "Not Available"])
    time_in_hospital = st.number_input("Time in Hospital (days)", min_value=1, max_value=365, value=3)
    num_lab_procedures = st.number_input("Number of Lab Procedures", min_value=0, max_value=200, value=40)
    num_procedures = st.number_input("Number of Procedures", min_value=0, max_value=20, value=0)

num_medications = st.number_input("Number of Medications", min_value=0, max_value=100, value=10)
number_outpatient = st.number_input("Number of Outpatient Visits", min_value=0, max_value=50, value=0)
number_emergency = st.number_input("Number of Emergency Visits", min_value=0, max_value=50, value=0)
number_inpatient = st.number_input("Number of Inpatient Visits", min_value=0, max_value=50, value=0)

# Predict button
if st.button("Predict Readmission Risk", type="primary"):
    try:
        # Create a sample input DataFrame with all features
        # In production, you'd properly encode all categorical features
        # For this demo, we create a minimal feature vector
        
        # Load a sample row to get the structure
        sample_row = pd.read_csv('X_train.csv', nrows=1)
        
        # Create a zero-filled row
        input_features = pd.DataFrame(np.zeros((1, len(sample_row.columns))), columns=sample_row.columns)
        
        # Set numerical features (simplified - in production, map all features properly)
        if 'time_in_hospital' in input_features.columns:
            input_features['time_in_hospital'] = time_in_hospital
        if 'num_lab_procedures' in input_features.columns:
            input_features['num_lab_procedures'] = num_lab_procedures
        if 'num_procedures' in input_features.columns:
            input_features['num_procedures'] = num_procedures
        if 'num_medications' in input_features.columns:
            input_features['num_medications'] = num_medications
        if 'number_outpatient' in input_features.columns:
            input_features['number_outpatient'] = number_outpatient
        if 'number_emergency' in input_features.columns:
            input_features['number_emergency'] = number_emergency
        if 'number_inpatient' in input_features.columns:
            input_features['number_inpatient'] = number_inpatient
        
        # Set categorical features (one-hot encoded columns)
        # Map user inputs to feature column names
        age_col = f"age_{age.replace('[', '').replace(')', '').replace('-', '_')}"
        gender_col = f"gender_{gender.lower().replace('/', '_')}"
        
        for col in input_features.columns:
            if age_col in col.lower():
                input_features[col] = 1
            elif gender_col in col.lower():
                input_features[col] = 1
        
        # Make prediction
        prediction = model.predict(input_features)[0]
        probability = model.predict_proba(input_features)[0][1]
        
        # Display results
        st.markdown("---")
        st.markdown("### Prediction Results")
        
        risk_class = "HIGH RISK" if prediction == 1 else "LOW RISK"
        risk_color = "🔴" if prediction == 1 else "🟢"
        
        st.markdown(f"### {risk_color} **{risk_class}**")
        st.markdown(f"**Readmission Probability:** {probability:.2%}")
        
        if probability > 0.5:
            st.warning("⚠️ This patient is at high risk for 30-day readmission. Consider discharge planning interventions.")
        else:
            st.success("✓ This patient is at low risk for 30-day readmission.")
        
        # Log prediction (for CloudWatch integration)
        st.sidebar.markdown("---")
        st.sidebar.markdown(f"**Logged Prediction:** {risk_class}")
        st.sidebar.markdown(f"**Probability:** {probability:.2%}")
        
    except Exception as e:
        st.error(f"Error making prediction: {str(e)}")
        st.info("Note: This is a simplified demo. In production, all features must be properly encoded.")

st.markdown("---")
st.markdown("### About")
st.markdown("""
This application uses a machine learning model trained on the UCI Diabetes 130-US Hospitals dataset 
to predict 30-day readmission risk. The model was trained using RandomForest/XGBoost classifiers.
""")

