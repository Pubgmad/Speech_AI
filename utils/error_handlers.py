from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
import logging
import traceback
from datetime import datetime
from typing import Any, Dict
import time

logger = logging.getLogger(__name__)

class SpeechAIException(Exception):
    """Base exception for Speech AI application"""
    def __init__(self, message: str, error_code: str = None, details: Dict[str, Any] = None):
        self.message = message
        self.error_code = error_code or "SPEECH_AI_ERROR"
        self.details = details or {}
        super().__init__(self.message)

class AudioProcessingException(SpeechAIException):
    """Exception for audio processing errors"""
    def __init__(self, message: str, details: Dict[str, Any] = None):
        super().__init__(message, "AUDIO_PROCESSING_ERROR", details)

class NLUException(SpeechAIException):
    """Exception for NLU processing errors"""
    def __init__(self, message: str, details: Dict[str, Any] = None):
        super().__init__(message, "NLU_ERROR", details)

class DialogueException(SpeechAIException):
    """Exception for dialogue management errors"""
    def __init__(self, message: str, details: Dict[str, Any] = None):
        super().__init__(message, "DIALOGUE_ERROR", details)

class TaskExecutionException(SpeechAIException):
    """Exception for task execution errors"""
    def __init__(self, message: str, details: Dict[str, Any] = None):
        super().__init__(message, "TASK_EXECUTION_ERROR", details)

class DatabaseException(SpeechAIException):
    """Exception for database errors"""
    def __init__(self, message: str, details: Dict[str, Any] = None):
        super().__init__(message, "DATABASE_ERROR", details)

async def speech_ai_exception_handler(request: Request, exc: SpeechAIException):
    """Handle custom Speech AI exceptions"""
    logger.error(f"Speech AI Exception: {exc.message}", extra={
        "error_code": exc.error_code,
        "details": exc.details,
        "request_url": str(request.url),
        "request_method": request.method
    })
    
    return JSONResponse(
        status_code=400,
        content={
            "error": True,
            "error_code": exc.error_code,
            "message": exc.message,
            "details": exc.details,
            "timestamp": datetime.now().isoformat()
        }
    )

async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    logger.warning(f"HTTP Exception: {exc.detail}", extra={
        "status_code": exc.status_code,
        "request_url": str(request.url),
        "request_method": request.method
    })
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "error_code": f"HTTP_{exc.status_code}",
            "message": exc.detail,
            "timestamp": datetime.now().isoformat()
        }
    )

async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    error_id = f"ERROR_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    logger.error(f"Unhandled exception [{error_id}]: {str(exc)}", extra={
        "error_id": error_id,
        "exception_type": type(exc).__name__,
        "traceback": traceback.format_exc(),
        "request_url": str(request.url),
        "request_method": request.method
    })
    
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": "An internal server error occurred",
            "error_id": error_id,
            "timestamp": datetime.now().isoformat()
        }
    )

def safe_execute(func, default_return=None, log_errors=True):
    """Safely execute a function with error handling"""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if log_errors:
                logger.error(f"Error in {func.__name__}: {str(e)}")
            return default_return
    return wrapper

class CircuitBreaker:
    """Circuit breaker pattern for external service calls"""
    
    def __init__(self, failure_threshold=5, recovery_timeout=60, expected_exception=Exception):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception
        
        self.failure_count = 0
        self.last_failure_time = None
        self.state = 'CLOSED'  # CLOSED, OPEN, HALF_OPEN
    
    def call(self, func, *args, **kwargs):
        """Execute function with circuit breaker protection"""
        if self.state == 'OPEN':
            if self._should_attempt_reset():
                self.state = 'HALF_OPEN'
            else:
                raise Exception("Circuit breaker is OPEN")
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except self.expected_exception as e:
            self._on_failure()
            raise e
    
    def _should_attempt_reset(self):
        """Check if enough time has passed to attempt reset"""
        if self.last_failure_time is None:
            return True
        return (datetime.now() - self.last_failure_time).seconds >= self.recovery_timeout
    
    def _on_success(self):
        """Handle successful call"""
        self.failure_count = 0
        self.state = 'CLOSED'
    
    def _on_failure(self):
        """Handle failed call"""
        self.failure_count += 1
        self.last_failure_time = datetime.now()
        
        if self.failure_count >= self.failure_threshold:
            self.state = 'OPEN'

# Global circuit breakers for external services
speech_model_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=30)
database_breaker = CircuitBreaker(failure_threshold=5, recovery_timeout=60)

def with_retry(max_attempts=3, delay=1):
    """Decorator to retry function execution on failure"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        logger.warning(f"Attempt {attempt + 1} failed for {func.__name__}: {str(e)}")
                        time.sleep(delay * (2 ** attempt))  # Exponential backoff
                    else:
                        logger.error(f"All {max_attempts} attempts failed for {func.__name__}")
            
            raise last_exception
        return wrapper
    return decorator