# Smart Farming Advisor - Complete System Flow Explained

## 🎯 Overview

The Smart Farming Advisor is an AI-powered system that helps Indian farmers make informed crop planning decisions by analyzing soil health, weather patterns, crop yields, and market prices.

## 📊 High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER LAYER                               │
│  ┌──────────────────┐              ┌──────────────────┐        │
│  │  Farmer (Mobile/ │              │  Streamlit Web   │        │
│  │  Desktop Browser)│◄────────────►│  Application     │        │
│  └──────────────────┘              └──────────────────┘        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTPS
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API GATEWAY LAYER                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  AWS API Gateway (REST API)                              │  │
│  │  • Endpoint: POST /analyze                               │  │
│  │  • CORS enabled                                          │  │
│  │  • Rate limiting: 100 requests/minute                    │  │
│  │  • Request validation                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Invoke
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   ORCHESTRATOR LAYER                             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Orchestrator Lambda Function                            │  │
│  │  • Validates input                                       │  │
│  │  • Checks DynamoDB cache                                 │  │
│  │  • Coordinates all AI analyzers                          │  │
│  │  • Saves results to cache                                │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Sequential Execution
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      AI ANALYSIS LAYER                           │
│                                                                   │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │
│  │   Step 1    │  │   Step 2    │  │   Step 3    │            │
│  │   Soil      │─►│  Weather    │─►│   Yield     │            │
│  │  Analyzer   │  │  Predictor  │  │  Predictor  │            │
│  └─────────────┘  └─────────────┘  └─────────────┘            │
│         │                 │                 │                    │
│         └─────────────────┴─────────────────┘                   │
│                           │                                      │
│                           ▼                                      │
│                  ┌─────────────┐                                │
│                  │   Step 4    │                                │
│                  │   Price     │                                │
│                  │ Forecaster  │                                │
│                  └─────────────┘                                │
│                           │                                      │
│                           ▼                                      │
│                  ┌─────────────┐                                │
│                  │   Step 5    │                                │
│                  │   Report    │                                │
│                  │  Generator  │                                │
│                  └─────────────┘                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Uses
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      AI/ML SERVICES                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  AWS Bedrock                                             │  │
│  │  ┌────────────────────┐  ┌────────────────────┐        │  │
│  │  │ Claude 3 Haiku     │  │ Titan Embeddings   │        │  │
│  │  │ (LLM Reasoning)    │  │ (Vector Generation)│        │  │
│  │  └────────────────────┘  └────────────────────┘        │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Retrieves from
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    KNOWLEDGE BASE LAYER                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  ChromaDB Vector Store (S3-backed)                       │  │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐          │  │
│  │  │   Soil     │ │  Weather   │ │   Yield    │          │  │
│  │  │ Knowledge  │ │ Knowledge  │ │ Knowledge  │          │  │
│  │  └────────────┘ └────────────┘ └────────────┘          │  │
│  │  ┌────────────┐                                         │  │
│  │  │   Price    │                                         │  │
│  │  │ Knowledge  │                                         │  │
│  │  └────────────┘                                         │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Stored in
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      STORAGE LAYER                               │
│  ┌──────────────────┐  ┌──────────────────┐                    │
│  │  Amazon S3       │  │  DynamoDB        │                    │
│  │  • Raw data      │  │  • Cache results │                    │
│  │  • ChromaDB data │  │  • 7-day TTL     │                    │
│  │  • Backups       │  │  • Fast lookup   │                    │
│  └──────────────────┘  └──────────────────┘                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Monitored by
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    MONITORING LAYER                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  CloudWatch                                              │  │
│  │  • Logs (Lambda execution, errors)                      │  │
│  │  • Metrics (invocations, duration, costs)               │  │
│  │  • Alarms (budget, errors, throttling)                  │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```


## 🔄 Detailed Request Flow

### Step-by-Step Flow Explanation

#### **1. User Input (Streamlit UI)**

```
Farmer opens Streamlit UI → Fills 6-step form:
├── Step 1: Location (State: Maharashtra, District: Pune)
├── Step 2: Crop (Rice, Planting: June 15, Area: 2.5 hectares)
├── Step 3: Soil (pH: 6.5, NPK levels, Organic matter)
├── Step 4: Crop History (Previous crops: Wheat, Cotton)
├── Step 5: Analysis (Progress bar, API call)
└── Step 6: Results (Report with recommendations)
```

**Data Collected:**
```json
{
  "soil_data": {"ph_level": 6.5, "nitrogen_ppm": 180, ...},
  "location": {"state": "Maharashtra", "district": "Pune"},
  "crop_type": "Rice",
  "planting_date": "2024-06-15",
  "land_area": 2.5,
  "land_area_unit": "hectares",
  "crop_history": [...]
}
```

---

#### **2. API Gateway (Entry Point)**

```
POST /analyze
├── Validates request format
├── Checks rate limits (100 req/min)
├── Adds CORS headers
└── Invokes Orchestrator Lambda
```

**What happens:**
- Request arrives at API Gateway endpoint
- Gateway validates JSON structure
- Checks if rate limit exceeded
- Forwards to Lambda with event object

---

#### **3. Orchestrator Lambda (Coordinator)**

```
Orchestrator receives request
├── 1. Parse and validate input
│   └── Check: valid state, crop, pH range, dates
├── 2. Generate cache key (SHA256 hash of input)
├── 3. Check DynamoDB cache
│   ├── Cache HIT → Return cached result (fast!)
│   └── Cache MISS → Continue to analysis
├── 4. Initialize components (if cold start)
│   ├── Bedrock client
│   ├── ChromaDB manager (load from S3)
│   └── Knowledge base manager
└── 5. Execute analysis pipeline (sequential)
```

**Cache Logic:**
- Generates unique hash from farmer input
- Checks DynamoDB for existing result
- If found and < 7 days old → return immediately
- If not found → perform full analysis
- Saves result to cache with 7-day TTL

---

#### **4. AI Analysis Pipeline (Sequential Execution)**

##### **Step 1: Soil Analysis** 🌱

```
Soil Analyzer
├── 1. Build retrieval query
│   └── "Soil health for Rice, pH 6.5, NPK levels..."
├── 2. Query ChromaDB (soil_knowledge collection)
│   ├── Generate query embedding (Titan Embeddings)
│   ├── Similarity search (top 5 documents)
│   └── Filter by location (Maharashtra)
├── 3. Retrieve ICAR soil science knowledge
│   └── Returns: soil health guidelines, NPK requirements
├── 4. Build Claude prompt
│   ├── Include: Retrieved knowledge
│   ├── Include: Farmer's soil data
│   ├── Include: Crop history
│   └── Include: Indian context (monsoon, climate)
├── 5. Invoke Claude 3 Haiku
│   └── Temperature: 0.3 (deterministic)
├── 6. Parse JSON response
│   ├── risk_score: LOW/MEDIUM/HIGH
│   ├── nutrient_deficiencies: [list]
│   ├── degradation_risk: description
│   ├── confidence_score: 0.0-1.0
│   └── explanation: farmer-friendly text
└── 7. Return SoilAnalysisResult
```

**Output Example:**
```json
{
  "risk_score": "MEDIUM",
  "nutrient_deficiencies": ["Nitrogen deficiency detected"],
  "degradation_risk": "Moderate risk due to continuous cropping",
  "confidence_score": 0.75,
  "explanation": "Your soil has moderate nitrogen levels..."
}
```

---

##### **Step 2: Weather Prediction** ☁️

```
Weather Predictor
├── 1. Determine Indian season
│   └── June planting → Kharif season (monsoon)
├── 2. Build retrieval query
│   └── "Weather patterns Maharashtra June, monsoon, Rice"
├── 3. Query ChromaDB (weather_knowledge collection)
│   └── Retrieve IMD historical climate data
├── 4. Build Claude prompt
│   ├── Include: IMD climate data (30+ years)
│   ├── Include: Monsoon patterns
│   ├── Include: Crop water requirements
│   └── Include: Critical growth stages
├── 5. Invoke Claude 3 Haiku
├── 6. Parse response
│   ├── rainfall_range: {min, expected, max} in mm
│   ├── drought_risk_periods: [{week, risk}]
│   ├── monsoon_impact: description
│   └── confidence_score: 0.0-1.0
└── 7. Return WeatherPredictionResult
```

**Output Example:**
```json
{
  "risk_score": "LOW",
  "rainfall_range": {"min": 800, "expected": 1200, "max": 1600, "unit": "mm"},
  "drought_risk_periods": [{"week": 8, "risk": "MEDIUM"}],
  "monsoon_impact": "Normal monsoon expected...",
  "confidence_score": 0.82
}
```

---

##### **Step 3: Yield Prediction** 🌾

```
Yield Predictor
├── 1. Build retrieval query
│   └── "Rice yield Maharashtra, soil MEDIUM risk, weather LOW risk"
├── 2. Query ChromaDB (yield_knowledge collection)
│   └── Retrieve Ministry of Agriculture yield data
├── 3. Build Claude prompt
│   ├── Include: Historical yield data
│   ├── Include: Soil analysis results
│   ├── Include: Weather prediction results
│   └── Include: Small farm context (1-2 hectares)
├── 4. Invoke Claude 3 Haiku
├── 5. Parse response
│   ├── yield_range: {conservative, expected, optimistic}
│   ├── factor_contributions: {soil, weather, monsoon}
│   └── confidence_score: 0.0-1.0
└── 6. Return YieldPredictionResult
```

**Output Example:**
```json
{
  "yield_range": {
    "minimum": 35,
    "expected": 45,
    "maximum": 55,
    "unit": "quintals/hectare"
  },
  "factor_contributions": {
    "soil_health": "Moderate nitrogen affects yield by 10-15%",
    "weather_risk": "Good monsoon supports optimal growth"
  },
  "confidence_score": 0.78
}
```

---

##### **Step 4: Price Forecasting** 💰

```
Price Forecaster
├── 1. Calculate harvest date
│   └── Planting + 120 days (Rice season) = October
├── 2. Build retrieval query
│   └── "Rice prices Maharashtra October, mandi rates, MSP"
├── 3. Query ChromaDB (price_knowledge collection)
│   └── Retrieve Agmarknet historical price data
├── 4. Build Claude prompt
│   ├── Include: Historical mandi prices
│   ├── Include: MSP (Minimum Support Price)
│   ├── Include: Seasonal patterns
│   └── Include: Yield prediction
├── 5. Invoke Claude 3 Haiku
├── 6. Calculate income range
│   └── income = yield × price (for each scenario)
├── 7. Parse response
│   ├── price_range: {min, expected, max} ₹/quintal
│   ├── volatility_risk: LOW/MEDIUM/HIGH
│   ├── income_range: {min, expected, max} ₹
│   └── mandi_recommendations: [list]
└── 8. Return PriceForecastResult
```

**Output Example:**
```json
{
  "price_range": {"min": 1800, "expected": 2100, "max": 2400, "unit": "₹/quintal"},
  "volatility_risk": "LOW",
  "income_range": {"min": 63000, "expected": 94500, "max": 132000, "unit": "₹"},
  "mandi_recommendations": ["Pune APMC", "Baramati Mandi"],
  "confidence_score": 0.71
}
```

---

##### **Step 5: Report Generation** 📝

```
Report Generator
├── 1. Collect all analysis results
│   ├── Soil analysis
│   ├── Weather prediction
│   ├── Yield prediction
│   └── Price forecast
├── 2. Build comprehensive prompt
│   ├── Include: All results
│   ├── Include: Farmer context
│   └── Specify: Simple language, visual indicators
├── 3. Invoke Claude 3 Haiku (temperature: 0.5)
│   └── Higher temperature for natural language
├── 4. Generate report components
│   ├── report_text: Full narrative report
│   ├── visual_indicators: 🟢🟡🔴 for each component
│   ├── recommendations: Practical action items
│   └── disclaimers: AI limitations, uncertainty
└── 5. Return FarmerReport
```

**Output Example:**
```
# Smart Farming Advisor Report
Namaste Farmer! 🙏

