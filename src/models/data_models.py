"""
Core data models for Smart Farming Advisor (India Deployment)
"""
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import List, Optional, Dict


# Enums
class RiskLevel(Enum):
    """Risk level indicator for various agricultural risks"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class QueryType(Enum):
    """Type of knowledge base query"""
    SOIL = "SOIL"
    WEATHER = "WEATHER"
    YIELD = "YIELD"
    PRICE = "PRICE"


# Input Models
@dataclass
class SoilData:
    """Soil test data from farmer"""
    ph_level: float  # 0-14
    organic_matter_percentage: float  # 0-100
    nitrogen_ppm: float  # Parts per million
    phosphorus_ppm: float  # Parts per million
    potassium_ppm: float  # Parts per million
    
    def __post_init__(self):
        """Validate soil data ranges"""
        if not 0 <= self.ph_level <= 14:
            raise ValueError(f"pH level must be between 0 and 14, got {self.ph_level}")
        if not 0 <= self.organic_matter_percentage <= 100:
            raise ValueError(f"Organic matter must be between 0 and 100%, got {self.organic_matter_percentage}")
        if self.nitrogen_ppm < 0 or self.phosphorus_ppm < 0 or self.potassium_ppm < 0:
            raise ValueError("NPK values must be non-negative")


@dataclass
class CropRecord:
    """Historical crop record"""
    crop_name: str
    year: int
    season: str  # "Kharif", "Rabi", "Zaid"
    
    def __post_init__(self):
        """Validate crop record"""
        current_year = datetime.now().year
        if not 1900 <= self.year <= current_year:
            raise ValueError(f"Year must be between 1900 and {current_year}, got {self.year}")
        valid_seasons = ["Kharif", "Rabi", "Zaid", "Summer", "Winter"]
        if self.season not in valid_seasons:
            raise ValueError(f"Season must be one of {valid_seasons}, got {self.season}")


@dataclass
class IndianLocation:
    """Indian location with state and district"""
    state: str
    district: str
    village: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    
    def to_string(self) -> str:
        """Convert to string representation"""
        if self.village:
            return f"{self.village}, {self.district}, {self.state}"
        return f"{self.district}, {self.state}"


@dataclass
class FarmerInput:
    """Complete farmer input for analysis"""
    soil_data: SoilData
    crop_history: List[CropRecord]
    location: IndianLocation
    crop_type: str
    planting_date: date
    land_area: float
    land_area_unit: str  # "acres" or "hectares"
    
    def __post_init__(self):
        """Validate farmer input"""
        if self.land_area <= 0:
            raise ValueError(f"Land area must be positive, got {self.land_area}")
        if self.land_area_unit not in ["acres", "hectares"]:
            raise ValueError(f"Land area unit must be 'acres' or 'hectares', got {self.land_area_unit}")


# Output Models
@dataclass
class UncertaintyRange:
    """Represents a range of values with min, expected, and max"""
    minimum: float
    expected: float
    maximum: float
    unit: str
    
    def __post_init__(self):
        """Validate uncertainty range"""
        if not (self.minimum <= self.expected <= self.maximum):
            raise ValueError(
                f"Range must satisfy: minimum <= expected <= maximum. "
                f"Got min={self.minimum}, expected={self.expected}, max={self.maximum}"
            )
        # Check for non-negative values where semantically appropriate
        # (prices, yields, rainfall should be non-negative)
        if self.unit in ["mm", "quintals/hectare", "₹/quintal", "₹"]:
            if self.minimum < 0:
                raise ValueError(f"Minimum value must be non-negative for unit {self.unit}")


@dataclass
class RetrievalResult:
    """Result from knowledge base retrieval"""
    documents: List[str]
    relevance_scores: List[float]
    source_citations: List[str]
    
    def __post_init__(self):
        """Validate retrieval result"""
        if len(self.documents) != len(self.relevance_scores):
            raise ValueError("Documents and relevance scores must have same length")
        if len(self.documents) != len(self.source_citations):
            raise ValueError("Documents and source citations must have same length")


@dataclass
class SoilAnalysisResult:
    """Result from AI soil analysis"""
    risk_score: RiskLevel
    nutrient_deficiencies: List[str]
    degradation_risk: str
    confidence_score: float  # 0-1
    explanation: str
    sources: List[str]
    
    def __post_init__(self):
        """Validate soil analysis result"""
        if not 0 <= self.confidence_score <= 1:
            raise ValueError(f"Confidence score must be between 0 and 1, got {self.confidence_score}")
        if not self.explanation:
            raise ValueError("Explanation cannot be empty")


@dataclass
class WeatherPredictionResult:
    """Result from AI weather prediction"""
    risk_score: RiskLevel
    rainfall_range: UncertaintyRange  # in mm
    drought_risk_periods: List[Dict]  # [{"week": int, "risk": RiskLevel}]
    monsoon_impact: str
    confidence_score: float  # 0-1
    explanation: str
    sources: List[str]
    
    def __post_init__(self):
        """Validate weather prediction result"""
        if not 0 <= self.confidence_score <= 1:
            raise ValueError(f"Confidence score must be between 0 and 1, got {self.confidence_score}")
        if not self.explanation:
            raise ValueError("Explanation cannot be empty")


@dataclass
class YieldPredictionResult:
    """Result from AI yield prediction"""
    yield_range: UncertaintyRange  # in quintals/hectare
    factor_contributions: Dict[str, str]  # {"soil_health": str, "weather_risk": str, ...}
    confidence_score: float  # 0-1
    explanation: str
    sources: List[str]
    
    def __post_init__(self):
        """Validate yield prediction result"""
        if not 0 <= self.confidence_score <= 1:
            raise ValueError(f"Confidence score must be between 0 and 1, got {self.confidence_score}")
        if not self.explanation:
            raise ValueError("Explanation cannot be empty")


@dataclass
class PriceForecastResult:
    """Result from AI price forecasting"""
    price_range: UncertaintyRange  # per unit (₹/quintal)
    volatility_risk: RiskLevel
    income_range: UncertaintyRange  # total potential income in ₹
    mandi_recommendations: List[str]  # Recommended mandis for best prices
    confidence_score: float  # 0-1
    explanation: str
    sources: List[str]
    
    def __post_init__(self):
        """Validate price forecast result"""
        if not 0 <= self.confidence_score <= 1:
            raise ValueError(f"Confidence score must be between 0 and 1, got {self.confidence_score}")
        if not self.explanation:
            raise ValueError("Explanation cannot be empty")


@dataclass
class FarmerReport:
    """Complete farmer-friendly report"""
    report_text: str
    visual_indicators: Dict[str, str]  # {"soil": "🟢", "weather": "🟡", ...}
    disclaimers: List[str]
    recommendations: List[str]
    generation_timestamp: datetime
    soil_analysis: SoilAnalysisResult
    weather_prediction: WeatherPredictionResult
    yield_prediction: YieldPredictionResult
    price_forecast: PriceForecastResult
    
    def __post_init__(self):
        """Validate farmer report"""
        if not self.report_text:
            raise ValueError("Report text cannot be empty")
        if not self.disclaimers:
            raise ValueError("Report must include disclaimers")


# AWS-Specific Models
@dataclass
class DynamoDBCacheKey:
    """Cache key for DynamoDB"""
    input_hash: str
    timestamp: datetime
    ttl: int  # Time to live in seconds (7 days = 604800)


@dataclass
class S3DataPath:
    """S3 path for data storage"""
    bucket: str
    key: str
    
    def to_uri(self) -> str:
        """Convert to S3 URI"""
        return f"s3://{self.bucket}/{self.key}"


@dataclass
class BedrockConfig:
    """AWS Bedrock configuration"""
    region: str = "ap-south-1"
    claude_model_id: str = "anthropic.claude-3-haiku-20240307-v1:0"
    titan_embeddings_model_id: str = "amazon.titan-embed-text-v1"
    max_tokens: int = 2000
    temperature: float = 0.3
    
    def __post_init__(self):
        """Validate Bedrock config"""
        if not 0 <= self.temperature <= 1:
            raise ValueError(f"Temperature must be between 0 and 1, got {self.temperature}")
        if self.max_tokens <= 0:
            raise ValueError(f"Max tokens must be positive, got {self.max_tokens}")
