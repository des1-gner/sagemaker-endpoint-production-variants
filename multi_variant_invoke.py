"""
SageMaker Multi-Variant Endpoint Testing Script

This script demonstrates how to:
1. Target specific production variants for testing
2. Observe automatic traffic distribution based on variant weights
3. View endpoint configuration details

Prerequisites:
- boto3 installed: pip install boto3
- AWS credentials configured with sagemaker:InvokeEndpoint permission
- Replace placeholders with your actual values

Documentation:
https://docs.aws.amazon.com/sagemaker/latest/dg/model-ab-testing.html
"""

import boto3
import json

# Configuration - Update these values
REGION = '<your-aws-region>'  # Example: 'us-east-1'
ENDPOINT_NAME = '<your-endpoint-name>'
VARIANT_1_NAME = '<your-variant-name-1>'
VARIANT_2_NAME = '<your-variant-name-2>'

# Update this payload to match your model's expected input format and feature count
test_payload_csv = '1.0,2.0,3.0,4.0'

runtime_client = boto3.client('sagemaker-runtime', region_name=REGION)

print("Testing Production Variants\n" + "="*60)

# Test Variant 1 explicitly
try:
    response = runtime_client.invoke_endpoint(
        EndpointName=ENDPOINT_NAME,
        ContentType='text/csv',
        Body=test_payload_csv,
        TargetVariant=VARIANT_1_NAME
    )
    print(f"Variant 1 ({VARIANT_1_NAME}):")
    print(f"  Invoked: {response['InvokedProductionVariant']}")
    print(f"  Prediction: {response['Body'].read().decode()}\n")
except Exception as e:
    print(f"Error testing Variant 1: {e}\n")

# Test Variant 2 explicitly
try:
    response = runtime_client.invoke_endpoint(
        EndpointName=ENDPOINT_NAME,
        ContentType='text/csv',
        Body=test_payload_csv,
        TargetVariant=VARIANT_2_NAME
    )
    print(f"Variant 2 ({VARIANT_2_NAME}):")
    print(f"  Invoked: {response['InvokedProductionVariant']}")
    print(f"  Prediction: {response['Body'].read().decode()}\n")
except Exception as e:
    print(f"Error testing Variant 2: {e}\n")

# Test automatic traffic distribution based on variant weights
print("="*60)
print("Traffic Distribution Test (20 requests without TargetVariant)")
print("Distribution is based on the InitialVariantWeight of each variant\n")

variant_counts = {}
for i in range(20):
    try:
        response = runtime_client.invoke_endpoint(
            EndpointName=ENDPOINT_NAME,
            ContentType='text/csv',
            Body=test_payload_csv
        )
        variant = response['InvokedProductionVariant']
        variant_counts[variant] = variant_counts.get(variant, 0) + 1
    except Exception as e:
        print(f"Request {i+1} failed: {e}")

print("Results:")
for variant, count in sorted(variant_counts.items()):
    print(f"  {variant}: {count} requests ({count*5}%)")

# Display endpoint configuration
print("\n" + "="*60)
print("Endpoint Configuration Details\n")

try:
    sagemaker_client = boto3.client('sagemaker', region_name=REGION)
    response = sagemaker_client.describe_endpoint(EndpointName=ENDPOINT_NAME)
    
    for variant in response['ProductionVariants']:
        instance_type = variant.get('InstanceType', variant.get('CurrentInstanceType', 'N/A'))
        print(f"{variant['VariantName']}:")
        print(f"  Instance Type: {instance_type}")
        print(f"  Instance Count: {variant.get('CurrentInstanceCount', 'N/A')}")
        print(f"  Variant Weight: {variant['CurrentWeight']}")
        print()
except Exception as e:
    print(f"Error retrieving endpoint details: {e}")
