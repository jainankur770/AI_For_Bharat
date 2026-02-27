"""
AI Soil Analyzer using RAG and AWS Bedrock Claude 3 Haiku
"""
from typing import List
from src.models.data_models import (
    SoilData, CropRecord, SoilAnalysisResult, RiskLevel, QueryType
)
from src.aws.bedrock_client import BedrockClient
from src.knowledge_base.knowledge_base_manager import KnowledgeBaseManager
from src.utils.logging_utils import get_lambda_logger


class AISoilAnalyzer:
    """Analyzes soil health using RAG and AWS Bedrock Claude 3 Haiku"""
    
    def __init__(self, bedrock_client: BedrockClient, 
                 knowledge_base: KnowledgeBaseManager):
        """
        Initialize AI Soil Analyzer
        
        Args:
            bedrock_client: Bedrock client for Claude invocation
            knowledge_base: Knowledge base manager for retrieval
        """
        self.bedrock_client = bedrock_client
        self.knowledge_base = knowledge_base
        self.logger = get_lambda_logger(__name__)
    
    def analyze_soil(self, soil_data: SoilData, crop_history: List[CropRecord],
                    location: str, crop_type: str) -> SoilAnalysisResult:
        """
        Analyze soil health using RAG and AWS Bedrock Claude 3 Haiku
        
        Args:
            soil_data: Soil test data
            crop_history: Historical crop records
            location: Location string (e.g., "Maharashtra, Pune")
            crop_type: Crop to be planted
            
        Returns:
            SoilAnalysisResult with risk score, deficiencies, and explanation
        """
        try:
            self.logger.info(f"Analyzing soil for {location}, crop: {crop_type}")
            
            # Step 1: Retrieve relevant ICAR soil science knowledge
            query = self._build_retrieval_query(soil_data, crop_type)
            retrieval_result = self.knowledge_base.retrieve_knowledge(
                query=query,
                query_type=QueryType.SOIL,
                location=location,
                crop_type=crop_type,
                top_k=5
            )
            
            # Step 2: Assemble context from retrieved documents
            context = self.knowledge_base.assemble_context(retrieval_result)
            
            # Step 3: Build Claude prompt
            prompt = self._build_claude_prompt(
                soil_data, crop_history, location, crop_type, context
            )
            
            # Step 4: Invoke Claude 3 Haiku
            response = self.bedrock_client.invoke_claude(prompt)
            
            # Step 5: Parse response
            parsed_result = self.bedrock_client.parse_claude_json_response(response)
            
            # Step 6: Create SoilAnalysisResult
            result = self._create_result(parsed_result, retrieval_result)
            
            self.logger.info(
                f"Soil analysis complete. Risk: {result.risk_score.value}, "
                f"Confidence: {result.confidence_score:.2f}"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in soil analysis: {str(e)}")
            raise
    
    def _build_retrieval_query(self, soil_data: SoilData, crop_type: str) -> str:
        """Build query for knowledge base retrieval"""
        return (
            f"Soil health analysis for {crop_type}. "
            f"pH: {soil_data.ph_level}, "
            f"Organic matter: {soil_data.organic_matter_percentage}%, "
            f"NPK: N={soil_data.nitrogen_ppm}, P={soil_data.phosphorus_ppm}, "
            f"K={soil_data.potassium_ppm} ppm. "
            f"Nutrient requirements, deficiency symptoms, soil degradation patterns."
        )
    
    def _build_claude_prompt(self, soil_data: SoilData, crop_history: List[CropRecord],
                            location: str, crop_type: str, context: str) -> str:
        """Build prompt for Claude 3 Haiku"""
        
        # Format crop history
        crop_history_str = "\n".join([
            f"  - {record.crop_name} ({record.season} {record.year})"
            for record in crop_history
        ]) if crop_history else "  No previous crop history available"
        
        prompt = f"""You are an agricultural AI assistant analyzing soil health for an Indian farmer.

RETRIEVED KNOWLEDGE FROM ICAR:
{context}

FARMER'S SOIL DATA:
- Location: {location}, India
- Planned Crop: {crop_type}
- pH: {soil_data.ph_level}
- Organic Matter: {soil_data.organic_matter_percentage}%
- NPK Levels: N={soil_data.nitrogen_ppm} ppm, P={soil_data.phosphorus_ppm} ppm, K={soil_data.potassium_ppm} ppm
- Crop History:
{crop_history_str}

INDIAN CONTEXT:
- Monsoon patterns affect soil leaching and nutrient availability
- Tropical/subtropical climate considerations
- Common Indian crops: rice, wheat, cotton, sugarcane, pulses
- Small farm sizes (average 1-2 hectares)

TASK:
1. Analyze soil data against ICAR best practices for Indian conditions
2. Identify nutrient deficiencies specific to {crop_type}
3. Predict soil degradation risk based on crop history and monsoon impact
4. Generate risk score (LOW, MEDIUM, HIGH)
5. Explain in simple English (suitable for farmers with basic literacy)

IMPORTANT:
- Express uncertainty honestly (use "may", "likely", "estimated")
- Use ranges, not single predictions
- Explain in terms Indian farmers understand
- Cite ICAR/NBSS&LUP sources used
- Consider monsoon impact on nutrient leaching

OUTPUT FORMAT (JSON):
{{
  "risk_score": "LOW|MEDIUM|HIGH",
  "nutrient_deficiencies": ["list of deficiencies with crop-specific impact"],
  "degradation_risk": "description of soil degradation risk",
  "confidence_score": 0.0-1.0,
  "explanation": "farmer-friendly explanation in simple English",
  "sources": ["ICAR source citations"]
}}"""
        
        return prompt
    
    def _create_result(self, parsed_result: dict, retrieval_result) -> SoilAnalysisResult:
        """Create SoilAnalysisResult from parsed Claude response"""
        
        # Parse risk score
        risk_score_str = parsed_result.get("risk_score", "MEDIUM").upper()
        risk_score = RiskLevel[risk_score_str]
        
        # Extract other fields
        nutrient_deficiencies = parsed_result.get("nutrient_deficiencies", [])
        degradation_risk = parsed_result.get("degradation_risk", "Unknown")
        confidence_score = float(parsed_result.get("confidence_score", 0.5))
        explanation = parsed_result.get("explanation", "")
        sources = parsed_result.get("sources", [])
        
        # Add retrieval sources
        all_sources = sources + retrieval_result.source_citations
        
        return SoilAnalysisResult(
            risk_score=risk_score,
            nutrient_deficiencies=nutrient_deficiencies,
            degradation_risk=degradation_risk,
            confidence_score=confidence_score,
            explanation=explanation,
            sources=list(set(all_sources))  # Remove duplicates
        )
