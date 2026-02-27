#!/bin/bash
# Deployment script for Smart Farming Advisor

set -e

echo "🚀 Smart Farming Advisor - Deployment Script"
echo "=============================================="

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI not found. Please install it first."
    exit 1
fi

# Check if SAM CLI is installed
if ! command -v sam &> /dev/null; then
    echo "❌ SAM CLI not found. Please install it first."
    exit 1
fi

# Get environment (default: dev)
ENVIRONMENT=${1:-dev}
echo "📦 Environment: $ENVIRONMENT"

# Get AWS region (default: ap-south-1)
AWS_REGION=${2:-ap-south-1}
echo "🌍 Region: $AWS_REGION"

# Build SAM application
echo ""
echo "🔨 Building SAM application..."
sam build --use-container

# Deploy SAM application
echo ""
echo "🚀 Deploying to AWS..."
sam deploy \
    --stack-name farming-advisor-$ENVIRONMENT \
    --region $AWS_REGION \
    --parameter-overrides Environment=$ENVIRONMENT \
    --capabilities CAPABILITY_IAM \
    --no-fail-on-empty-changeset \
    --resolve-s3

# Get outputs
echo ""
echo "📊 Deployment complete! Getting outputs..."
API_ENDPOINT=$(aws cloudformation describe-stacks \
    --stack-name farming-advisor-$ENVIRONMENT \
    --region $AWS_REGION \
    --query 'Stacks[0].Outputs[?OutputKey==`ApiEndpoint`].OutputValue' \
    --output text)

DATA_BUCKET=$(aws cloudformation describe-stacks \
    --stack-name farming-advisor-$ENVIRONMENT \
    --region $AWS_REGION \
    --query 'Stacks[0].Outputs[?OutputKey==`DataBucketName`].OutputValue' \
    --output text)

echo ""
echo "✅ Deployment successful!"
echo "========================="
echo "API Endpoint: $API_ENDPOINT"
echo "Data Bucket: $DATA_BUCKET"
echo ""
echo "📝 Next steps:"
echo "1. Request Bedrock model access in AWS Console"
echo "2. Upload initial data to S3: aws s3 sync data/ s3://$DATA_BUCKET/"
echo "3. Test API: curl -X POST $API_ENDPOINT -d @sample_request.json"
echo ""
