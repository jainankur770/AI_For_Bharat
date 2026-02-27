# Smart Farming Advisor - Deployment Guide

## 🎯 Overview

Complete deployment guide for the Smart Farming Advisor system on AWS with India-specific data sources.

## 📋 Prerequisites

### Required Tools
- AWS Account with Bedrock access
- AWS CLI configured (`aws configure`)
- SAM CLI installed
- Docker installed (for Streamlit UI)
- Python 3.11+

### AWS Bedrock Access
1. Go to AWS Bedrock console (ap-south-1 region)
2. Request model access for:
   - **Claude 3 Haiku** (`anthropic.claude-3-haiku-20240307-v1:0`)
   - **Titan Embeddings G1** (`amazon.titan-embed-text-v1`)
3. Wait for approval (usually instant)

## 🚀 Deployment Steps

### Step 1: Deploy Backend Infrastructure

```bash
# Clone repository
git clone <repository-url>
cd smart-farming-advisor

# Install Python dependencies
pip install -r requirements.txt

# Deploy using SAM
./deploy.sh dev ap-south-1
```

This will create:
- ✅ S3 bucket for data storage
- ✅ DynamoDB table for caching
- ✅ Lambda function (Orchestrator)
- ✅ API Gateway REST API
- ✅ CloudWatch alarms

### Step 2: Upload Initial Data

```bash
# Get bucket name from deployment output
DATA_BUCKET=$(aws cloudformation describe-stacks \
    --stack-name farming-advisor-dev \
    --region ap-south-1 \
    --query 'Stacks[0].Outputs[?OutputKey==`DataBucketName`].OutputValue' \
    --output text)

# Upload sample data (if available)
aws s3 sync data/ s3://$DATA_BUCKET/
```

### Step 3: Test API

```bash
# Get API endpoint
API_ENDPOINT=$(aws cloudformation describe-stacks \
    --stack-name farming-advisor-dev \
    --region ap-south-1 \
    --query 'Stacks[0].Outputs[?OutputKey==`ApiEndpoint`].OutputValue' \
    --output text)

# Test with sample request
curl -X POST $API_ENDPOINT \
    -H "Content-Type: application/json" \
    -d @sample_request.json
```

### Step 4: Deploy Streamlit UI (Optional)

```bash
# Build Docker image
cd src/ui
docker build -t farming-advisor-ui .

# Create ECR repository
aws ecr create-repository \
    --repository-name farming-advisor-ui \
    --region ap-south-1

# Get ECR login
aws ecr get-login-password --region ap-south-1 | \
    docker login --username AWS --password-stdin \
    <account-id>.dkr.ecr.ap-south-1.amazonaws.com

# Tag and push
docker tag farming-advisor-ui:latest \
    <account-id>.dkr.ecr.ap-south-1.amazonaws.com/farming-advisor-ui:latest

docker push <account-id>.dkr.ecr.ap-south-1.amazonaws.com/farming-advisor-ui:latest

# Deploy to ECS Fargate (manual via console or add to SAM template)
```

## 📊 Architecture Overview

```
┌─────────────────┐
│  Streamlit UI   │ (ECS Fargate)
│  (Port 8501)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  API Gateway    │ (REST API)
│  /analyze       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Orchestrator   │ (Lambda)
│  Lambda         │
└────────┬────────┘
         │
    ┌────┴────┬────────┬────────┐
    ▼         ▼        ▼        ▼
┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐
│ Soil  │ │Weather│ │ Yield │ │ Price │
│Analyzer│ │Predict│ │Predict│ │Forecast│
└───┬───┘ └───┬───┘ └───┬───┘ └───┬───┘
    │         │         │         │
    └─────────┴─────────┴─────────┘
              │
              ▼
    ┌─────────────────┐
    │  AWS Bedrock    │
    │  Claude 3 Haiku │
    │  Titan Embeddings│
    └─────────────────┘
              │
              ▼
    ┌─────────────────┐
    │   ChromaDB      │ (S3-backed)
    │  Vector Store   │
    └─────────────────┘
```

## 💰 Cost Breakdown

### Monthly Costs (Estimated)

