"""
Logging configuration for structured logging.
"""

import sys
import structlog
from typing import Any, Dict
from app.core.config import settings

def setup_logging():
    """Setup structured logging configuration."""
    
    # Configure structlog processors
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]
    
    if settings.LOG_FORMAT == "json":
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.append(structlog.dev.ConsoleRenderer())
    
    # Configure structlog
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Configure standard library logging
    import logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.LOG_LEVEL.upper())
    )

def get_logger(name: str = None) -> structlog.BoundLogger:
    """Get a structured logger instance."""
    return structlog.get_logger(name)

def log_request_info(request_id: str, user_id: str = None, **kwargs):
    """Log request information with context."""
    logger = get_logger("request")
    log_data = {"request_id": request_id, **kwargs}
    if user_id:
        log_data["user_id"] = user_id
    logger.info("Request processed", **log_data)

def log_pipeline_event(
    run_id: str, 
    event_type: str, 
    status: str, 
    details: Dict[str, Any] = None
):
    """Log pipeline events with structured data."""
    logger = get_logger("pipeline")
    log_data = {
        "run_id": run_id,
        "event_type": event_type,
        "status": status
    }
    if details:
        log_data.update(details)
    logger.info("Pipeline event", **log_data)

def log_analysis_result(
    run_id: str,
    analysis_type: str,
    result_status: str,
    metrics: Dict[str, Any] = None
):
    """Log analysis results with metrics."""
    logger = get_logger("analysis")
    log_data = {
        "run_id": run_id,
        "analysis_type": analysis_type,
        "result_status": result_status
    }
    if metrics:
        log_data["metrics"] = metrics
    logger.info("Analysis completed", **log_data)

def log_error(
    error_type: str,
    error_message: str,
    context: Dict[str, Any] = None,
    exception: Exception = None
):
    """Log errors with structured context."""
    logger = get_logger("error")
    log_data = {
        "error_type": error_type,
        "error_message": error_message
    }
    if context:
        log_data["context"] = context
    if exception:
        log_data["exception"] = str(exception)
        log_data["exception_type"] = type(exception).__name__
    
    logger.error("Error occurred", **log_data, exc_info=exception is not None)

def log_performance_metric(
    operation: str,
    duration_ms: float,
    resource_usage: Dict[str, Any] = None,
    **kwargs
):
    """Log performance metrics."""
    logger = get_logger("performance")
    log_data = {
        "operation": operation,
        "duration_ms": duration_ms
    }
    if resource_usage:
        log_data["resource_usage"] = resource_usage
    log_data.update(kwargs)
    
    logger.info("Performance metric", **log_data)

