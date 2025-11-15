# Quick Start: Deploy to SageMaker

## Prerequisites Checklist

- [ ] AWS account with SageMaker access
- [ ] AWS CLI installed and configured (`aws configure`)
- [ ] IAM role with SageMaker permissions
- [ ] Model trained locally (`model.joblib` exists)

## Step-by-Step Deployment

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Ensure Model is Trained

```bash
# If not already done:
python data_prep.py
python train_model.py
```

This creates:
- `model.joblib` - Trained model
- `scaler.joblib` - Feature scaler
- `feature_names.joblib` - Feature names for inference

### 3. Set IAM Role (One-time setup)

```bash
# Option 1: Use environment variable
export SAGEMAKER_ROLE="arn:aws:iam::YOUR_ACCOUNT_ID:role/SageMakerExecutionRole"

# Option 2: Create role in AWS Console
# IAM → Roles → Create Role → AWS Service → SageMaker
# Attach: AmazonSageMakerFullAccess, AmazonS3FullAccess
```

### 4. Deploy to SageMaker

```bash
python deploy_sagemaker.py --test
```

This will:
1. Package model artifacts
2. Upload to S3
3. Create SageMaker model
4. Deploy endpoint (takes 5-10 minutes)
5. Test the endpoint

### 5. Test Endpoint

```bash
# Test with sample input
python invoke_endpoint.py --endpoint-name readmission-risk-endpoint

# Or with custom input
python invoke_endpoint.py --endpoint-name readmission-risk-endpoint --input-file sample_input.json
```

## Expected Output

```
Packaging model artifacts...
Model packaged successfully: model.tar.gz
Deploying to SageMaker...
Model uploaded to: s3://your-bucket/readmission-risk/models/model.tar.gz
Deploying endpoint: readmission-risk-endpoint...
✅ Deployment successful!
Endpoint name: readmission-risk-endpoint
```

## Cost Estimate

- **ml.t2.medium**: ~$0.05/hour (~$36/month if running 24/7)
- **ml.m5.large**: ~$0.12/hour (~$86/month if running 24/7)

**Tip**: Delete endpoint when not in use to avoid charges.

## Next Steps

- Monitor endpoint: `aws sagemaker describe-endpoint --endpoint-name readmission-risk-endpoint`
- View logs: `aws logs tail /aws/sagemaker/Endpoints/readmission-risk-endpoint --follow`
- Delete endpoint: `aws sagemaker delete-endpoint --endpoint-name readmission-risk-endpoint`

For detailed information, see `SAGEMAKER_DEPLOYMENT.md`.

