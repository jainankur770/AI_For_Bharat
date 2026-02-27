# Design Document: Smart Farming Advisor (India Deployment)

## Overview

The Smart Farming Advisor is an AI-powered decision support system that helps farmers make informed crop planning decisions. The system uses Retrieval-Augmented Generation (RAG) and Large Language Models (LLMs) to analyze soil health, predict weather risks, forecast crop yields, and estimate market prices—all explained in farmer-friendly language.

**Core Design Principles:**
- **AI-First Architecture**: Leverage LLMs and RAG throughout, no custom ML model training
- **Uncertainty-First**: All predictions include ranges (min, expected, max), never single-point predictions
- **Farmer-Centric**: Simple language, visual indicators, practical explanations
- **Transparency**: Clear confidence scores, source citations, honest limitations
- **India-Specific**: Real-time data from Indian agricultural sources, weather services, and market prices
- **Cost-Optimized**: AWS serverless architecture within $150-180/month budget

**Technology Approach:**
- **RAG (Retrieval-Augmented Generation)**: Retrieve relevant agricultural knowledge, climate data, yield information, and market data from knowledge bases
- **LLM Reasoning**: AWS Bedrock Claude models for reasoning and predictions
- **Embeddings**: AWS Bedrock Titan Embeddings for vector search
- **Vector Search**: ChromaDB for efficient knowledge retrieval
- **Serverless Infrastructure**: AWS Lambda, DynamoDB, S3 for scalable, cost-effective deployment
- **No Custom ML**: Avoid training custom models—use pre-trained LLMs and existing APIs

## India-Specific Deployment Configuration

### Target Region
- **Primary Region**: India (all states)
- **AWS Region**: ap-south-1 (Mumbai) for lowest latency
- **Language Support**: English (with potential for Hindi/regional languages in future)

### Budget Constraints
- **Total Monthly Budget**: $200
- **AWS Infrastructure Budget**: $150-180/month
- **Target**: High accuracy within budget constraints
- **Cost Monitoring**: CloudWatch alarms at 80% and 95% of budget

### India-Specific Data Sources