## Summary
Your soil has moderate health with some nitrogen deficiency. 
Weather outlook is favorable with good monsoon expected. 
Expected yield: 45 quintals/hectare. 
Potential income: ₹94,500.

## Recommendations
🌱 Apply nitrogen fertilizer before planting
☔ Prepare for dry spell in week 8
💰 Consider selling at Pune APMC for better prices

## Disclaimers
⚠️ These are estimates based on historical data, not guarantees...
```

---

#### **5. Cache and Return**

```
Orchestrator
├── 1. Receive all analysis results
├── 2. Combine into single response
├── 3. Save to DynamoDB cache
│   ├── Key: SHA256 hash of input
│   ├── TTL: 7 days (604800 seconds)
│   └── Value: Complete analysis result
├── 4. Format API response
│   └── Add "cached": false flag
└── 5. Return to API Gateway
```

---

#### **6. API Gateway Response**

```
API Gateway
├── 1. Receive Lambda response
├── 2. Add CORS headers
├── 3. Set status code (200 OK)
└── 4. Return JSON to client
```

---

#### **7. Streamlit UI Display**

```
Streamlit UI
├── 1. Receive API response
├── 2. Parse JSON
├── 3. Display results in tabs
│   ├── Overview: Summary with metrics
│   ├── Soil: Detailed soil analysis
│   ├── Weather: Rainfall and drought risks
│   ├── Yield: Expected production
│   └── Prices: Market forecast and income
├── 4. Show visual indicators (🟢🟡🔴)
├── 5. Display recommendations
└── 6. Show disclaimers
```


## ⚡ Performance Optimizations

### 1. **Caching Strategy**
```
First Request (Cache Miss):
User → API → Lambda → Full Analysis (4 AI calls) → 30-45 seconds
                    ↓
              Save to DynamoDB

Second Request (Cache Hit):
User → API → Lambda → DynamoDB lookup → < 1 second
```

**Savings:**
- 60-70% reduction in Bedrock API calls
- 95% faster response time for cached requests
- Significant cost savings

### 2. **Lambda Warm Starts**
```
Cold Start (First invocation):
├── Initialize Bedrock client
├── Load ChromaDB from S3 (~2-3 seconds)
├── Initialize analyzers
└── Total: ~5 seconds overhead

Warm Start (Subsequent invocations):
├── Reuse existing connections
├── ChromaDB already in memory
└── Total: ~0.1 seconds overhead
```

### 3. **Batch Embedding Generation**
```
Instead of: 1 API call per document (expensive)
We use: 25 documents per API call (cost-effective)

Savings: 25x reduction in API calls
```

