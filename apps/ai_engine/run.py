"""
AI Engine startup script.

Provides different ways to run the AI Engine service.
"""

import uvicorn
import logging
from config import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format=settings.log_format
)

logger = logging.getLogger(__name__)


def run_dev():
    """Run in development mode with auto-reload."""
    logger.info("Starting AI Engine in development mode...")
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        log_level=settings.log_level.lower(),
        access_log=True
    )


def run_prod():
    """Run in production mode."""
    logger.info("Starting AI Engine in production mode...")
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        workers=4,
        log_level=settings.log_level.lower(),
        access_log=True
    )


def run_worker():
    """Run as a worker process for background tasks."""
    logger.info("Starting AI Engine worker...")
    # This would be used for background processing
    # Implementation depends on specific requirements
    pass


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        mode = sys.argv[1]
        if mode == "dev":
            run_dev()
        elif mode == "prod":
            run_prod()
        elif mode == "worker":
            run_worker()
        else:
            print("Usage: python run.py [dev|prod|worker]")
    else:
        run_dev()
