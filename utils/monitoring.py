import time
import psutil
from datetime import datetime
from typing import Dict, Any
import logging
from functools import wraps

logger = logging.getLogger(__name__)

class PerformanceMonitor:
    """Monitor system performance and API metrics"""
    
    def __init__(self):
        self.metrics = {
            'api_calls': 0,
            'successful_calls': 0,
            'failed_calls': 0,
            'average_response_time': 0.0,
            'active_conversations': 0,
            'total_conversations': 0
        }
        self.response_times = []
        self.max_response_times = 1000  # Keep last 1000 response times
    
    def record_api_call(self, success: bool, response_time: float):
        """Record API call metrics"""
        self.metrics['api_calls'] += 1
        
        if success:
            self.metrics['successful_calls'] += 1
        else:
            self.metrics['failed_calls'] += 1
        
        # Update response times
        self.response_times.append(response_time)
        if len(self.response_times) > self.max_response_times:
            self.response_times.pop(0)
        
        # Calculate average response time
        if self.response_times:
            self.metrics['average_response_time'] = sum(self.response_times) / len(self.response_times)
    
    def update_conversation_count(self, active_count: int, total_count: int):
        """Update conversation metrics"""
        self.metrics['active_conversations'] = active_count
        self.metrics['total_conversations'] = total_count
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics"""
        return {
            **self.metrics,
            'system_metrics': self._get_system_metrics(),
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_system_metrics(self) -> Dict[str, Any]:
        """Get system resource metrics"""
        try:
            return {
                'cpu_percent': psutil.cpu_percent(interval=1),
                'memory_percent': psutil.virtual_memory().percent,
                'disk_usage': psutil.disk_usage('/').percent,
                'network_io': {
                    'bytes_sent': psutil.net_io_counters().bytes_sent,
                    'bytes_recv': psutil.net_io_counters().bytes_recv
                }
            }
        except Exception as e:
            logger.error(f"Failed to get system metrics: {e}")
            return {}

# Global performance monitor instance
performance_monitor = PerformanceMonitor()

def monitor_performance(func):
    """Decorator to monitor function performance"""
    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        start_time = time.time()
        success = True
        try:
            result = await func(*args, **kwargs)
            return result
        except Exception as e:
            success = False
            logger.error(f"Function {func.__name__} failed: {e}")
            raise
        finally:
            end_time = time.time()
            response_time = end_time - start_time
            performance_monitor.record_api_call(success, response_time)
            
            if response_time > 5.0:  # Log slow requests
                logger.warning(f"Slow request: {func.__name__} took {response_time:.2f}s")
    
    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        start_time = time.time()
        success = True
        try:
            result = func(*args, **kwargs)
            return result
        except Exception as e:
            success = False
            logger.error(f"Function {func.__name__} failed: {e}")
            raise
        finally:
            end_time = time.time()
            response_time = end_time - start_time
            performance_monitor.record_api_call(success, response_time)
            
            if response_time > 5.0:  # Log slow requests
                logger.warning(f"Slow request: {func.__name__} took {response_time:.2f}s")
    
    # Return appropriate wrapper based on function type
    import asyncio
    if asyncio.iscoroutinefunction(func):
        return async_wrapper
    else:
        return sync_wrapper

class HealthChecker:
    """System health monitoring"""
    
    @staticmethod
    def check_database_health() -> Dict[str, Any]:
        """Check database connectivity"""
        try:
            from core.database import get_db
            db = next(get_db())
            # Simple query to test connection
            db.execute("SELECT 1")
            db.close()
            return {"status": "healthy", "message": "Database connection successful"}
        except Exception as e:
            return {"status": "unhealthy", "message": f"Database error: {str(e)}"}
    
    @staticmethod
    def check_models_health() -> Dict[str, Any]:
        """Check if AI models are loaded and working"""
        try:
            from core.speech_processing import SpeechPipeline
            from core.nlu import NLUPipeline
            
            # Test speech pipeline
            pipeline = SpeechPipeline()
            if not pipeline.stt.model or not pipeline.tts.model:
                return {"status": "unhealthy", "message": "Speech models not loaded"}
            
            # Test NLU pipeline
            nlu = NLUPipeline()
            test_result = nlu.process("test message")
            if not test_result:
                return {"status": "unhealthy", "message": "NLU processing failed"}
            
            return {"status": "healthy", "message": "All models loaded and working"}
        except Exception as e:
            return {"status": "unhealthy", "message": f"Model error: {str(e)}"}
    
    @staticmethod
    def check_system_resources() -> Dict[str, Any]:
        """Check system resource usage"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory_percent = psutil.virtual_memory().percent
            disk_percent = psutil.disk_usage('/').percent
            
            status = "healthy"
            warnings = []
            
            if cpu_percent > 90:
                status = "warning"
                warnings.append(f"High CPU usage: {cpu_percent}%")
            
            if memory_percent > 90:
                status = "warning"
                warnings.append(f"High memory usage: {memory_percent}%")
            
            if disk_percent > 90:
                status = "warning"
                warnings.append(f"High disk usage: {disk_percent}%")
            
            return {
                "status": status,
                "cpu_percent": cpu_percent,
                "memory_percent": memory_percent,
                "disk_percent": disk_percent,
                "warnings": warnings
            }
        except Exception as e:
            return {"status": "unhealthy", "message": f"System check error: {str(e)}"}
    
    @classmethod
    def get_overall_health(cls) -> Dict[str, Any]:
        """Get overall system health status"""
        db_health = cls.check_database_health()
        models_health = cls.check_models_health()
        system_health = cls.check_system_resources()
        
        overall_status = "healthy"
        if any(h["status"] == "unhealthy" for h in [db_health, models_health, system_health]):
            overall_status = "unhealthy"
        elif any(h["status"] == "warning" for h in [db_health, models_health, system_health]):
            overall_status = "warning"
        
        return {
            "overall_status": overall_status,
            "timestamp": datetime.now().isoformat(),
            "components": {
                "database": db_health,
                "models": models_health,
                "system": system_health
            },
            "metrics": performance_monitor.get_metrics()
        }