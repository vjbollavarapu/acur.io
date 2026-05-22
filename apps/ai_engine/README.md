# AI Engine - Acurio AI Microservice

A FastAPI-based AI microservice for financial reconciliation, classification, forecasting, and anomaly detection.

## Features

- **Transaction Reconciliation**: ML-powered matching of bank transactions with invoices and receipts
- **Tax Classification**: NLP-based classification of transactions for tax purposes
- **Financial Forecasting**: Predictive models for tax and cashflow forecasting
- **Anomaly Detection**: Statistical and ML-based fraud detection
- **RESTful API**: Clean, documented API endpoints
- **CORS Support**: Ready for integration with Django backend
- **Health Monitoring**: Built-in health check endpoint

## Architecture

```
ai_engine/
├── main.py                 # FastAPI application entry point
├── schemas.py              # Pydantic request/response models
├── config.py               # Configuration settings
├── run.py                  # Startup scripts
├── requirements.txt        # Python dependencies
├── services/               # AI service modules
│   ├── reconcile.py        # Transaction reconciliation ML
│   ├── classify.py         # Tax classification NLP
│   ├── forecast.py         # Financial forecasting
│   └── anomaly.py          # Fraud detection
└── README.md               # This file
```

## API Endpoints

### Health Check
- `GET /health` - Service health status

### AI Services
- `POST /reconcile` - Transaction reconciliation
- `POST /classify` - Transaction classification
- `POST /forecast` - Financial forecasting
- `POST /anomaly` - Anomaly detection
- `POST /feedback` - User feedback submission

## Installation

### Prerequisites

- Python 3.8+
- pip or conda
- 4GB+ RAM (for ML models)

### Setup

1. **Navigate to the AI Engine directory:**
   ```bash
   cd apps/ai_engine
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download spaCy model (optional but recommended):**
   ```bash
   python -m spacy download en_core_web_sm
   ```

5. **Run the service:**
   ```bash
   # Development mode
   python run.py dev
   
   # Production mode
   python run.py prod
   ```

## Usage

### Starting the Service

```bash
# Development with auto-reload
python run.py dev

# Production mode
python run.py prod

# Direct uvicorn
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

### API Examples

#### Health Check
```bash
curl http://localhost:8001/health
```

#### Transaction Reconciliation
```bash
curl -X POST "http://localhost:8001/reconcile" \
  -H "Content-Type: application/json" \
  -d '{
    "bank_transactions": [
      {
        "id": "tx1",
        "amount": 1000.0,
        "date": "2024-01-15T10:00:00Z",
        "description": "Payment to ABC Corp",
        "bank_account": "acc1",
        "transaction_type": "debit"
      }
    ],
    "invoices": [
      {
        "id": "inv1",
        "amount": 1000.0,
        "date": "2024-01-15T09:00:00Z",
        "description": "Invoice from ABC Corp",
        "invoice_number": "INV-001",
        "vendor": "ABC Corp"
      }
    ],
    "receipts": []
  }'
```

#### Transaction Classification
```bash
curl -X POST "http://localhost:8001/classify" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_description": "Office supplies purchase",
    "amount": 250.0,
    "context": {"category": "business"}
  }'
```

#### Financial Forecasting
```bash
curl -X POST "http://localhost:8001/forecast" \
  -H "Content-Type: application/json" \
  -d '{
    "historical_data": [
      {
        "id": "tx1",
        "amount": 1000.0,
        "date": "2024-01-01T00:00:00Z",
        "description": "Revenue"
      }
    ],
    "forecast_period": 30,
    "forecast_type": "cashflow"
  }'
```

#### Anomaly Detection
```bash
curl -X POST "http://localhost:8001/anomaly" \
  -H "Content-Type: application/json" \
  -d '{
    "transactions": [
      {
        "id": "tx1",
        "amount": 10000.0,
        "date": "2024-01-15T02:00:00Z",
        "description": "Large transaction"
      }
    ],
    "user_profile": {
      "average_transaction_amount": 100.0,
      "typical_transaction_hours": [9, 10, 11, 14, 15, 16]
    }
  }'
```

## AI Services

### 1. Reconciliation Service (`services/reconcile.py`)

**Purpose**: Match bank transactions with invoices and receipts using ML.

**Features**:
- Text similarity matching using TF-IDF
- Amount matching with tolerance
- Date proximity analysis
- Pattern recognition
- Ensemble scoring

**Input**: Bank transactions, invoices, receipts, matching rules
**Output**: Matches with confidence scores and reasoning

### 2. Classification Service (`services/classify.py`)

