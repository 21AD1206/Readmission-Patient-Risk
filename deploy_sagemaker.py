"""
Deploy Patient Readmission Risk Model to AWS SageMaker
This script packages the model and deploys it to SageMaker
"""

import boto3
import sagemaker
from sagemaker.sklearn import SKLearnModel
from sagemaker import get_execution_role
import os
import tarfile
import json
from datetime import datetime

# Configuration
MODEL_NAME = 'readmission-risk-model'
ENDPOINT_NAME = 'readmission-risk-endpoint'
INSTANCE_TYPE = 'ml.t2.medium'  # Change to ml.m5.large for production
REGION = 'us-east-1'  # Change to your preferred region

def package_model():
    """Package model artifacts for SageMaker"""
    print("Packaging model artifacts...")
    
    # Check if model files exist
    if not os.path.exists('model.joblib'):
        raise FileNotFoundError("model.joblib not found. Please run train_model.py first.")
    if not os.path.exists('scaler.joblib'):
        raise FileNotFoundError("scaler.joblib not found. Please run data_prep.py first.")
    
    # Create model directory
    os.makedirs('model', exist_ok=True)
    
    # Copy model files
    import shutil
    shutil.copy('model.joblib', 'model/model.joblib')
    shutil.copy('scaler.joblib', 'model/scaler.joblib')
    shutil.copy('inference.py', 'model/inference.py')
    
    # Copy feature names if available
    if os.path.exists('feature_names.joblib'):
        shutil.copy('feature_names.joblib', 'model/feature_names.joblib')
        print("Included feature_names.joblib in package")
    else:
        print("Warning: feature_names.joblib not found. Run train_model.py to generate it.")
    
    # Create tar.gz archive
    with tarfile.open('model.tar.gz', 'w:gz') as tar:
        tar.add('model', arcname='.')
    
    print("Model packaged successfully: model.tar.gz")
    return 'model.tar.gz'

def deploy_to_sagemaker(model_path, s3_bucket=None, s3_prefix='readmission-risk'):
    """Deploy model to SageMaker"""
    print("Deploying to SageMaker...")
    
    # Initialize SageMaker session
    session = sagemaker.Session()
    
    # Get execution role (or use provided role ARN)
    try:
        role = get_execution_role()
    except:
        print("Warning: Could not get execution role automatically.")
        print("Please set SAGEMAKER_ROLE environment variable or update the script with your role ARN.")
        role = os.environ.get('SAGEMAKER_ROLE', 'arn:aws:iam::YOUR_ACCOUNT:role/SageMakerExecutionRole')
    
    # Upload model to S3
    if s3_bucket is None:
        s3_bucket = session.default_bucket()
    
    s3_model_path = session.upload_data(
        path=model_path,
        bucket=s3_bucket,
        key_prefix=f'{s3_prefix}/models'
    )
    
    print(f"Model uploaded to: s3://{s3_bucket}/{s3_prefix}/models/{os.path.basename(model_path)}")
    
    # Create SKLearn model
    sklearn_model = SKLearnModel(
        model_data=s3_model_path,
        role=role,
        entry_point='inference.py',
        framework_version='1.0-1',  # scikit-learn version
        py_version='py3'
    )
    
    # Deploy model to endpoint
    print(f"Deploying endpoint: {ENDPOINT_NAME}...")
    print("This may take 5-10 minutes...")
    
    predictor = sklearn_model.deploy(
        initial_instance_count=1,
        instance_type=INSTANCE_TYPE,
        endpoint_name=ENDPOINT_NAME
    )
    
    print(f"\n✅ Deployment successful!")
    print(f"Endpoint name: {ENDPOINT_NAME}")
    print(f"Endpoint ARN: {predictor.endpoint_name}")
    
    return predictor

def test_endpoint(endpoint_name):
    """Test the deployed endpoint with sample data"""
    print("\nTesting endpoint...")
    
    runtime = boto3.client('sagemaker-runtime', region_name=REGION)
    
    # Sample input data
    sample_input = {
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
        EndpointName=endpoint_name,
        ContentType='application/json',
        Body=json.dumps(sample_input)
    )
    
    result = json.loads(response['Body'].read().decode())
    print(f"Test prediction result: {json.dumps(result, indent=2)}")
    
    return result

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Deploy model to SageMaker')
    parser.add_argument('--bucket', type=str, help='S3 bucket name (optional)')
    parser.add_argument('--prefix', type=str, default='readmission-risk', help='S3 key prefix')
    parser.add_argument('--instance-type', type=str, default=INSTANCE_TYPE, help='SageMaker instance type')
    parser.add_argument('--test', action='store_true', help='Test endpoint after deployment')
    parser.add_argument('--endpoint-name', type=str, default=ENDPOINT_NAME, help='Endpoint name')
    
    args = parser.parse_args()
    
    # Package model
    model_path = package_model()
    
    # Deploy to SageMaker
    predictor = deploy_to_sagemaker(
        model_path=model_path,
        s3_bucket=args.bucket,
        s3_prefix=args.prefix
    )
    
    # Test endpoint if requested
    if args.test:
        test_endpoint(args.endpoint_name)
    
    print("\n" + "="*50)
    print("Deployment Complete!")
    print("="*50)
    print(f"\nTo invoke the endpoint, use:")
    print(f"  python invoke_endpoint.py --endpoint-name {args.endpoint_name}")
    print(f"\nTo delete the endpoint:")
    print(f"  aws sagemaker delete-endpoint --endpoint-name {args.endpoint_name}")

