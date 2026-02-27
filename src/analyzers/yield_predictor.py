"""
AI Yield Predictor using RAG and AWS Bedrock Claude 3 Haiku
"""
from src.models.data_models import (
    YieldPredictionResult, SoilAnalysisResult, WeatherPredictionResult,
    UncertaintyRange, QueryType
)
from src.aws.bedrock_client import BedrockClient
from src.knowledge_base.knowledge_base_manager import KnowledgeBaseManager
from src.utils.logging_utils import get_lambda_logger


class AIYieldPredictor:
    """Predicts crop yield using RAG and AWS Bedrock Claude 3 Haiku"""
    
    def __init__(self, bedrock_client: BedrockClient,
                 knowledge_base: KnowledgeBaseManager):
        """
        Initialize AI Yield Predictor
        
        Args:
            bedrock_client: Bedrock client for Claude invocation
            knowledge_base: Knowledge base manager for retrieval
        """
        self.bedrock_client = bedrock_client
        self.knowledge_base = knowledge_base
        self.logger = get_lambda_logger(__name__)
    
    def predict_yield(self, crop_type: str, land_area: float,
                     soil_analysis: SoilAnalysisResult,
                     weather_prediction: WeatherPredictionResult,
                     location: str) -> YieldPredictionResult:
        """
        Predict crop yield using RAG and AWS Bedrock Claude 3 Haiku
        
        Args:
            crop_type: Type of crop
            land_area: Land area in hectares
            soil_analysis: Results from soil analysis
            weather_prediction: Results from weather prediction
            location: Location string
            
        Returns:
            YieldPredictionResult with yield range, factor contributions, and explanation
        """
        try:
            self.logger.info(
                f"Predicting yield for {crop_type} in {location}, "
                f"area: {land_area} hectares"
            )
            
            # Step 1: Retrieve Ministry of Agriculture yield data
            query = self._build_retrieval_query(
                crop_type, location, soil_analysis, weather_prediction
            )
            retrieval_result = self.knowledge_base.retrieve_knowledge(
                query=query,
                query_type=QueryType.YIELD,
                location=location,
                crop_type=crop_type,
                top_k=5
            )
            
            # Step 2: Assemble context
            context = self.knowledge_base.assemble_context(retrieval_result)
            
            # Step 3: Build Claude prompt
            prompt = self._build_claude_prompt(
                crop_type, land_area, soil_analysis, weather_prediction,
                location, context
            )
            
            # Step 4: Invoke Claude 3 Haiku
            response = self.bedrock_client.invoke_claude(prompt)
            
            # Step 5: Parse response
            parsed_result = self.bedrock_client.parse_claude_json_response(response)
            
            # Step 6: Create YieldPredictionResult
            result = self._create_result(parsed_result, retrieval_result)
            
            self.logger.info(
                f"Yield prediction complete. Expected: {result.yield_range.expected} "
                f"{result.yield_range.unit}, Confidence: {result.confidence_score:.2f}"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in yield prediction: {str(e)}")
            raise
    
    def _build_retrieval_query(self, crop_type: str, location: str,
                               soil_analysis: SoilAnalysisResult,
                               weather_prediction: WeatherPredictionResult) -> str:
        """Build query for knowledge base retrieval"""
        return (
            f"Crop yield data for {crop_type} in {location}. "
            f"Soil conditions: {soil_analysis.risk_score.value} risk, "
            f"deficiencies: {', '.join(soil_analysis.nutrient_deficiencies[:3])}. "
            f"Weather conditions: {weather_prediction.risk_score.value} risk, "
            f"rainfall: {weather_prediction.rainfall_range.expected}mm. "
            f"Historical yield data, production statistics, yield factors."
        )
    
    def _build_claude_prompt(self, crop_type: str, land_area: float,
                            soil_analysis: SoilAnalysisResult,
                            weather_prediction: WeatherPredictionResult,
                            location: str, context: str) -> str:
        """Build prompt for Claude 3 Haiku"""
        
        prompt = f"""You are an agricultural AI assistant predicting crop yields for an Indian farmer.

RETRIEVED YIELD DATA FROM MINISTRY OF AGRICULTURE:
{context}

FARMER'S CONDITIONS:
- Location: {location}, India
- Crop: {crop_type}
- Land Area: {land_area} hectares

SOIL HEALTH ANALYSIS:
- Risk Score: {soil_analysis.risk_score.value}
- Nutrient Deficiencies: {', '.join(soil_analysis.nutrient_deficiencies) if soil_analysis.nutrient_deficiencies else 'None detected'}
- Degradation Risk: {soil_analysis.degradation_risk}
- Confidence: {soil_analysis.confidence_score:.2f}

WEATHER RISK ANALYSIS:
- Risk Score: {weather_prediction.risk_score.value}
- Expected Rainfall: {weather_prediction.rainfall_range.expected} mm (range: {weather_prediction.rainfall_range.minimum}-{weather_prediction.rainfall_range.maximum} mm)
- Drought Risk Periods: {len(weather_prediction.drought_risk_periods)} identified
- Monsoon Impact: {weather_prediction.monsoon_impact}
- Confidence: {weather_prediction.confidence_score:.2f}

INDIAN FARMING CONTEXT:
- Small farm sizes (average 1-2 hectares)
- Monsoon-dependent agriculture (60% of cultivated area is rainfed)
- Limited irrigation in many regions
- Traditional farming practices mixed with modern inputs
- Government MSP (Minimum Support Price) influences crop selection

TASK:
1. Compare farmer's conditions to retrieved Indian yield data
2. Predict yield range (conservative, expected, optimistic) in quintals/hectare
3. Explain how soil health, weather, and monsoon affect yield
4. Generate confidence score based on data similarity and condition severity
5. Explain prediction in simple English

IMPORTANT:
- Generate ranges, not single predictions
- Wider ranges when confidence is low or conditions are poor
- Explain which factors most influence yield
- Be honest about uncertainty
- Use Indian units (quintals/hectare, where 1 quintal = 100 kg)
- Consider that poor soil or weather can significantly reduce yields

OUTPUT FORMAT (JSON):
{{
  "yield_range": {{"conservative": X, "expected": Y, "optimistic": Z, "unit": "quintals/hectare"}},
  "factor_contributions": {{
    "soil_health": "detailed impact description",
    "weather_risk": "detailed impact description",
    "monsoon_timing": "detailed impact description",
    "irrigation_availability": "impact description"
  }},
  "confidence_score": 0.0-1.0,
  "explanation": "farmer-friendly explanation in simple English",
  "sources": ["Ministry of Agriculture citations"]
}}"""
        
        return prompt
    
    def _create_result(self, parsed_result: dict, retrieval_result) -> YieldPredictionResult:
        """Create YieldPredictionResult from parsed Claude response"""
        
        # Parse yield range
        yield_data = parsed_result.get("yield_range", {})
        yield_range = UncertaintyRange(
            minimum=float(yield_data.get("conservative", 0)),
            expected=float(yield_data.get("expected", 0)),
            maximum=float(yield_data.get("optimistic", 0)),
            unit=yield_data.get("unit", "quintals/hectare")
        )
        
        # Extract other fields
        factor_contributions = parsed_result.get("factor_contributions", {})
        confidence_score = float(parsed_result.get("confidence_score", 0.5))
        explanation = parsed_result.get("explanation", "")
        sources = parsed_result.get("sources", [])
        
        # Add retrieval sources
        all_sources = sources + retrieval_result.source_citations
        
        return YieldPredictionResult(
            yield_range=yield_range,
            factor_contributions=factor_contributions,
            confidence_score=confidence_score,
            explanation=explanation,
            sources=list(set(all_sources))
        )
