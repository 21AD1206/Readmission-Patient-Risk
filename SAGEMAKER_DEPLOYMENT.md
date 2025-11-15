# AWS SageMaker Deployment Guide

## Prerequisites

1. **AWS Account Setup:**
   - AWS account with SageMaker access
   - AWS CLI configured (`aws configure`)
   - IAM role with SageMaker permissions

2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Train Model Locally:**
   ```bash
   python data_prep.py
   python train_model.py
   ```
   This creates `model.joblib` and `scaler.joblib` files.

## Quick Deployment

### Step 1: Set Up IAM Role

Create or use an existing IAM role with SageMaker execution permissions:

```bash
# Option 1: Use existing role (recommended)
export SAGEMAKER_ROLE="arn:aws:iam::YOUR_ACCOUNT_ID:role/SageMakerExecutionRole"

# Option 2: Create new role via AWS Console
# Go to IAM → Roles → Create Role → AWS Service → SageMaker
# Attach policies: AmazonSageMakerFullAccess, AmazonS3FullAccess
```

### Step 2: Deploy Model

```bash
python deploy_sagemaker.py --test
```

This will:
- Package model artifacts (`model.joblib`, `scaler.joblib`, `inference.py`)
- Upload to S3
- Create SageMaker model
- Deploy endpoint
- Test the endpoint

### Step 3: Invoke Endpoint

```bash
# Using sample input
python invoke_endpoint.py --endpoint-name readmission-risk-endpoint

# Using custom JSON file
python invoke_endpoint.py --endpoint-name readmission-risk-endpoint --input-file sample_input.json

# Using inline JSON
python invoke_endpoint.py --endpoint-name readmission-risk-endpoint --features '{"features": {"time_in_hospital": 5, "num_lab_procedures": 50}}'
```

## Manual Deployment Steps

### 1. Package Model Artifacts

```bash
# Create model directory
mkdir -p model

# Copy files
cp model.joblib model/
cp scaler.joblib model/
cp inference.py model/

# Create tar.gz
tar -czf model.tar.gz -C model .
```

### 2. Upload to S3

```bash
# Set your bucket name
BUCKET_NAME="your-sagemaker-bucket"
PREFIX="readmission-risk/models"

# Upload model
aws s3 cp model.tar.gz s3://${BUCKET_NAME}/${PREFIX}/model.tar.gz
```

### 3. Create SageMaker Model (Python)

```python
import boto3
import sagemaker
from sagemaker.sklearn import SKLearnModel

session = sagemaker.Session()
role = "arn:aws:iam::YOUR_ACCOUNT:role/SageMakerExecutionRole"

sklearn_model = SKLearnModel(
    model_data=f"s3://{BUCKET_NAME}/{PREFIX}/model.tar.gz",
    role=role,
    entry_point='inference.py',
    framework_version='1.0-1',
    py_version='py3'
)
```

### 4. Deploy Endpoint

```python
# Deploy to endpoint
predictor = sklearn_model.deploy(
    initial_instance_count=1,
    instance_type='ml.t2.medium',  # or 'ml.m5.large' for production
    endpoint_name='readmission-risk-endpoint'
)
```

### 5. Invoke Endpoint

```python
import json
import boto3

runtime = boto3.client('sagemaker-runtime')

input_data = {
    "features": {
        "time_in_hospital": 3,
        "num_lab_procedures": 40,
        "num_procedures": 0,
        "num_medications": 10,
        "number_outpatient": 0,
        "number_emergency": 0,
        "number_inpatient": 0
    }
}

response = runtime.invoke_endpoint(
    EndpointName='readmission-risk-endpoint',
    ContentType='application/json',
    Body=json.dumps(input_data)
)

result = json.loads(response['Body'].read().decode())
print(result)
```

## Configuration Options

### Instance Types

- **Development/Testing:** `ml.t2.medium` (cheaper, slower)
- **Production:** `ml.m5.large` or `ml.m5.xlarge` (faster, more reliable)

### Update Deployment Script

Edit `deploy_sagemaker.py`:

```python
INSTANCE_TYPE = 'ml.m5.large'  # Change instance type
REGION = 'us-west-2'  # Change region
```

## Monitoring & Management

### View Endpoint Status

```bash
aws sagemaker describe-endpoint --endpoint-name readmission-risk-endpoint
```

### View Endpoint Metrics (CloudWatch)

```bash
aws cloudwatch get-metric-statistics \
    --namespace AWS/SageMaker \
    --metric-name ModelLatency \
    --dimensions Name=EndpointName,Value=readmission-risk-endpoint \
    --start-time 2024-01-01T00:00:00Z \
    --end-time 2024-01-02T00:00:00Z \
    --period 3600 \
    --statistics Average
```

### Update Endpoint (Blue/Green Deployment)

```python
# Create new endpoint configuration
sklearn_model.deploy(
    initial_instance_count=1,
    instance_type='ml.m5.large',
    endpoint_name='readmission-risk-endpoint-v2',
    update_endpoint=True  # Updates existing endpoint
)
```

### Delete Endpoint

```bash
# Delete endpoint (stops billing)
aws sagemaker delete-endpoint --endpoint-name readmission-risk-endpoint

# Delete endpoint configuration
aws sagemaker delete-endpoint-config --endpoint-config-name readmission-risk-config

# Delete model
aws sagemaker delete-model --model-name readmission-risk-model
```

## Cost Optimization

1. **Use Spot Instances for Training:**
   ```python
   estimator = sklearn_model.deploy(
       initial_instance_count=1,
       instance_type='ml.t2.medium',
       use_spot_instances=True,
       max_wait=3600
   )
   ```

2. **Auto-Scaling:**
   ```bash
   aws application-autoscaling register-scalable-target \
       --service-namespace sagemaker \
       --resource-id endpoint/readmission-risk-endpoint/variant/AllTraffic \
       --scalable-dimension sagemaker:variant:DesiredInstanceCount \
       --min-capacity 1 \
       --max-capacity 3
   ```

3. **Delete Endpoint When Not in Use:**
   - Endpoints are billed per hour
   - Delete when not actively serving predictions

## Troubleshooting

### Common Issues

1. **"Model files not found"**
   - Ensure `model.joblib` and `scaler.joblib` exist
   - Run `train_model.py` first

2. **"Permission denied"**
   - Check IAM role permissions
   - Verify S3 bucket access

3. **"Endpoint creation failed"**
   - Check CloudWatch logs: `/aws/sagemaker/Endpoints/readmission-risk-endpoint`
   - Verify instance type availability in your region

4. **"Invalid input format"**
   - Ensure input matches expected JSON structure
   - Check feature names match training data

### View Logs

```bash
# View endpoint logs
aws logs tail /aws/sagemaker/Endpoints/readmission-risk-endpoint --follow
```

## Integration with Streamlit App

Update `app.py` to use SageMaker endpoint:

```python
import boto3
import json

def predict_with_sagemaker(features):
    runtime = boto3.client('sagemaker-runtime')
    
    input_data = {"features": features}
    
    response = runtime.invoke_endpoint(
        EndpointName='readmission-risk-endpoint',
        ContentType='application/json',
        Body=json.dumps(input_data)
    )
    
    result = json.loads(response['Body'].read().decode())
    return result[0]  # Return first prediction
```

## Next Steps

1. Set up CloudWatch alarms for endpoint health
2. Implement A/B testing with multiple model versions
3. Set up SageMaker Model Registry for versioning
4. Configure auto-scaling based on traffic
5. Integrate with your application/API

