"""
Orchestrator Lambda - Main handler for Smart Farming Advisor API
"""
import json
import os
from datetime import datetime, date
from typing import Dict, Any, Optional
import boto3

from src.models.data_models import (
    FarmerInput, SoilData, CropRecord, IndianLocation, BedrockConfig
)
from src.utils.validation import validate_farmer_input, generate_cache_key
from src.utils.error_handling import (
    create_validation_error, create_system_error, ErrorResponse
)
from src.utils.logging_utils import get_lambda_logger, log_lambda_metrics
from src.aws.bedrock_client import BedrockClient
from src.knowledge_base.chromadb_manager import ChromaDBManager
from src.knowledge_base.knowledge_base_manager import KnowledgeBaseManager
from src.analyzers.soil_analyzer import AISoilAnalyzer
from src.analyzers.weather_predictor import AIWeatherPredictor
from src.analyzers.yield_predictor import AIYieldPredictor
from src.analyzers.price_forecaster import AIPriceForecaster
from src.report_generator.report_generator import LLMReportGenerator


# Environment variables
S3_BUCKET = os.environ.get('S3_BUCKET', 'farming-advisor-data')
DYNAMODB_TABLE = os.environ.get('DYNAMODB_TABLE', 'farming-advisor-cache')
CACHE_TTL_DAYS = int(os.environ.get('CACHE_TTL_DAYS', '7'))

# Initialize AWS clients
dynamodb = boto3.resource('dynamodb')
cache_table = dynamodb.Table(DYNAMODB_TABLE)

# Initialize logger
logger = get_lambda_logger(__name__)

# Global variables for Lambda warm starts
bedrock_client = None
chromadb_manager = None
knowledge_base = None
analyzers = None


def initialize_components():
    """Initialize components on Lambda cold start"""
    global bedrock_client, chromadb_manager, knowledge_base, analyzers
    
    logger.info("Initializing components (cold start)")
    
    # Initialize Bedrock client
    bedrock_config = BedrockConfig()
    bedrock_client = BedrockClient(bedrock_config)
    
    # Initialize ChromaDB manager
    chromadb_manager = ChromaDBManager(s3_bucket=S3_BUCKET)
    chromadb_manager.load_from_s3()
    
    # Initialize Knowledge Base manager
    knowledge_base = KnowledgeBaseManager(
        s3_bucket=S3_BUCKET,
        bedrock_client=bedrock_client,
        chromadb_manager=chromadb_manager
    )
    
    # Initialize analyzers
    analyzers = {
        'soil': AISoilAnalyzer(bedrock_client, knowledge_base),
        'weather': AIWeatherPredictor(bedrock_client, knowledge_base),
        'yield': AIYieldPredictor(bedrock_client, knowledge_base),
        'price': AIPriceForecaster(bedrock_client, knowledge_base),
        'report': LLMReportGenerator(bedrock_client)
    }
    
    logger.info("Components initialized successfully")


def check_cache(cache_key: str) -> Optional[Dict[str, Any]]:
    """
    Check DynamoDB cache for existing analysis
    
    Args:
        cache_key: Cache key (hash of farmer input)
        
    Returns:
        Cached result or None
    """
    try:
        response = cache_table.get_item(Key={'cache_key': cache_key})
        
        if 'Item' in response:
            item = response['Item']
            
            # Check if cache is still valid (TTL not expired)
            cached_time = datetime.fromisoformat(item['timestamp'])
            age_days = (datetime.now() - cached_time).days
            
            if age_days < CACHE_TTL_DAYS:
                logger.info(f"Cache hit! Age: {age_days} days")
                return item['result']
            else:
                logger.info(f"Cache expired (age: {age_days} days)")
                return None
        
        logger.info("Cache miss")
        return None
        
    except Exception as e:
        logger.warning(f"Error checking cache: {str(e)}")
        return None


def save_to_cache(cache_key: str, result: Dict[str, Any]):
    """
    Save analysis result to DynamoDB cache
    
    Args:
        cache_key: Cache key (hash of farmer input)
        result: Analysis result to cache
    """
    try:
        # Calculate TTL (7 days from now)
        ttl = int((datetime.now().timestamp()) + (CACHE_TTL_DAYS * 24 * 60 * 60))
        
        cache_table.put_item(
            Item={
                'cache_key': cache_key,
                'timestamp': datetime.now().isoformat(),
                'ttl': ttl,
                'result': result
            }
        )
        
        logger.info("Result saved to cache")
        
    except Exception as e:
        logger.warning(f"Error saving to cache: {str(e)}")


