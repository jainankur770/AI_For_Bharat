"""Data models for Smart Farming Advisor"""
from src.models.data_models import (
    RiskLevel,
    QueryType,
    SoilData,
    CropRecord,
    IndianLocation,
    FarmerInput,
    UncertaintyRange,
    RetrievalResult,
    SoilAnalysisResult,
    WeatherPredictionResult,
    YieldPredictionResult,
    PriceForecastResult,
    FarmerReport,
    DynamoDBCacheKey,
    S3DataPath,
    BedrockConfig
)

__all__ = [
    "RiskLevel",
    "QueryType",
    "SoilData",
    "CropRecord",
    "IndianLocation",
    "FarmerInput",
    "UncertaintyRange",
    "RetrievalResult",
    "SoilAnalysisResult",
    "WeatherPredictionResult",
    "YieldPredictionResult",
    "PriceForecastResult",
    "FarmerReport",
    "DynamoDBCacheKey",
    "S3DataPath",
    "BedrockConfig"
]