**1. Weather Data Sources:**
- **India Meteorological Department (IMD)**: Primary source for historical and forecast data
  - API: IMD Open Data Portal (https://mausam.imd.gov.in/)
  - Data: District-level rainfall, temperature, humidity
  - Historical: 30+ years of climate data
- **Agromet Advisory Service**: Crop-specific weather advisories
- **Fallback**: OpenWeatherMap API (India-specific data)

**2. Soil Data Sources:**
- **Indian Council of Agricultural Research (ICAR)**: Soil health card data
- **National Bureau of Soil Survey (NBSS&LUP)**: Soil type classifications
- **State Agricultural Departments**: Regional soil databases
- **Soil Health Card Scheme**: Government soil testing data

**3. Crop Yield Data Sources:**
- **Ministry of Agriculture & Farmers Welfare**: Crop production statistics
- **Directorate of Economics and Statistics**: State-wise yield data
- **ICAR Research Institutes**: Crop-specific research data
- **Agricultural Universities**: Regional yield studies

**4. Market Price Data Sources:**
- **Agmarknet**: Real-time mandi (market) prices across India
  - API: https://agmarknet.gov.in/
  - Coverage: 3000+ markets, 300+ commodities
- **eNAM (National Agriculture Market)**: Unified market prices
- **State Agricultural Marketing Boards**: Regional price data
- **Commodity Exchanges**: NCDEX, MCX for futures prices

## Architecture

### AWS Infrastructure Architecture

```mermaid
graph TB
    subgraph "User Interface"
        A[Streamlit Web App on ECS Fargate]
    end
    
    subgraph "API Gateway"
        B[API Gateway REST API]
    end
    
    subgraph "AWS Lambda Functions"
        C[Orchestrator Lambda]
        D[Soil Analysis Lambda]
        E[Weather Prediction Lambda]
        F[Yield Prediction Lambda]
        G[Price Forecast Lambda]
        H[Report Generator Lambda]
        I[Data Ingestion Lambda]
    end
    
    subgraph "AWS Bedrock"
        J[Claude 3 Haiku - Analysis]
        K[Titan Embeddings - Vectors]
    end
    
    subgraph "Data Storage"
        L[S3: Raw Data & Documents]
        M[DynamoDB: Farmer Data & Cache]
        N[ChromaDB on Lambda: Vector Store]
    end
    
    subgraph "India Data Sources"
        O[IMD Weather API]
        P[Agmarknet Prices]
        Q[ICAR Soil Data]
        R[Govt Yield Data]
    end
    
    subgraph "Monitoring"
        S[CloudWatch Logs]
        T[CloudWatch Alarms]
        U[Cost Explorer]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    D --> H
    E --> H
    F --> H
    G --> H
    
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    
    D --> K
    E --> K
    F --> K
    G --> K
    
    D --> N
    E --> N
    F --> N
    G --> N
    
    I --> O
    I --> P
    I --> Q
    I --> R
    
    I --> L
    L --> N
    
    C --> M
    D --> M
    E --> M
    F --> M
    G --> M
    
    A --> S
    C --> S
    D --> S
    E --> S
    F --> S
    G --> S
    H --> S
    
    T --> U
```

### Streamlit UI Deployment

**Purpose**: User-friendly conversational interface that collects farmer information step-by-step

**Deployment**: AWS ECS Fargate (containerized Streamlit app)

**Features:**
- **Step-by-step data collection**: Conversational flow that guides farmers through input
- **Visual feedback**: Progress indicators, validation messages, risk indicators
- **Multi-language support**: English (with potential for Hindi/regional languages)
- **Responsive design**: Works on mobile and desktop
- **Session management**: Maintains conversation state across steps

**Architecture:**
- **Container**: Docker image with Streamlit app
- **ECS Fargate**: Serverless container orchestration (no EC2 management)
- **Application Load Balancer**: HTTPS endpoint with SSL certificate
- **Auto-scaling**: Scale based on CPU/memory usage (1-3 tasks)
- **Cost**: ~$20-30/month for Fargate (0.25 vCPU, 0.5 GB RAM)

**Conversational Flow:**
```
Step 1: Welcome & Location
  "Welcome to Smart Farming Advisor! Let's help you plan your crop."
  "Which state are you farming in?" [Dropdown: Maharashtra, Punjab, etc.]
  "Which district?" [Dropdown based on state]

Step 2: Crop Selection
  "What crop are you planning to grow?" [Dropdown: Rice, Wheat, Cotton, etc.]
  "When do you plan to plant?" [Date picker]
  "What is your land area?" [Number input] [Unit: Acres/Hectares]

Step 3: Soil Information
  "Let's understand your soil health."
  "Do you have a soil test report?" [Yes/No]
  If Yes:
    "What is the pH level?" [Number input: 4-9]
    "Organic matter percentage?" [Number input: 0-10%]
    "NPK levels?" [Three number inputs]
  If No:
    "We'll use typical values for your region. Results may be less accurate."

Step 4: Crop History
  "What crops have you grown in the past 3 years?"
  [Add crop entries: Crop name, Year, Season]
  [Optional: Skip if first-time farmer]

Step 5: Analysis
  "Great! Let me analyze your farming conditions..."
  [Progress bar showing: Analyzing soil... Predicting weather... Forecasting yield... Estimating prices...]

Step 6: Results
  [Display comprehensive report with visual indicators]
  [Allow download as PDF]
  [Option to adjust inputs and re-analyze]
```

### AWS Bedrock Model Selection

**LLM Selection: Claude 3 Haiku**
- **Cost**: $0.25 per 1M input tokens, $1.25 per 1M output tokens
- **Rationale**: 
  - Most cost-effective Claude model
  - Fast inference (low latency)
  - Sufficient reasoning capability for agricultural analysis
  - 200K context window (adequate for RAG)
- **Estimated Usage**: ~10M input tokens, ~2M output tokens per month = ~$5/month
- **Alternative**: Claude 3.5 Sonnet if higher accuracy needed ($3/$15 per 1M tokens)

**Embedding Model: Amazon Titan Embeddings G1 - Text**
- **Cost**: $0.10 per 1M input tokens
- **Rationale**:
  - Most cost-effective embedding model on Bedrock
  - 8K token context length
  - 1536 dimensions (good for semantic search)
  - Native AWS integration
- **Estimated Usage**: ~5M tokens per month = ~$0.50/month

**Total Bedrock Cost Estimate**: $5-6/month (well within budget)

### AWS Infrastructure Components

**1. API Gateway**
- **Purpose**: REST API endpoint for farmer requests
- **Configuration**: Regional API (ap-south-1)
- **Cost**: $3.50 per million requests + data transfer
- **Estimated Cost**: ~$2/month (assuming 100K requests)

**2. AWS Lambda Functions**
- **Runtime**: Python 3.11
- **Memory**: 512MB - 1024MB per function
- **Timeout**: 30-60 seconds
- **Concurrency**: Reserved concurrency of 10 to control costs
- **Cost**: $0.20 per 1M requests + compute time
- **Estimated Cost**: ~$10-15/month

**Lambda Function Breakdown:**
- **Orchestrator Lambda** (512MB): Routes requests, coordinates analysis
- **Soil Analysis Lambda** (1024MB): RAG + Bedrock for soil analysis
- **Weather Prediction Lambda** (1024MB): RAG + Bedrock for weather
- **Yield Prediction Lambda** (1024MB): RAG + Bedrock for yield
- **Price Forecast Lambda** (1024MB): RAG + Bedrock for prices
- **Report Generator Lambda** (512MB): Bedrock for report generation
- **Data Ingestion Lambda** (512MB): Scheduled data updates from Indian sources

**3. DynamoDB**
- **Purpose**: Store farmer data, analysis results, cache
- **Configuration**: On-demand pricing
- **Tables**:
  - `farmers`: Farmer profiles and input data
  - `analysis_cache`: Cache analysis results (TTL: 7 days)
  - `data_sources`: Metadata for Indian data sources
- **Cost**: $1.25 per million write requests, $0.25 per million read requests
- **Estimated Cost**: ~$5-10/month

**4. S3 Storage**
- **Purpose**: Store raw data, documents, embeddings backup
- **Buckets**:
  - `farming-advisor-raw-data`: Indian agricultural data
  - `farming-advisor-documents`: Knowledge base documents
  - `farming-advisor-backups`: ChromaDB backups
- **Storage Class**: S3 Standard for active data, S3 IA for archives
- **Cost**: $0.023 per GB per month
- **Estimated Cost**: ~$5-10/month (for ~300GB data)

**5. ChromaDB Vector Store**
- **Deployment**: Embedded in Lambda functions (ephemeral)
- **Persistence**: S3 backup/restore on cold starts
- **Configuration**: 
  - In-memory during Lambda execution
  - Loaded from S3 on cold start
  - Saved to S3 after updates
- **Cost**: Included in Lambda costs
- **Alternative**: Consider AWS OpenSearch Serverless if budget allows (~$50/month minimum)

**6. CloudWatch**
- **Purpose**: Logging, monitoring, cost alarms
- **Configuration**:
  - Log retention: 7 days
  - Alarms: Budget at 80% and 95%
  - Metrics: Lambda duration, Bedrock token usage, DynamoDB throttles
- **Cost**: $0.50 per GB ingested
- **Estimated Cost**: ~$5-10/month

**Total Infrastructure Cost Estimate**: $35-55/month (Lambda, DynamoDB, S3, CloudWatch)
**Total Bedrock Cost Estimate**: $5-6/month
**Total API Gateway Cost**: ~$2/month
**Streamlit UI on ECS Fargate**: ~$20-30/month (0.25 vCPU, 0.5 GB RAM, 1-3 tasks)
**Application Load Balancer**: ~$16/month
**Buffer for Data Transfer & Misc**: ~$10-15/month
**Grand Total**: ~$88-124/month (well within $150-180 budget with room for scaling)


### Component Interaction Flow

```mermaid
sequenceDiagram
    participant Farmer
    participant APIGateway
    participant Orchestrator
    participant AnalysisLambda
    participant Bedrock
    participant ChromaDB
    participant DynamoDB
    participant S3
    participant IndianDataSources
    
    Farmer->>APIGateway: POST /analyze (soil, location, crop)
    APIGateway->>Orchestrator: Invoke Lambda
    Orchestrator->>DynamoDB: Check cache
    
    alt Cache Hit
        DynamoDB-->>Orchestrator: Return cached result
    else Cache Miss
        Orchestrator->>AnalysisLambda: Invoke Soil/Weather/Yield/Price Lambdas
        AnalysisLambda->>S3: Load ChromaDB snapshot
        S3-->>AnalysisLambda: Vector DB data
        AnalysisLambda->>ChromaDB: Initialize in-memory
        AnalysisLambda->>Bedrock: Generate embeddings (Titan)
        Bedrock-->>AnalysisLambda: Query embeddings
        AnalysisLambda->>ChromaDB: Similarity search
        ChromaDB-->>AnalysisLambda: Relevant documents
        AnalysisLambda->>Bedrock: Analyze with Claude 3 Haiku
        Bedrock-->>AnalysisLambda: Analysis results
        AnalysisLambda-->>Orchestrator: Return results
        Orchestrator->>DynamoDB: Cache results (TTL: 7 days)
    end
    
    Orchestrator->>Bedrock: Generate report (Claude 3 Haiku)
    Bedrock-->>Orchestrator: Farmer-friendly report
    Orchestrator-->>APIGateway: Return report
    APIGateway-->>Farmer: Display report
    
    Note over IndianDataSources: Scheduled Data Ingestion (Daily)
    IndianDataSources->>S3: IMD weather, Agmarknet prices, ICAR data
    S3->>ChromaDB: Update vector store
    ChromaDB->>S3: Save updated snapshot
```

### Cost Optimization Strategies

**1. Caching Strategy**
- **DynamoDB Cache**: Cache analysis results for 7 days (TTL)
- **Rationale**: Same farmer inputs within a week likely yield similar results
- **Savings**: Reduce Bedrock API calls by 60-70%
- **Implementation**: Hash farmer inputs as cache key

**2. Batch Processing**
- **Data Ingestion**: Update Indian data sources once daily (not real-time)
- **Rationale**: Weather and price data don't change hourly
- **Savings**: Reduce Lambda invocations and API calls
- **Schedule**: EventBridge rule at 2 AM IST daily

**3. Lambda Optimization**
- **Memory Tuning**: Right-size Lambda memory (512MB-1024MB)
- **Reserved Concurrency**: Limit to 10 concurrent executions
- **Rationale**: Prevent runaway costs from traffic spikes
- **Savings**: Predictable costs, prevent over-provisioning

**4. S3 Lifecycle Policies**
- **Transition**: Move raw data to S3 IA after 30 days
- **Expiration**: Delete old backups after 90 days
- **Rationale**: Reduce storage costs for infrequently accessed data
- **Savings**: 50% reduction in storage costs

**5. Bedrock Model Selection**
- **Use Claude 3 Haiku**: Most cost-effective model
- **Prompt Optimization**: Concise prompts to reduce token usage
- **Rationale**: Haiku is 20x cheaper than Sonnet
- **Savings**: $100+/month vs. using Claude 3.5 Sonnet

**6. CloudWatch Log Retention**
- **Retention**: 7 days (not indefinite)
- **Rationale**: Reduce log storage costs
- **Savings**: ~$5-10/month

**7. DynamoDB On-Demand**
- **Pricing Model**: On-demand (not provisioned)
- **Rationale**: Unpredictable traffic patterns
- **Savings**: Pay only for actual usage

**8. Regional Data Transfer**
- **Same Region**: Keep all resources in ap-south-1
- **Rationale**: Avoid cross-region data transfer charges
- **Savings**: ~$10-20/month

**Total Estimated Savings**: ~$100-150/month compared to unoptimized architecture

## Components and Interfaces

### 1. Knowledge Base Manager

**Purpose**: Manage access to India-specific agricultural knowledge bases and enable efficient retrieval using ChromaDB and AWS Bedrock embeddings.

**India-Specific Knowledge Sources:**
- **Weather Data**: IMD historical climate data (30+ years, district-level)
- **Soil Data**: ICAR soil health databases, NBSS&LUP soil classifications
- **Yield Data**: Ministry of Agriculture crop production statistics, state-wise yield data
- **Market Prices**: Agmarknet real-time mandi prices, eNAM unified market data
- **Agricultural Research**: ICAR research papers, agricultural university studies

**Inputs:**
- `query`: String or structured query describing information need
- `query_type`: Enum (SOIL, WEATHER, YIELD, PRICE)
- `location`: Indian state/district for geographic filtering
- `crop_type`: Crop name (Indian crops: rice, wheat, cotton, sugarcane, etc.)

**Outputs:**
- `retrieved_documents`: List of relevant documents/data from Indian sources
- `relevance_scores`: Confidence scores for each retrieved item
- `source_citations`: Source information (IMD, Agmarknet, ICAR, etc.)

**Implementation Approach:**
1. **Document Preprocessing**: 
   - Convert Indian data sources to text chunks (512 tokens each)
   - Maintain metadata: source, date, location, crop
2. **Embedding Generation**: 
   - Use AWS Bedrock Titan Embeddings G1 - Text
   - Batch process: 25 documents per API call
   - Cost: $0.10 per 1M tokens
3. **Vector Storage**: 
   - ChromaDB embedded in Lambda (ephemeral)
   - Load from S3 on cold start (~2-3 seconds)
   - Save to S3 after updates
   - Collection per data type: soil_knowledge, weather_knowledge, yield_knowledge, price_knowledge
4. **Similarity Search**: 
   - Find top-k most relevant documents (k=5 default)
   - Filter by location and crop metadata
   - Cosine similarity threshold: 0.7
5. **Context Assembly**: 
   - Combine retrieved documents into context for Claude
   - Include source citations for transparency
   - Limit context to 10K tokens (within Claude's 200K limit)

**Interface:**
```python
class KnowledgeBaseManager:
    def __init__(self, s3_bucket: str, bedrock_client, chromadb_path: str):
        """
        Initialize with S3 bucket for ChromaDB persistence and Bedrock client.
        """
        self.s3_bucket = s3_bucket
        self.bedrock_client = bedrock_client
        self.chromadb_path = chromadb_path
        self.chroma_client = None
    
    def load_from_s3(self):
        """Load ChromaDB snapshot from S3 on Lambda cold start."""
        pass
    
    def save_to_s3(self):
        """Save ChromaDB snapshot to S3 after updates."""
        pass
    
    def retrieve_knowledge(
        self,
        query: str,
        query_type: QueryType,
        location: str,  # Indian state/district
        crop_type: Optional[str] = None,
        top_k: int = 5
    ) -> RetrievalResult:
        """
        Retrieves relevant knowledge from India-specific knowledge bases.
        
        Returns:
            RetrievalResult with documents, relevance scores, and citations
        """
        pass
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings using AWS Bedrock Titan Embeddings.
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            List of embedding vectors (1536 dimensions each)
        """
        pass
```

**AWS Integration:**
- **Bedrock API**: `bedrock-runtime.invoke_model()` for Titan Embeddings
- **S3 API**: `s3.get_object()` and `s3.put_object()` for ChromaDB persistence
- **DynamoDB**: Cache embedding results for frequently queried documents


### 2. AI Soil Analyzer

**Purpose**: Analyze soil data using RAG and AWS Bedrock Claude 3 Haiku to detect nutrient deficiencies and predict degradation risk for Indian soil conditions.

**Inputs:**
- `soil_data`: Object with pH, organic_matter_%, NPK_levels
- `crop_history`: List of previous crops grown (Indian crops)
- `location`: Indian state/district for regional soil context

**Outputs:**
- `risk_score`: Enum (LOW, MEDIUM, HIGH)
- `nutrient_deficiencies`: List of detected deficiencies
- `degradation_risk`: Prediction of soil degradation
- `confidence_score`: Float (0-1) indicating prediction confidence
- `explanation`: Farmer-friendly explanation in simple English
- `sources`: Citations (ICAR, NBSS&LUP, etc.)

**Implementation Approach:**
1. **Knowledge Retrieval**: 
   - Query ChromaDB for ICAR soil science data matching farmer's soil type
   - Filter by Indian state/district for regional context
   - Retrieve top 5 relevant documents
2. **Prompt Construction**: 
   - Build Claude 3 Haiku prompt with retrieved knowledge
   - Include farmer's soil data and crop history
   - Specify Indian context (monsoon patterns, tropical climate)
3. **Bedrock Invocation**: 
   - Model: `anthropic.claude-3-haiku-20240307-v1:0`
   - Temperature: 0.3 (more deterministic)
   - Max tokens: 2000
   - Cost: ~$0.25 per 1M input tokens, ~$1.25 per 1M output tokens
4. **Structured Output**: 
   - Parse Claude JSON response
   - Validate risk_score enum
   - Extract confidence score
5. **Confidence Calculation**: 
   - Based on retrieval relevance scores (ChromaDB)
   - Based on Claude's certainty indicators
   - Lower confidence for unusual soil conditions

**Prompt Template:**
```
You are an agricultural AI assistant analyzing soil health for an Indian farmer.

RETRIEVED KNOWLEDGE FROM ICAR:
{retrieved_soil_science}

FARMER'S SOIL DATA:
- Location: {state}, {district}, India
- pH: {ph}
- Organic Matter: {organic_matter}%
- NPK Levels: N={n} ppm, P={p} ppm, K={k} ppm
- Crop History: {crop_history}

INDIAN CONTEXT:
- Monsoon patterns affect soil leaching
- Tropical/subtropical climate considerations
- Common Indian crops: rice, wheat, cotton, sugarcane, pulses

TASK:
1. Analyze soil data against ICAR best practices for Indian conditions
2. Identify nutrient deficiencies specific to the planned crop
3. Predict soil degradation risk based on crop history and monsoon impact
4. Generate risk score (LOW, MEDIUM, HIGH)
5. Explain in simple English (suitable for farmers with basic literacy)

IMPORTANT:
- Express uncertainty honestly (use "may", "likely", "estimated")
- Use ranges, not single predictions
- Explain in terms Indian farmers understand
- Cite ICAR/NBSS&LUP sources used

OUTPUT FORMAT (JSON):
{
  "risk_score": "LOW|MEDIUM|HIGH",
  "nutrient_deficiencies": ["list of deficiencies"],
  "degradation_risk": "description",
  "confidence_score": 0.0-1.0,
  "explanation": "farmer-friendly explanation",
  "sources": ["ICAR source citations"]
}
```

**Interface:**
```python
class AISoilAnalyzer:
    def __init__(self, bedrock_client, knowledge_base: KnowledgeBaseManager):
        """Initialize with Bedrock client and knowledge base."""
        self.bedrock_client = bedrock_client
        self.knowledge_base = knowledge_base
    
    def analyze_soil(
        self,
        soil_data: SoilData,
        crop_history: List[CropRecord],
        location: str  # "Maharashtra, Pune" format
    ) -> SoilAnalysisResult:
        """
        Analyzes soil health using RAG and AWS Bedrock Claude 3 Haiku.
        
        Returns:
            SoilAnalysisResult with risk score, deficiencies, and explanation
        """
        pass
    
    def invoke_bedrock_claude(self, prompt: str) -> dict:
        """
        Invoke AWS Bedrock Claude 3 Haiku model.
        
        Args:
            prompt: Formatted prompt with context and instructions
            
        Returns:
            Parsed JSON response from Claude
        """
        pass
```

**AWS Integration:**
- **Bedrock API**: `bedrock-runtime.invoke_model()` with Claude 3 Haiku
- **Model ID**: `anthropic.claude-3-haiku-20240307-v1:0`
- **Request Format**: Anthropic Messages API format
- **Response Parsing**: Extract JSON from Claude's response
- **Error Handling**: Retry with exponential backoff (3 attempts)


### 3. AI Weather Predictor

**Purpose**: Predict weather risks using RAG to retrieve IMD historical climate data and AWS Bedrock Claude 3 Haiku to identify drought and rainfall risks for Indian regions.

**Inputs:**
- `location`: Indian state/district coordinates
- `planting_date`: Date when crop will be planted
- `crop_type`: Indian crop type (rice, wheat, cotton, etc.)
- `growing_season_length`: Days from planting to harvest

**Outputs:**
- `risk_score`: Enum (LOW, MEDIUM, HIGH)
- `rainfall_range`: UncertaintyRange (min, expected, max) in mm
- `drought_risk_periods`: List of (week_number, risk_level) tuples
- `monsoon_impact`: Analysis of monsoon patterns
- `confidence_score`: Float (0-1)
- `explanation`: Farmer-friendly explanation
- `sources`: Citations (IMD, Agromet Advisory)

**Implementation Approach:**
1. **Climate Data Retrieval**: 
   - Query ChromaDB for IMD historical weather data (30+ years)
   - Filter by Indian state/district and season
   - Include monsoon pattern data (critical for Indian agriculture)
2. **Prompt Construction**: 
   - Build Claude prompt with IMD climate data
   - Include monsoon timing and intensity patterns
   - Specify crop-specific water requirements
3. **Bedrock Invocation**: 
   - Model: Claude 3 Haiku
   - Temperature: 0.3
   - Max tokens: 2000
4. **Uncertainty Quantification**: 
   - Claude generates ranges based on IMD historical variability
   - Wider ranges for erratic monsoon years
5. **Risk Period Identification**: 
   - Map risks to crop growth stages (germination, flowering, maturation)
   - Consider monsoon onset/withdrawal timing

**Prompt Template:**
```
You are an agricultural AI assistant predicting weather risks for an Indian farmer.

RETRIEVED IMD CLIMATE DATA:
{historical_weather_patterns}

FARMER'S SITUATION:
- Location: {state}, {district}, India
- Planting Date: {planting_date}
- Crop: {crop_type}
- Growing Season: {season_length} days

INDIAN MONSOON CONTEXT:
- Southwest Monsoon: June-September (critical for Kharif crops)
- Northeast Monsoon: October-December (critical for Rabi crops)
- Pre-monsoon: March-May
- Post-monsoon: October-December

TASK:
1. Analyze IMD historical weather patterns for this location and season
2. Predict rainfall range (minimum, expected, maximum) in mm
3. Identify drought risk periods during critical crop growth stages
4. Assess monsoon impact (onset timing, intensity, withdrawal)
5. Generate overall climate risk score (LOW, MEDIUM, HIGH)
6. Explain risks in simple English

IMPORTANT:
- Base predictions on IMD historical patterns, not guarantees
- Express uncertainty with ranges
- Flag specific high-risk weeks
- Consider monsoon variability

OUTPUT FORMAT (JSON):
{
  "risk_score": "LOW|MEDIUM|HIGH",
  "rainfall_range": {"min": X, "expected": Y, "max": Z, "unit": "mm"},
  "drought_risk_periods": [{"week": N, "risk": "LOW|MEDIUM|HIGH"}],
  "monsoon_impact": "description of monsoon patterns",
  "confidence_score": 0.0-1.0,
  "explanation": "farmer-friendly explanation",
  "sources": ["IMD data citations"]
}
```

**Interface:**
```python
class AIWeatherPredictor:
    def __init__(self, bedrock_client, knowledge_base: KnowledgeBaseManager):
        """Initialize with Bedrock client and knowledge base."""
        self.bedrock_client = bedrock_client
        self.knowledge_base = knowledge_base
    
    def predict_weather_risks(
        self,
        location: str,  # "Maharashtra, Pune" format
        planting_date: date,
        crop_type: str,
        season_length: int
    ) -> WeatherPredictionResult:
        """
        Predicts weather risks using RAG and AWS Bedrock Claude 3 Haiku.
        
        Returns:
            WeatherPredictionResult with risk score, rainfall range, and drought periods
        """
        pass
```

**AWS Integration:**
- **Bedrock API**: Claude 3 Haiku for weather analysis
- **IMD Data**: Stored in S3, indexed in ChromaDB
- **Caching**: DynamoDB cache for location+season combinations (7-day TTL)


### 4. AI Yield Predictor

**Purpose**: Predict crop yield ranges using RAG to retrieve Indian yield data and AWS Bedrock Claude 3 Haiku to synthesize predictions for Indian farming conditions.

**Inputs:**
- `crop_type`: Indian crop type (rice, wheat, cotton, sugarcane, pulses, etc.)
- `land_area`: Area in acres or hectares
- `soil_analysis`: Results from AI Soil Analyzer
- `weather_prediction`: Results from AI Weather Predictor
- `location`: Indian state/district

**Outputs:**
- `yield_range`: UncertaintyRange (conservative, expected, optimistic) in quintals/hectare
- `factor_contributions`: How each factor affects yield
- `confidence_score`: Float (0-1)
- `explanation`: Farmer-friendly explanation
- `sources`: Citations (Ministry of Agriculture, ICAR, state data)

**Implementation Approach:**
1. **Yield Data Retrieval**: 
   - Query ChromaDB for Ministry of Agriculture yield data
   - Filter by Indian state, crop type, and similar conditions
   - Include ICAR research on yield factors
2. **Prompt Construction**: 
   - Build Claude prompt with retrieved yield data
   - Include farmer's soil and weather analysis
   - Specify Indian context (small farm sizes, monsoon dependency)
3. **Bedrock Invocation**: 
   - Model: Claude 3 Haiku
   - Temperature: 0.3
   - Max tokens: 2000
4. **Range Generation**: 
   - Conservative: 25th percentile of similar cases
   - Expected: Median of similar cases
   - Optimistic: 75th percentile of similar cases
5. **Factor Analysis**: 
   - Soil health impact (NPK deficiencies reduce yield)
   - Weather impact (drought periods reduce yield)
   - Monsoon timing impact (critical for Indian crops)

**Prompt Template:**
```
You are an agricultural AI assistant predicting crop yields for an Indian farmer.

RETRIEVED YIELD DATA FROM MINISTRY OF AGRICULTURE:
{similar_yield_cases}

FARMER'S CONDITIONS:
- Location: {state}, {district}, India
- Crop: {crop_type}
- Land Area: {land_area} hectares
- Soil Health: {soil_risk_score} (deficiencies: {deficiencies})
- Weather Risk: {weather_risk_score} (drought periods: {drought_periods})
- Monsoon Impact: {monsoon_impact}

INDIAN FARMING CONTEXT:
- Small farm sizes (average 1-2 hectares)
- Monsoon-dependent agriculture (60% of cultivated area)
- Limited irrigation in many regions
- Traditional farming practices mixed with modern inputs

TASK:
1. Compare farmer's conditions to retrieved Indian yield data
2. Predict yield range (conservative, expected, optimistic) in quintals/hectare
3. Explain how soil health, weather, and monsoon affect yield
4. Generate confidence score based on data similarity
5. Explain prediction in simple English

IMPORTANT:
- Generate ranges, not single predictions
- Wider ranges when confidence is low
- Explain which factors most influence yield
- Be honest about uncertainty
- Use Indian units (quintals/hectare)

OUTPUT FORMAT (JSON):
{
  "yield_range": {"conservative": X, "expected": Y, "optimistic": Z, "unit": "quintals/hectare"},
  "factor_contributions": {
    "soil_health": "impact description",
    "weather_risk": "impact description",
    "monsoon_timing": "impact description"
  },
  "confidence_score": 0.0-1.0,
  "explanation": "farmer-friendly explanation",
  "sources": ["Ministry of Agriculture citations"]
}
```

**Interface:**
```python
class AIYieldPredictor:
    def __init__(self, bedrock_client, knowledge_base: KnowledgeBaseManager):
        """Initialize with Bedrock client and knowledge base."""
        self.bedrock_client = bedrock_client
        self.knowledge_base = knowledge_base
    
    def predict_yield(
        self,
        crop_type: str,
        land_area: float,
        soil_analysis: SoilAnalysisResult,
        weather_prediction: WeatherPredictionResult,
        location: str  # "Maharashtra, Pune" format
    ) -> YieldPredictionResult:
        """
        Predicts crop yield using RAG and AWS Bedrock Claude 3 Haiku.
        
        Returns:
            YieldPredictionResult with yield range, factor contributions, and explanation
        """
        pass
```

**AWS Integration:**
- **Bedrock API**: Claude 3 Haiku for yield prediction
- **Government Data**: Ministry of Agriculture data in S3, indexed in ChromaDB
- **Caching**: DynamoDB cache for crop+location+season combinations


### 5. AI Price Forecaster

**Purpose**: Forecast market prices using RAG to retrieve Agmarknet historical price data and AWS Bedrock Claude 3 Haiku to predict future prices for Indian agricultural markets.

**Inputs:**
- `crop_type`: Indian crop type
- `harvest_date`: Expected harvest date
- `location`: Indian state/district/mandi (market)

**Outputs:**
- `price_range`: UncertaintyRange (min, expected, max) in ₹/quintal
- `volatility_risk`: Enum (LOW, MEDIUM, HIGH)
- `income_range`: Combined yield × price range in ₹
- `mandi_recommendations`: Nearby mandis with better prices
- `confidence_score`: Float (0-1)
- `explanation`: Farmer-friendly explanation
- `sources`: Citations (Agmarknet, eNAM, NCDEX)

**Implementation Approach:**
1. **Price Data Retrieval**: 
   - Query ChromaDB for Agmarknet historical price data (5+ years)
   - Filter by crop type, season, and nearby mandis
   - Include eNAM unified market data
   - Include NCDEX futures prices for major crops
2. **Prompt Construction**: 
   - Build Claude prompt with Agmarknet price data
   - Include seasonal patterns (harvest glut, lean season)
   - Specify Indian market context (MSP, government procurement)
3. **Bedrock Invocation**: 
   - Model: Claude 3 Haiku
   - Temperature: 0.3
   - Max tokens: 2000
4. **Range Generation**: 
   - Min: 10th percentile of historical prices
   - Expected: Median of historical prices
   - Max: 90th percentile of historical prices
5. **Income Calculation**: 
   - Combine price range with yield prediction
   - Calculate total income range in ₹

**Prompt Template:**
```
You are an agricultural AI assistant forecasting crop prices for an Indian farmer.

RETRIEVED AGMARKNET PRICE DATA:
{historical_price_data}

FARMER'S SITUATION:
- Crop: {crop_type}
- Harvest Date: {harvest_date}
- Location: {state}, {district}, India
- Nearby Mandis: {mandi_list}
- Expected Yield: {yield_range} quintals

INDIAN MARKET CONTEXT:
- Minimum Support Price (MSP): Government-guaranteed minimum price
- Harvest season glut: Prices drop during peak harvest
- Lean season: Prices rise when supply is low
- Government procurement: NAFED, FCI purchase at MSP
- eNAM: Electronic National Agriculture Market for price discovery

TASK:
1. Analyze Agmarknet historical price patterns for this crop and season
2. Forecast price range (minimum, expected, maximum) in ₹/quintal
3. Identify market volatility risk (LOW, MEDIUM, HIGH)
4. Calculate potential income range (yield × price) in ₹
5. Recommend nearby mandis with historically better prices
6. Explain price patterns in simple English

IMPORTANT:
- Prices are estimates based on Agmarknet historical patterns
- Express uncertainty with ranges
- Explain seasonal patterns (harvest glut vs. lean season)
- Mention MSP if applicable
- Warn about high volatility

OUTPUT FORMAT (JSON):
{
  "price_range": {"min": X, "expected": Y, "max": Z, "unit": "₹/quintal"},
  "volatility_risk": "LOW|MEDIUM|HIGH",
  "income_range": {"min": A, "expected": B, "max": C, "currency": "INR"},
  "mandi_recommendations": ["list of nearby mandis with better prices"],
  "confidence_score": 0.0-1.0,
  "explanation": "farmer-friendly explanation",
  "sources": ["Agmarknet citations"]
}
```

**Interface:**
```python
class AIPriceForecaster:
    def __init__(self, bedrock_client, knowledge_base: KnowledgeBaseManager):
        """Initialize with Bedrock client and knowledge base."""
        self.bedrock_client = bedrock_client
        self.knowledge_base = knowledge_base
    
    def forecast_prices(
        self,
        crop_type: str,
        harvest_date: date,
        location: str,  # "Maharashtra, Pune" format
        yield_prediction: YieldPredictionResult
    ) -> PriceForecastResult:
        """
        Forecasts market prices using RAG and AWS Bedrock Claude 3 Haiku.
        
        Returns:
            PriceForecastResult with price range, volatility, and income range
        """
        pass
```

**AWS Integration:**
- **Bedrock API**: Claude 3 Haiku for price forecasting
- **Agmarknet Data**: Daily price updates stored in S3, indexed in ChromaDB
- **Real-time Updates**: Lambda scheduled daily to fetch latest Agmarknet prices
- **Caching**: DynamoDB cache for crop+location+date combinations


### 6. LLM Report Generator

**Purpose**: Generate comprehensive, farmer-friendly reports in simple English using AWS Bedrock Claude 3 Haiku natural language generation.

**Inputs:**
- `soil_analysis`: Results from AI Soil Analyzer
- `weather_prediction`: Results from AI Weather Predictor
- `yield_prediction`: Results from AI Yield Predictor
- `price_forecast`: Results from AI Price Forecaster
- `farmer_profile`: Optional farmer information for personalization

**Outputs:**
- `report_text`: Farmer-friendly report in simple English
- `visual_indicators`: Risk level icons and colors
- `disclaimers`: Prominent uncertainty disclaimers
- `recommendations`: Practical next steps
- `language`: English (with potential for Hindi in future)

**Implementation Approach:**
1. **Context Assembly**: 
   - Combine all analysis results into comprehensive context
   - Include all uncertainty ranges and confidence scores
2. **Prompt Construction**: 
   - Build Claude prompt for report generation
   - Emphasize simplicity and clarity (8th grade reading level)
   - Include Indian farming context
3. **Bedrock Invocation**: 
   - Model: Claude 3 Haiku
   - Temperature: 0.5 (more creative for natural language)
   - Max tokens: 3000
4. **Formatting**: 
   - Add visual indicators (🟢 Low Risk, 🟡 Medium Risk, 🔴 High Risk)
   - Add section headers
   - Add prominent disclaimers
5. **Validation**: 
   - Ensure no guarantee language ("will", "guaranteed", "certain")
   - Ensure uncertainty terms present ("may", "estimated", "could range from")

**Prompt Template:**
```
You are an agricultural AI assistant creating a report for an Indian farmer.

ANALYSIS RESULTS:
Soil Health: {soil_analysis}
Weather Risks: {weather_prediction}
Yield Prediction: {yield_prediction}
Price Forecast: {price_forecast}

TASK:
Create a comprehensive, farmer-friendly report in simple English that:
1. Summarizes key findings in simple language (8th grade reading level)
2. Explains what the numbers mean practically for Indian farmers
3. Uses visual indicators (🟢 Low Risk, 🟡 Medium Risk, 🔴 High Risk)
4. Includes uncertainty language ("may", "estimated", "could range from")
5. Provides practical recommendations for Indian farming context
6. Includes prominent disclaimers

INDIAN FARMING CONTEXT:
- Small farm sizes (1-2 hectares average)
- Monsoon-dependent agriculture
- Limited access to irrigation
- Government support (MSP, subsidies, Kisan Credit Card)
- Local agricultural extension services available

REPORT STRUCTURE:
# Smart Farming Advisor Report

## Soil Health Summary
[Simple explanation of soil condition with risk indicator]

## Weather Outlook
[Simple explanation of weather risks and monsoon impact with risk indicator]

## Yield Expectations
[Simple explanation of yield range in quintals/hectare with confidence level]

## Market Price Forecast
[Simple explanation of price range in ₹/quintal and income potential]

## Key Recommendations
[Practical next steps: soil amendments, planting timing, market strategy]

## Government Support
[Mention MSP, subsidies, Kisan Credit Card if applicable]

## Important Disclaimers
[Clear statement that predictions are estimates based on historical data, not guarantees]
[Encourage farmers to consult local agricultural extension officers]

IMPORTANT:
- Use simple English (avoid technical jargon)
- Use analogies Indian farmers understand
- Be honest about uncertainty
- Never use words like "guaranteed", "certain", "accurate"
- Encourage farmers to trust their experience
- Mention government support schemes where relevant
```

**Interface:**
```python
class LLMReportGenerator:
    def __init__(self, bedrock_client):
        """Initialize with Bedrock client."""
        self.bedrock_client = bedrock_client
    
    def generate_report(
        self,
        soil_analysis: SoilAnalysisResult,
        weather_prediction: WeatherPredictionResult,
        yield_prediction: YieldPredictionResult,
        price_forecast: PriceForecastResult,
        farmer_profile: Optional[FarmerProfile] = None
    ) -> FarmerReport:
        """
        Generates farmer-friendly report using AWS Bedrock Claude 3 Haiku.
        
        Returns:
            FarmerReport with text, visual indicators, and disclaimers
        """
        pass
```

**AWS Integration:**
- **Bedrock API**: Claude 3 Haiku for report generation
- **S3 Storage**: Store generated reports for farmer history
- **DynamoDB**: Cache reports for repeat requests

### 7. Data Ingestion Service

**Purpose**: Scheduled service to fetch and update India-specific agricultural data from government sources.

**Data Sources:**
- **IMD Weather Data**: Daily updates from India Meteorological Department
- **Agmarknet Prices**: Daily mandi price updates (3000+ markets)
- **ICAR Research**: Periodic updates from agricultural research institutes
- **Government Yield Data**: Seasonal updates from Ministry of Agriculture

**Implementation Approach:**
1. **Scheduled Lambda**: 
   - EventBridge rule triggers daily at 2 AM IST
   - Lambda function fetches data from Indian government APIs
2. **Data Processing**:
   - Parse API responses (JSON, CSV formats)
   - Clean and normalize data
   - Generate embeddings using Bedrock Titan
3. **Storage**:
   - Raw data stored in S3
   - Embeddings added to ChromaDB
   - Metadata stored in DynamoDB
4. **Error Handling**:
   - Retry failed API calls (3 attempts)
   - Alert on persistent failures (SNS notification)
   - Fallback to cached data if sources unavailable

**Interface:**
```python
class DataIngestionService:
    def __init__(self, bedrock_client, s3_client, dynamodb_client):
        """Initialize with AWS clients."""
        self.bedrock_client = bedrock_client
        self.s3_client = s3_client
        self.dynamodb_client = dynamodb_client
    
    def fetch_imd_weather_data(self, date: date) -> List[dict]:
        """Fetch IMD weather data for specified date."""
        pass
    
    def fetch_agmarknet_prices(self, date: date) -> List[dict]:
        """Fetch Agmarknet mandi prices for specified date."""
        pass
    
    def process_and_store(self, data: List[dict], data_type: str):
        """Process data, generate embeddings, and store in S3/ChromaDB."""
        pass
    
    def update_knowledge_base(self):
        """Main function to update all knowledge bases."""
        pass
```

**AWS Integration:**
- **EventBridge**: Schedule daily at 2 AM IST
- **Lambda**: 512MB, 5-minute timeout
- **S3**: Store raw data and processed embeddings
- **ChromaDB**: Update vector store with new embeddings
- **SNS**: Alert on failures
- **Cost**: ~$2-3/month for daily updates

### 8. Streamlit UI Application

**Purpose**: User-friendly conversational web interface that guides farmers through data collection step-by-step.

**Deployment**: AWS ECS Fargate (containerized Streamlit app)

**Features:**
- **Conversational Flow**: Step-by-step data collection with validation
- **Visual Feedback**: Progress indicators, risk level icons, charts
- **Input Validation**: Real-time validation with helpful error messages
- **Session Management**: Maintains state across conversation steps
- **Responsive Design**: Works on mobile and desktop browsers
- **Multi-language Support**: English (extensible to Hindi/regional languages)
- **Report Download**: Export analysis as PDF

**Conversational Flow Design:**

**Step 1: Welcome & Location**
```
Welcome to Smart Farming Advisor! 🌾
Let's help you plan your crop for the best results.

📍 Where are you farming?
[Dropdown: Select State] → Maharashtra, Punjab, Haryana, etc.
[Dropdown: Select District] → (populated based on state)
[Optional: Village name]

[Next Button]
```

**Step 2: Crop Selection**
```
Great! Now let's talk about your crop.

🌱 What crop are you planning to grow?
[Dropdown: Select Crop] → Rice, Wheat, Cotton, Sugarcane, etc.

📅 When do you plan to plant?
[Date Picker] → (validates against season)

📏 What is your land area?
[Number Input] [Unit Selector: Acres/Hectares]

[Back] [Next]
```

**Step 3: Soil Information**
```
Let's understand your soil health.

🧪 Do you have a soil test report?
[Yes] [No]

If Yes:
  pH Level: [Number Input: 4-9] ℹ️ Normal range: 6-7.5
  Organic Matter: [Number Input: 0-10%] ℹ️ Good: > 2%
  Nitrogen (N): [Number Input] ppm
  Phosphorus (P): [Number Input] ppm
  Potassium (K): [Number Input] ppm

If No:
  ⚠️ We'll use typical values for your region.
  Results may be less accurate without soil test data.
  [Recommend getting soil test from nearest Krishi Vigyan Kendra]

[Back] [Next]
```

**Step 4: Crop History (Optional)**
```
What crops have you grown in the past 3 years?
This helps us understand soil health better.

[Add Crop Entry]
  Crop: [Dropdown]
  Year: [Dropdown: 2021-2024]
  Season: [Dropdown: Kharif/Rabi/Zaid]

[+ Add Another Crop]
[Skip this step] [Back] [Next]
```

**Step 5: Analysis in Progress**
```
Analyzing your farming conditions... ⏳

✅ Analyzing soil health...
✅ Predicting weather risks...
✅ Forecasting crop yield...
✅ Estimating market prices...
🔄 Generating your personalized report...

[Progress Bar: 80%]
```

**Step 6: Results Display**
```
Your Smart Farming Advisor Report 📊

[Tabs: Overview | Soil | Weather | Yield | Prices]

Overview Tab:
  🟢 Soil Health: LOW RISK
  🟡 Weather Risk: MEDIUM RISK
  🟢 Yield Forecast: 45-55 quintals/hectare
  🟡 Price Forecast: ₹2,500-3,200/quintal

[View Detailed Report] [Download PDF] [Start New Analysis]

Detailed sections with:
- Visual charts (bar charts, line graphs)
- Risk indicators with explanations
- Recommendations in simple language
- Government support information (MSP, subsidies)
- Contact info for local Krishi Vigyan Kendra
```

**Implementation Approach:**

1. **Streamlit App Structure**:
```python
# app.py
import streamlit as st
import requests
from datetime import date

# Session state management
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'farmer_data' not in st.session_state:
    st.session_state.farmer_data = {}

# Step navigation
def next_step():
    st.session_state.step += 1

def prev_step():
    st.session_state.step -= 1

# Step 1: Location
def step_location():
    st.title("🌾 Smart Farming Advisor")
    st.subheader("Step 1: Where are you farming?")
    
    state = st.selectbox("Select State", INDIAN_STATES)
    district = st.selectbox("Select District", get_districts(state))
    village = st.text_input("Village (Optional)")
    
    if st.button("Next"):
        st.session_state.farmer_data['location'] = {
            'state': state,
            'district': district,
            'village': village
        }
        next_step()

# Step 2: Crop Selection
def step_crop():
    st.subheader("Step 2: What crop are you planning?")
    
    crop = st.selectbox("Select Crop", INDIAN_CROPS)
    planting_date = st.date_input("Planting Date")
    land_area = st.number_input("Land Area", min_value=0.1)
    unit = st.radio("Unit", ["Acres", "Hectares"])
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Back"):
            prev_step()
    with col2:
        if st.button("Next"):
            st.session_state.farmer_data['crop'] = {
                'type': crop,
                'planting_date': planting_date,
                'land_area': land_area,
                'unit': unit
            }
            next_step()

# Step 3: Soil Information
def step_soil():
    st.subheader("Step 3: Soil Information")
    
    has_soil_test = st.radio("Do you have a soil test report?", ["Yes", "No"])
    
    if has_soil_test == "Yes":
        ph = st.number_input("pH Level", min_value=4.0, max_value=9.0, value=7.0)
        st.caption("ℹ️ Normal range: 6.0-7.5")
        
        organic_matter = st.number_input("Organic Matter (%)", min_value=0.0, max_value=10.0)
        st.caption("ℹ️ Good: > 2%")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            n = st.number_input("Nitrogen (ppm)", min_value=0.0)
        with col2:
            p = st.number_input("Phosphorus (ppm)", min_value=0.0)
        with col3:
            k = st.number_input("Potassium (ppm)", min_value=0.0)
        
        st.session_state.farmer_data['soil'] = {
            'ph': ph,
            'organic_matter': organic_matter,
            'nitrogen': n,
            'phosphorus': p,
            'potassium': k
        }
    else:
        st.warning("⚠️ We'll use typical values for your region. Results may be less accurate.")
        st.info("💡 Recommend getting soil test from nearest Krishi Vigyan Kendra")
        st.session_state.farmer_data['soil'] = None
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Back"):
            prev_step()
    with col2:
        if st.button("Next"):
            next_step()

# Step 4: Crop History
def step_history():
    st.subheader("Step 4: Crop History (Optional)")
    
    if 'crop_history' not in st.session_state.farmer_data:
        st.session_state.farmer_data['crop_history'] = []
    
    # Add crop entry
    with st.expander("Add Crop Entry"):
        crop = st.selectbox("Crop", INDIAN_CROPS, key="history_crop")
        year = st.selectbox("Year", range(2021, 2025), key="history_year")
        season = st.selectbox("Season", ["Kharif", "Rabi", "Zaid"], key="history_season")
        
        if st.button("Add"):
            st.session_state.farmer_data['crop_history'].append({
                'crop': crop,
                'year': year,
                'season': season
            })
    
    # Display added crops
    if st.session_state.farmer_data['crop_history']:
        st.write("Added crops:")
        for i, entry in enumerate(st.session_state.farmer_data['crop_history']):
            st.write(f"{i+1}. {entry['crop']} - {entry['season']} {entry['year']}")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Back"):
            prev_step()
    with col2:
        if st.button("Skip"):
            next_step()
    with col3:
        if st.button("Next"):
            next_step()

# Step 5: Analysis
def step_analysis():
    st.subheader("Analyzing your farming conditions...")
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Call API
    api_url = "https://your-api-gateway-url/prod/analyze"
    
    status_text.text("✅ Analyzing soil health...")
    progress_bar.progress(25)
    
    status_text.text("✅ Predicting weather risks...")
    progress_bar.progress(50)
    
    status_text.text("✅ Forecasting crop yield...")
    progress_bar.progress(75)
    
    status_text.text("✅ Estimating market prices...")
    progress_bar.progress(90)
    
    # Make API call
    response = requests.post(api_url, json=st.session_state.farmer_data)
    
    if response.status_code == 200:
        st.session_state.analysis_result = response.json()
        status_text.text("✅ Report generated!")
        progress_bar.progress(100)
        next_step()
    else:
        st.error("❌ Analysis failed. Please try again.")

# Step 6: Results
def step_results():
    st.title("Your Smart Farming Advisor Report 📊")
    
    result = st.session_state.analysis_result
    
    # Overview tab
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Soil", "Weather", "Yield", "Prices"])
    
    with tab1:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Soil Health", result['soil']['risk_score'], 
                     delta="Low Risk" if result['soil']['risk_score'] == "LOW" else "")
        with col2:
            st.metric("Weather Risk", result['weather']['risk_score'])
        with col3:
            st.metric("Yield Forecast", f"{result['yield']['expected']} q/ha")
        with col4:
            st.metric("Price Forecast", f"₹{result['price']['expected']}/q")
        
        st.markdown(result['report']['report_text'])
    
    with tab2:
        st.subheader("Soil Health Analysis")
        st.write(result['soil']['explanation'])
        # Add charts, recommendations
    
    with tab3:
        st.subheader("Weather Outlook")
        st.write(result['weather']['explanation'])
        # Add rainfall chart, drought risk periods
    
    with tab4:
        st.subheader("Yield Expectations")
        st.write(result['yield']['explanation'])
        # Add yield range chart
    
    with tab5:
        st.subheader("Market Price Forecast")
        st.write(result['price']['explanation'])
        # Add price chart, mandi recommendations
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Download PDF"):
            # Generate PDF
            pass
    with col2:
        if st.button("Start New Analysis"):
            st.session_state.clear()
            st.rerun()

# Main app
def main():
    st.set_page_config(page_title="Smart Farming Advisor", page_icon="🌾", layout="wide")
    
    # Render current step
    if st.session_state.step == 1:
        step_location()
    elif st.session_state.step == 2:
        step_crop()
    elif st.session_state.step == 3:
        step_soil()
    elif st.session_state.step == 4:
        step_history()
    elif st.session_state.step == 5:
        step_analysis()
    elif st.session_state.step == 6:
        step_results()

if __name__ == "__main__":
    main()
```

2. **Docker Container**:
```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY utils/ ./utils/

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

3. **ECS Task Definition**:
```json
{
  "family": "farming-advisor-streamlit",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "containerDefinitions": [
    {
      "name": "streamlit-app",
      "image": "your-ecr-repo/farming-advisor-streamlit:latest",
      "portMappings": [
        {
          "containerPort": 8501,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "API_GATEWAY_URL",
          "value": "https://your-api-id.execute-api.ap-south-1.amazonaws.com/prod"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/farming-advisor-streamlit",
          "awslogs-region": "ap-south-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

**Interface:**
```python
class StreamlitUI:
    def __init__(self, api_gateway_url: str):
        """Initialize Streamlit UI with API Gateway URL."""
        self.api_url = api_gateway_url
    
    def collect_farmer_input(self) -> FarmerInput:
        """Collect farmer input through conversational flow."""
        pass
    
    def call_analysis_api(self, farmer_input: FarmerInput) -> dict:
        """Call backend API for analysis."""
        pass
    
    def display_results(self, analysis_result: dict):
        """Display analysis results with visualizations."""
        pass
    
    def generate_pdf_report(self, analysis_result: dict) -> bytes:
        """Generate PDF report for download."""
        pass
```

**AWS Integration:**
- **ECS Fargate**: Run Streamlit container (0.25 vCPU, 0.5 GB RAM)
- **Application Load Balancer**: HTTPS endpoint with SSL certificate
- **ECR**: Store Docker images
- **CloudWatch**: Container logs and metrics
- **Auto-scaling**: Scale 1-3 tasks based on CPU/memory
- **Cost**: ~$20-30/month for Fargate + ~$16/month for ALB


## Data Models

### Core Data Structures

```python
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional
from datetime import date

# Enums
class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class QueryType(Enum):
    SOIL = "soil"
    WEATHER = "weather"
    YIELD = "yield"
    PRICE = "price"

class IndianState(Enum):
    """Major Indian states for agriculture"""
    MAHARASHTRA = "Maharashtra"
    PUNJAB = "Punjab"
    HARYANA = "Haryana"
    UTTAR_PRADESH = "Uttar Pradesh"
    MADHYA_PRADESH = "Madhya Pradesh"
    RAJASTHAN = "Rajasthan"
    KARNATAKA = "Karnataka"
    ANDHRA_PRADESH = "Andhra Pradesh"
    TELANGANA = "Telangana"
    TAMIL_NADU = "Tamil Nadu"
    WEST_BENGAL = "West Bengal"
    GUJARAT = "Gujarat"
    # Add more states as needed

class IndianCrop(Enum):
    """Major Indian crops"""
    RICE = "Rice"
    WHEAT = "Wheat"
    COTTON = "Cotton"
    SUGARCANE = "Sugarcane"
    MAIZE = "Maize"
    PULSES = "Pulses"
    SOYBEAN = "Soybean"
    GROUNDNUT = "Groundnut"
    SUNFLOWER = "Sunflower"
    JOWAR = "Jowar"
    BAJRA = "Bajra"
    # Add more crops as needed

# Input Models
@dataclass
class SoilData:
    ph_level: float  # 0-14
    organic_matter_percentage: float  # 0-100
    nitrogen_ppm: float
    phosphorus_ppm: float
    potassium_ppm: float

@dataclass
class CropRecord:
    crop_name: str
    year: int
    season: str  # "Kharif", "Rabi", "Zaid"

@dataclass
class IndianLocation:
    """Location information for Indian farmers"""
    state: str  # e.g., "Maharashtra"
    district: str  # e.g., "Pune"
    taluka: Optional[str] = None  # Sub-district
    village: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

@dataclass
class FarmerInput:
    soil_data: SoilData
    crop_history: List[CropRecord]
    location: IndianLocation
    crop_type: str  # Indian crop name
    planting_date: date
    land_area: float
    land_area_unit: str  # "acres" or "hectares"
    season: str  # "Kharif", "Rabi", "Zaid"

# Output Models
@dataclass
class UncertaintyRange:
    """Represents a range of values with min, expected, and max."""
    minimum: float
    expected: float
    maximum: float
    unit: str
    
    def __post_init__(self):
        assert self.minimum <= self.expected <= self.maximum, \
            "Range must satisfy: minimum <= expected <= maximum"

@dataclass
class RetrievalResult:
    documents: List[str]
    relevance_scores: List[float]
    source_citations: List[str]

@dataclass
class SoilAnalysisResult:
    risk_score: RiskLevel
    nutrient_deficiencies: List[str]
    degradation_risk: str
    confidence_score: float  # 0-1
    explanation: str
    sources: List[str]  # ICAR, NBSS&LUP citations

@dataclass
class WeatherPredictionResult:
    risk_score: RiskLevel
    rainfall_range: UncertaintyRange  # in mm
    drought_risk_periods: List[dict]  # [{"week": int, "risk": RiskLevel}]
    monsoon_impact: str  # Analysis of monsoon patterns
    confidence_score: float  # 0-1
    explanation: str
    sources: List[str]  # IMD citations

@dataclass
class YieldPredictionResult:
    yield_range: UncertaintyRange  # in quintals/hectare
    factor_contributions: dict  # {"soil_health": str, "weather_risk": str, "monsoon_timing": str}
    confidence_score: float  # 0-1
    explanation: str
    sources: List[str]  # Ministry of Agriculture citations

@dataclass
class PriceForecastResult:
    price_range: UncertaintyRange  # in ₹/quintal
    volatility_risk: RiskLevel
    income_range: UncertaintyRange  # in ₹
    mandi_recommendations: List[str]  # Nearby mandis with better prices
    confidence_score: float  # 0-1
    explanation: str
    sources: List[str]  # Agmarknet citations

@dataclass
class FarmerReport:
    report_text: str
    visual_indicators: dict  # {"soil": "🟢", "weather": "🟡", ...}
    disclaimers: List[str]
    recommendations: List[str]
    government_support: List[str]  # MSP, subsidies, schemes
    generation_timestamp: date

# AWS-Specific Models
@dataclass
class DynamoDBCacheKey:
    """Cache key for DynamoDB"""
    farmer_id: str
    input_hash: str  # Hash of farmer inputs
    analysis_type: str  # "soil", "weather", "yield", "price"
    ttl: int  # Unix timestamp for TTL

@dataclass
class S3DataPath:
    """S3 paths for data storage"""
    bucket: str
    raw_data_prefix: str  # "raw-data/"
    documents_prefix: str  # "documents/"
    chromadb_prefix: str  # "chromadb/"
    reports_prefix: str  # "reports/"

@dataclass
class BedrockConfig:
    """AWS Bedrock configuration"""
    region: str  # "ap-south-1"
    claude_model_id: str  # "anthropic.claude-3-haiku-20240307-v1:0"
    titan_embeddings_model_id: str  # "amazon.titan-embed-text-v1"
    max_tokens: int  # 2000-3000
    temperature: float  # 0.3-0.5
```

### DynamoDB Table Schemas

**Table: farmers**
```python
{
    "farmer_id": "string (partition key)",
    "name": "string",
    "location": {
        "state": "string",
        "district": "string",
        "taluka": "string",
        "village": "string"
    },
    "phone": "string",
    "created_at": "timestamp",
    "updated_at": "timestamp"
}
```

**Table: analysis_cache**
```python
{
    "cache_key": "string (partition key)",  # Hash of inputs
    "analysis_type": "string (sort key)",  # "soil", "weather", "yield", "price"
    "result": "map",  # Serialized analysis result
    "confidence_score": "number",
    "created_at": "timestamp",
    "ttl": "number"  # Unix timestamp for auto-deletion after 7 days
}
```

**Table: data_sources**
```python
{
    "source_id": "string (partition key)",  # "imd", "agmarknet", "icar"
    "source_type": "string (sort key)",  # "weather", "price", "soil", "yield"
    "last_updated": "timestamp",
    "update_frequency": "string",  # "daily", "weekly", "monthly"
    "api_endpoint": "string",
    "status": "string"  # "active", "inactive", "error"
}
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Uncertainty Range Validity

*For any* prediction output containing UncertaintyRange objects (rainfall, yield, price, income), all ranges SHALL satisfy the invariant: minimum <= expected <= maximum, and all values SHALL be non-negative where semantically appropriate.

**Validates: Requirements 2.2, 3.2, 4.2**

### Property 2: Risk Score Validity

*For any* analysis output containing RiskLevel enums (soil health, weather, volatility), the values SHALL be valid members of the RiskLevel enumeration (LOW, MEDIUM, HIGH).

**Validates: Requirements 1.4, 2.4, 4.3**

### Property 3: Confidence Score Bounds

*For any* AI prediction (soil, weather, yield, price), the confidence_score SHALL be in the range [0, 1].

**Validates: Requirements 1.5, 2.6, 3.4, 4.5, 6.1**

### Property 4: Knowledge Retrieval Success

*For any* valid query to the knowledge base, the system SHALL retrieve at least one relevant document OR explicitly indicate that no relevant knowledge was found.

**Validates: Requirements 1.1, 2.1, 3.1, 4.1**

### Property 5: Disclaimer Presence

*For any* user-facing output (analysis results, predictions, reports), the content SHALL include disclaimers that predictions are estimates, not guarantees, and SHALL NOT contain guarantee language ("will", "guaranteed", "certain", "accurate").

**Validates: Requirements 1.7, 2.7, 3.6, 4.7, 5.6, 6.6**

### Property 6: Source Citation Presence

*For any* AI analysis result, the output SHALL include source citations indicating what knowledge was used to inform the analysis.

**Validates: Requirements 6.4**

### Property 7: Explanation Presence

*For any* AI prediction, the output SHALL include a non-empty explanation field that describes the reasoning in simple language.

**Validates: Requirements 1.6, 2.5, 3.5, 4.6, 5.3**

### Property 8: Conditional High-Risk Flagging

*For any* weather analysis where drought_risk_periods contain HIGH risk entries, the explanation SHALL explicitly mention these high-risk periods and explain why they are concerning.

**Validates: Requirements 2.5**

### Property 9: Conditional Low-Confidence Warning

*For any* prediction where confidence_score < 0.5, the system SHALL widen the uncertainty range by at least 20% and include an explicit warning about higher uncertainty.

**Validates: Requirements 3.7, 6.3**

### Property 10: Income Calculation Correctness

*For any* price forecast, the income_range SHALL be calculated as yield_range × price_range for each scenario (minimum, expected, maximum), within rounding tolerance.

**Validates: Requirements 4.4**

### Property 11: Visual Indicator Presence

*For any* generated farmer report, the visual_indicators field SHALL contain risk level indicators for all analyzed components (soil, weather, yield, price).

**Validates: Requirements 5.4**

### Property 12: Uncertainty Language Usage

*For any* farmer report, the report_text SHALL contain uncertainty-appropriate language terms ("may", "estimated", "based on patterns", "could range from") and SHALL NOT contain absolute language ("will definitely", "guaranteed", "certain").

**Validates: Requirements 5.5, 6.6**

### Property 13: Transparency Information Completeness

*For any* analysis result, the output SHALL include: confidence scores, source citations, and acknowledgment of potential limitations.

**Validates: Requirements 6.1, 6.4, 6.5**

### Property 14: Extension Service Contact Information

*For any* farmer report, the report SHALL include contact information for agricultural extension services or local experts.

**Validates: Requirements 6.7**

### Property 15: Nutrient Deficiency Detection

*For any* soil analysis where NPK levels are below agronomic thresholds for the specified crop, the nutrient_deficiencies list SHALL include the deficient nutrients.

**Validates: Requirements 1.2**

### Property 16: Degradation Risk from Crop History

*For any* soil analysis where crop_history shows repeated planting of nutrient-depleting crops (3+ consecutive years), the degradation_risk SHALL indicate elevated risk.

**Validates: Requirements 1.3**


## Error Handling

### Error Categories and Handling Strategies

**1. Input Validation Errors**
- **Cause**: Invalid farmer input (negative values, out-of-range pH, missing required fields)
- **Handling**: 
  - Validate at API Gateway level using request validators
  - Return clear error messages with acceptable ranges
  - Do not proceed with analysis
  - HTTP 400 Bad Request
- **Examples**: pH > 14, negative land area, missing location

**2. Knowledge Base Retrieval Failures**
- **Cause**: No relevant knowledge found, ChromaDB unavailable, S3 access failure
- **Handling**:
  - If no relevant documents found, inform user and suggest manual consultation
  - If ChromaDB unavailable, attempt to reload from S3
  - If S3 unavailable, use cached fallback data with clear indication
  - Reduce confidence scores when using fallback data
- **Examples**: Unsupported crop type, region with no IMD data

**3. AWS Bedrock API Failures**
- **Cause**: Bedrock API timeout, throttling, service unavailable, quota exceeded
- **Handling**:
  - Implement exponential backoff retry (3 attempts: 1s, 2s, 4s)
  - If retries fail, return user-friendly error message
  - Log failures to CloudWatch for monitoring
  - Alert via SNS if failure rate > 10%
  - Suggest trying again later
  - HTTP 503 Service Unavailable
- **Examples**: Bedrock throttling, model unavailable, token quota exceeded

**4. Bedrock Output Parsing Errors**
- **Cause**: Claude returns malformed JSON or unexpected format
- **Handling**:
  - Implement robust JSON parsing with fallbacks
  - If parsing fails, retry with clarified prompt (add "OUTPUT MUST BE VALID JSON")
  - If still fails, log error and return generic error message
  - Never show raw Claude output to user
  - HTTP 500 Internal Server Error
- **Examples**: Missing required fields, invalid enum values, truncated response

**5. Indian Data Source Failures**
- **Cause**: IMD API down, Agmarknet unavailable, government website maintenance
- **Handling**:
  - Use cached data from S3 (last successful fetch)
  - Add disclaimer: "Using data from [date] due to source unavailability"
  - Reduce confidence scores by 20%
  - Alert via SNS for manual investigation
  - Continue with degraded service
- **Examples**: IMD API timeout, Agmarknet maintenance window

**6. Low Confidence Scenarios**
- **Cause**: Poor data quality, no similar cases in knowledge base, unusual conditions
- **Handling**:
  - Widen uncertainty ranges by 50%
  - Add prominent warnings about low confidence
  - Suggest seeking expert advice from agricultural extension officers
  - Still provide best-effort prediction with caveats
  - Include contact info for local Krishi Vigyan Kendra (KVK)
- **Examples**: Unusual soil conditions, rare crop variety, extreme weather patterns

**7. AWS Service Limits**
- **Cause**: Lambda timeout, DynamoDB throttling, S3 rate limits
- **Handling**:
  - Lambda: Increase timeout to 60s, optimize cold start
  - DynamoDB: Use on-demand pricing, implement exponential backoff
  - S3: Batch operations, use CloudFront for frequently accessed data
  - Monitor CloudWatch metrics and set alarms
- **Examples**: Lambda timeout after 30s, DynamoDB throttling during peak

**8. Cost Budget Exceeded**
- **Cause**: Unexpected traffic spike, inefficient queries, missing cache
- **Handling**:
  - CloudWatch alarm at 80% and 95% of monthly budget
  - Implement rate limiting at API Gateway (100 requests/minute per IP)
  - Enable aggressive caching (increase TTL to 14 days)
  - Reduce Lambda concurrency to 5
  - Send SNS alert to admin
- **Examples**: Viral traffic, bot attacks, cache misses

### Error Response Format

```python
@dataclass
class ErrorResponse:
    error_code: str  # Machine-readable code (e.g., "BEDROCK_TIMEOUT")
    error_message: str  # User-friendly message in English
    error_category: str  # Category from above
    suggestions: List[str]  # Actionable suggestions
    support_contact: str  # Agricultural extension officer contact
    timestamp: date
    request_id: str  # For debugging

# Example
{
    "error_code": "IMD_DATA_UNAVAILABLE",
    "error_message": "Weather data is temporarily unavailable. Using data from 2 days ago.",
    "error_category": "Indian Data Source Failures",
    "suggestions": [
        "Results may be less accurate due to older weather data",
        "Try again in a few hours for updated data",
        "Contact your local Krishi Vigyan Kendra for current weather advice"
    ],
    "support_contact": "Krishi Vigyan Kendra, Pune: +91-20-12345678",
    "timestamp": "2024-01-15T10:30:00Z",
    "request_id": "abc123-def456"
}
```

### CloudWatch Alarms

**Critical Alarms (SNS notification):**
- Bedrock API error rate > 10%
- Lambda function errors > 5%
- DynamoDB throttling events > 10/minute
- Monthly cost > 95% of budget ($171)
- Indian data source failures > 3 consecutive attempts

**Warning Alarms (CloudWatch dashboard):**
- Lambda cold start duration > 5 seconds
- ChromaDB load time > 3 seconds
- Cache hit rate < 50%
- Monthly cost > 80% of budget ($144)

## Testing Strategy

### Dual Testing Approach

The system requires both **unit testing** and **property-based testing**:

- **Unit tests**: Verify specific examples, edge cases, AWS integrations, Bedrock prompt correctness
- **Property tests**: Verify universal properties across all inputs through randomized testing

### Unit Testing Focus Areas

1. **AWS Bedrock Integration**
   - Test Bedrock API calls with mocked responses
   - Test Claude 3 Haiku prompt construction
   - Test Titan Embeddings generation
   - Test error handling (throttling, timeouts, quota exceeded)
   - Test response parsing and validation

2. **ChromaDB Integration**
   - Test S3 load/save operations
   - Test vector similarity search
   - Test collection management
   - Test embedding storage and retrieval

3. **DynamoDB Caching**
   - Test cache key generation (input hashing)
   - Test cache hit/miss scenarios
   - Test TTL expiration (7 days)
   - Test cache invalidation

4. **Indian Data Source Integration**
   - Test IMD API integration (mocked)
   - Test Agmarknet API integration (mocked)
   - Test data parsing (JSON, CSV formats)
   - Test fallback to cached data on failure

5. **Bedrock Prompt Validation**
   - Test prompts are correctly constructed with all required context
   - Test prompts include appropriate instructions for uncertainty
   - Test prompts include Indian farming context
   - Test prompt templates with various input combinations

6. **Edge Cases**
   - Empty crop history (first-time farmer)
   - Extreme soil conditions (pH < 4 or > 9)
   - Missing optional data fields
   - Unsupported crops or regions
   - Monsoon failure scenarios (drought years)

7. **Error Conditions**
   - Invalid input handling (negative values, out-of-range)
   - Bedrock API failures and retries
   - ChromaDB unavailability
   - S3 access failures
   - Low confidence scenarios

8. **Cost Optimization**
   - Test cache hit rate > 60%
   - Test Lambda cold start < 5 seconds
   - Test Bedrock token usage within budget
   - Test DynamoDB request optimization

### Property-Based Testing Configuration

**Framework**: Hypothesis (Python)

**Test Configuration**:
- **Minimum 100 iterations per property test**
- **Custom generators** for domain-specific data:
  - `SoilData`: pH (4-9), organic matter (0-10%), NPK (0-500 ppm)
  - `IndianLocation`: Valid Indian states and districts
  - `CropRecord`: Indian crops (rice, wheat, cotton, etc.)
  - `UncertaintyRange`: min <= expected <= max
- **Shrinking enabled** to find minimal failing examples

**Property Test Tagging**:
Each property test MUST include a comment tag:
```python
# Feature: smart-farming-advisor-india, Property 1: Uncertainty Range Validity
@given(yield_prediction=yield_prediction_strategy())
def test_uncertainty_range_validity(yield_prediction):
    assert yield_prediction.yield_range.minimum <= yield_prediction.yield_range.expected
    assert yield_prediction.yield_range.expected <= yield_prediction.yield_range.maximum
```

### Test Coverage Goals

- **Unit test coverage**: 70%+ of code lines (lower due to AWS integrations)
- **Property test coverage**: 100% of correctness properties from design document
- **Integration test coverage**: All Bedrock API interactions and ChromaDB operations
- **Prompt test coverage**: All Bedrock prompts validated with example inputs

### Testing Challenges with AWS Bedrock

**Challenge 1: Non-Deterministic Outputs**
- Claude may generate slightly different outputs for same input
- **Solution**: Test for structural properties, not exact text matching
- **Solution**: Use temperature=0.3 for more deterministic outputs in tests
- **Solution**: Test JSON schema validation, not exact values

**Challenge 2: Expensive API Calls**
- Running tests with real Bedrock APIs is slow and costly
- **Solution**: Use mocked Bedrock responses for most unit tests
- **Solution**: Run integration tests with real Bedrock less frequently (nightly builds)
- **Solution**: Use Claude 3 Haiku (cheapest model) for testing
- **Solution**: Limit integration test runs to 10 per day

**Challenge 3: Prompt Quality**
- Hard to test if prompts will consistently produce good outputs
- **Solution**: Manual review of prompts with agricultural domain experts
- **Solution**: Test prompts with diverse example inputs (edge cases)
- **Solution**: Monitor production outputs and iterate on prompts
- **Solution**: A/B test prompt variations with real farmers

**Challenge 4: Indian Data Source Availability**
- IMD and Agmarknet APIs may be unavailable during tests
- **Solution**: Use mocked API responses for unit tests
- **Solution**: Cache real API responses for integration tests
- **Solution**: Test fallback behavior when sources unavailable

**Challenge 5: ChromaDB Persistence**
- ChromaDB state must be loaded from S3 on each Lambda invocation
- **Solution**: Test S3 load/save operations separately
- **Solution**: Use in-memory ChromaDB for unit tests
- **Solution**: Test cold start performance with real S3 data

### AWS-Specific Testing

**Lambda Testing:**
- Test Lambda handler functions locally using `python-lambda-local`
- Test environment variables and IAM permissions
- Test cold start performance (< 5 seconds)
- Test memory usage (< 1024MB)
- Test timeout handling (< 60 seconds)

**DynamoDB Testing:**
- Use DynamoDB Local for unit tests
- Test on-demand pricing behavior
- Test TTL expiration
- Test query performance

**S3 Testing:**
- Use LocalStack for unit tests
- Test multipart uploads for large files
- Test lifecycle policies
- Test access permissions

**API Gateway Testing:**
- Test request validation
- Test rate limiting (100 requests/minute)
- Test CORS configuration
- Test error responses

## Deployment Architecture

### AWS Infrastructure Setup

**Region**: ap-south-1 (Mumbai, India)

**Services Used:**
1. **API Gateway**: REST API endpoint
2. **Lambda**: 7 functions (Orchestrator, Soil, Weather, Yield, Price, Report, Data Ingestion)
3. **DynamoDB**: 3 tables (farmers, analysis_cache, data_sources)
4. **S3**: 3 buckets (raw-data, documents, chromadb-backups)
5. **Bedrock**: Claude 3 Haiku + Titan Embeddings
6. **CloudWatch**: Logs, metrics, alarms
7. **EventBridge**: Scheduled data ingestion (daily at 2 AM IST)
8. **SNS**: Alerts for failures and budget warnings
9. **IAM**: Roles and policies for Lambda functions

### Infrastructure as Code

**Tool**: AWS SAM (Serverless Application Model) or Terraform

**Key Resources:**
```yaml
# SAM template.yaml (simplified)
Resources:
  # API Gateway
  FarmingAdvisorAPI:
    Type: AWS::Serverless::Api
    Properties:
      StageName: prod
      Cors:
        AllowOrigin: "'*'"
      ThrottleSettings:
        RateLimit: 100
        BurstLimit: 200
  
  # Lambda Functions
  OrchestratorFunction:
    Type: AWS::Serverless::Function
    Properties:
      Runtime: python3.11
      Handler: orchestrator.handler
      MemorySize: 512
      Timeout: 60
      ReservedConcurrentExecutions: 10
      Environment:
        Variables:
          BEDROCK_REGION: ap-south-1
          DYNAMODB_TABLE: analysis_cache
          S3_BUCKET: farming-advisor-data
  
  SoilAnalysisFunction:
    Type: AWS::Serverless::Function
    Properties:
      Runtime: python3.11
      Handler: soil_analyzer.handler
      MemorySize: 1024
      Timeout: 60
      ReservedConcurrentExecutions: 10
  
  # DynamoDB Tables
  AnalysisCacheTable:
    Type: AWS::DynamoDB::Table
    Properties:
      TableName: analysis_cache
      BillingMode: PAY_PER_REQUEST
      AttributeDefinitions:
        - AttributeName: cache_key
          AttributeType: S
        - AttributeName: analysis_type
          AttributeType: S
      KeySchema:
        - AttributeName: cache_key
          KeyType: HASH
        - AttributeName: analysis_type
          KeyType: RANGE
      TimeToLiveSpecification:
        Enabled: true
        AttributeName: ttl
  
  # S3 Buckets
  DataBucket:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: farming-advisor-data-ap-south-1
      LifecycleConfiguration:
        Rules:
          - Id: TransitionToIA
            Status: Enabled
            Transitions:
              - StorageClass: STANDARD_IA
                TransitionInDays: 30
  
  # EventBridge Rule for Data Ingestion
  DataIngestionSchedule:
    Type: AWS::Events::Rule
    Properties:
      ScheduleExpression: cron(0 20 * * ? *)  # 2 AM IST = 8:30 PM UTC
      State: ENABLED
      Targets:
        - Arn: !GetAtt DataIngestionFunction.Arn
          Id: DataIngestionTarget
  
  # CloudWatch Alarms
  BudgetAlarm:
    Type: AWS::CloudWatch::Alarm
    Properties:
      AlarmName: FarmingAdvisor-BudgetWarning
      MetricName: EstimatedCharges
      Namespace: AWS/Billing
      Statistic: Maximum
      Period: 86400
      EvaluationPeriods: 1
      Threshold: 144  # 80% of $180
      ComparisonOperator: GreaterThanThreshold
      AlarmActions:
        - !Ref AlertTopic
```

### Deployment Steps

**1. Prerequisites:**
- AWS account with Bedrock access enabled in ap-south-1
- AWS CLI configured with appropriate credentials
- Python 3.11 installed
- SAM CLI or Terraform installed

**2. Initial Setup:**
```bash
# Clone repository
git clone https://github.com/your-org/smart-farming-advisor-india.git
cd smart-farming-advisor-india

# Install dependencies
pip install -r requirements.txt

# Configure AWS credentials
aws configure --profile farming-advisor

# Request Bedrock model access (one-time)
# Go to AWS Console > Bedrock > Model access
# Request access to Claude 3 Haiku and Titan Embeddings
```

**3. Deploy Infrastructure:**
```bash
# Build SAM application
sam build

# Deploy to AWS
sam deploy --guided \
  --stack-name farming-advisor-prod \
  --region ap-south-1 \
  --capabilities CAPABILITY_IAM \
  --parameter-overrides \
    Environment=prod \
    BedrockRegion=ap-south-1 \
    MonthlyBudget=180

# Or using Terraform
terraform init
terraform plan -var="environment=prod"
terraform apply -var="environment=prod"
```

**4. Initial Data Ingestion:**
```bash
# Manually trigger first data ingestion
aws lambda invoke \
  --function-name farming-advisor-data-ingestion \
  --region ap-south-1 \
  --payload '{"initial_load": true}' \
  response.json

# Verify ChromaDB populated
aws s3 ls s3://farming-advisor-data-ap-south-1/chromadb/
```

**5. Verify Deployment:**
```bash
# Test API endpoint
curl -X POST https://your-api-id.execute-api.ap-south-1.amazonaws.com/prod/analyze \
  -H "Content-Type: application/json" \
  -d @test_input.json

# Check CloudWatch logs
aws logs tail /aws/lambda/farming-advisor-orchestrator --follow

# Verify DynamoDB tables
aws dynamodb describe-table --table-name analysis_cache --region ap-south-1
```

**6. Set Up Monitoring:**
```bash
# Create CloudWatch dashboard
aws cloudwatch put-dashboard \
  --dashboard-name FarmingAdvisor \
  --dashboard-body file://dashboard.json

# Subscribe to SNS alerts
aws sns subscribe \
  --topic-arn arn:aws:sns:ap-south-1:ACCOUNT_ID:farming-advisor-alerts \
  --protocol email \
  --notification-endpoint admin@example.com
```

### CI/CD Pipeline

**Tool**: GitHub Actions or AWS CodePipeline

**Pipeline Stages:**
1. **Build**: Install dependencies, run linters
2. **Test**: Run unit tests and property tests
3. **Deploy to Staging**: Deploy to staging environment
4. **Integration Tests**: Run integration tests with real Bedrock
5. **Deploy to Production**: Deploy to production with approval
6. **Smoke Tests**: Verify production deployment

**GitHub Actions Example:**
```yaml
name: Deploy Farming Advisor

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.11
      
      - name: Install dependencies
        run: pip install -r requirements.txt
      
      - name: Run tests
        run: pytest tests/ --cov=src/
      
      - name: Deploy to AWS
        run: |
          sam build
          sam deploy --no-confirm-changeset --no-fail-on-empty-changeset
        env:
          AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
          AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          AWS_REGION: ap-south-1
```

### Cost Monitoring and Optimization

**Daily Monitoring:**
- Check CloudWatch dashboard for cost metrics
- Review Bedrock token usage
- Monitor cache hit rate (target: > 60%)
- Check Lambda invocation count

**Weekly Review:**
- Analyze cost breakdown by service
- Identify optimization opportunities
- Review error rates and retry patterns
- Adjust cache TTL if needed

**Monthly Review:**
- Compare actual vs. budgeted costs
- Optimize Lambda memory allocation
- Review DynamoDB usage patterns
- Consider reserved capacity if usage is predictable

**Cost Optimization Checklist:**
- ✅ Enable DynamoDB caching (7-day TTL)
- ✅ Use Claude 3 Haiku (not Sonnet)
- ✅ Limit Lambda concurrency to 10
- ✅ Use S3 lifecycle policies (IA after 30 days)
- ✅ Batch Bedrock API calls where possible
- ✅ Optimize Lambda memory (right-size to 512-1024MB)
- ✅ Enable CloudWatch log retention (7 days)
- ✅ Use API Gateway caching (optional, adds cost)

## Notes

- **India-Specific**: This design uses real Indian data sources (IMD, Agmarknet, ICAR) for accurate, localized predictions
- **Cost-Optimized**: AWS serverless architecture with Claude 3 Haiku stays within $150-180/month budget
- **RAG-First**: All AI components use retrieval-augmented generation with ChromaDB for grounded predictions
- **Uncertainty-First**: All predictions include ranges and confidence scores
- **Farmer-Centric**: Simple English language, visual indicators, practical explanations for Indian farmers
- **Transparent**: Clear source citations (IMD, Agmarknet, ICAR), confidence scores, and honest limitations
- **Scalable**: Serverless architecture scales automatically with demand
- **Deployable**: Complete AWS infrastructure with SAM/Terraform templates
- **Monitorable**: CloudWatch alarms for errors, budget, and performance
- **Government Integration**: Mentions MSP, subsidies, Krishi Vigyan Kendra for farmer support
