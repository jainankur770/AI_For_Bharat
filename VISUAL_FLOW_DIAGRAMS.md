# Smart Farming Advisor - Visual Flow Diagrams

## 📊 Complete System Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER INTERACTION                                │
│                                                                               │
│  👨‍🌾 Farmer                                                                   │
│  Opens Browser → http://farming-advisor-ui.com                              │
│                                                                               │
│  Fills Form:                                                                 │
│  ├── 📍 Location: Maharashtra, Pune                                         │
│  ├── 🌾 Crop: Rice, 2.5 hectares                                            │
│  ├── 🧪 Soil: pH 6.5, NPK levels                                            │
│  └── 📅 History: Previous crops                                             │
│                                                                               │
│  Clicks "Analyze" Button                                                     │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │
                                    │ HTTPS POST Request
                                    │ JSON payload
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           API GATEWAY LAYER                                  │
│                                                                               │
│  🌐 AWS API Gateway (ap-south-1)                                            │
│  Endpoint: POST /analyze                                                     │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐           │
│  │ 1. Receive Request                                           │           │
│  │ 2. Validate JSON format                                      │           │
│  │ 3. Check rate limit (100 req/min)                           │           │
│  │ 4. Add CORS headers                                          │           │
│  │ 5. Forward to Lambda                                         │           │
│  └─────────────────────────────────────────────────────────────┘           │
│                                                                               │
│  Rate Limit: ✅ 100 requests/minute                                         │
│  CORS: ✅ Enabled for all origins                                           │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │
                                    │ Lambda Invocation
                                    │ Event object
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        ORCHESTRATOR LAMBDA                                   │
│                                                                               │
│  ⚡ Lambda Function: farming-advisor-orchestrator-dev                       │
│  Memory: 1024 MB | Timeout: 60s | Concurrency: 10                          │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐           │
│  │ STEP 1: Initialize (Cold Start Only)                        │           │
│  │ ├── Load Bedrock client                                     │           │
│  │ ├── Load ChromaDB from S3 (~2-3 seconds)                   │           │
│  │ └── Initialize AI analyzers                                 │           │
│  └─────────────────────────────────────────────────────────────┘           │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐           │
│  │ STEP 2: Validate Input                                      │           │
│  │ ├── Check: Valid state, district                            │           │
│  │ ├── Check: Valid crop type                                  │           │
│  │ ├── Check: pH range (4-9)                                   │           │
│  │ ├── Check: NPK values (non-negative)                        │           │
│  │ └── Check: Date range (not too far past/future)            │           │
│  └─────────────────────────────────────────────────────────────┘           │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐           │
│  │ STEP 3: Check Cache                                         │           │
│  │ ├── Generate SHA256 hash of input                           │           │
│  │ ├── Query DynamoDB: cache_key = hash                        │           │
│  │ ├── If found AND age < 7 days:                             │           │
│  │ │   └── Return cached result (< 1 second) ⚡               │           │
│  │ └── If not found:                                           │           │
│  │     └── Continue to analysis                                │           │
│  └─────────────────────────────────────────────────────────────┘           │
│                                                                               │
│  Cache Hit Rate: 60-70% (saves $$$)                                         │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │
                                    │ Cache Miss - Start Analysis
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         AI ANALYSIS PIPELINE                                 │
│                         (Sequential Execution)                               │
│                                                                               │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │ 🌱 STEP 1: SOIL ANALYSIS (~8-10 seconds)                             │ │
│  │                                                                         │ │
│  │ Input: pH 6.5, NPK levels, crop history                               │ │
│  │                                                                         │ │
│  │ 1. Build Query: "Soil health for Rice, pH 6.5, NPK..."               │ │
│  │    ↓                                                                   │ │
│  │ 2. Generate Embedding (Titan) → [1536 dimensions]                    │ │
│  │    ↓                                                                   │ │
│  │ 3. ChromaDB Search (soil_knowledge collection)                        │ │
│  │    ├── Similarity search (cosine)                                     │ │
│  │    ├── Filter: state=Maharashtra                                      │ │
│  │    └── Return: Top 5 ICAR documents                                   │ │
│  │    ↓                                                                   │ │
│  │ 4. Build Claude Prompt:                                               │ │
│  │    ├── Retrieved ICAR knowledge                                       │ │
│  │    ├── Farmer's soil data                                             │ │
│  │    ├── Crop history                                                   │ │
│  │    └── Indian context (monsoon, climate)                              │ │
│  │    ↓                                                                   │ │
│  │ 5. Invoke Claude 3 Haiku                                              │ │
│  │    ├── Model: anthropic.claude-3-haiku-20240307-v1:0                 │ │
│  │    ├── Temperature: 0.3 (deterministic)                               │ │
│  │    ├── Max tokens: 2000                                               │ │
│  │    └── Cost: ~$0.001 per request                                      │ │
│  │    ↓                                                                   │ │
│  │ 6. Parse JSON Response                                                │ │
│  │    ↓                                                                   │ │
│  │ Output:                                                                │ │
│  │ ├── risk_score: MEDIUM 🟡                                             │ │
│  │ ├── nutrient_deficiencies: ["Nitrogen deficiency"]                   │ │
│  │ ├── degradation_risk: "Moderate"                                      │ │
│  │ ├── confidence_score: 0.75                                            │ │
│  │ └── explanation: "Your soil has moderate nitrogen..."                 │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                    │                                          │
│                                    ▼                                          │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │ ☁️ STEP 2: WEATHER PREDICTION (~8-10 seconds)                        │ │
│  │                                                                         │ │
│  │ Input: Location, planting date (June 15), crop (Rice)                │ │
│  │                                                                         │ │
│  │ 1. Determine Season: June → Kharif (Monsoon)                         │ │
│  │    ↓                                                                   │ │
│  │ 2. Build Query: "Weather Maharashtra June, monsoon, Rice"            │ │
│  │    ↓                                                                   │ │
│  │ 3. ChromaDB Search (weather_knowledge collection)                     │ │
│  │    └── Return: IMD historical data (30+ years)                        │ │
│  │    ↓                                                                   │ │
│  │ 4. Build Claude Prompt:                                               │ │
│  │    ├── IMD climate data                                               │ │
│  │    ├── Monsoon patterns (SW monsoon: June-Sept)                      │ │
│  │    ├── Crop water requirements                                        │ │
│  │    └── Critical growth stages                                         │ │
│  │    ↓                                                                   │ │
│  │ 5. Invoke Claude 3 Haiku                                              │ │
│  │    ↓                                                                   │ │
│  │ Output:                                                                │ │
│  │ ├── risk_score: LOW 🟢                                                │ │
│  │ ├── rainfall_range: 800-1200-1600 mm                                 │ │
│  │ ├── drought_risk_periods: [Week 8: MEDIUM]                           │ │
│  │ ├── monsoon_impact: "Normal monsoon expected..."                     │ │
│  │ └── confidence_score: 0.82                                            │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                    │                                          │
│                                    ▼                                          │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │ 🌾 STEP 3: YIELD PREDICTION (~8-10 seconds)                          │ │
│  │                                                                         │ │
│  │ Input: Crop, area, soil analysis, weather prediction                 │ │
│  │                                                                         │ │
│  │ 1. Build Query: "Rice yield Maharashtra, soil MEDIUM, weather LOW"   │ │
│  │    ↓                                                                   │ │
│  │ 2. ChromaDB Search (yield_knowledge collection)                       │ │
│  │    └── Return: Ministry of Agriculture yield data                     │ │
│  │    ↓                                                                   │ │
│  │ 3. Build Claude Prompt:                                               │ │
│  │    ├── Historical yield data                                          │ │
│  │    ├── Soil analysis results                                          │ │
│  │    ├── Weather prediction results                                     │ │
│  │    └── Small farm context (1-2 hectares)                              │ │
│  │    ↓                                                                   │ │
│  │ 4. Invoke Claude 3 Haiku                                              │ │
│  │    ↓                                                                   │ │
│  │ Output:                                                                │ │
│  │ ├── yield_range: 35-45-55 quintals/hectare                           │ │
│  │ ├── factor_contributions:                                             │ │
│  │ │   ├── soil_health: "Nitrogen affects yield by 10-15%"              │ │
│  │ │   └── weather_risk: "Good monsoon supports growth"                 │ │
│  │ └── confidence_score: 0.78                                            │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                    │                                          │
│                                    ▼                                          │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │ 💰 STEP 4: PRICE FORECASTING (~8-10 seconds)                         │ │
│  │                                                                         │ │
│  │ Input: Crop, harvest date (Oct), location, yield                     │ │
│  │                                                                         │ │
│  │ 1. Calculate Harvest: June 15 + 120 days = October 13                │ │
│  │    ↓                                                                   │ │
│  │ 2. Build Query: "Rice prices Maharashtra October, mandi, MSP"        │ │
│  │    ↓                                                                   │ │
│  │ 3. ChromaDB Search (price_knowledge collection)                       │ │
│  │    └── Return: Agmarknet historical prices                            │ │
│  │    ↓                                                                   │ │
│  │ 4. Build Claude Prompt:                                               │ │
│  │    ├── Historical mandi prices                                        │ │
│  │    ├── MSP (Minimum Support Price)                                    │ │
│  │    ├── Seasonal patterns                                              │ │
│  │    └── Yield prediction                                               │ │
│  │    ↓                                                                   │ │
│  │ 5. Invoke Claude 3 Haiku                                              │ │
│  │    ↓                                                                   │ │
│  │ 6. Calculate Income: yield × price (each scenario)                   │ │
│  │    ↓                                                                   │ │
│  │ Output:                                                                │ │
│  │ ├── price_range: ₹1800-2100-2400 per quintal                         │ │
│  │ ├── volatility_risk: LOW 🟢                                           │ │
│  │ ├── income_range: ₹63,000-94,500-132,000                             │ │
│  │ ├── mandi_recommendations: ["Pune APMC", "Baramati"]                 │ │
│  │ └── confidence_score: 0.71                                            │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                    │                                          │
│                                    ▼                                          │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │ 📝 STEP 5: REPORT GENERATION (~5-8 seconds)                          │ │
│  │                                                                         │ │
│  │ Input: All analysis results                                           │ │
│  │                                                                         │ │
│  │ 1. Collect Results:                                                   │ │
│  │    ├── Soil analysis                                                  │ │
│  │    ├── Weather prediction                                             │ │
│  │    ├── Yield prediction                                               │ │
│  │    └── Price forecast                                                 │ │
│  │    ↓                                                                   │ │
│  │ 2. Build Comprehensive Prompt:                                        │ │
│  │    ├── All results                                                    │ │
│  │    ├── Farmer context                                                 │ │
│  │    └── Instructions: Simple language, visual indicators              │ │
│  │    ↓                                                                   │ │
│  │ 3. Invoke Claude 3 Haiku (temperature: 0.5)                          │ │
│  │    └── Higher temperature for natural language                        │ │
│  │    ↓                                                                   │ │
│  │ 4. Generate Components:                                               │ │
│  │    ├── report_text: Full narrative                                    │ │
│  │    ├── visual_indicators: 🟢🟡🔴                                      │ │
│  │    ├── recommendations: Action items                                  │ │
│  │    └── disclaimers: AI limitations                                    │ │
│  │    ↓                                                                   │ │
│  │ Output: Complete FarmerReport                                         │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│                                                                               │
│  Total Analysis Time: ~40-50 seconds (first time)                           │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │
                                    │ Save to Cache
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          CACHE STORAGE                                       │
│                                                                               │
│  💾 DynamoDB Table: farming-advisor-cache-dev                               │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐           │
│  │ Save Result:                                                 │           │
│  │ ├── cache_key: SHA256(input_json)                          │           │
│  │ ├── result: Complete analysis JSON                          │           │
│  │ ├── timestamp: 2026-02-27T10:30:00Z                        │           │
│  │ ├── ttl: timestamp + 7 days (auto-delete)                  │           │
│  │ └── metadata: state, crop, season                           │           │
│  └─────────────────────────────────────────────────────────────┘           │
│                                                                               │
│  Storage Cost: ~$0.25/month (1 GB free tier)                               │
│  TTL: 7 days (automatic cleanup)                                            │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │
                                    │ Return Response
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        RESPONSE TO USER                                      │
│                                                                               │
│  📤 JSON Response (via API Gateway)                                         │
│                                                                               │
│  {                                                                           │
│    "status": "success",                                                      │
│    "analysis": {                                                             │
│      "soil": { risk_score: "MEDIUM", ... },                                │
│      "weather": { risk_score: "LOW", ... },                                │
│      "yield": { yield_range: [35, 45, 55], ... },                          │
│      "price": { price_range: [1800, 2100, 2400], ... }                     │
│    },                                                                        │
│    "report": {                                                               │
│      "report_text": "Full narrative...",                                    │
│      "recommendations": [...],                                               │
│      "visual_indicators": {...}                                             │
│    },                                                                        │
│    "metadata": {                                                             │
│      "cached": false,                                                        │
│      "processing_time_seconds": 42.3                                        │
│    }                                                                         │
│  }                                                                           │
│                                                                               │
│  Response Time:                                                              │
│  ├── Cache Hit: < 1 second ⚡                                               │
│  └── Cache Miss: 40-50 seconds 🔄                                           │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │
                                    │ Display Results
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         UI DISPLAY                                           │
│                                                                               │
│  🖥️ Streamlit UI - Results Page                                            │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐           │
│  │ TAB 1: SOIL ANALYSIS                                         │           │
│  │ ├── Risk Score: 🟡 MEDIUM                                   │           │
│  │ ├── Nutrient Deficiencies: Nitrogen                         │           │
│  │ ├── Recommendations: Apply urea 50 kg/hectare               │           │
│  │ └── Confidence: 75%                                          │           │
│  └─────────────────────────────────────────────────────────────┘           │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐           │
│  │ TAB 2: WEATHER PREDICTION                                    │           │
│  │ ├── Risk Score: 🟢 LOW                                      │           │
│  │ ├── Rainfall: 800-1200-1600 mm                              │           │
│  │ ├── Chart: Rainfall distribution by week                    │           │
│  │ └── Monsoon Impact: Normal expected                         │           │
│  └─────────────────────────────────────────────────────────────┘           │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐           │
│  │ TAB 3: YIELD PREDICTION                                      │           │
│  │ ├── Expected Yield: 35-45-55 quintals/hectare               │           │
│  │ ├── Chart: Yield scenarios (pessimistic/base/optimistic)    │           │
│  │ ├── Total Production: 87.5-112.5-137.5 quintals (2.5 ha)   │           │
│  │ └── Confidence: 78%                                          │           │
│  └─────────────────────────────────────────────────────────────┘           │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐           │
│  │ TAB 4: PRICE FORECAST                                        │           │
│  │ ├── Price Range: ₹1800-2100-2400 per quintal                │           │
│  │ ├── Income Range: ₹63,000-94,500-132,000                    │           │
│  │ ├── Chart: Income scenarios                                 │           │
│  │ ├── Mandi Recommendations: Pune APMC, Baramati              │           │
│  │ └── Volatility Risk: 🟢 LOW                                 │           │
│  └─────────────────────────────────────────────────────────────┘           │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐           │
│  │ TAB 5: COMPLETE REPORT                                       │           │
│  │ ├── Full narrative in simple language                       │           │
│  │ ├── Action items with priorities                            │           │
│  │ ├── Timeline for activities                                 │           │
│  │ └── Disclaimers and limitations                             │           │
│  └─────────────────────────────────────────────────────────────┘           │
│                                                                               │
│  [Download PDF] [Share Report] [New Analysis]                               │
└─────────────────────────────────────────────────────────────────────────────┘


