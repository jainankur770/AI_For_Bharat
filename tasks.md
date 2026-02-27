# Implementation Plan: Smart Farming Advisor (India Deployment)

## Overview

This implementation plan covers the complete deployment of the Smart Farming Advisor system on AWS with India-specific data sources, AWS Bedrock integration, and a Streamlit UI. The system will be deployed in AWS region ap-south-1 (Mumbai) with a budget of $150-180/month.

## Programming Language

**Python 3.11** will be used for all implementation tasks (Lambda functions, Streamlit UI, data processing).

## Tasks

- [ ] 1. Set up AWS infrastructure foundation
  - Create AWS account and configure IAM roles
  - Set up AWS CLI and SAM CLI locally
  - Request AWS Bedrock model access (Claude 3 Haiku, Titan Embeddings)
  - Create S3 buckets for data storage
  - Set up DynamoDB tables
  - Configure CloudWatch logging and alarms
  - _Requirements: All infrastructure requirements_

- [x] 2. Implement core data models and utilities
  - [x] 2.1 Create Python data models (dataclasses)
    - Implement SoilData, CropRecord, IndianLocation models
    - Implement UncertaintyRange with validation
    - Implement result models (SoilAnalysisResult, WeatherPredictionResult, etc.)
    - Implement AWS-specific models (DynamoDBCacheKey, S3DataPath, BedrockConfig)
    - _Requirements: Data Models section_
  
  - [ ]* 2.2 Write property test for UncertaintyRange validation
    - **Property 1: Uncertainty Range Validity**
    - **Validates: Requirements 2.2, 3.2, 4.2**
  
  - [x] 2.3 Create utility functions
    - Implement input validation functions
    - Implement hash function for cache keys
    - Implement error response formatting
    - Implement logging utilities
    - _Requirements: 1.1, 2.1, 3.1, 4.1_

- [ ] 3. Set up India-specific data ingestion
  - [ ] 3.1 Implement IMD weather data fetcher
    - Create Lambda function for IMD API integration
    - Parse IMD JSON/CSV responses
    - Store raw data in S3
    - Handle API failures with retry logic
    - _Requirements: 2.1_
  
  - [ ] 3.2 Implement Agmarknet price data fetcher
    - Create Lambda function for Agmarknet API integration
    - Parse mandi price data (3000+ markets)
    - Store raw data in S3
    - Handle API failures with fallback to cached data
    - _Requirements: 4.1_
  
  - [ ] 3.3 Implement ICAR soil data loader
    - Load ICAR soil science databases
    - Parse and normalize soil data
    - Store in S3 with metadata
    - _Requirements: 1.1_
  
  - [ ] 3.4 Implement Ministry of Agriculture yield data loader
    - Load government crop production statistics
    - Parse state-wise yield data
    - Store in S3 with metadata
    - _Requirements: 3.1_
  
  - [ ] 3.5 Create scheduled data ingestion Lambda
    - Implement orchestrator for all data sources
    - Schedule with EventBridge (daily at 2 AM IST)
    - Send SNS alerts on failures
    - _Requirements: All data source requirements_
  
  - [ ]* 3.6 Write unit tests for data ingestion
    - Test IMD API parsing
    - Test Agmarknet API parsing
    - Test error handling and retries
    - Test S3 storage operations

- [ ] 4. Checkpoint - Verify data ingestion
  - Ensure all data sources are fetching successfully, check S3 buckets for data, verify CloudWatch logs

- [ ] 5. Implement AWS Bedrock integration
  - [x] 5.1 Create Bedrock client wrapper
    - Implement BedrockClient class with retry logic
    - Configure Claude 3 Haiku model invocation
    - Configure Titan Embeddings generation
    - Implement exponential backoff for throttling
    - Handle quota exceeded errors
    - _Requirements: 6.1_
  
  - [ ] 5.2 Implement embedding generation service
    - Batch process documents (25 per API call)
    - Generate embeddings using Titan Embeddings G1
    - Cache embeddings in DynamoDB
    - Optimize for cost (minimize API calls)
    - _Requirements: 1.1, 2.1, 3.1, 4.1_
  
  - [ ]* 5.3 Write unit tests for Bedrock integration
    - Test Claude 3 Haiku invocation with mocked responses
    - Test Titan Embeddings generation
    - Test retry logic and error handling
    - Test response parsing

