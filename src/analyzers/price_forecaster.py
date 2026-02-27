"""
AI Price Forecaster using RAG and AWS Bedrock Claude 3 Haiku
"""
from datetime import date
from src.models.data_models import (
    PriceForecastResult, YieldPredictionResult, RiskLevel,
    UncertaintyRange, QueryType
)
from src.aws.bedrock_client import BedrockClient
from src.knowledge_base.knowledge_base_manager import KnowledgeBaseManager
from src.utils.logging_utils import get_lambda_logger


class AIPriceForecaster:
    """Forecasts market prices using RAG and AWS Bedrock Claude 3 Haiku"""
    
    def __init__(self, bedrock_client: BedrockClient,
                 knowledge_base: KnowledgeBaseManager):
        """
        Initialize AI Price Forecaster
        
        Args:
            bedrock_client: Bedrock client for Claude invocation
            knowledge_base: Knowledge base manager for retrieval
        """
        self.bedrock_client = bedrock_client
        self.knowledge_base = knowledge_base
        self.logger = get_lambda_logger(__name__)
    
    def forecast_prices(self, crop_type: str, harvest_date: date,
                       location: str, yield_prediction: YieldPredictionResult,
                       land_area: float) -> PriceForecastResult:
        """
        Forecast market prices using RAG and AWS Bedrock Claude 3 Haiku
        
        Args:
            crop_type: Type of crop
            harvest_date: Expected harvest date
            location: Location string
            yield_prediction: Results from yield prediction
            land_area: Land area in hectares
            
        Returns:
            PriceForecastResult with price range, volatility, and income range
        """
        try:
            self.logger.info(
                f"Forecasting prices for {crop_type} in {location}, "
                f"harvest: {harvest_date}"
            )
            
            # Step 1: Retrieve Agmarknet price data
            query = self._build_retrieval_query(crop_type, location, harvest_date)
            retrieval_result = self.knowledge_base.retrieve_knowledge(
                query=query,
                query_type=QueryType.PRICE,
                location=location,
                crop_type=crop_type,
                top_k=5
            )
            
            # Step 2: Assemble context
            context = self.knowledge_base.assemble_context(retrieval_result)
            
            # Step 3: Build Claude prompt
            prompt = self._build_claude_prompt(
                crop_type, harvest_date, location, yield_prediction,
                land_area, context
            )
            
            # Step 4: Invoke Claude 3 Haiku
            response = self.bedrock_client.invoke_claude(prompt)
            
            # Step 5: Parse response
            parsed_result = self.bedrock_client.parse_claude_json_response(response)
            
            # Step 6: Create PriceForecastResult
            result = self._create_result(
                parsed_result, retrieval_result, yield_prediction, land_area
            )
            
            self.logger.info(
                f"Price forecast complete. Expected: ₹{result.price_range.expected} "
                f"per quintal, Volatility: {result.volatility_risk.value}"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in price forecasting: {str(e)}")
            raise
    
    def _build_retrieval_query(self, crop_type: str, location: str,
                               harvest_date: date) -> str:
        """Build query for knowledge base retrieval"""
        month = harvest_date.strftime("%B")
        
        return (
            f"Market price data for {crop_type} in {location} during {month}. "
            f"Historical mandi prices, seasonal price patterns, MSP (Minimum Support Price), "
            f"price volatility, market trends, Agmarknet data."
        )
    
    def _build_claude_prompt(self, crop_type: str, harvest_date: date,
                            location: str, yield_prediction: YieldPredictionResult,
                            land_area: float, context: str) -> str:
        """Build prompt for Claude 3 Haiku"""
        
        # Calculate total production
        conservative_production = yield_prediction.yield_range.minimum * land_area
        expected_production = yield_prediction.yield_range.expected * land_area
        optimistic_production = yield_prediction.yield_range.maximum * land_area
        
        prompt = f"""You are an agricultural AI assistant forecasting crop prices for an Indian farmer.

RETRIEVED PRICE DATA FROM AGMARKNET:
{context}

FARMER'S SITUATION:
- Crop: {crop_type}
- Harvest Date: {harvest_date.strftime("%B %Y")}
- Location: {location}, India
- Land Area: {land_area} hectares

EXPECTED PRODUCTION:
- Conservative: {conservative_production:.1f} quintals
- Expected: {expected_production:.1f} quintals
- Optimistic: {optimistic_production:.1f} quintals

INDIAN MARKET CONTEXT:
- MSP (Minimum Support Price): Government-set floor price for many crops
- Mandi System: Traditional agricultural markets (APMCs)
- eNAM: Electronic National Agriculture Market for better price discovery
- Seasonal Price Variations: Prices typically drop during harvest season, rise during off-season
- Storage Facilities: Limited cold storage affects perishable crop prices
- Transportation: Distance to major mandis affects local prices

TASK:
1. Analyze historical Agmarknet price data for this crop, location, and season
2. Forecast price range (minimum, expected, maximum) in ₹/quintal
3. Identify market volatility risk (LOW, MEDIUM, HIGH) based on historical price fluctuations
4. Calculate potential income range (yield × price) in ₹
5. Recommend nearby mandis with historically better prices
6. Explain seasonal price patterns in simple terms

IMPORTANT:
- Prices are estimates based on historical patterns, not guarantees
- Express uncertainty with ranges
- Consider MSP as price floor for applicable crops
- Explain seasonal patterns (harvest glut, off-season premium)
- Warn about high volatility if present
- Use Indian currency (₹) and units (quintals)

OUTPUT FORMAT (JSON):
{{
  "price_range": {{"min": X, "expected": Y, "max": Z, "unit": "₹/quintal"}},
  "volatility_risk": "LOW|MEDIUM|HIGH",
  "income_range": {{"min": A, "expected": B, "max": C, "unit": "₹"}},
  "mandi_recommendations": ["List of nearby mandis with better prices"],
  "msp_info": "MSP information if applicable",
  "confidence_score": 0.0-1.0,
  "explanation": "farmer-friendly explanation in simple English",
  "sources": ["Agmarknet citations"]
}}"""
        
        return prompt
    
    def _create_result(self, parsed_result: dict, retrieval_result,
                      yield_prediction: YieldPredictionResult,
                      land_area: float) -> PriceForecastResult:
        """Create PriceForecastResult from parsed Claude response"""
        
        # Parse price range
        price_data = parsed_result.get("price_range", {})
        price_range = UncertaintyRange(
            minimum=float(price_data.get("min", 0)),
            expected=float(price_data.get("expected", 0)),
            maximum=float(price_data.get("max", 0)),
            unit=price_data.get("unit", "₹/quintal")
        )
        
        # Parse volatility risk
        volatility_str = parsed_result.get("volatility_risk", "MEDIUM").upper()
        volatility_risk = RiskLevel[volatility_str]
        
        # Parse or calculate income range
        income_data = parsed_result.get("income_range", {})
        
        if income_data:
            # Use Claude's calculation
            income_range = UncertaintyRange(
                minimum=float(income_data.get("min", 0)),
                expected=float(income_data.get("expected", 0)),
                maximum=float(income_data.get("max", 0)),
                unit=income_data.get("unit", "₹")
            )
        else:
            # Calculate income range: yield × price
            income_range = self._calculate_income_range(
                yield_prediction, land_area, price_range
            )
        
        # Extract other fields
        mandi_recommendations = parsed_result.get("mandi_recommendations", [])
        confidence_score = float(parsed_result.get("confidence_score", 0.5))
        explanation = parsed_result.get("explanation", "")
        sources = parsed_result.get("sources", [])
        
        # Add MSP info to explanation if present
        msp_info = parsed_result.get("msp_info", "")
        if msp_info:
            explanation = f"{explanation}\n\nMSP Information: {msp_info}"
        
        # Add retrieval sources
        all_sources = sources + retrieval_result.source_citations
        
        return PriceForecastResult(
            price_range=price_range,
            volatility_risk=volatility_risk,
            income_range=income_range,
            mandi_recommendations=mandi_recommendations,
            confidence_score=confidence_score,
            explanation=explanation,
            sources=list(set(all_sources))
        )
    
    def _calculate_income_range(self, yield_prediction: YieldPredictionResult,
                                land_area: float,
                                price_range: UncertaintyRange) -> UncertaintyRange:
        """
        Calculate income range from yield and price ranges
        
        Args:
            yield_prediction: Yield prediction result
            land_area: Land area in hectares
            price_range: Price range in ₹/quintal
            
        Returns:
            Income range in ₹
        """
        # Calculate total production for each scenario
        conservative_yield = yield_prediction.yield_range.minimum * land_area
        expected_yield = yield_prediction.yield_range.expected * land_area
        optimistic_yield = yield_prediction.yield_range.maximum * land_area
        
        # Calculate income for each scenario
        # Minimum income: conservative yield × minimum price
        min_income = conservative_yield * price_range.minimum
        
        # Expected income: expected yield × expected price
        expected_income = expected_yield * price_range.expected
        
        # Maximum income: optimistic yield × maximum price
        max_income = optimistic_yield * price_range.maximum
        
        return UncertaintyRange(
            minimum=min_income,
            expected=expected_income,
            maximum=max_income,
            unit="₹"
        )