## 🔄 Data Flow Sequence

```
1. USER INPUT
   └─> Streamlit Form (6 steps)
       └─> JSON payload

2. API REQUEST
   └─> API Gateway
       └─> Rate limiting + CORS
           └─> Lambda invocation

3. ORCHESTRATOR
   └─> Validate input
       └─> Check DynamoDB cache
           ├─> Cache HIT: Return result (< 1s)
           └─> Cache MISS: Continue

4. AI ANALYSIS (Sequential)
   └─> Soil Analyzer
       ├─> Embedding generation (Titan)
       ├─> ChromaDB search
       └─> Claude 3 Haiku inference
           └─> Soil results
   
   └─> Weather Predictor
       ├─> Embedding generation
       ├─> ChromaDB search
       └─> Claude 3 Haiku inference
           └─> Weather results
   
   └─> Yield Predictor
       ├─> Embedding generation
       ├─> ChromaDB search
       └─> Claude 3 Haiku inference
           └─> Yield results
   
   └─> Price Forecaster
       ├─> Embedding generation
       ├─> ChromaDB search
       └─> Claude 3 Haiku inference
           └─> Price results

5. REPORT GENERATION
   └─> Aggregate all results
       └─> Claude 3 Haiku (narrative)
           └─> Complete report

6. CACHE STORAGE
   └─> Save to DynamoDB
       └─> TTL: 7 days

7. RESPONSE
   └─> Return JSON to API Gateway
       └─> Return to Streamlit UI
           └─> Display results in tabs
```


