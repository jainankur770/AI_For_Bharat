"""
AI Weather Predictor using RAG and AWS Bedrock Claude 3 Haiku
"""
from datetime import date
from src.models.data_models import (
    WeatherPredictionResult, RiskLevel, UncertaintyRange, QueryType
)
from src.aws.bedrock_client import BedrockClient
from src.knowledge_base.knowledge_base_manager import KnowledgeBaseManager
from src.utils.logging_utils import get_lambda_logger


class AIWeatherPredictor:
    """Predicts weather risks using RAG and AWS Bedrock Claude 3 Haiku"""
    
    def __init__(self, bedrock_client: BedrockClient,
                 knowledge_base: KnowledgeBaseManager):
        """
        Initialize AI Weather Predictor
        
        Args:
            bedrock_client: Bedrock client for Claude invocation
            knowledge_base: Knowledge base manager for retrieval
        """
        self.bedrock_client = bedrock_client
        self.knowledge_base = knowledge_base
        self.logger = get_lambda_logger(__name__)
    
    def predict_weather_risks(self, location: str, planting_date: date,
                             crop_type: str, season_length: int) -> WeatherPredictionResult:
        """
        Predict weather risks using RAG and AWS Bedrock Claude 3 Haiku
        
        Args:
            location: Location string (e.g., "Maharashtra, Pune")
            planting_date: Date when crop will be planted
            crop_type: Type of crop
            season_length: Growing season length in days
            
        Returns:
            WeatherPredictionResult with risk score, rainfall range, and drought periods
        """
        try:
            self.logger.info(
                f"Predicting weather risks for {location}, crop: {crop_type}, "
                f"planting: {planting_date}"
            )
            
            # Step 1: Retrieve IMD historical climate data
            query = self._build_retrieval_query(location, planting_date, crop_type)
            retrieval_result = self.knowledge_base.retrieve_knowledge(
                query=query,
                query_type=QueryType.WEATHER,
                location=location,
                crop_type=crop_type,
                top_k=5
            )
            
            # Step 2: Assemble context
            context = self.knowledge_base.assemble_context(retrieval_result)
            
            # Step 3: Build Claude prompt
            prompt = self._build_claude_prompt(
                location, planting_date, crop_type, season_length, context
            )
            
            # Step 4: Invoke Claude 3 Haiku
            response = self.bedrock_client.invoke_claude(prompt)
            
            # Step 5: Parse response
            parsed_result = self.bedrock_client.parse_claude_json_response(response)
            
            # Step 6: Create WeatherPredictionResult
            result = self._create_result(parsed_result, retrieval_result)
            
            self.logger.info(
                f"Weather prediction complete. Risk: {result.risk_score.value}, "
                f"Confidence: {result.confidence_score:.2f}"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in weather prediction: {str(e)}")
            raise
    
    def _build_retrieval_query(self, location: str, planting_date: date,
                               crop_type: str) -> str:
        """Build query for knowledge base retrieval"""
        month = planting_date.strftime("%B")
        season = self._get_indian_season(planting_date)
        
        return (
            f"Historical weather patterns for {location} during {month} ({season}). "
            f"Rainfall data, drought patterns, monsoon timing for {crop_type}. "
            f"IMD climate data, seasonal variations, crop water requirements."
        )
    
    def _get_indian_season(self, planting_date: date) -> str:
        """Determine Indian agricultural season from planting date"""
        month = planting_date.month
        
        # Kharif: June-October (monsoon season)
        if 6 <= month <= 10:
            return "Kharif"
        # Rabi: November-March (winter season)
        elif month >= 11 or month <= 3:
            return "Rabi"
        # Zaid: April-May (summer season)
        else:
            return "Zaid"
    
    def _build_claude_prompt(self, location: str, planting_date: date,
                            crop_type: str, season_length: int, context: str) -> str:
        """Build prompt for Claude 3 Haiku"""
        
        season = self._get_indian_season(planting_date)
        harvest_date = date.fromordinal(planting_date.toordinal() + season_length)
        
        prompt = f"""You are an agricultural AI assistant predicting weather risks for an Indian farmer.

RETRIEVED IMD CLIMATE DATA:
{context}

FARMER'S SITUATION:
- Location: {location}, India
- Planting Date: {planting_date.strftime("%B %d, %Y")}
- Harvest Date: {harvest_date.strftime("%B %d, %Y")} (approximately)
- Crop: {crop_type}
- Growing Season: {season_length} days
- Agricultural Season: {season}

INDIAN MONSOON CONTEXT:
- Southwest Monsoon: June-September (critical for Kharif crops like rice, cotton, sugarcane)
- Northeast Monsoon: October-December (critical for Rabi crops in southern states)
- Rabi Season: November-March (wheat, mustard, chickpea - depends on winter rainfall)
- Zaid Season: April-May (summer crops - requires irrigation)
- Pre-monsoon: March-May (hot and dry)
- Post-monsoon: October-December (transition period)

TASK:
1. Analyze IMD historical weather patterns for this location and season
2. Predict rainfall range (minimum, expected, maximum) in mm for the growing season
3. Identify drought risk periods during critical crop growth stages (germination, flowering, maturation)
4. Assess monsoon impact (onset timing, intensity, withdrawal) if applicable
5. Generate overall climate risk score (LOW, MEDIUM, HIGH)
6. Explain risks in simple English

IMPORTANT:
- Base predictions on IMD historical patterns, not guarantees
- Express uncertainty with ranges
- Flag specific high-risk weeks during critical growth stages
- Consider monsoon variability and El Niño/La Niña effects if mentioned in data
- Explain what farmers can do to mitigate risks

OUTPUT FORMAT (JSON):
{{
  "risk_score": "LOW|MEDIUM|HIGH",
  "rainfall_range": {{"min": X, "expected": Y, "max": Z, "unit": "mm"}},
  "drought_risk_periods": [{{"week": N, "risk": "LOW|MEDIUM|HIGH", "growth_stage": "stage name"}}],
  "monsoon_impact": "description of monsoon patterns and their impact on this crop",
  "confidence_score": 0.0-1.0,
  "explanation": "farmer-friendly explanation in simple English",
  "sources": ["IMD data citations"]
}}"""
        
        return prompt
    
    def _create_result(self, parsed_result: dict, retrieval_result) -> WeatherPredictionResult:
        """Create WeatherPredictionResult from parsed Claude response"""
        
        # Parse risk score
        risk_score_str = parsed_result.get("risk_score", "MEDIUM").upper()
        risk_score = RiskLevel[risk_score_str]
        
        # Parse rainfall range
        rainfall_data = parsed_result.get("rainfall_range", {})
        rainfall_range = UncertaintyRange(
            minimum=float(rainfall_data.get("min", 0)),
            expected=float(rainfall_data.get("expected", 0)),
            maximum=float(rainfall_data.get("max", 0)),
            unit=rainfall_data.get("unit", "mm")
        )
        
        # Parse drought risk periods
        drought_periods = parsed_result.get("drought_risk_periods", [])
        
        # Extract other fields
        monsoon_impact = parsed_result.get("monsoon_impact", "")
        confidence_score = float(parsed_result.get("confidence_score", 0.5))
        explanation = parsed_result.get("explanation", "")
        sources = parsed_result.get("sources", [])
        
        # Add retrieval sources
        all_sources = sources + retrieval_result.source_citations
        
        return WeatherPredictionResult(
            risk_score=risk_score,
            rainfall_range=rainfall_range,
            drought_risk_periods=drought_periods,
            monsoon_impact=monsoon_impact,
            confidence_score=confidence_score,
            explanation=explanation,
            sources=list(set(all_sources))
        )
