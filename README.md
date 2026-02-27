# Smart Farming Advisor - India Deployment

An AI-powered decision support system for Indian farmers using AWS Bedrock, ChromaDB, and serverless architecture.

## Overview

The Smart Farming Advisor helps small-scale farmers make informed crop planning decisions by analyzing:
- **Soil Health**: Nutrient deficiencies and degradation risk
- **Weather Risks**: Drought and rainfall predictions based on IMD data
- **Crop Yields**: Expected yield ranges with uncertainty
- **Market Prices**: Price forecasts from Agmarknet data

## Architecture

### Technology Stack
- **LLM**: AWS Bedrock Claude 3 Haiku (cost-effective, high accuracy)
- **Embeddings**: AWS Bedrock Titan Embeddings G1
- **Vector DB**: ChromaDB (embedded in Lambda)
- **Compute**: AWS Lambda (Python 3.11)
- **Storage**: S3, DynamoDB
- **UI**: Streamlit on ECS Fargate
- **Region**: ap-south-1 (Mumbai)

### Cost Estimate
- **Total**: $88-124/month (well within $150-180 budget)
- **Bedrock**: ~$5-6/month
- **Lambda**: ~$10-15/month
- **DynamoDB**: ~$5-10/month
- **S3**: ~$5-10/month
- **ECS Fargate**: ~$20-30/month
- **ALB**: ~$16/month
- **Misc**: ~$10-15/month

## Project Structure

```
smart-farming-advisor/
├── src/
│   ├── models/
│   │   └── data_models.py          # Core data models
│   ├── utils/
│   │   ├── validation.py           # Input validation
│   │   ├── error_handling.py       # Error handling
│   │   └── logging_utils.py        # CloudWatch logging
│   ├── aws/
│   │   └── bedrock_client.py       # AWS Bedrock wrapper
│   ├── knowledge_base/
│   │   ├── chromadb_manager.py     # ChromaDB manager
│   │   └── knowledge_base_manager.py # Knowledge retrieval
│   ├── analyzers/
│   │   ├── soil_analyzer.py        # Soil analysis Lambda
│   │   ├── weather_predictor.py    # Weather prediction Lambda
│   │   ├── yield_predictor.py      # Yield prediction Lambda
│   │   └── price_forecaster.py     # Price forecasting Lambda
│   ├── lambdas/
│   │   ├── orchestrator/           # Main orchestrator Lambda
│   │   ├── report_generator/       # Report generation Lambda
│   │   └── data_ingestion/         # Data ingestion Lambda
│   └── ui/
│       └── streamlit_app.py        # Streamlit UI
├── tests/
│   ├── unit/                       # Unit tests
│   └── property/                   # Property-based tests
├── infrastructure/
│   ├── template.yaml               # SAM template
│   └── terraform/                  # Terraform configs (alternative)
├── data/
│   └── sample_data/                # Sample Indian agricultural data
├── requirements.txt
├── README.md
└── tasks.md                        # Implementation tasks
```

## India-Specific Data Sources

### Weather Data
- **IMD (India Meteorological Department)**: Historical climate data (30+ years)
- **Agromet Advisory Service**: Crop-specific weather advisories
- **API**: https://mausam.imd.gov.in/

### Soil Data
- **ICAR**: Soil health card data
- **NBSS&LUP**: Soil type classifications
- **State Agricultural Departments**: Regional soil databases

### Crop Yield Data
- **Ministry of Agriculture & Farmers Welfare**: Crop production statistics
- **Directorate of Economics and Statistics**: State-wise yield data
- **ICAR Research Institutes**: Crop-specific research

### Market Price Data
- **Agmarknet**: Real-time mandi prices (3000+ markets, 300+ commodities)
- **eNAM**: Unified market prices
- **API**: https://agmarknet.gov.in/

## Setup Instructions

### Prerequisites
1. AWS Account with Bedrock access
2. Python 3.11+
3. AWS CLI configured
4. SAM CLI (for deployment)

### Local Development

1. **Clone repository**
```bash
git clone <repository-url>
cd smart-farming-advisor
```

2. **Create virtual environment**
```bash
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
export AWS_REGION=ap-south-1
export S3_BUCKET=farming-advisor-data
export DYNAMODB_TABLE=farming-advisor-cache
```

5. **Run tests**
```bash
pytest tests/
```

### AWS Deployment

1. **Request Bedrock model access**
   - Go to AWS Bedrock console
   - Request access to Claude 3 Haiku and Titan Embeddings

2. **Deploy infrastructure**
```bash
sam build
sam deploy --guided
```

3. **Upload initial data to S3**
```bash
aws s3 sync data/sample_data/ s3://farming-advisor-data/
```

4. **Deploy Streamlit UI**
```bash
cd src/ui
docker build -t farming-advisor-ui .
aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.ap-south-1.amazonaws.com
docker tag farming-advisor-ui:latest <account-id>.dkr.ecr.ap-south-1.amazonaws.com/farming-advisor-ui:latest
docker push <account-id>.dkr.ecr.ap-south-1.amazonaws.com/farming-advisor-ui:latest
```

## Usage

### API Endpoint

**POST /analyze**

Request:
```json
{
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
  "land_area_unit": "hectares",
  "crop_history": [
    {
      "crop_name": "Wheat",
      "year": 2023,
      "season": "Rabi"
    }
  ]
}
```

Response:
```json
{
  "report_text": "...",
  "soil_analysis": {...},
  "weather_prediction": {...},
  "yield_prediction": {...},
  "price_forecast": {...},
  "visual_indicators": {...},
  "disclaimers": [...],
  "recommendations": [...]
}
```

### Streamlit UI

Access the UI at: `https://<alb-dns-name>`

The UI provides a step-by-step conversational interface:
1. Location selection (state, district)
2. Crop selection and planting date
3. Soil information (optional if no soil test)
4. Crop history (optional)
5. Analysis progress
6. Results with charts and recommendations

## Monitoring

### CloudWatch Dashboard
- Lambda metrics (duration, errors, invocations)
- Bedrock metrics (token usage, API calls)
- DynamoDB metrics (read/write capacity, throttles)
- ECS metrics (CPU, memory, task count)
- Cost metrics

### Alarms
- Budget alarm at 80% ($144) and 95% ($171)
- Bedrock API error rate > 10%
- Lambda function errors > 5%
- DynamoDB throttling > 10/minute

## Cost Optimization

1. **DynamoDB Caching**: 7-day TTL reduces Bedrock calls by 60-70%
2. **Batch Processing**: Daily data ingestion at 2 AM IST
3. **Lambda Optimization**: Right-sized memory (512-1024MB)
4. **S3 Lifecycle**: Transition to IA after 30 days
5. **Claude 3 Haiku**: 20x cheaper than Sonnet
6. **Reserved Concurrency**: Limit to 10 concurrent executions

## Testing

### Unit Tests
```bash
pytest tests/unit/ -v
```

### Property-Based Tests
```bash
pytest tests/property/ -v
```

### Integration Tests
```bash
pytest tests/integration/ -v
```

## Contributing

1. Follow the task list in `tasks.md`
2. Write tests for all new code
3. Use Black for code formatting
4. Run linting with Flake8
5. Update documentation

## License

MIT License

## Support

For issues or questions:
- GitHub Issues: <repository-url>/issues
- Email: support@example.com

## Acknowledgments

- India Meteorological Department (IMD)
- Agmarknet
- Indian Council of Agricultural Research (ICAR)
- Ministry of Agriculture & Farmers Welfare