- [ ] 6. Implement ChromaDB vector store
  - [x] 6.1 Create ChromaDB manager
    - Implement ChromaDB initialization in Lambda
    - Implement S3 load/save operations
    - Create collections for each data type (soil, weather, yield, price)
    - Implement similarity search with metadata filtering
    - _Requirements: 1.1, 2.1, 3.1, 4.1_
  
  - [x] 6.2 Implement knowledge base manager
    - Implement retrieve_knowledge() method
    - Implement generate_embeddings() method
    - Implement context assembly for Claude prompts
    - Filter by Indian location (state/district)
    - _Requirements: 1.1, 2.1, 3.1, 4.1_
  
  - [ ]* 6.3 Write property test for knowledge retrieval
    - **Property 4: Knowledge Retrieval Success**
    - **Validates: Requirements 1.1, 2.1, 3.1, 4.1**
  
  - [ ]* 6.4 Write unit tests for ChromaDB operations
    - Test S3 load/save with mocked S3
    - Test similarity search
    - Test metadata filtering
    - Test cold start performance

- [ ] 7. Implement AI Soil Analyzer Lambda
  - [x] 7.1 Create soil analysis Lambda function
    - Implement analyze_soil() method
    - Build Claude prompt with ICAR knowledge
    - Invoke Bedrock Claude 3 Haiku
    - Parse JSON response
    - Calculate confidence scores
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7_
  
  - [ ]* 7.2 Write property test for soil analysis
    - **Property 2: Risk Score Validity**
    - **Property 3: Confidence Score Bounds**
    - **Property 7: Explanation Presence**
    - **Validates: Requirements 1.4, 1.5, 1.6_
  
  - [ ]* 7.3 Write property test for nutrient deficiency detection
    - **Property 15: Nutrient Deficiency Detection**
    - **Validates: Requirements 1.2**
  
  - [ ]* 7.4 Write unit tests for soil analyzer
    - Test prompt construction
    - Test response parsing
    - Test error handling (malformed JSON)
    - Test edge cases (extreme pH values)

- [ ] 8. Implement AI Weather Predictor Lambda
  - [x] 8.1 Create weather prediction Lambda function
    - Implement predict_weather_risks() method
    - Build Claude prompt with IMD climate data
    - Include monsoon pattern analysis
    - Invoke Bedrock Claude 3 Haiku
    - Parse JSON response with rainfall ranges
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7_
  
  - [ ]* 8.2 Write property test for weather prediction
    - **Property 1: Uncertainty Range Validity**
    - **Property 8: Conditional High-Risk Flagging**
    - **Validates: Requirements 2.2, 2.5**
  
  - [ ]* 8.3 Write unit tests for weather predictor
    - Test prompt construction with monsoon context
    - Test drought risk period identification
    - Test error handling
    - Test edge cases (monsoon failure years)

- [ ] 9. Implement AI Yield Predictor Lambda
  - [x] 9.1 Create yield prediction Lambda function
    - Implement predict_yield() method
    - Build Claude prompt with Ministry of Agriculture data
    - Include soil and weather analysis results
    - Invoke Bedrock Claude 3 Haiku
    - Parse JSON response with yield ranges
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7_
  
  - [ ]* 9.2 Write property test for yield prediction
    - **Property 1: Uncertainty Range Validity**
    - **Property 9: Conditional Low-Confidence Warning**
    - **Validates: Requirements 3.2, 3.7**
  
  - [ ]* 9.3 Write property test for degradation risk
    - **Property 16: Degradation Risk from Crop History**
    - **Validates: Requirements 1.3**
  
  - [ ]* 9.4 Write unit tests for yield predictor
    - Test factor contribution analysis
    - Test confidence score calculation
    - Test error handling
    - Test edge cases (first-time farmer, no crop history)

- [ ] 10. Implement AI Price Forecaster Lambda
  - [x] 10.1 Create price forecasting Lambda function
    - Implement forecast_prices() method
    - Build Claude prompt with Agmarknet price data
    - Include MSP and seasonal patterns
    - Invoke Bedrock Claude 3 Haiku
    - Parse JSON response with price ranges
    - Calculate income range (yield × price)
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7_
  
  - [ ]* 10.2 Write property test for price forecasting
    - **Property 1: Uncertainty Range Validity**
    - **Property 10: Income Calculation Correctness**
    - **Validates: Requirements 4.2, 4.4**
  
  - [ ]* 10.3 Write unit tests for price forecaster
    - Test mandi recommendations
    - Test volatility risk calculation
    - Test income range calculation
    - Test error handling

- [ ] 11. Checkpoint - Verify all AI components
  - Ensure all Lambda functions are working, test with sample inputs, verify Bedrock API calls, check CloudWatch logs

