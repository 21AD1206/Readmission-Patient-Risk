"""
SageMaker inference script for Patient Readmission Risk Prediction
This script is used by SageMaker to serve predictions
"""

import json
import os
import joblib
import pandas as pd
import numpy as np

# SageMaker model directory
MODEL_PATH = '/opt/ml/model'

def model_fn(model_dir):
    """Load the model, scaler, and feature names from the model directory"""
    model = joblib.load(os.path.join(model_dir, 'model.joblib'))
    scaler = joblib.load(os.path.join(model_dir, 'scaler.joblib'))
    
    # Load feature names if available
    feature_names_path = os.path.join(model_dir, 'feature_names.joblib')
    feature_names = None
    if os.path.exists(feature_names_path):
        feature_names = joblib.load(feature_names_path)
    
    return {'model': model, 'scaler': scaler, 'feature_names': feature_names}

def input_fn(request_body, request_content_type):
    """
    Deserialize and prepare the prediction input
    
    Expected input format: JSON with patient features
    {
        "features": {
            "time_in_hospital": 3,
            "num_lab_procedures": 40,
            ...
        }
    }
    """
    if request_content_type == 'application/json':
        input_data = json.loads(request_body)
        
        # If features are provided as a dict, convert to DataFrame
        if 'features' in input_data:
            features = input_data['features']
            # Create a DataFrame with a single row
            df = pd.DataFrame([features])
        elif isinstance(input_data, list):
            # Handle list of feature dicts
            df = pd.DataFrame(input_data)
        elif isinstance(input_data, dict):
            # Handle single feature dict
            df = pd.DataFrame([input_data])
        else:
            raise ValueError(f"Unexpected input format: {type(input_data)}")
        
        return df
    else:
        raise ValueError(f"Unsupported content type: {request_content_type}")

def predict_fn(input_data, model_dict):
    """
    Perform prediction on the deserialized input
    """
    model = model_dict['model']
    scaler = model_dict['scaler']
    feature_names = model_dict.get('feature_names')
    
    # Ensure input matches expected feature structure
    if feature_names is not None:
        # Create DataFrame with all expected features, filling missing with 0
        input_df = pd.DataFrame(0, index=range(len(input_data)), columns=feature_names)
        
        # Fill in provided features
        for idx, row in input_data.iterrows():
            for col in row.index:
                if col in input_df.columns:
                    input_df.loc[idx, col] = row[col]
        
        input_data = input_df
    else:
        # Fallback: assume input already has correct structure
        pass
    
    # Make prediction
    predictions = model.predict(input_data)
    probabilities = model.predict_proba(input_data)
    
    # Return results
    results = []
    for i in range(len(predictions)):
        results.append({
            'prediction': int(predictions[i]),
            'probability': float(probabilities[i][1]),
            'risk_class': 'HIGH RISK' if predictions[i] == 1 else 'LOW RISK'
        })
    
    return results

def output_fn(prediction, response_content_type):
    """
    Serialize the prediction result
    """
    if response_content_type == 'application/json':
        return json.dumps(prediction), response_content_type
    else:
        raise ValueError(f"Unsupported content type: {response_content_type}")