def parse_farmer_input(event_body: Dict[str, Any]) -> FarmerInput:
    """
    Parse and validate farmer input from API request
    
    Args:
        event_body: Request body from API Gateway
        
    Returns:
        FarmerInput object
    """
    # Parse soil data
    soil_data_dict = event_body['soil_data']
    soil_data = SoilData(
        ph_level=float(soil_data_dict['ph_level']),
        organic_matter_percentage=float(soil_data_dict['organic_matter_percentage']),
        nitrogen_ppm=float(soil_data_dict['nitrogen_ppm']),
        phosphorus_ppm=float(soil_data_dict['phosphorus_ppm']),
        potassium_ppm=float(soil_data_dict['potassium_ppm'])
    )
    
    # Parse location
    location_dict = event_body['location']
    location = IndianLocation(
        state=location_dict['state'],
        district=location_dict['district'],
        village=location_dict.get('village'),
        latitude=location_dict.get('latitude'),
        longitude=location_dict.get('longitude')
    )
    
    # Parse crop history (optional)
    crop_history = []
    if 'crop_history' in event_body:
        for record in event_body['crop_history']:
            crop_history.append(CropRecord(
                crop_name=record['crop_name'],
                year=int(record['year']),
                season=record['season']
            ))
    
    # Parse planting date
    planting_date = date.fromisoformat(event_body['planting_date'])
    
    # Create FarmerInput
    farmer_input = FarmerInput(
        soil_data=soil_data,
        crop_history=crop_history,
        location=location,
        crop_type=event_body['crop_type'],
        planting_date=planting_date,
        land_area=float(event_body['land_area']),
        land_area_unit=event_body['land_area_unit']
    )
    
    return farmer_input


def perform_analysis(farmer_input: FarmerInput) -> Dict[str, Any]:
    """
    Perform complete analysis using all AI components
    
    Args:
        farmer_input: Validated farmer input
        
    Returns:
        Complete analysis results
    """
    location_str = farmer_input.location.to_string()
    
    # Step 1: Soil Analysis
    logger.info("Step 1: Analyzing soil health")
    soil_analysis = analyzers['soil'].analyze_soil(
        soil_data=farmer_input.soil_data,
        crop_history=farmer_input.crop_history,
        location=location_str,
        crop_type=farmer_input.crop_type
    )
    
    # Step 2: Weather Prediction
    logger.info("Step 2: Predicting weather risks")
    # Estimate growing season length (crop-specific, default 120 days)
    season_length = get_season_length(farmer_input.crop_type)
    weather_prediction = analyzers['weather'].predict_weather_risks(
        location=location_str,
        planting_date=farmer_input.planting_date,
        crop_type=farmer_input.crop_type,
        season_length=season_length
    )
    
    # Step 3: Yield Prediction
    logger.info("Step 3: Predicting crop yield")
    # Convert land area to hectares if needed
    land_area_hectares = farmer_input.land_area
    if farmer_input.land_area_unit == 'acres':
        land_area_hectares = farmer_input.land_area * 0.404686  # 1 acre = 0.404686 hectares
    
    yield_prediction = analyzers['yield'].predict_yield(
        crop_type=farmer_input.crop_type,
        land_area=land_area_hectares,
        soil_analysis=soil_analysis,
        weather_prediction=weather_prediction,
        location=location_str
    )
    
    # Step 4: Price Forecasting
    logger.info("Step 4: Forecasting market prices")
    harvest_date = date.fromordinal(
        farmer_input.planting_date.toordinal() + season_length
    )
    price_forecast = analyzers['price'].forecast_prices(
        crop_type=farmer_input.crop_type,
        harvest_date=harvest_date,
        location=location_str,
        yield_prediction=yield_prediction,
        land_area=land_area_hectares
    )
    
    # Step 5: Generate Report
    logger.info("Step 5: Generating farmer-friendly report")
    report = analyzers['report'].generate_report(
        soil_analysis=soil_analysis,
        weather_prediction=weather_prediction,
        yield_prediction=yield_prediction,
        price_forecast=price_forecast
    )
    
    # Convert to dictionary for JSON serialization
    result = {
        'report_text': report.report_text,
        'visual_indicators': report.visual_indicators,
        'disclaimers': report.disclaimers,
        'recommendations': report.recommendations,
        'generation_timestamp': report.generation_timestamp.isoformat(),
        'soil_analysis': {
            'risk_score': soil_analysis.risk_score.value,
            'nutrient_deficiencies': soil_analysis.nutrient_deficiencies,
            'degradation_risk': soil_analysis.degradation_risk,
            'confidence_score': soil_analysis.confidence_score,
            'explanation': soil_analysis.explanation,
            'sources': soil_analysis.sources
        },
        'weather_prediction': {
            'risk_score': weather_prediction.risk_score.value,
            'rainfall_range': {
                'minimum': weather_prediction.rainfall_range.minimum,
                'expected': weather_prediction.rainfall_range.expected,
                'maximum': weather_prediction.rainfall_range.maximum,
                'unit': weather_prediction.rainfall_range.unit
            },
            'drought_risk_periods': weather_prediction.drought_risk_periods,
            'monsoon_impact': weather_prediction.monsoon_impact,
            'confidence_score': weather_prediction.confidence_score,
            'explanation': weather_prediction.explanation,
            'sources': weather_prediction.sources
        },
        'yield_prediction': {
            'yield_range': {
                'minimum': yield_prediction.yield_range.minimum,
                'expected': yield_prediction.yield_range.expected,
                'maximum': yield_prediction.yield_range.maximum,
                'unit': yield_prediction.yield_range.unit
            },
            'factor_contributions': yield_prediction.factor_contributions,
            'confidence_score': yield_prediction.confidence_score,
            'explanation': yield_prediction.explanation,
            'sources': yield_prediction.sources
        },
        'price_forecast': {
            'price_range': {
                'minimum': price_forecast.price_range.minimum,
                'expected': price_forecast.price_range.expected,
                'maximum': price_forecast.price_range.maximum,
                'unit': price_forecast.price_range.unit
            },
            'volatility_risk': price_forecast.volatility_risk.value,
            'income_range': {
                'minimum': price_forecast.income_range.minimum,
                'expected': price_forecast.income_range.expected,
                'maximum': price_forecast.income_range.maximum,
                'unit': price_forecast.income_range.unit
            },
            'mandi_recommendations': price_forecast.mandi_recommendations,
            'confidence_score': price_forecast.confidence_score,
            'explanation': price_forecast.explanation,
            'sources': price_forecast.sources
        }
    }
    
    return result


