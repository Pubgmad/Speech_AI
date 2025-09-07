import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path
import json

from config.config import settings

class CustomJSONFormatter(logging.Formatter):
    def format(self, record):
        log_obj = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        # Add extra fields if they exist
        if hasattr(record, 'session_id'):
            log_obj['session_id'] = record.session_id
        if hasattr(record, 'user_id'):
            log_obj['user_id'] = record.user_id
        if hasattr(record, 'business_type'):
            log_obj['business_type'] = record.business_type
        
        # Add exception info if present
        if record.exc_info:
            log_obj['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_obj)

def setup_logging():
    """Configure logging for the entire application"""
    
    # Create logs directory
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    
    # Root logger configuration
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.LOG_LEVEL))
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # Console handler with colored output
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_format = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_format)
    
    # File handler for all logs
    file_handler = logging.handlers.RotatingFileHandler(
        settings.LOG_FILE,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(CustomJSONFormatter())
    
    # Error file handler for errors only
    error_handler = logging.handlers.RotatingFileHandler(
        'logs/errors.log',
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(CustomJSONFormatter())
    
    # Add handlers to root logger
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(error_handler)
    
    # Configure specific loggers
    
    # FastAPI/Uvicorn
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    
    # Database
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    
    # Speech processing
    speech_logger = logging.getLogger("speech_processing")
    speech_logger.setLevel(logging.INFO)
    
    # NLU processing
    nlu_logger = logging.getLogger("nlu")
    nlu_logger.setLevel(logging.INFO)
    
    # Dialogue management
    dialogue_logger = logging.getLogger("dialogue")
    dialogue_logger.setLevel(logging.INFO)
    
    logging.info("Logging system initialized")

def get_logger(name: str, **kwargs):
    """Get a logger with optional context"""
    logger = logging.getLogger(name)
    
    # Add context if provided
    if kwargs:
        logger = logging.LoggerAdapter(logger, kwargs)
    
    return logger

class ConversationLoggerAdapter(logging.LoggerAdapter):
    """Logger adapter for conversation-specific logging"""
    
    def __init__(self, logger, session_id, business_type=None):
        self.logger = logger
        self.session_id = session_id
        self.business_type = business_type
        
    def process(self, msg, kwargs):
        return '[Session: %s] %s' % (self.session_id, msg), kwargs