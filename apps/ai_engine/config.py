"""
Configuration settings for AI Engine.

Environment-based configuration for different deployment scenarios.
"""

import os
from typing import List, Optional
from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # Application settings
    app_name: str = "Acurio AI Engine"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Server settings
    host: str = "0.0.0.0"
    port: int = 8001
    
    # CORS settings
    cors_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
    ]
    
    # Model settings
    model_cache_size: int = 1000
    model_timeout: int = 30
    max_batch_size: int = 100
    
    # ML model settings
    reconcile_confidence_threshold: float = 0.7
    classify_confidence_threshold: float = 0.6
    forecast_confidence_threshold: float = 0.5
    anomaly_confidence_threshold: float = 0.8
    
    # Logging settings
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Performance settings
    max_concurrent_requests: int = 100
    request_timeout: int = 300
    response_timeout: int = 30
    
    # Security settings
    api_key_header: str = "X-API-Key"
    rate_limit_per_minute: int = 100
    
    # Database settings (if needed for caching)
    redis_url: Optional[str] = None
    cache_ttl: int = 3600  # 1 hour
    
    # External service settings
    django_backend_url: str = "http://localhost:8000"
    webhook_url: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
