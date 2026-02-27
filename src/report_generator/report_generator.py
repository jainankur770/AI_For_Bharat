"""
LLM Report Generator using AWS Bedrock Claude 3 Haiku
"""
from datetime import datetime
from typing import Dict, List
from src.models.data_models import (
    FarmerReport, SoilAnalysisResult, WeatherPredictionResult,
    YieldPredictionResult, PriceForecastResult, RiskLevel
)
from src.aws.bedrock_client import BedrockClient, BedrockConfig
from src.utils.logging_utils import get_lambda_logger


class LLMReportGenerator:
    """Generates farmer-friendly reports using LLM natural language generation"""
    
    def __init__(self, bedrock_client: BedrockClient):
        """
        Initialize LLM Report Generator
        
        Args:
            bedrock_client: Bedrock client for Claude invocation
        """
        self.bedrock_client = bedrock_client
        self.logger = get_lambda_logger(__name__)
        
        # Risk level to emoji mapping
        self.risk_emoji = {
            RiskLevel.LOW: "🟢",
            RiskLevel.MEDIUM: "🟡",
            RiskLevel.HIGH: "🔴"
        }
    
    def generate_report(self, soil_analysis: SoilAnalysisResult,
                       weather_prediction: WeatherPredictionResult,
                       yield_prediction: YieldPredictionResult,
                       price_forecast: PriceForecastResult,
                       farmer_name: str = "Farmer") -> FarmerReport:
        """
        Generate comprehensive farmer-friendly report
        
        Args:
            soil_analysis: Soil analysis results
            weather_prediction: Weather prediction results
            yield_prediction: Yield prediction results
            price_forecast: Price forecast results
            farmer_name: Optional farmer name for personalization
            
        Returns:
            FarmerReport with text, visual indicators, and recommendations
        """
        try:
            self.logger.info("Generating farmer-friendly report")
            
            # Step 1: Build Claude prompt for report generation
            prompt = self._build_claude_prompt(
                soil_analysis, weather_prediction, yield_prediction,
                price_forecast, farmer_name
            )
            
            # Step 2: Invoke Claude with higher temperature for natural language
            config = BedrockConfig(temperature=0.5)  # More creative for report writing
            temp_client = BedrockClient(config)
            response = temp_client.invoke_claude(prompt)
            
            # Step 3: Extract report text
            content = response.get('content', [])
            report_text = content[0].get('text', '') if content else ''
            
            # Step 4: Create visual indicators
            visual_indicators = self._create_visual_indicators(
                soil_analysis, weather_prediction, yield_prediction, price_forecast
            )
            
            # Step 5: Generate disclaimers
            disclaimers = self._generate_disclaimers()
            
            # Step 6: Generate recommendations
            recommendations = self._generate_recommendations(
                soil_analysis, weather_prediction, yield_prediction, price_forecast
            )
            
            # Step 7: Create FarmerReport
            report = FarmerReport(
                report_text=report_text,
                visual_indicators=visual_indicators,
                disclaimers=disclaimers,
                recommendations=recommendations,
                generation_timestamp=datetime.now(),
                soil_analysis=soil_analysis,
                weather_prediction=weather_prediction,
                yield_prediction=yield_prediction,
                price_forecast=price_forecast
            )
            
            self.logger.info("Report generation complete")
            
            return report
            
        except Exception as e:
            self.logger.error(f"Error generating report: {str(e)}")
            raise
    
    def _build_claude_prompt(self, soil_analysis: SoilAnalysisResult,
                            weather_prediction: WeatherPredictionResult,
                            yield_prediction: YieldPredictionResult,
                            price_forecast: PriceForecastResult,
                            farmer_name: str) -> str:
        """Build prompt for Claude to generate farmer-friendly report"""
        
        prompt = f"""You are an agricultural AI assistant creating a comprehensive report for an Indian farmer.

ANALYSIS RESULTS:

SOIL HEALTH:
- Risk Score: {soil_analysis.risk_score.value} {self.risk_emoji[soil_analysis.risk_score]}
- Nutrient Deficiencies: {', '.join(soil_analysis.nutrient_deficiencies) if soil_analysis.nutrient_deficiencies else 'None detected'}
- Degradation Risk: {soil_analysis.degradation_risk}
- Confidence: {soil_analysis.confidence_score:.0%}
- Explanation: {soil_analysis.explanation}

WEATHER OUTLOOK:
- Risk Score: {weather_prediction.risk_score.value} {self.risk_emoji[weather_prediction.risk_score]}
- Expected Rainfall: {weather_prediction.rainfall_range.expected} mm (range: {weather_prediction.rainfall_range.minimum}-{weather_prediction.rainfall_range.maximum} mm)
- Drought Risk Periods: {len(weather_prediction.drought_risk_periods)} identified
- Monsoon Impact: {weather_prediction.monsoon_impact}
- Confidence: {weather_prediction.confidence_score:.0%}
- Explanation: {weather_prediction.explanation}

YIELD EXPECTATIONS:
- Expected Yield: {yield_prediction.yield_range.expected} quintals/hectare
- Range: {yield_prediction.yield_range.minimum} to {yield_prediction.yield_range.maximum} quintals/hectare
- Confidence: {yield_prediction.confidence_score:.0%}
- Explanation: {yield_prediction.explanation}

MARKET PRICE FORECAST:
- Expected Price: ₹{price_forecast.price_range.expected} per quintal
- Range: ₹{price_forecast.price_range.minimum} to ₹{price_forecast.price_range.maximum} per quintal
- Volatility Risk: {price_forecast.volatility_risk.value} {self.risk_emoji[price_forecast.volatility_risk]}
- Expected Income: ₹{price_forecast.income_range.expected:,.0f}
- Income Range: ₹{price_forecast.income_range.minimum:,.0f} to ₹{price_forecast.income_range.maximum:,.0f}
- Confidence: {price_forecast.confidence_score:.0%}
- Explanation: {price_forecast.explanation}

TASK:
Create a comprehensive, farmer-friendly report that:
1. Summarizes key findings in simple language (8th grade reading level)
2. Explains what the numbers mean practically for the farmer
3. Uses visual indicators (🟢 Low Risk, 🟡 Medium Risk, 🔴 High Risk)
4. Uses uncertainty language ("may", "estimated", "could range from", "based on patterns")
5. Provides practical recommendations
6. Includes prominent disclaimers

REPORT STRUCTURE:

# Smart Farming Advisor Report
Namaste {farmer_name}! 🙏

## Summary
[Brief 2-3 sentence overview of overall situation]

## Soil Health Analysis
[Explain soil condition in simple terms, what it means for crops]

## Weather Outlook
[Explain weather risks, monsoon impact, what farmer should watch for]

## Expected Harvest
[Explain yield expectations, what affects the harvest]

## Market Prices & Income
[Explain price forecast, income potential, best time/place to sell]

## Key Recommendations
[3-5 practical action items the farmer can take]

## Important Notes
[Disclaimers about AI predictions, when to seek expert advice]

IMPORTANT GUIDELINES:
- Use simple Hindi-English words that farmers understand
- Avoid technical jargon (or explain it simply)
- Use analogies farmers can relate to
- Be honest about uncertainty - never guarantee outcomes
- Encourage farmers to trust their own experience
- Mention Krishi Vigyan Kendra (KVK) for additional support
- Use Indian context (monsoon, mandi, MSP, etc.)
- Keep tone warm, supportive, and respectful

FORBIDDEN WORDS/PHRASES:
- "guaranteed", "certain", "accurate", "will definitely"
- "100% sure", "perfect", "exact"

REQUIRED PHRASES:
- "may", "estimated", "based on historical patterns"
- "could range from", "approximately", "likely"
- "predictions are not guarantees"

Generate the complete report now:"""
        
        return prompt
    
    def _create_visual_indicators(self, soil_analysis: SoilAnalysisResult,
                                  weather_prediction: WeatherPredictionResult,
                                  yield_prediction: YieldPredictionResult,
                                  price_forecast: PriceForecastResult) -> Dict[str, str]:
        """Create visual risk indicators"""
        return {
            "soil": self.risk_emoji[soil_analysis.risk_score],
            "weather": self.risk_emoji[weather_prediction.risk_score],
            "price_volatility": self.risk_emoji[price_forecast.volatility_risk],
            "overall": self._calculate_overall_indicator(
                soil_analysis, weather_prediction, price_forecast
            )
        }
    
    def _calculate_overall_indicator(self, soil_analysis: SoilAnalysisResult,
                                     weather_prediction: WeatherPredictionResult,
                                     price_forecast: PriceForecastResult) -> str:
        """Calculate overall risk indicator"""
        risk_scores = [
            soil_analysis.risk_score,
            weather_prediction.risk_score,
            price_forecast.volatility_risk
        ]
        
        # If any HIGH risk, overall is HIGH
        if RiskLevel.HIGH in risk_scores:
            return self.risk_emoji[RiskLevel.HIGH]
        # If any MEDIUM risk, overall is MEDIUM
        elif RiskLevel.MEDIUM in risk_scores:
            return self.risk_emoji[RiskLevel.MEDIUM]
        # All LOW
        else:
            return self.risk_emoji[RiskLevel.LOW]
    
    def _generate_disclaimers(self) -> List[str]:
        """Generate standard disclaimers"""
        return [
            "⚠️ These predictions are estimates based on historical data and AI analysis, not guarantees.",
            "🌾 Actual results may vary based on farming practices, local conditions, and unforeseen events.",
            "👨‍🌾 Please use your own farming experience and judgment when making decisions.",
            "📞 For personalized advice, contact your nearest Krishi Vigyan Kendra (KVK) or agricultural extension officer.",
            "🔬 Soil test results from certified labs are more accurate than AI estimates.",
            "☁️ Weather predictions have inherent uncertainty - monitor local forecasts regularly.",
            "💰 Market prices fluctuate daily - check current mandi rates before selling.",
            "📚 This tool is meant to support, not replace, traditional agricultural knowledge."
        ]
    
    def _generate_recommendations(self, soil_analysis: SoilAnalysisResult,
                                  weather_prediction: WeatherPredictionResult,
                                  yield_prediction: YieldPredictionResult,
                                  price_forecast: PriceForecastResult) -> List[str]:
        """Generate practical recommendations based on analysis"""
        recommendations = []
        
        # Soil-based recommendations
        if soil_analysis.risk_score == RiskLevel.HIGH:
            recommendations.append(
                "🌱 Soil Health: Consider soil testing at a certified lab and apply recommended fertilizers"
            )
        if soil_analysis.nutrient_deficiencies:
            recommendations.append(
                f"💊 Nutrients: Address deficiencies in {', '.join(soil_analysis.nutrient_deficiencies[:2])}"
            )
        
        # Weather-based recommendations
        if weather_prediction.risk_score == RiskLevel.HIGH:
            recommendations.append(
                "☔ Weather: Plan for irrigation backup or drought-resistant varieties"
            )
        if len(weather_prediction.drought_risk_periods) > 0:
            recommendations.append(
                "💧 Water Management: Prepare for dry spells during critical growth stages"
            )
        
        # Yield-based recommendations
        if yield_prediction.confidence_score < 0.5:
            recommendations.append(
                "📊 Yield Uncertainty: Consult local agricultural experts for your specific conditions"
            )
        
        # Price-based recommendations
        if price_forecast.volatility_risk == RiskLevel.HIGH:
            recommendations.append(
                "💰 Price Risk: Consider staggered selling or storage to manage price volatility"
            )
        if price_forecast.mandi_recommendations:
            recommendations.append(
                f"🏪 Best Markets: Check prices at {', '.join(price_forecast.mandi_recommendations[:2])}"
            )
        
        # General recommendations
        recommendations.extend([
            "📱 Stay Updated: Monitor IMD weather forecasts and Agmarknet prices regularly",
            "🤝 Join Groups: Connect with farmer producer organizations (FPOs) for better market access",
            "📖 Learn More: Attend training programs at your local Krishi Vigyan Kendra"
        ])
        
        return recommendations[:8]  # Limit to 8 recommendations
