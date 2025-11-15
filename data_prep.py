"""
Data Preprocessing for Patient Readmission Risk Prediction
Processes UCI Diabetes 130-US Hospitals dataset
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import joblib

def load_data(filepath='diabetic_data.csv'):
    """Load the dataset from CSV file"""
    print(f"Loading data from {filepath}...")
    df = pd.read_csv(filepath)
    print(f"Dataset shape: {df.shape}")
    return df

def preprocess_data(df):
    """Preprocess the dataset: handle missing values, encode categoricals, scale features"""
    print("Preprocessing data...")
    
    # Create binary target: readmitted < 30 days
    df['target'] = (df['readmitted'] == '<30').astype(int)
    
    # Drop unnecessary columns
    cols_to_drop = ['encounter_id', 'patient_nbr', 'readmitted']
    df = df.drop(columns=[col for col in cols_to_drop if col in df.columns])
    
    # Handle missing values: replace '?' with NaN, then fill
    df = df.replace('?', np.nan)
    
    # Fill missing values
    for col in df.columns:
        if df[col].isna().sum() > 0:
            if df[col].dtype == 'object':
                df[col].fillna(df[col].mode()[0] if len(df[col].mode()) > 0 else 'Unknown', inplace=True)
            else:
                df[col].fillna(df[col].median(), inplace=True)
    
    # Separate features and target
    X = df.drop(columns=['target'])
    y = df['target']
    
    # Identify categorical and numerical columns
    categorical_cols = X.select_dtypes(include=['object']).columns.tolist()
    numerical_cols = X.select_dtypes(include=[np.number]).columns.tolist()
    
    print(f"Categorical columns: {len(categorical_cols)}")
    print(f"Numerical columns: {len(numerical_cols)}")
    
    # Encode categorical variables (one-hot encoding)
    X_encoded = pd.get_dummies(X[categorical_cols], drop_first=True)
    
    # Sanitize feature names for XGBoost (remove invalid characters: [, ], <, >, etc.)
    def sanitize_feature_names(df):
        """Replace invalid characters in column names for XGBoost compatibility"""
        df.columns = df.columns.str.replace('[', '_', regex=False)
        df.columns = df.columns.str.replace(']', '_', regex=False)
        df.columns = df.columns.str.replace('<', '_lt_', regex=False)
        df.columns = df.columns.str.replace('>', '_gt_', regex=False)
        df.columns = df.columns.str.replace('(', '_', regex=False)
        df.columns = df.columns.str.replace(')', '_', regex=False)
        df.columns = df.columns.str.replace('-', '_', regex=False)
        df.columns = df.columns.str.replace(' ', '_', regex=False)
        return df
    
    X_encoded = sanitize_feature_names(X_encoded)
    
    # Scale numerical features
    scaler = StandardScaler()
    X_scaled = pd.DataFrame(
        scaler.fit_transform(X[numerical_cols]),
        columns=numerical_cols,
        index=X.index
    )
    
    # Combine encoded and scaled features
    X_final = pd.concat([X_scaled, X_encoded], axis=1)
    
    # Sanitize final feature names
    X_final = sanitize_feature_names(X_final)
    
    # Save scaler for inference
    joblib.dump(scaler, 'scaler.joblib')
    
    print(f"Final feature matrix shape: {X_final.shape}")
    print(f"Target distribution:\n{y.value_counts()}")
    
    return X_final, y, scaler

def split_data(X, y, test_size=0.2, random_state=42):
    """Split data into train and test sets"""
    print(f"Splitting data (test_size={test_size})...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    print(f"Train set: {X_train.shape}, Test set: {X_test.shape}")
    return X_train, X_test, y_train, y_test

if __name__ == '__main__':
    # Load data
    df = load_data('diabetic_data.csv')
    
    # Preprocess
    X, y, scaler = preprocess_data(df)
    
    # Split data
    X_train, X_test, y_train, y_test = split_data(X, y)
    
    # Save preprocessed data
    X_train.to_csv('X_train.csv', index=False)
    X_test.to_csv('X_test.csv', index=False)
    y_train.to_csv('y_train.csv', index=False)
    y_test.to_csv('y_test.csv', index=False)
    
    print("\nPreprocessing complete! Files saved:")
    print("- X_train.csv, X_test.csv")
    print("- y_train.csv, y_test.csv")
    print("- scaler.joblib")