- [ ] 12. Implement Report Generator Lambda
  - [x] 12.1 Create report generation Lambda function
    - Implement generate_report() method
    - Build Claude prompt for farmer-friendly report
    - Include all analysis results
    - Invoke Bedrock Claude 3 Haiku with temperature=0.5
    - Parse and format report text
    - Add visual indicators (🟢🟡🔴)
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7_
  
  - [ ]* 12.2 Write property test for report generation
    - **Property 5: Disclaimer Presence**
    - **Property 11: Visual Indicator Presence**
    - **Property 12: Uncertainty Language Usage**
    - **Property 14: Extension Service Contact Information**
    - **Validates: Requirements 5.4, 5.5, 5.6, 6.6, 6.7**
  
  - [ ]* 12.3 Write unit tests for report generator
    - Test report structure
    - Test language validation (no guarantee words)
    - Test visual indicator formatting
    - Test disclaimer inclusion

- [ ] 13. Implement Orchestrator Lambda
  - [x] 13.1 Create orchestrator Lambda function
    - Implement main handler for API Gateway requests
    - Validate farmer input
    - Check DynamoDB cache (7-day TTL)
    - Invoke analysis Lambdas in sequence
    - Invoke report generator Lambda
    - Store results in DynamoDB cache
    - Return formatted response
    - _Requirements: All requirements_
  
  - [x] 13.2 Implement DynamoDB caching logic
    - Generate cache keys from input hash
    - Check cache before analysis
    - Store results with TTL (7 days)
    - Handle cache misses
    - _Requirements: 6.1_
  
  - [ ]* 13.3 Write unit tests for orchestrator
    - Test input validation
    - Test cache hit/miss scenarios
    - Test Lambda invocation sequence
    - Test error handling and rollback

- [ ] 14. Implement API Gateway integration
  - [x] 14.1 Create API Gateway REST API
    - Define /analyze POST endpoint
    - Configure request validation
    - Set up CORS for Streamlit UI
    - Configure rate limiting (100 requests/minute)
    - Set up API keys (optional)
    - _Requirements: All requirements_
  
  - [x] 14.2 Configure Lambda integrations
    - Connect API Gateway to Orchestrator Lambda
    - Set up request/response mappings
    - Configure error responses (400, 500, 503)
    - _Requirements: Error Handling section_
  
  - [ ]* 14.3 Write integration tests for API
    - Test /analyze endpoint with valid input
    - Test input validation errors
    - Test rate limiting
    - Test error responses

- [ ] 15. Implement Streamlit UI
  - [x] 15.1 Create Streamlit app structure
    - Implement main app.py with session state
    - Create step navigation functions
    - Implement constants (INDIAN_STATES, INDIAN_CROPS)
    - _Requirements: 5.1, 5.2, 5.3, 5.4_
  
  - [x] 15.2 Implement Step 1: Location selection
    - Create state dropdown with Indian states
    - Create district dropdown (populated based on state)
    - Add optional village input
    - Implement validation and next button
    - _Requirements: 5.1_
  
  - [x] 15.3 Implement Step 2: Crop selection
    - Create crop dropdown with Indian crops
    - Add planting date picker with validation
    - Add land area input with unit selector
    - Implement back/next navigation
    - _Requirements: 5.1_
  
  - [x] 15.4 Implement Step 3: Soil information
    - Add "Do you have soil test?" radio button
    - Conditional soil input fields (pH, NPK, organic matter)
    - Add helpful tooltips and validation
    - Show warning if no soil test
    - _Requirements: 5.1, 5.3_
  
  - [x] 15.5 Implement Step 4: Crop history (optional)
    - Add crop entry form (crop, year, season)
    - Implement add/remove crop functionality
    - Display added crops
    - Add skip button
    - _Requirements: 5.1_
  
  - [x] 15.6 Implement Step 5: Analysis progress
    - Show progress bar with status updates
    - Call API Gateway /analyze endpoint
    - Handle API errors gracefully
    - Display loading animation
    - _Requirements: 5.1_
  
  - [x] 15.7 Implement Step 6: Results display
    - Create tabs for Overview, Soil, Weather, Yield, Prices
    - Display metrics with visual indicators
    - Show detailed explanations
    - Add charts (bar charts, line graphs)
    - Implement PDF download button
    - Add "Start New Analysis" button
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_
  
  - [ ]* 15.8 Write unit tests for Streamlit UI
    - Test session state management
    - Test input validation
    - Test API call handling
    - Test error display

- [ ] 16. Containerize and deploy Streamlit UI
  - [x] 16.1 Create Docker container
    - Write Dockerfile for Streamlit app
    - Create requirements.txt with dependencies
    - Add health check endpoint
    - Build and test locally
    - _Requirements: Deployment section_
  
  - [ ] 16.2 Push to Amazon ECR
    - Create ECR repository
    - Build Docker image
    - Tag and push to ECR
    - _Requirements: Deployment section_
  
  - [ ] 16.3 Create ECS Fargate service
    - Create ECS cluster
    - Define ECS task definition (0.25 vCPU, 0.5 GB RAM)
    - Create ECS service with auto-scaling (1-3 tasks)
    - Configure health checks
    - _Requirements: Deployment section_
  
  - [ ] 16.4 Set up Application Load Balancer
    - Create ALB with HTTPS listener
    - Request SSL certificate from ACM
    - Configure target group for ECS tasks
    - Set up sticky sessions for Streamlit
    - _Requirements: Deployment section_
  
  - [ ]* 16.5 Write integration tests for Streamlit deployment
    - Test ALB health checks
    - Test HTTPS access
    - Test session persistence
    - Test auto-scaling behavior

