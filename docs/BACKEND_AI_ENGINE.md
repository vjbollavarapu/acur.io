# Backend & AI Engine Integration Documentation

## Table of Contents
1. [Overview](#overview)
2. [Architecture](#architecture)
3. [AI Engine Implementation](#ai-engine-implementation)
4. [Backend Integration](#backend-integration)
5. [Communication Patterns](#communication-patterns)
6. [API Endpoints](#api-endpoints)
7. [Data Flow](#data-flow)
8. [Error Handling](#error-handling)
9. [Configuration](#configuration)
10. [Deployment](#deployment)
11. [Monitoring & Logging](#monitoring--logging)

## Overview

The Acurio system uses a **microservices architecture** where the Django backend and FastAPI AI engine are separate, independently deployable services that communicate via HTTP REST APIs. This design provides:

- **Scalability**: Each service can be scaled independently
- **Technology Flexibility**: Different tech stacks for different concerns
- **Fault Isolation**: AI engine failures don't crash the backend
- **Development Velocity**: Teams can work on services independently

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Acurio System                           │
├─────────────────────────────────────────────────────────────────┤
│  Frontend (Next.js)                                            │
│  ┌─────────────────┐    ┌─────────────────┐                    │
│  │   Dashboard     │    │   Reconciliation│                    │
│  │   Compliance    │    │   Advisory      │                    │
│  └─────────────────┘    └─────────────────┘                    │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Backend (Django)                             │
│  ┌─────────────────┐    ┌─────────────────┐                    │
│  │   API Views     │    │   Celery Tasks  │                    │
│  │   Models        │    │   AI Helpers    │                    │
│  │   Serializers   │    │   AI Client     │                    │
│  └─────────────────┘    └─────────────────┘                    │
└─────────────────────────────────────────────────────────────────┘
                                │
                                │ HTTP REST API
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    AI Engine (FastAPI)                         │
│  ┌─────────────────┐    ┌─────────────────┐                    │
│  │   Reconciliation│    │   Classification│                    │
│  │   Forecasting   │    │   Anomaly Det.  │                    │
│  │   Advisory      │    │   Learning      │                    │
│  └─────────────────┘    └─────────────────┘                    │
└─────────────────────────────────────────────────────────────────┘
```

## AI Engine Implementation

### Technology Stack
- **Framework**: FastAPI (Python 3.8+)
- **ML Libraries**: pandas, scikit-learn, spaCy
- **Data Processing**: NumPy, pandas
- **API Documentation**: OpenAPI/Swagger
- **CORS**: Enabled for cross-origin requests

### Service Structure
```
apps/ai_engine/
├── main.py                 # FastAPI application entry point
├── schemas.py              # Pydantic request/response models
├── config.py               # Configuration settings
├── run.py                  # Startup scripts
├── requirements.txt        # Python dependencies
├── data/                   # Learning data storage
│   ├── learning.jsonl      # User feedback data
│   ├── learning_stats.json # Aggregated statistics
│   └── params.json         # Model parameters
└── services/               # AI service modules
    ├── reconcile.py        # Transaction reconciliation ML
    ├── classify.py         # Tax classification NLP
    ├── forecast.py         # Financial forecasting
    └── anomaly.py          # Fraud detection
```

### Core Services

#### 1. Reconciliation Service
**Purpose**: Match bank transactions with invoices and receipts using ML.

**Features**:
- Text similarity matching using TF-IDF
- Amount matching with tolerance
- Date proximity analysis
- Pattern recognition
- Ensemble scoring

**Key Functions**:
```python
def match_transactions(bank_df, invoice_df):
    """Main reconciliation algorithm"""
    
def calculate_similarity(text1, text2):
    """Text similarity scoring"""
    
def amount_match(amount1, amount2, tolerance=0.01):
    """Amount matching with tolerance"""
```

#### 2. Classification Service
**Purpose**: Classify transactions for tax purposes using NLP.

**Features**:
- spaCy for entity recognition
- Transformer models for semantic understanding
- TF-IDF with logistic regression
- Rule-based classification
- Ensemble methods

#### 3. Forecasting Service
**Purpose**: Predict financial trends using time series analysis.

**Features**:
- Time series decomposition
- Machine learning regression
- Seasonal pattern detection
- Statistical confidence intervals
- Risk factor identification

#### 4. Anomaly Detection Service
**Purpose**: Detect fraudulent or unusual transactions.

**Features**:
- Statistical anomaly detection
- Machine learning models
- Behavioral pattern analysis
- Real-time scoring
- Confidence intervals

## Backend Integration

### Integration Components

#### 1. AI Client (`core/services/ai_client.py`)
```python
class AIEngineClient:
    """Client for communicating with the AI Engine FastAPI service."""
    
    def __init__(self):
        self.base_url = getattr(settings, 'AI_ENGINE_URL', 'http://localhost:8001')
        self.timeout = getattr(settings, 'AI_ENGINE_TIMEOUT', 30)
        self.retry_attempts = getattr(settings, 'AI_ENGINE_RETRY_ATTEMPTS', 3)
    
    async def _make_request(self, endpoint: str, payload: Dict[str, Any]):
        """Make HTTP request to AI engine with retry logic"""
```

#### 2. AI Helpers (`core/ai_helpers.py`)
```python
def trigger_reconciliation(
    bank_transactions: List[Dict[str, Any]], 
    invoices: List[Dict[str, Any]], 
    receipts: List[Dict[str, Any]],
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None,
    matching_rules: Optional[List[Dict[str, Any]]] = None,
    async_task: bool = True
) -> Dict[str, Any]:
    """Trigger AI-powered transaction reconciliation."""
```

#### 3. Celery Tasks (`core/tasks.py`)
```python
@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def run_reconciliation(
    self,
    bank_transactions: List[Dict[str, Any]],
    invoices: List[Dict[str, Any]],
    receipts: List[Dict[str, Any]],
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None,
    matching_rules: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """Celery task for AI reconciliation processing."""
```

### Integration Patterns

#### 1. Synchronous Integration
```python
# Direct API call from Django views
def _get_ai_recommendations(self, data):
    """Send data to AI Engine and get recommendations."""
    try:
        ai_engine_url = getattr(settings, 'AI_ENGINE_URL', 'http://localhost:8001')
        
        response = requests.post(
            f"{ai_engine_url}/advisory/recommend",
            json=data,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to connect to AI engine: {e}")
        return self._get_mock_recommendations(data)
```

#### 2. Asynchronous Integration
```python
# Celery task for background processing
@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def scheduled_reconciliation(self) -> Dict[str, Any]:
    """Scheduled reconciliation for all tenants."""
    # ... data preparation ...
    
    # Call AI engine reconciliation
    ai_engine_url = getattr(settings, 'AI_ENGINE_URL', 'http://localhost:8001')
    response = requests.post(
        f"{ai_engine_url}/reconcile-simple",
        json=data,
        timeout=30
    )
    response.raise_for_status()
    ai_result = response.json()
```

## Communication Patterns

### 1. Request-Response Pattern
**Use Case**: Real-time AI processing
**Example**: Advisory insights generation

```python
# Backend sends request
POST /advisory/recommend
{
    "reconciliation": {...},
    "compliance": {...},
    "forecast": {...},
    "financial_kpis": {...}
}

# AI Engine responds
{
    "insights": [
        {
            "category": "Cashflow",
            "title": "Low cash flow detected",
            "recommendation": "Consider invoice factoring",
            "confidence": 0.85,
            "impact": "HIGH"
        }
    ],
    "count": 1
}
```

### 2. Batch Processing Pattern
**Use Case**: Scheduled reconciliation
**Example**: Daily reconciliation runs

```python
# Backend sends batch data
POST /reconcile-simple
{
    "bank": [...],
    "invoices": [...],
    "bills": [...]
}

# AI Engine processes and returns results
{
    "matches": [...],
    "unmatched_bank": [...],
    "match_rate": 0.85,
    "confidence_scores": [...]
}
```

### 3. Learning Pattern
**Use Case**: User feedback collection
**Example**: Insight helpfulness feedback

```python
# Backend sends feedback
POST /feedback/learn
{
    "tenant_id": "uuid",
    "insight_id": "uuid",
    "helpful": true,
    "notes": "Very helpful",
    "signals": {...},
    "timestamp": "2025-10-27T01:34:58Z"
}

# AI Engine stores and processes
{
    "ok": true,
    "message": "Feedback recorded"
}
```

## API Endpoints

### AI Engine Endpoints

#### Health & Status
- `GET /health` - Service health status
- `GET /` - API information and available endpoints

#### Core AI Services
- `POST /reconcile` - Transaction reconciliation (full ML)
- `POST /reconcile-simple` - Simplified reconciliation
- `POST /classify` - Transaction classification
- `POST /forecast` - Financial forecasting
- `POST /anomaly` - Anomaly detection
- `POST /anomalies/detect` - Batch anomaly detection

#### Specialized Services
- `POST /tax/compliance` - Tax compliance analysis
- `POST /tax/forecast` - Tax forecasting
- `POST /advisory/recommend` - Advisory insights generation

#### Learning & Feedback
- `POST /feedback/learn` - User feedback collection
- `POST /models/retrain` - Model retraining

### Backend AI Integration Endpoints

#### Reconciliation
- `POST /api/v1/reconciliation/run_reconciliation/` - Trigger reconciliation
- `POST /api/v1/reconciliation/upload/<source>/` - Upload data files

#### Compliance
- `POST /api/v1/compliance/run_tax_analysis/` - Tax analysis
- `POST /api/v1/compliance/run_tax_forecast/` - Tax forecasting

#### Advisory
- `POST /api/v1/advisory/refresh/` - Generate insights
- `POST /api/v1/advisory/feedback/` - Submit feedback

#### Analytics
- `GET /api/v1/analytics/anomalies/` - Anomaly detection

## Data Flow

### 1. Reconciliation Flow
```
1. User uploads CSV files (bank, invoices, bills)
   ↓
2. Backend parses and validates data
   ↓
3. Backend calls AI Engine /reconcile-simple
   ↓
4. AI Engine processes with ML algorithms
   ↓
5. AI Engine returns matches and confidence scores
   ↓
6. Backend stores results in database
   ↓
7. Frontend displays reconciliation results
```

### 2. Advisory Insights Flow
```
1. User clicks "Refresh Insights"
   ↓
2. Backend collects financial data from all modules
   ↓
3. Backend calls AI Engine /advisory/recommend
   ↓
4. AI Engine analyzes data and generates insights
   ↓
5. AI Engine returns recommendations with confidence scores
   ↓
6. Backend stores insights in database
   ↓
7. Frontend displays insight cards
```

### 3. Learning Flow
```
1. User provides feedback on insights
   ↓
2. Backend calls AI Engine /feedback/learn
   ↓
3. AI Engine stores feedback in learning.jsonl
   ↓
4. AI Engine updates learning statistics
   ↓
5. Periodic retraining uses accumulated feedback
   ↓
6. Improved models provide better recommendations
```

## Error Handling

### Backend Error Handling
```python
try:
    response = requests.post(
        f"{ai_engine_url}/advisory/recommend",
        json=data,
        timeout=30
    )
    response.raise_for_status()
    return response.json()
except requests.exceptions.RequestException as e:
    logger.error(f"Failed to connect to AI engine: {e}")
    # Fallback to mock recommendations
    return self._get_mock_recommendations(data)
except Exception as e:
    logger.error(f"AI engine request failed: {e}")
    return self._get_mock_recommendations(data)
```

### AI Engine Error Handling
```python
@app.post("/reconcile-simple")
def reconcile_transactions_simple(data: dict):
    try:
        # Process data
        result = process_reconciliation(data)
        return result
    except Exception as e:
        logger.error(f"Reconciliation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Reconciliation failed: {str(e)}")
```

### Graceful Degradation
- **AI Engine Down**: Backend falls back to mock responses
- **Timeout**: Requests timeout after 30 seconds
- **Invalid Data**: Returns 400 Bad Request with error details
- **Service Unavailable**: Returns 503 Service Unavailable

## Configuration

### Backend Settings
```python
# settings.py
AI_ENGINE_URL = config('AI_ENGINE_URL', default='http://localhost:8001')
AI_ENGINE_TIMEOUT = config('AI_ENGINE_TIMEOUT', default=30, cast=int)
AI_ENGINE_RETRY_ATTEMPTS = config('AI_ENGINE_RETRY_ATTEMPTS', default=3, cast=int)
```

### AI Engine Settings
```python
# config.py
class Settings(BaseSettings):
    app_name: str = "Acurio AI Engine"
    version: str = "1.0.0"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8001
    
    # CORS settings
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = ["*"]
    cors_allow_headers: List[str] = ["*"]
```

### Environment Variables
```bash
# Backend
AI_ENGINE_URL=http://localhost:8001
AI_ENGINE_TIMEOUT=30
AI_ENGINE_RETRY_ATTEMPTS=3

# AI Engine
AI_ENGINE_HOST=0.0.0.0
AI_ENGINE_PORT=8001
AI_ENGINE_DEBUG=False
```

## Deployment

### Docker Compose
```yaml
# docker-compose.dev.yml
services:
  backend:
    build:
      context: .
      dockerfile: docker/Dockerfile.backend
    ports:
      - "8000:8000"
    environment:
      - AI_ENGINE_URL=http://ai-engine:8001
    depends_on:
      - ai-engine

  ai-engine:
    build:
      context: .
      dockerfile: docker/Dockerfile.ai-engine
    ports:
      - "8001:8001"
    environment:
      - AI_ENGINE_HOST=0.0.0.0
      - AI_ENGINE_PORT=8001
```

### Individual Services
```bash
# Start AI Engine
cd apps/ai_engine
python main.py

# Start Backend
cd apps/backend
python manage.py runserver 8000
```

### Production Deployment
```bash
# AI Engine with Gunicorn
cd apps/ai_engine
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8001

# Backend with Gunicorn
cd apps/backend
gunicorn backend.wsgi:application -w 4 -b 0.0.0.0:8000
```

## Monitoring & Logging

### Logging Configuration
```python
# AI Engine logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Backend logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'logs/ai_integration.log',
        },
    },
    'loggers': {
        'core.ai_helpers': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}
```

### Health Checks
```python
# AI Engine health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "reconcile": reconcile_service.is_loaded() if reconcile_service else False,
            "classify": classify_service.is_loaded() if classify_service else False,
            "forecast": forecast_service.is_loaded() if forecast_service else False,
            "anomaly": anomaly_service.is_loaded() if anomaly_service else False
        }
    }
```

### Metrics Collection
- **Request Count**: Number of AI engine calls
- **Response Time**: Average response time
- **Error Rate**: Percentage of failed requests
- **Success Rate**: Percentage of successful requests
- **Learning Data**: Feedback collection metrics

## Best Practices

### 1. Error Handling
- Always implement fallback mechanisms
- Use proper HTTP status codes
- Log errors with context
- Implement retry logic with exponential backoff

### 2. Performance
- Use async/await for I/O operations
- Implement request timeouts
- Cache frequently used data
- Use connection pooling

### 3. Security
- Validate all input data
- Use HTTPS in production
- Implement rate limiting
- Sanitize error messages

### 4. Monitoring
- Log all AI engine interactions
- Monitor response times
- Track error rates
- Set up alerts for failures

### 5. Testing
- Mock AI engine responses in tests
- Test error scenarios
- Validate data transformations
- Test timeout handling

## Troubleshooting

### Common Issues

#### 1. Connection Refused
```bash
# Check if AI engine is running
curl http://localhost:8001/health

# Check network connectivity
telnet localhost 8001
```

#### 2. Timeout Errors
```python
# Increase timeout in settings
AI_ENGINE_TIMEOUT = 60  # seconds
```

#### 3. CORS Issues
```python
# Update CORS settings in AI engine
cors_origins = ["http://localhost:3000", "http://localhost:8000"]
```

#### 4. Data Serialization Errors
```python
# Convert Decimal to float before sending
for transaction in bank_transactions:
    if 'amount' in transaction and transaction['amount']:
        transaction['amount'] = float(transaction['amount'])
```

### Debug Commands
```bash
# Check AI engine logs
docker logs ai-engine

# Check backend logs
tail -f logs/ai_integration.log

# Test AI engine directly
curl -X POST http://localhost:8001/reconcile-simple \
  -H "Content-Type: application/json" \
  -d '{"bank": [], "invoices": [], "bills": []}'
```

---

This documentation provides a comprehensive overview of how the AI engine is implemented separately and how it integrates with the Django backend. The microservices architecture allows for independent scaling, development, and deployment while maintaining loose coupling through well-defined HTTP APIs.