| Service | Usage | Cost |
|---------|-------|------|
| **AWS Bedrock** | | |
| Claude 3 Haiku | 10M input, 2M output tokens | $5-6 |
| Titan Embeddings | 5M tokens | $0.50 |
| **Lambda** | 100K requests, 1024MB | $10-15 |
| **DynamoDB** | On-demand, 100K reads/writes | $5-10 |
| **S3** | 300GB storage | $5-10 |
| **API Gateway** | 100K requests | $2 |
| **ECS Fargate** | 0.25 vCPU, 0.5GB RAM | $20-30 |
| **ALB** | 1 load balancer | $16 |
| **CloudWatch** | Logs, metrics | $5-10 |
| **Data Transfer** | Misc | $10-15 |
| **Total** | | **$88-124/month** |

**Budget**: $150-180/month ✅ (Well within limits!)

## 🔧 Configuration

### Environment Variables

Set in SAM template or Lambda console:

```bash
S3_BUCKET=farming-advisor-data-dev
DYNAMODB_TABLE=farming-advisor-cache-dev
CACHE_TTL_DAYS=7
AWS_REGION=ap-south-1
LOG_LEVEL=INFO
```

### Streamlit UI Configuration

Set environment variable for API endpoint:

```bash
API_ENDPOINT=https://<api-id>.execute-api.ap-south-1.amazonaws.com/dev/analyze
```

## 📈 Monitoring

### CloudWatch Dashboard

Access at: AWS Console → CloudWatch → Dashboards

Metrics to monitor:
- Lambda invocations, duration, errors
- Bedrock token usage and costs
- DynamoDB read/write capacity
- API Gateway requests and latency
- ECS task CPU and memory

### Alarms

Configured alarms:
- ✅ Budget at 80% ($144)
- ✅ Budget at 95% ($171)
- ✅ Lambda error rate > 5%
- ✅ DynamoDB throttling > 10/min

## 🧪 Testing

### Unit Tests

```bash
pytest tests/unit/ -v
```

### Integration Tests

```bash
# Set API endpoint
export API_ENDPOINT=<your-api-endpoint>

# Run integration tests
pytest tests/integration/ -v
```

### Manual Testing

```bash
# Test API directly
curl -X POST $API_ENDPOINT \
    -H "Content-Type: application/json" \
    -d '{
      "soil_data": {
        "ph_level": 6.5,
        "organic_matter_percentage": 2.5,
        "nitrogen_ppm": 180,
        "phosphorus_ppm": 25,
        "potassium_ppm": 150
      },
      "location": {
        "state": "Maharashtra",
        "district": "Pune"
      },
      "crop_type": "Rice",
      "planting_date": "2024-06-15",
      "land_area": 2.5,
      "land_area_unit": "hectares"
    }'
```

## 🔄 Updates and Maintenance

### Update Lambda Code

```bash
# Make code changes
# ...

# Redeploy
sam build
sam deploy
```

### Update Streamlit UI

```bash
# Make UI changes
# ...

# Rebuild and push Docker image
cd src/ui
docker build -t farming-advisor-ui .
docker tag farming-advisor-ui:latest \
    <account-id>.dkr.ecr.ap-south-1.amazonaws.com/farming-advisor-ui:latest
docker push <account-id>.dkr.ecr.ap-south-1.amazonaws.com/farming-advisor-ui:latest

# Update ECS service (force new deployment)
aws ecs update-service \
    --cluster farming-advisor-cluster \
    --service farming-advisor-ui-service \
    --force-new-deployment \
    --region ap-south-1
```

### Update ChromaDB Data

```bash
# Upload new data to S3
aws s3 cp new_data.json s3://$DATA_BUCKET/chromadb/

# Lambda will automatically load on next cold start
# Or manually trigger a cold start by updating Lambda configuration
```

## 🐛 Troubleshooting

### Issue: Lambda timeout

**Solution**: Increase timeout in template.yaml (max 900 seconds)

### Issue: Bedrock throttling

**Solution**: 
- Implement exponential backoff (already done)
- Request quota increase in AWS Console

### Issue: High costs

**Solution**:
- Check CloudWatch metrics for unexpected usage
- Verify caching is working (check DynamoDB)
- Reduce Lambda memory if possible

### Issue: ChromaDB not loading

**Solution**:
- Check S3 bucket permissions
- Verify ChromaDB data exists in S3
- Check Lambda logs in CloudWatch

## 📚 Additional Resources

- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [SAM CLI Documentation](https://docs.aws.amazon.com/serverless-application-model/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [ChromaDB Documentation](https://docs.trychroma.com/)

## 🆘 Support

For issues or questions:
- GitHub Issues: <repository-url>/issues
- Email: support@example.com

## 📝 License

MIT License
