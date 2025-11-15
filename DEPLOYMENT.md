# Deployment & Monitoring Guide

## Dataset Setup

1. Download the dataset from: https://archive.ics.uci.edu/ml/datasets/diabetes+130-us+hospitals+for+years+1999-2008
2. Place `diabetic_data.csv` in the project root directory

## Local Execution

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Preprocess Data
```bash
python data_prep.py
```

### Step 3: Train Models
```bash
python train_model.py
```

### Step 4: Run Streamlit App
```bash
streamlit run app.py
```

The app will be available at `http://localhost:8501`

## AWS Deployment

### Option 1: Deploy Model to AWS SageMaker

1. **Package Model for SageMaker:**
```bash
# Create model package
tar -czf model.tar.gz model.joblib scaler.joblib

# Upload to S3
aws s3 cp model.tar.gz s3://your-bucket/models/readmission-risk/model.tar.gz
```

2. **Create SageMaker Model:**
```python
import boto3
sagemaker = boto3.client('sagemaker')

sagemaker.create_model(
    ModelName='readmission-risk-model',
    PrimaryContainer={
        'Image': '246618743249.dkr.ecr.us-east-1.amazonaws.com/sagemaker-scikit-learn:0.24-1-cpu-py3',
        'ModelDataUrl': 's3://your-bucket/models/readmission-risk/model.tar.gz'
    },
    ExecutionRoleArn='arn:aws:iam::ACCOUNT:role/SageMakerRole'
)
```

3. **Deploy Endpoint:**
```python
sagemaker.create_endpoint_config(
    EndpointConfigName='readmission-risk-config',
    ProductionVariants=[{
        'VariantName': 'AllTraffic',
        'ModelName': 'readmission-risk-model',
        'InitialInstanceCount': 1,
        'InstanceType': 'ml.t2.medium'
    }]
)

sagemaker.create_endpoint(
    EndpointName='readmission-risk-endpoint',
    EndpointConfigName='readmission-risk-config'
)
```

### Option 2: Deploy Streamlit on EC2

1. **Launch EC2 Instance:**
```bash
# Use Amazon Linux 2 or Ubuntu
# Instance type: t2.medium or larger
```

2. **Install Dependencies:**
```bash
sudo yum update -y
sudo yum install python3-pip -y
pip3 install -r requirements.txt
```

3. **Run Streamlit:**
```bash
# Run on port 8501
streamlit run app.py --server.port 8501 --server.address 0.0.0.0

# Or use systemd service for auto-start
```

4. **Configure Security Group:**
- Allow inbound traffic on port 8501 from your IP or VPC

### Option 3: Deploy on Streamlit Cloud

1. Push code to GitHub repository
2. Connect repository to Streamlit Cloud (https://streamlit.io/cloud)
3. Set requirements.txt in root directory
4. Deploy automatically

## Database Setup (AWS RDS)

### Store Predictions in RDS PostgreSQL:

```python
import psycopg2
import boto3

# Connect to RDS
conn = psycopg2.connect(
    host='your-rds-endpoint.region.rds.amazonaws.com',
    database='readmission_db',
    user='admin',
    password='your-password'
)

# Store prediction
cursor = conn.cursor()
cursor.execute("""
    INSERT INTO predictions (patient_id, risk_probability, risk_class, timestamp)
    VALUES (%s, %s, %s, NOW())
""", (patient_id, probability, risk_class))
conn.commit()
```

## CloudWatch Monitoring & Alerts

### 1. Log High-Risk Predictions

Add to `app.py` after prediction:
```python
import boto3
import json
from datetime import datetime

cloudwatch = boto3.client('cloudwatch')

# Log high-risk prediction
if probability > 0.5:
    cloudwatch.put_metric_data(
        Namespace='ReadmissionRisk',
        MetricData=[{
            'MetricName': 'HighRiskPrediction',
            'Value': 1,
            'Unit': 'Count',
            'Timestamp': datetime.utcnow()
        }]
    )
```

### 2. Create CloudWatch Alarm

```bash
aws cloudwatch put-metric-alarm \
    --alarm-name "HighReadmissionRiskAlert" \
    --alarm-description "Alert when high-risk predictions exceed threshold" \
    --metric-name HighRiskPrediction \
    --namespace ReadmissionRisk \
    --statistic Sum \
    --period 300 \
    --threshold 10 \
    --comparison-operator GreaterThanThreshold \
    --evaluation-periods 1 \
    --alarm-actions arn:aws:sns:region:account:topic-name
```

### 3. SNS Notification Setup

```bash
# Create SNS topic
aws sns create-topic --name readmission-alerts

# Subscribe email
aws sns subscribe \
    --topic-arn arn:aws:sns:region:account:readmission-alerts \
    --protocol email \
    --notification-endpoint clinician@hospital.com
```

### 4. CloudWatch Dashboard

Create dashboard to monitor:
- High-risk prediction rate
- Model prediction latency
- API endpoint health
- Error rates

```bash
aws cloudwatch put-dashboard \
    --dashboard-name ReadmissionRiskDashboard \
    --dashboard-body file://dashboard.json
```

## Monitoring Commands

```bash
# View CloudWatch logs
aws logs tail /aws/lambda/readmission-predictor --follow

# Check SageMaker endpoint status
aws sagemaker describe-endpoint --endpoint-name readmission-risk-endpoint

# View metrics
aws cloudwatch get-metric-statistics \
    --namespace ReadmissionRisk \
    --metric-name HighRiskPrediction \
    --start-time 2024-01-01T00:00:00Z \
    --end-time 2024-01-02T00:00:00Z \
    --period 3600 \
    --statistics Sum
```

## Notes

- **Model Retraining**: Schedule periodic retraining (e.g., monthly) using SageMaker Pipelines
- **A/B Testing**: Use SageMaker multi-variant endpoints to test new models
- **Cost Optimization**: Use EC2 Spot Instances for training, reserved instances for endpoints
- **Security**: Encrypt model artifacts in S3, use IAM roles for SageMaker, enable VPC for endpoints