## 💾 Data Storage Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    KNOWLEDGE BASE (S3)                           │
│                                                                   │
│  📦 S3 Bucket: farming-advisor-knowledge-dev                    │
│                                                                   │
│  ├── chromadb/                                                   │
│  │   ├── chroma.sqlite3 (metadata)                              │
│  │   └── collections/                                            │
│  │       ├── soil_knowledge/                                     │
│  │       │   └── embeddings.parquet (ICAR data)                 │
│  │       ├── weather_knowledge/                                  │
│  │       │   └── embeddings.parquet (IMD data)                  │
│  │       ├── yield_knowledge/                                    │
│  │       │   └── embeddings.parquet (Ministry data)             │
│  │       └── price_knowledge/                                    │
│  │           └── embeddings.parquet (Agmarknet data)            │
│  │                                                               │
│  └── raw_data/ (optional)                                        │
│      ├── icar_soil_reports.pdf                                  │
│      ├── imd_climate_data.csv                                   │
│      ├── ministry_yield_data.xlsx                               │
│      └── agmarknet_prices.json                                  │
│                                                                   │
│  Storage: ~500 MB - 1 GB                                         │
│  Cost: Free tier (5 GB)                                          │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    CACHE LAYER (DynamoDB)                        │
│                                                                   │
│  💾 Table: farming-advisor-cache-dev                            │
│                                                                   │
│  Schema:                                                         │
│  ├── cache_key (String, Partition Key)                          │
│  ├── result (Map) - Complete analysis                           │
│  ├── timestamp (Number) - Unix timestamp                        │
│  ├── ttl (Number) - Auto-delete after 7 days                    │
│  └── metadata (Map)                                              │
│      ├── state                                                   │
│      ├── crop                                                    │
│      └── season                                                  │
│                                                                   │
│  Capacity: On-demand (pay per request)                          │
│  Cost: ~$0.25/month (1 GB free tier)                            │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    LOGS (CloudWatch)                             │
│                                                                   │
│  📊 Log Groups:                                                  │
│  ├── /aws/lambda/farming-advisor-orchestrator-dev               │
│  │   ├── Request/response logs                                  │
│  │   ├── Error traces                                           │
│  │   └── Performance metrics                                    │
│  │                                                               │
│  └── /aws/apigateway/farming-advisor-api-dev                    │
│      ├── Access logs                                             │
│      └── Rate limit violations                                   │
│                                                                   │
│  Retention: 7 days (configurable)                               │
│  Cost: Free tier (5 GB)                                          │
└─────────────────────────────────────────────────────────────────┘
```


## 🔐 Security & IAM Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    IAM ROLES & PERMISSIONS                       │
│                                                                   │
│  🔑 Lambda Execution Role                                        │
│  Name: farming-advisor-orchestrator-role                        │
│                                                                   │
│  Permissions:                                                    │
│  ├── bedrock:InvokeModel (Claude 3 Haiku)                       │
│  ├── bedrock:InvokeModelWithResponseStream                      │
│  ├── s3:GetObject (read ChromaDB from S3)                       │
│  ├── s3:PutObject (save ChromaDB to S3)                         │
│  ├── dynamodb:GetItem (read cache)                              │
│  ├── dynamodb:PutItem (write cache)                             │
│  ├── logs:CreateLogGroup                                        │
│  └── logs:CreateLogStream, PutLogEvents                         │
│                                                                   │
│  Resource Restrictions:                                          │
│  ├── S3: arn:aws:s3:::farming-advisor-knowledge-dev/*           │
│  ├── DynamoDB: arn:aws:dynamodb:*:*:table/farming-advisor-*     │
│  └── Bedrock: Only Haiku and Titan models                       │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    API SECURITY                                  │
│                                                                   │
│  🛡️ API Gateway Security                                        │
│                                                                   │
│  ├── CORS: Enabled for all origins (*)                          │
│  ├── Rate Limiting: 100 requests/minute per IP                  │
│  ├── Throttling: 10 concurrent Lambda executions                │
│  ├── Request Validation: JSON schema validation                 │
│  └── HTTPS Only: TLS 1.2+                                        │
│                                                                   │
│  Optional Enhancements:                                          │
│  ├── API Key authentication                                     │
│  ├── AWS WAF (Web Application Firewall)                         │
│  └── CloudFront CDN with DDoS protection                        │
└─────────────────────────────────────────────────────────────────┘
```


