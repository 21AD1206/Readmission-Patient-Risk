# System Architecture

```mermaid
flowchart TD
    A[UCI Dataset<br/>diabetic_data.csv] --> B[Data Preprocessing<br/>data_prep.py]
    B --> C[Feature Engineering<br/>Missing Values, Encoding, Scaling]
    C --> D[Train/Test Split<br/>80/20]
    D --> E[Model Training<br/>train_model.py]
    E --> F[RandomForest<br/>Classifier]
    E --> G[XGBoost<br/>Classifier]
    F --> H[Model Evaluation<br/>Accuracy, Precision, Recall, F1, ROC-AUC]
    G --> H
    H --> I[Best Model Selection<br/>model.joblib]
    I --> J[AWS SageMaker<br/>Model Registry]
    I --> K[Local Model Storage]
    K --> L[Streamlit App<br/>app.py]
    J --> M[EC2/Streamlit Cloud<br/>Deployment]
    L --> M
    M --> N[Dashboard UI<br/>Patient Risk Prediction]
    N --> O[CloudWatch<br/>Logging & Alerts]
    O --> P[Clinician Notifications<br/>High-Risk Patients]
    
    style A fill:#e1f5ff
    style I fill:#fff4e1
    style M fill:#e8f5e9
    style O fill:#fce4ec
```

