"""
Error handling utilities for Smart Farming Advisor
"""
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
import logging


@dataclass
class ErrorResponse:
    """Standardized error response format"""
    error_code: str  # Machine-readable code
    error_message: str  # User-friendly message
    error_category: str  # Category from error taxonomy
    suggestions: List[str]  # Actionable suggestions
    timestamp: datetime
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            "error_code": self.error_code,
            "error_message": self.error_message,
            "error_category": self.error_category,
            "suggestions": self.suggestions,
            "timestamp": self.timestamp.isoformat()
        }


class ErrorCategory:
    """Error category constants"""
    INPUT_VALIDATION = "INPUT_VALIDATION"
    KNOWLEDGE_BASE = "KNOWLEDGE_BASE"
    LLM_API = "LLM_API"
    PARSING = "PARSING"
    LOW_CONFIDENCE = "LOW_CONFIDENCE"
    SYSTEM = "SYSTEM"


def create_validation_error(field: str, message: str) -> ErrorResponse:
    """
    Create a validation error response
    
    Args:
        field: Field name that failed validation
        message: Validation error message
        
    Returns:
        ErrorResponse object
    """
    return ErrorResponse(
        error_code="VALIDATION_ERROR",
        error_message=f"Invalid input for {field}: {message}",
        error_category=ErrorCategory.INPUT_VALIDATION,
        suggestions=[
            "Please check your input values",
            "Ensure all required fields are provided",
            "Verify that values are within acceptable ranges"
        ],
        timestamp=datetime.now()
    )


def create_knowledge_base_error(query_type: str, location: str) -> ErrorResponse:
    """
    Create a knowledge base retrieval error
    
    Args:
        query_type: Type of query (SOIL, WEATHER, YIELD, PRICE)
        location: Location for which data was not found
        
    Returns:
        ErrorResponse object
    """
    return ErrorResponse(
        error_code="KNOWLEDGE_BASE_ERROR",
        error_message=f"No relevant {query_type} data found for {location}",
        error_category=ErrorCategory.KNOWLEDGE_BASE,
        suggestions=[
            "Try a nearby district or state",
            "Contact your local Krishi Vigyan Kendra for manual consultation",
            "Check if the location name is spelled correctly"
        ],
        timestamp=datetime.now()
    )


def create_llm_api_error(retry_count: int, error_details: str) -> ErrorResponse:
    """
    Create an LLM API error response
    
    Args:
        retry_count: Number of retries attempted
        error_details: Details of the error
        
    Returns:
        ErrorResponse object
    """
    return ErrorResponse(
        error_code="LLM_API_ERROR",
        error_message=f"AI service temporarily unavailable after {retry_count} retries",
        error_category=ErrorCategory.LLM_API,
        suggestions=[
            "Please try again in a few minutes",
            "The system is experiencing high demand",
            "Contact support if the issue persists"
        ],
        timestamp=datetime.now()
    )


def create_parsing_error(component: str) -> ErrorResponse:
    """
    Create a parsing error response
    
    Args:
        component: Component that failed to parse (soil, weather, yield, price)
        
    Returns:
        ErrorResponse object
    """
    return ErrorResponse(
        error_code="PARSING_ERROR",
        error_message=f"Failed to process {component} analysis results",
        error_category=ErrorCategory.PARSING,
        suggestions=[
            "Please try again",
            "The system will retry automatically",
            "Contact support if the issue persists"
        ],
        timestamp=datetime.now()
    )


def create_low_confidence_warning(component: str, confidence: float) -> ErrorResponse:
    """
    Create a low confidence warning
    
    Args:
        component: Component with low confidence
        confidence: Confidence score (0-1)
        
    Returns:
        ErrorResponse object
    """
    return ErrorResponse(
        error_code="LOW_CONFIDENCE_WARNING",
        error_message=f"{component} prediction has low confidence ({confidence:.2f})",
        error_category=ErrorCategory.LOW_CONFIDENCE,
        suggestions=[
            "Results have higher uncertainty - use with caution",
            "Consider consulting with local agricultural experts",
            "Visit your nearest Krishi Vigyan Kendra for personalized advice",
            "Predictions are based on limited data for your specific conditions"
        ],
        timestamp=datetime.now()
    )


def create_system_error(error_details: str) -> ErrorResponse:
    """
    Create a generic system error response
    
    Args:
        error_details: Details of the system error
        
    Returns:
        ErrorResponse object
    """
    return ErrorResponse(
        error_code="SYSTEM_ERROR",
        error_message="An unexpected error occurred",
        error_category=ErrorCategory.SYSTEM,
        suggestions=[
            "Please try again later",
            "Contact support if the issue persists",
            "Error details have been logged for investigation"
        ],
        timestamp=datetime.now()
    )


def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """
    Set up logging configuration
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        
    Returns:
        Configured logger
    """
    logger = logging.getLogger("smart_farming_advisor")
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level.upper()))
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    
    return logger


def log_error(logger: logging.Logger, error: ErrorResponse, context: Optional[dict] = None):
    """
    Log an error with context
    
    Args:
        logger: Logger instance
        error: ErrorResponse object
        context: Optional context dictionary
    """
    log_message = f"[{error.error_category}] {error.error_code}: {error.error_message}"
    
    if context:
        log_message += f" | Context: {context}"
    
    logger.error(log_message)
