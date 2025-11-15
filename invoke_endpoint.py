"""
Invoke SageMaker endpoint for predictions
"""

import boto3
import json
import argparse

def invoke_endpoint(endpoint_name, input_data):
    """Invoke SageMaker endpoint with input data"""
    runtime = boto3.client('sagemaker-runtime')
    
    response = runtime.invoke_endpoint(
        EndpointName=endpoint_name,
        ContentType='application/json',
        Body=json.dumps(input_data)
    )
    
    result = json.loads(response['Body'].read().decode())
    return result

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Invoke SageMaker endpoint')
    parser.add_argument('--endpoint-name', type=str, required=True, help='SageMaker endpoint name')
    parser.add_argument('--input-file', type=str, help='JSON file with input data')
    parser.add_argument('--features', type=str, help='JSON string with features')
    
    args = parser.parse_args()
    
    # Prepare input data
    if args.input_file:
        with open(args.input_file, 'r') as f:
            input_data = json.load(f)
    elif args.features:
        input_data = json.loads(args.features)
    else:
        # Default sample input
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
        print("Using default sample input. Use --input-file or --features for custom input.")
    
    # Invoke endpoint
    print(f"Invoking endpoint: {args.endpoint_name}")
    print(f"Input: {json.dumps(input_data, indent=2)}")
    
    result = invoke_endpoint(args.endpoint_name, input_data)
    
    print("\nPrediction Result:")
    print(json.dumps(result, indent=2))