## 💰 Cost Breakdown Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    MONTHLY COST ESTIMATE                         │
│                                                                   │
│  Assumptions:                                                    │
│  ├── 1,000 unique requests/month                                │
│  ├── 60% cache hit rate                                         │
│  └── 400 new analyses/month                                     │
│                                                                   │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ AWS BEDROCK COSTS                                          │ │
│  │                                                             │ │
│  │ Claude 3 Haiku:                                            │ │
│  │ ├── Input: $0.25 per 1M tokens                            │ │
│  │ ├── Output: $1.25 per 1M tokens                           │ │
│  │ ├── Per request: ~3,000 input + 2,000 output tokens       │ │
│  │ ├── Cost per request: $0.0033                             │ │
│  │ └── 400 requests × 5 calls = 2,000 calls                  │ │
│  │     └─> $6.60/month                                        │ │
│  │                                                             │ │
│  │ Titan Embeddings:                                          │ │
│  │ ├── $0.10 per 1M tokens                                   │ │
│  │ ├── Per request: ~200 tokens                              │ │
│  │ ├── 400 requests × 4 calls = 1,600 calls                  │ │
│  │ └─> $0.03/month                                            │ │
│  │                                                             │ │
│  │ Total Bedrock: $6.63/month                                 │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ AWS LAMBDA COSTS                                           │ │
│  │                                                             │ │
│  │ Invocations:                                               │ │
│  │ ├── 1,000 requests/month                                  │ │
│  │ ├── Free tier: 1M requests/month                          │ │
│  │ └─> $0.00/month                                            │ │
│  │                                                             │ │
│  │ Compute:                                                   │ │
│  │ ├── 1024 MB memory                                        │ │
│  │ ├── Cache hit: 1 second × 600 = 600 GB-seconds           │ │
│  │ ├── Cache miss: 50 seconds × 400 = 20,000 GB-seconds     │ │
│  │ ├── Total: 20,600 GB-seconds                              │ │
│  │ ├── Free tier: 400,000 GB-seconds/month                   │ │
│  │ └─> $0.00/month                                            │ │
│  │                                                             │ │
│  │ Total Lambda: $0.00/month (within free tier)               │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ DYNAMODB COSTS                                             │ │
│  │                                                             │ │
│  │ Storage:                                                   │ │
│  │ ├── ~100 MB (400 cached results)                          │ │
│  │ ├── Free tier: 25 GB                                      │ │
│  │ └─> $0.00/month                                            │ │
│  │                                                             │ │
│  │ Read/Write:                                                │ │
│  │ ├── On-demand pricing                                     │ │
│  │ ├── 1,000 reads + 400 writes                              │ │
│  │ └─> $0.25/month                                            │ │
│  │                                                             │ │
│  │ Total DynamoDB: $0.25/month                                │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ S3 COSTS                                                   │ │
│  │                                                             │ │
│  │ Storage:                                                   │ │
│  │ ├── ~1 GB (ChromaDB + raw data)                           │ │
│  │ ├── Free tier: 5 GB                                       │ │
│  │ └─> $0.00/month                                            │ │
│  │                                                             │ │
│  │ Requests:                                                  │ │
│  │ ├── 400 GET requests (cold starts)                        │ │
│  │ ├── Free tier: 20,000 GET requests                        │ │
│  │ └─> $0.00/month                                            │ │
│  │                                                             │ │
│  │ Total S3: $0.00/month (within free tier)                   │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ API GATEWAY COSTS                                          │ │
│  │                                                             │ │
│  │ REST API:                                                  │ │
│  │ ├── 1,000 requests/month                                  │ │
│  │ ├── Free tier: 1M requests/month                          │ │
│  │ └─> $0.00/month                                            │ │
│  │                                                             │ │
│  │ Total API Gateway: $0.00/month (within free tier)          │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ CLOUDWATCH COSTS                                           │ │
│  │                                                             │ │
│  │ Logs:                                                      │ │
│  │ ├── ~500 MB/month                                         │ │
│  │ ├── Free tier: 5 GB                                       │ │
│  │ └─> $0.00/month                                            │ │
│  │                                                             │ │
│  │ Total CloudWatch: $0.00/month (within free tier)           │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ╔═══════════════════════════════════════════════════════════╗ │
│  ║ TOTAL MONTHLY COST: $6.88                                 ║ │
│  ║                                                            ║ │
│  ║ Breakdown:                                                ║ │
│  ║ ├── Bedrock: $6.63 (96%)                                 ║ │
│  ║ ├── DynamoDB: $0.25 (4%)                                 ║ │
│  ║ └── Others: $0.00 (free tier)                            ║ │
│  ║                                                            ║ │
│  ║ Budget: $150-180/month                                    ║ │
│  ║ Utilization: 4.6% of budget                               ║ │
│  ║ Headroom: Can scale to 20,000+ requests/month             ║ │
│  ╚═══════════════════════════════════════════════════════════╝ │
└─────────────────────────────────────────────────────────────────┘
```


## 🚀 Deployment Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    DEPLOYMENT PROCESS                            │
│                                                                   │
│  Developer Machine                                               │
│  └─> Run: ./deploy.sh dev                                       │
│      │                                                            │
│      ├─> STEP 1: Install Dependencies                           │
│      │   └─> pip install -r requirements.txt                    │
│      │                                                            │
│      ├─> STEP 2: Build SAM Application                          │
│      │   └─> sam build --use-container                          │
│      │       ├── Build Lambda layer (dependencies)              │
│      │       └── Package Lambda code                            │
│      │                                                            │
│      ├─> STEP 3: Deploy to AWS                                  │
│      │   └─> sam deploy --guided                                │
│      │       ├── Create S3 bucket for deployment                │
│      │       ├── Upload Lambda code                             │
│      │       ├── Create CloudFormation stack                    │
│      │       └── Deploy resources:                              │
│      │           ├── Lambda function                            │
│      │           ├── API Gateway                                │
│      │           ├── DynamoDB table                             │
│      │           ├── S3 bucket                                  │
│      │           └── IAM roles                                  │
│      │                                                            │
│      ├─> STEP 4: Initialize Knowledge Base                      │
│      │   └─> python scripts/init_knowledge_base.py             │
│      │       ├── Load ICAR soil data                            │
│      │       ├── Load IMD weather data                          │
│      │       ├── Load Ministry yield data                       │
│      │       ├── Load Agmarknet price data                      │
│      │       ├── Generate embeddings (Titan)                    │
│      │       └── Upload ChromaDB to S3                          │
│      │                                                            │
│      ├─> STEP 5: Test Deployment                                │
│      │   └─> curl -X POST <API_URL>/analyze                     │
│      │       └─> Verify response                                │
│      │                                                            │
│      └─> STEP 6: Deploy UI (Optional)                           │
│          └─> docker build -t farming-advisor-ui .               │
│              └─> docker push to ECR                             │
│                  └─> Deploy to ECS Fargate                      │
│                                                                   │
│  Total Deployment Time: ~10-15 minutes                          │
└─────────────────────────────────────────────────────────────────┘
```