- [ ] 17. Checkpoint - Verify end-to-end flow
  - Test complete flow from Streamlit UI to API to results, verify all steps work correctly, check CloudWatch logs

- [ ] 18. Implement monitoring and alerting
  - [ ] 18.1 Create CloudWatch dashboard
    - Add Lambda metrics (duration, errors, invocations)
    - Add Bedrock metrics (token usage, API calls)
    - Add DynamoDB metrics (read/write capacity, throttles)
    - Add ECS metrics (CPU, memory, task count)
    - Add cost metrics
    - _Requirements: 6.1_
  
  - [ ] 18.2 Set up CloudWatch alarms
    - Budget alarm at 80% ($144) and 95% ($171)
    - Bedrock API error rate > 10%
    - Lambda function errors > 5%
    - DynamoDB throttling > 10/minute
    - Indian data source failures > 3 consecutive
    - _Requirements: Error Handling section_
  
  - [ ] 18.3 Configure SNS notifications
    - Create SNS topic for alerts
    - Subscribe email addresses
    - Test alert delivery
    - _Requirements: Error Handling section_

- [ ] 19. Implement cost optimization
  - [ ] 19.1 Enable DynamoDB caching
    - Verify 7-day TTL on analysis_cache table
    - Monitor cache hit rate (target > 60%)
    - _Requirements: Cost Optimization section_
  
  - [ ] 19.2 Optimize Lambda functions
    - Right-size memory allocation (512-1024MB)
    - Set reserved concurrency to 10
    - Optimize cold start time (< 5 seconds)
    - _Requirements: Cost Optimization section_
  
  - [ ] 19.3 Configure S3 lifecycle policies
    - Transition to S3 IA after 30 days
    - Delete old backups after 90 days
    - _Requirements: Cost Optimization section_
  
  - [ ] 19.4 Optimize Bedrock usage
    - Verify using Claude 3 Haiku (not Sonnet)
    - Optimize prompt lengths
    - Batch embedding generation
    - _Requirements: Cost Optimization section_

- [ ] 20. Create deployment automation
  - [ ] 20.1 Write SAM template
    - Define all Lambda functions
    - Define DynamoDB tables
    - Define S3 buckets
    - Define API Gateway
    - Define ECS service and ALB
    - Define CloudWatch alarms
    - Define EventBridge rules
    - _Requirements: Deployment section_
  
  - [ ] 20.2 Create deployment scripts
    - Write deploy.sh for initial deployment
    - Write update.sh for updates
    - Write rollback.sh for rollbacks
    - _Requirements: Deployment section_
  
  - [ ] 20.3 Set up CI/CD pipeline
    - Create GitHub Actions workflow
    - Add build, test, and deploy stages
    - Add approval gate for production
    - _Requirements: Deployment section_

- [ ] 21. Write comprehensive documentation
  - [ ] 21.1 Create README.md
    - Add project overview
    - Add architecture diagram
    - Add setup instructions
    - Add deployment instructions
    - Add cost breakdown
    - _Requirements: All requirements_
  
  - [ ] 21.2 Create API documentation
    - Document /analyze endpoint
    - Add request/response examples
    - Add error codes and messages
    - _Requirements: All requirements_
  
  - [ ] 21.3 Create user guide
    - Add Streamlit UI screenshots
    - Add step-by-step usage guide
    - Add FAQ section
    - Add troubleshooting guide
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7_

- [ ] 22. Final checkpoint - Production readiness
  - Run all tests (unit, property, integration), verify cost is within budget, test with real Indian data sources, verify monitoring and alerts, perform load testing

## Notes

- Tasks marked with `*` are optional testing tasks and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties
- Unit tests validate specific examples and edge cases
- Focus on cost optimization throughout to stay within $150-180/month budget
- Use Python 3.11 for all implementation
- Deploy to AWS region ap-south-1 (Mumbai, India)
- Use AWS Bedrock Claude 3 Haiku for cost-effective LLM inference
- Use AWS Bedrock Titan Embeddings for vector generation
- Implement robust error handling for Indian data source failures
- Include India-specific context (monsoon patterns, MSP, Krishi Vigyan Kendra) throughout