**Purpose**: Classify transactions for tax purposes using NLP.

**Features**:
- spaCy for entity recognition
- Transformer models for semantic understanding
- TF-IDF with logistic regression
- Rule-based classification
- Ensemble methods

**Input**: Transaction description, amount, context
**Output**: Tax category, confidence breakdown, suggestions

### 3. Forecasting Service (`services/forecast.py`)

**Purpose**: Predict financial trends using time series analysis.

**Features**:
- Time series decomposition
- Machine learning regression
- Seasonal pattern detection
- Statistical confidence intervals
- Risk factor identification

**Input**: Historical data, forecast period, forecast type
**Output**: Forecasted values, confidence scores, recommendations

### 4. Anomaly Detection Service (`services/anomaly.py`)

**Purpose**: Detect suspicious transactions using statistical analysis.

**Features**:
- Statistical outlier detection
- Isolation Forest for unsupervised learning
- Behavioral pattern analysis
- Time-based anomaly detection
- Risk scoring

**Input**: Transactions, user profile, detection rules
**Output**: Anomalies with severity levels and recommendations

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Application settings
DEBUG=False
LOG_LEVEL=INFO

# Server settings
HOST=0.0.0.0
PORT=8001

# CORS settings
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# ML model settings
RECONCILE_CONFIDENCE_THRESHOLD=0.7
CLASSIFY_CONFIDENCE_THRESHOLD=0.6
FORECAST_CONFIDENCE_THRESHOLD=0.5
ANOMALY_CONFIDENCE_THRESHOLD=0.8

# Performance settings
MAX_CONCURRENT_REQUESTS=100
REQUEST_TIMEOUT=300

# External services
DJANGO_BACKEND_URL=http://localhost:8000
```

### Model Configuration

The AI Engine uses different ML models for different tasks:

- **Reconciliation**: TF-IDF + Cosine Similarity + Random Forest
- **Classification**: spaCy + Transformers + Logistic Regression
- **Forecasting**: Time Series Analysis + Random Forest + Linear Regression
- **Anomaly Detection**: Isolation Forest + Statistical Analysis

## Integration with Django Backend

### CORS Configuration

The AI Engine is configured to accept requests from the Django backend:

```python
# In Django settings
CORS_ALLOWED_ORIGINS = [
    "http://localhost:8001",  # AI Engine
]
```

### API Client Example

```python
# In Django views
import httpx

async def call_ai_service():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8001/reconcile",
            json={
                "bank_transactions": bank_txns,
                "invoices": invoices,
                "receipts": receipts
            }
        )
        return response.json()
```

## Performance Considerations

### Model Loading
- Models are loaded once at startup
- Caching is implemented for frequently used predictions
- Async processing for concurrent requests

### Memory Usage
- spaCy model: ~100MB
- Transformers model: ~500MB
- Total memory: ~1GB recommended

### Response Times
- Health check: <10ms
- Simple classification: <100ms
- Complex reconciliation: <500ms
- Forecasting: <1000ms

## Monitoring and Health Checks

### Health Endpoint
```bash
GET /health
```

Response:
```json
{
  "status": "healthy",
  "services": {
    "reconcile": true,
    "classify": true,
    "forecast": true,
    "anomaly": true
  },
  "message": "AI Engine is operational",
  "timestamp": "2024-01-15T10:00:00Z"
}
```

### Metrics
- Request count per endpoint
- Response time percentiles
- Model confidence scores
- Error rates

## Development

### Running Tests
```bash
pytest tests/
```

### Code Quality
```bash
# Format code
black .

# Lint code
flake8 .

# Type checking
mypy .
```

### Adding New Models

1. Create new service in `services/`
2. Add Pydantic schemas in `schemas.py`
3. Add endpoint in `main.py`
4. Update health check

## Deployment

### Docker
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8001

CMD ["python", "run.py", "prod"]
```

### Production Considerations
- Use multiple workers for high availability
- Implement proper logging and monitoring
- Set up health checks and alerts
- Consider model versioning
- Implement request rate limiting

## Troubleshooting

### Common Issues

1. **Model Loading Errors**
   - Check Python version (3.8+)
   - Verify all dependencies installed
   - Check available memory

2. **CORS Issues**
   - Verify CORS origins in config
   - Check Django backend URL

3. **Performance Issues**
   - Monitor memory usage
   - Check model loading times
   - Consider model optimization

### Logs
```bash
# View logs
tail -f logs/ai_engine.log

# Debug mode
python run.py dev
```

## License

This project is part of the Acurio platform and is licensed under the same terms.