## 🔍 Monitoring & Observability Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    CLOUDWATCH METRICS                            │
│                                                                   │
│  📊 Lambda Metrics                                               │
│  ├── Invocations (count)                                        │
│  ├── Duration (milliseconds)                                    │
│  ├── Errors (count)                                             │
│  ├── Throttles (count)                                          │
│  └── Concurrent Executions (count)                              │
│                                                                   │
│  📊 API Gateway Metrics                                          │
│  ├── Count (requests)                                           │
│  ├── 4XXError (client errors)                                   │
│  ├── 5XXError (server errors)                                   │
│  ├── Latency (milliseconds)                                     │
│  └── IntegrationLatency (Lambda execution time)                 │
│                                                                   │
│  📊 DynamoDB Metrics                                             │
│  ├── ConsumedReadCapacityUnits                                  │
│  ├── ConsumedWriteCapacityUnits                                 │
│  ├── UserErrors (validation failures)                           │
│  └── SystemErrors (service errors)                              │
│                                                                   │
│  📊 Custom Metrics (via Lambda)                                  │
│  ├── CacheHitRate (percentage)                                  │
│  ├── AnalysisTime (seconds per component)                       │
│  ├── BedrockCost (dollars per request)                          │
│  └── ConfidenceScore (average across analyses)                  │
│                                                                   │
│  Alarms:                                                         │
│  ├── Lambda errors > 5% → SNS notification                      │
│  ├── API latency > 60 seconds → SNS notification                │
│  └── DynamoDB throttling → SNS notification                     │
└─────────────────────────────────────────────────────────────────┘
```


## 🎯 Key Takeaways

1. **Sequential Processing**: Each AI analyzer runs one after another, building on previous results
2. **Caching Strategy**: 60-70% cache hit rate saves significant costs and improves response time
3. **Cost Optimization**: Bedrock is 96% of costs; everything else is within AWS free tier
4. **Scalability**: Can handle 20,000+ requests/month within $150 budget
5. **India-Specific**: All prompts, data sources, and outputs tailored for Indian farmers
6. **Reliability**: Retry logic, error handling, and validation at every step
7. **Observability**: Comprehensive logging and metrics for monitoring and debugging

---

**Next Steps**: Deploy the system using `./deploy.sh dev` and test with sample requests!