def get_season_length(crop_type: str) -> int:
    """
    Get typical growing season length for crop
    
    Args:
        crop_type: Type of crop
        
    Returns:
        Season length in days
    """
    # Typical growing seasons for Indian crops (in days)
    season_lengths = {
        'Rice': 120,
        'Wheat': 120,
        'Cotton': 180,
        'Sugarcane': 365,
        'Maize': 90,
        'Jowar': 110,
        'Bajra': 90,
        'Ragi': 120,
        'Barley': 120,
        'Gram': 120,
        'Tur': 150,
        'Moong': 70,
        'Urad': 80,
        'Groundnut': 120,
        'Soybean': 100,
        'Sunflower': 90,
        'Mustard': 120,
        'Potato': 90,
        'Onion': 120,
        'Tomato': 90
    }
    
    return season_lengths.get(crop_type, 120)  # Default 120 days


def lambda_handler(event, context):
    """
    Main Lambda handler for orchestrator
    
    Args:
        event: API Gateway event
        context: Lambda context
        
    Returns:
        API Gateway response
    """
    start_time = datetime.now()
    cold_start = bedrock_client is None
    
    try:
        # Initialize components if cold start
        if cold_start:
            initialize_components()
        
        # Parse request body
        body = json.loads(event.get('body', '{}'))
        
        # Validate input
        is_valid, error_message = validate_farmer_input(body)
        if not is_valid:
            error = create_validation_error("farmer_input", error_message)
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps(error.to_dict())
            }
        
        # Parse farmer input
        farmer_input = parse_farmer_input(body)
        
        # Generate cache key
        cache_key = generate_cache_key(body)
        
        # Check cache
        cached_result = check_cache(cache_key)
        if cached_result:
            logger.info("Returning cached result")
            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    **cached_result,
                    'cached': True
                })
            }
        
        # Perform analysis
        result = perform_analysis(farmer_input)
        
        # Save to cache
        save_to_cache(cache_key, result)
        
        # Log metrics
        duration_ms = (datetime.now() - start_time).total_seconds() * 1000
        log_lambda_metrics(
            logger,
            function_name='orchestrator',
            duration_ms=duration_ms,
            memory_used_mb=context.memory_limit_in_mb if context else 0,
            cold_start=cold_start
        )
        
        # Return success response
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                **result,
                'cached': False
            })
        }
        
    except Exception as e:
        logger.error(f"Error in orchestrator: {str(e)}", exc_info=True)
        
        error = create_system_error(str(e))
        
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(error.to_dict())
        }
