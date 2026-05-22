"""
AI Engine Client for Django integration.

Provides helper functions to communicate with the AI Engine FastAPI service.
"""

import httpx
import logging
from typing import Dict, Any, Optional
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
import asyncio
from functools import wraps

logger = logging.getLogger(__name__)


class AIEngineClient:
    """
    Client for communicating with the AI Engine FastAPI service.
    
    Handles HTTP requests, timeouts, retries, and error handling.
    """
    
    def __init__(self):
        self.base_url = getattr(settings, 'AI_ENGINE_URL', 'http://localhost:8001')
        self.timeout = getattr(settings, 'AI_ENGINE_TIMEOUT', 30)
        self.retry_attempts = getattr(settings, 'AI_ENGINE_RETRY_ATTEMPTS', 3)
        
        if not self.base_url:
            raise ImproperlyConfigured("AI_ENGINE_URL must be set in settings")
    
    async def _make_request(
        self, 
        endpoint: str, 
        payload: Dict[str, Any],
        method: str = 'POST'
    ) -> Dict[str, Any]:
        """
        Make HTTP request to AI Engine with retry logic.
        
        Args:
            endpoint: API endpoint (e.g., '/reconcile')
            payload: Request payload
            method: HTTP method (GET, POST, etc.)
            
        Returns:
            Response data as dictionary
            
        Raises:
            AIEngineError: If request fails after retries
        """
        url = f"{self.base_url.rstrip('/')}{endpoint}"
        
        for attempt in range(self.retry_attempts):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    if method.upper() == 'GET':
                        response = await client.get(url)
                    else:
                        response = await client.post(
                            url, 
                            json=payload,
                            headers={'Content-Type': 'application/json'}
                        )
                    
                    response.raise_for_status()
                    return response.json()
                    
            except httpx.TimeoutException:
                logger.warning(f"AI Engine request timeout (attempt {attempt + 1}/{self.retry_attempts})")
                if attempt == self.retry_attempts - 1:
                    raise AIEngineError(f"AI Engine request timed out after {self.retry_attempts} attempts")
                    
            except httpx.HTTPStatusError as e:
                logger.error(f"AI Engine HTTP error: {e.response.status_code} - {e.response.text}")
                if attempt == self.retry_attempts - 1:
                    raise AIEngineError(f"AI Engine HTTP error: {e.response.status_code}")
                    
            except httpx.RequestError as e:
                logger.error(f"AI Engine request error: {str(e)}")
                if attempt == self.retry_attempts - 1:
                    raise AIEngineError(f"AI Engine request failed: {str(e)}")
            
            # Wait before retry
            if attempt < self.retry_attempts - 1:
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
        
        raise AIEngineError("AI Engine request failed after all retry attempts")
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Check AI Engine health status.
        
        Returns:
            Health status information
        """
        try:
            return await self._make_request('/health', {}, 'GET')
        except AIEngineError:
            return {
                'status': 'unhealthy',
                'services': {},
                'message': 'AI Engine is not responding'
            }
    
    async def reconcile_transactions(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call AI Engine reconciliation service.
        
        Args:
            payload: Reconciliation request payload
            
        Returns:
            Reconciliation results with matches and confidence scores
        """
        logger.info("Calling AI Engine reconciliation service")
        return await self._make_request('/reconcile', payload)
    
    async def classify_tax(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call AI Engine tax classification service.
        
        Args:
            payload: Classification request payload
            
        Returns:
            Classification results with tax category and confidence
        """
        logger.info("Calling AI Engine tax classification service")
        return await self._make_request('/classify', payload)
    
    async def forecast_tax(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call AI Engine forecasting service.
        
        Args:
            payload: Forecasting request payload
            
        Returns:
            Forecast results with predictions and confidence
        """
        logger.info("Calling AI Engine forecasting service")
        return await self._make_request('/forecast', payload)
    
    async def detect_anomalies(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call AI Engine anomaly detection service.
        
        Args:
            payload: Anomaly detection request payload
            
        Returns:
            Anomaly detection results with flagged transactions
        """
        logger.info("Calling AI Engine anomaly detection service")
        return await self._make_request('/anomaly', payload)


class AIEngineError(Exception):
    """Exception raised for AI Engine communication errors."""
    pass


# Global client instance
ai_client = AIEngineClient()


# Synchronous wrapper functions for use in Django views
def sync_to_async(func):
    """Decorator to run async functions in sync context."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(func(*args, **kwargs))
    return wrapper


@sync_to_async
async def reconcile_transactions(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synchronous wrapper for transaction reconciliation.
    
    Args:
        payload: Reconciliation request payload
        
    Returns:
        Reconciliation results
    """
    return await ai_client.reconcile_transactions(payload)


@sync_to_async
async def classify_tax(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synchronous wrapper for tax classification.
    
    Args:
        payload: Classification request payload
        
    Returns:
        Classification results
    """
    return await ai_client.classify_tax(payload)


@sync_to_async
async def forecast_tax(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synchronous wrapper for tax forecasting.
    
    Args:
        payload: Forecasting request payload
        
    Returns:
        Forecast results
    """
    return await ai_client.forecast_tax(payload)


@sync_to_async
async def detect_anomalies(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synchronous wrapper for anomaly detection.
    
    Args:
        payload: Anomaly detection request payload
        
    Returns:
        Anomaly detection results
    """
    return await ai_client.detect_anomalies(payload)


# Health check function
@sync_to_async
async def check_ai_engine_health() -> Dict[str, Any]:
    """
    Check AI Engine health status.
    
    Returns:
        Health status information
    """
    return await ai_client.health_check()


# Direct sync wrappers for DRF compatibility
def reconcile_sync(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synchronous wrapper for transaction reconciliation.
    
    Args:
        payload: Reconciliation request payload
        
    Returns:
        Reconciliation results
    """
    return asyncio.run(ai_client.reconcile_transactions(payload))


def classify_tax_sync(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synchronous wrapper for tax classification.
    
    Args:
        payload: Classification request payload
        
    Returns:
        Classification results
    """
    return asyncio.run(ai_client.classify_tax(payload))


def forecast_tax_sync(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synchronous wrapper for tax forecasting.
    
    Args:
        payload: Forecasting request payload
        
    Returns:
        Forecast results
    """
    return asyncio.run(ai_client.forecast_tax(payload))


def detect_anomalies_sync(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synchronous wrapper for anomaly detection.
    
    Args:
        payload: Anomaly detection request payload
        
    Returns:
        Anomaly detection results
    """
    return asyncio.run(ai_client.detect_anomalies(payload))


def forecast_sync(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Synchronous wrapper for forecasting.
    
    Args:
        payload: Forecasting request payload
        
    Returns:
        Forecast results
    """
    return asyncio.run(ai_client.forecast_tax(payload))


def check_ai_engine_health_sync() -> Dict[str, Any]:
    """
    Synchronous wrapper for AI engine health check.
    
    Returns:
        Health check results
    """
    return asyncio.run(ai_client.check_health())
