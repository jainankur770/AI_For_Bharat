"""
Logging utilities for AWS Lambda and CloudWatch
"""
import json
import logging
from typing import Any, Dict
from datetime import datetime


class CloudWatchFormatter(logging.Formatter):
    """Custom formatter for CloudWatch logs"""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON for CloudWatch"""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add custom fields if present
        if hasattr(record, "custom_fields"):
            log_data.update(record.custom_fields)
        
        return json.dumps(log_data)


def get_lambda_logger(name: str, level: str = "INFO") -> logging.Logger:
    """
    Get a logger configured for AWS Lambda
    
    Args:
        name: Logger name
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        
    Returns:
        Configured logger
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Remove existing handlers
    logger.handlers = []
    
    # Add CloudWatch handler
    handler = logging.StreamHandler()
    handler.setFormatter(CloudWatchFormatter())
    logger.addHandler(handler)
    
    return logger


def log_with_context(logger: logging.Logger, level: str, message: str, **context):
    """
    Log a message with additional context
    
    Args:
        logger: Logger instance
        level: Log level (debug, info, warning, error, critical)
        message: Log message
        **context: Additional context fields
    """
    log_func = getattr(logger, level.lower())
    
    # Create a log record with custom fields
    extra = {"custom_fields": context}
    log_func(message, extra=extra)


def log_bedrock_call(logger: logging.Logger, model_id: str, input_tokens: int, 
                     output_tokens: int, duration_ms: float):
    """
    Log AWS Bedrock API call metrics
    
    Args:
        logger: Logger instance
        model_id: Bedrock model ID
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens
        duration_ms: Call duration in milliseconds
    """
    log_with_context(
        logger,
        "info",
        "Bedrock API call completed",
        model_id=model_id,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        duration_ms=duration_ms,
        cost_estimate_usd=calculate_bedrock_cost(model_id, input_tokens, output_tokens)
    )


def calculate_bedrock_cost(model_id: str, input_tokens: int, output_tokens: int) -> float:
    """
    Calculate estimated cost for Bedrock API call
    
    Args:
        model_id: Bedrock model ID
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens
        
    Returns:
        Estimated cost in USD
    """
    # Claude 3 Haiku pricing
    if "haiku" in model_id.lower():
        input_cost_per_1m = 0.25
        output_cost_per_1m = 1.25
    # Claude 3.5 Sonnet pricing
    elif "sonnet" in model_id.lower():
        input_cost_per_1m = 3.0
        output_cost_per_1m = 15.0
    # Titan Embeddings pricing
    elif "titan-embed" in model_id.lower():
        input_cost_per_1m = 0.10
        output_cost_per_1m = 0.0
    else:
        return 0.0
    
    input_cost = (input_tokens / 1_000_000) * input_cost_per_1m
    output_cost = (output_tokens / 1_000_000) * output_cost_per_1m
    
    return input_cost + output_cost


def log_lambda_metrics(logger: logging.Logger, function_name: str, duration_ms: float,
                       memory_used_mb: int, cold_start: bool):
    """
    Log Lambda function metrics
    
    Args:
        logger: Logger instance
        function_name: Lambda function name
        duration_ms: Execution duration in milliseconds
        memory_used_mb: Memory used in MB
        cold_start: Whether this was a cold start
    """
    log_with_context(
        logger,
        "info",
        "Lambda execution completed",
        function_name=function_name,
        duration_ms=duration_ms,
        memory_used_mb=memory_used_mb,
        cold_start=cold_start
    )
