# Patient Readmission Risk Prediction System

A machine learning system that predicts 30-day hospital readmission risk using the UCI Diabetes 130-US Hospitals dataset.

## 📋 Overview

This project implements an end-to-end ML pipeline for predicting patient readmission risk:
- **Data Preprocessing**: Handles missing values, encodes categoricals, scales features
- **Model Training**: Compares RandomForest and XGBoost classifiers
- **Deployment**: Streamlit app and AWS SageMaker endpoint
- **Monitoring**: CloudWatch integration for alerts

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- AWS Account (for SageMaker deployment)

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd Patient_Risk

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Dataset Setup

1. Download the dataset from: https://archive.ics.uci.edu/ml/datasets/diabetes+130-us+hospitals+for+years+1999-2008
2. Place `diabetic_data.csv` in the project root directory

### Local Execution

```bash
# 1. Preprocess data
python data_prep.py

# 2. Train models
python train_model.py

# 3. Run Streamlit app
streamlit run app.py
```

The app will be available at `http://localhost:8501`

## 📁 Project Structure

```
Patient_Risk/
├── data_prep.py              # Data preprocessing script
├── train_model.py            # Model training and comparison
├── app.py                    # Streamlit web application
├── inference.py              # SageMaker inference script
├── deploy_sagemaker.py       # SageMaker deployment script
├── invoke_endpoint.py        # Endpoint testing script
├── requirements.txt          # Python dependencies
├── SUMMARY.md                # Project summary
├── ARCHITECTURE.md           # System architecture diagram
├── DEPLOYMENT.md             # Deployment guide
├── SAGEMAKER_DEPLOYMENT.md   # SageMaker-specific guide
└── QUICK_START_SAGEMAKER.md  # Quick start for SageMaker
```

## 🏗️ Architecture

See `ARCHITECTURE.md` for the complete system architecture diagram.

## 📊 Model Performance

The system trains both RandomForest and XGBoost models and selects the best based on:
- ROC-AUC Score
- F1-Score
- Accuracy, Precision, Recall

Expected performance:
- ROC-AUC: > 0.65
- F1-Score: > 0.50

## ☁️ AWS SageMaker Deployment

### Quick Deployment

```bash
# 1. Configure AWS credentials
aws configure

# 2. Set IAM role
export SAGEMAKER_ROLE="arn:aws:iam::YOUR_ACCOUNT:role/SageMakerRole"

# 3. Deploy
python deploy_sagemaker.py --test
```

See `SAGEMAKER_DEPLOYMENT.md` for detailed instructions.

## 📝 Files to Exclude from Git

The following files are excluded via `.gitignore`:
- Model files (`.joblib`, `model.tar.gz`)
- Data files (`.csv`)
- Virtual environment (`venv/`)
- Preprocessed data files
- AWS credentials

## 🔧 Configuration

### Model Configuration

Edit `train_model.py` to modify:
- Model hyperparameters
- Evaluation metrics
- Model selection criteria

### Deployment Configuration

Edit `deploy_sagemaker.py` to modify:
- Instance type (`ml.t2.medium` for dev, `ml.m5.large` for prod)
- Region (`us-east-1`)
- Endpoint name

## 📚 Documentation

- **SUMMARY.md**: Problem statement, solution, and outcomes
- **ARCHITECTURE.md**: System architecture with Mermaid diagram
- **DEPLOYMENT.md**: Complete deployment guide
- **SAGEMAKER_DEPLOYMENT.md**: AWS SageMaker deployment details
- **QUICK_START_SAGEMAKER.md**: Quick start for SageMaker

## 🧪 Testing

```bash
# Test SageMaker endpoint
python invoke_endpoint.py --endpoint-name readmission-risk-endpoint

# Test with custom input
python invoke_endpoint.py --endpoint-name readmission-risk-endpoint --input-file sample_input.json
```

## 📈 Monitoring

- **CloudWatch**: Logs and metrics for SageMaker endpoints
- **Alarms**: Configure alerts for high-risk predictions
- **Dashboard**: Monitor endpoint health and performance

See `DEPLOYMENT.md` for monitoring setup.

## 💰 Cost Estimate

- **SageMaker Endpoint** (ml.t2.medium): ~$0.05/hour (~$36/month if running 24/7)
- **S3 Storage**: Minimal (model artifacts)
- **Data Transfer**: Based on usage

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is for educational/demonstration purposes.

## 🔗 References

- Dataset: [UCI Diabetes 130-US Hospitals](https://archive.ics.uci.edu/ml/datasets/diabetes+130-us+hospitals+for+years+1999-2008)
- AWS SageMaker: https://aws.amazon.com/sagemaker/
- Streamlit: https://streamlit.io/

## 📧 Contact

For questions or issues, please open an issue in the repository.

