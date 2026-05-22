"""
AI Engine - FastAPI microservice for Acurio AI services.

Provides ML models for reconciliation, classification, forecasting, and anomaly detection.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import logging
from typing import Dict, Any
import asyncio
from contextlib import asynccontextmanager
import pandas as pd

from schemas import (
    ReconcileRequest, ReconcileResponse,
    ClassifyRequest, ClassifyResponse,
    ForecastRequest, ForecastResponse,
    AnomalyRequest, AnomalyResponse,
    HealthResponse, FeedbackRequest, FeedbackResponse
)
from services.reconcile import ReconcileService
from services.classify import ClassifyService
from services.forecast import ForecastService
from services.anomaly import AnomalyService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global service instances
reconcile_service = None
classify_service = None
forecast_service = None
anomaly_service = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown."""
    global reconcile_service, classify_service, forecast_service, anomaly_service
    
    logger.info("Starting AI Engine services...")
    
    try:
        # Initialize services
        reconcile_service = ReconcileService()
        classify_service = ClassifyService()
        forecast_service = ForecastService()
        anomaly_service = AnomalyService()
        
        # Load models (this might take some time)
        await asyncio.gather(
            reconcile_service.load_model(),
            classify_service.load_model(),
            forecast_service.load_model(),
            anomaly_service.load_model()
        )
        
        logger.info("All AI services initialized successfully")
        yield
        
    except Exception as e:
        logger.error(f"Failed to initialize AI services: {e}")
        raise
    finally:
        logger.info("Shutting down AI Engine services...")


# Create FastAPI app
app = FastAPI(
    title="Acurio AI Engine",
    description="AI microservice for financial reconciliation, classification, forecasting, and anomaly detection",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Frontend
        "http://localhost:8000",  # Django backend
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.post("/feedback/learn")
async def learn_from_feedback(feedback_data: Dict[str, Any]):
    """
    Learn from user feedback to improve AI recommendations.
    
    Stores feedback data in learning.jsonl and updates learning statistics.
    """
    try:
        import json
        import os
        from datetime import datetime
        
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Append feedback to learning.jsonl
        learning_file = "data/learning.jsonl"
        with open(learning_file, "a") as f:
            f.write(json.dumps(feedback_data) + "\n")
        
        # Update learning statistics
        stats_file = "data/learning_stats.json"
        stats = {}
        
        if os.path.exists(stats_file):
            with open(stats_file, "r") as f:
                stats = json.load(f)
        
        # Update counts
        tenant_id = feedback_data.get("tenant_id", "unknown")
        if tenant_id not in stats:
            stats[tenant_id] = {
                "total_feedback": 0,
                "helpful_count": 0,
                "categories": {},
                "last_updated": None
            }
        
        stats[tenant_id]["total_feedback"] += 1
        if feedback_data.get("helpful", False):
            stats[tenant_id]["helpful_count"] += 1
        
        # Update category counts
        signals = feedback_data.get("signals", {})
        for signal_name, signal_value in signals.items():
            if signal_name not in stats[tenant_id]["categories"]:
                stats[tenant_id]["categories"][signal_name] = {
                    "count": 0,
                    "total_value": 0.0,
                    "avg_value": 0.0
                }
            
            stats[tenant_id]["categories"][signal_name]["count"] += 1
            stats[tenant_id]["categories"][signal_name]["total_value"] += float(signal_value)
            stats[tenant_id]["categories"][signal_name]["avg_value"] = (
                stats[tenant_id]["categories"][signal_name]["total_value"] / 
                stats[tenant_id]["categories"][signal_name]["count"]
            )
        
        stats[tenant_id]["last_updated"] = datetime.now().isoformat()
        
        # Save updated stats
        with open(stats_file, "w") as f:
            json.dump(stats, f, indent=2)
        
        logger.info(f"Feedback learning data saved for tenant {tenant_id}")
        
        return {"ok": True, "message": "Feedback learned successfully"}
        
    except Exception as e:
        logger.error(f"Error learning from feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to learn from feedback: {str(e)}")


@app.post("/models/retrain")
async def retrain_model(retrain_data: Dict[str, Any]):
    """
    Retrain AI model based on accumulated feedback.
    
    For now, updates thresholds and parameters based on feedback patterns.
    """
    try:
        import json
        import os
        
        tenant_id = retrain_data.get("tenant_id")
        feedback_count = retrain_data.get("feedback_count", 0)
        helpful_ratio = retrain_data.get("helpful_ratio", 0.0)
        
        # Load current parameters
        params_file = "data/params.json"
        params = {
            "confidence_threshold": 0.7,
            "impact_thresholds": {
                "high": 0.8,
                "medium": 0.6,
                "low": 0.4
            },
            "category_weights": {
                "Cashflow": 1.0,
                "Compliance": 1.0,
                "Ops": 1.0
            },
            "last_updated": None
        }
        
        if os.path.exists(params_file):
            with open(params_file, "r") as f:
                params = json.load(f)
        
        # Adjust parameters based on feedback
        if feedback_count > 10:  # Only adjust if we have enough feedback
            # Adjust confidence threshold based on helpful ratio
            if helpful_ratio < 0.5:  # Low helpful ratio
                params["confidence_threshold"] = min(0.9, params["confidence_threshold"] + 0.05)
            elif helpful_ratio > 0.8:  # High helpful ratio
                params["confidence_threshold"] = max(0.5, params["confidence_threshold"] - 0.05)
            
            # Adjust impact thresholds
            if helpful_ratio < 0.4:
                params["impact_thresholds"]["high"] = min(0.95, params["impact_thresholds"]["high"] + 0.05)
                params["impact_thresholds"]["medium"] = min(0.85, params["impact_thresholds"]["medium"] + 0.05)
            elif helpful_ratio > 0.7:
                params["impact_thresholds"]["high"] = max(0.7, params["impact_thresholds"]["high"] - 0.05)
                params["impact_thresholds"]["medium"] = max(0.5, params["impact_thresholds"]["medium"] - 0.05)
        
        # Update timestamp
        from datetime import datetime
        params["last_updated"] = datetime.now().isoformat()
        
        # Save updated parameters
        with open(params_file, "w") as f:
            json.dump(params, f, indent=2)
        
        logger.info(f"Model retrained for tenant {tenant_id} with {feedback_count} feedback entries")
        
        return {
            "ok": True,
            "message": "Model retrained successfully",
            "parameters_updated": {
                "confidence_threshold": params["confidence_threshold"],
                "impact_thresholds": params["impact_thresholds"]
            },
            "new_helpful_ratio": helpful_ratio,
            "feedback_count": feedback_count
        }
        
    except Exception as e:
        logger.error(f"Error retraining model: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrain model: {str(e)}")


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint for monitoring."""
    try:
        # Check if all services are loaded
        services_status = {
            "reconcile": reconcile_service is not None and reconcile_service.is_loaded(),
            "classify": classify_service is not None and classify_service.is_loaded(),
            "forecast": forecast_service is not None and forecast_service.is_loaded(),
            "anomaly": anomaly_service is not None and anomaly_service.is_loaded()
        }
        
        all_healthy = all(services_status.values())
        
        return HealthResponse(
            status="healthy" if all_healthy else "degraded",
            services=services_status,
            message="AI Engine is operational" if all_healthy else "Some services are not loaded"
        )
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            services={},
            message=f"Health check failed: {str(e)}"
        )


@app.post("/reconcile", response_model=ReconcileResponse)
async def reconcile_transactions(request: ReconcileRequest):
    """
    Reconcile transactions using ML models.
    
    Matches bank transactions with invoices and receipts using machine learning.
    """
    matches = match_transactions(pd.DataFrame(request.bank_transactions), pd.DataFrame(request.invoices))
    try:
        if not reconcile_service or not reconcile_service.is_loaded():
            raise HTTPException(status_code=503, detail="Reconciliation service not available")
        
        result = await reconcile_service.reconcile(
            bank_transactions=request.bank_transactions,
            invoices=request.invoices,
            receipts=request.receipts,
            matching_rules=request.matching_rules
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Reconciliation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Reconciliation failed: {str(e)}")


@app.post("/reconcile-simple")
def reconcile_transactions_simple(data: dict):
    """
    Simple reconciliation endpoint for matching bank transactions with invoices and bills.
    
    Uses basic matching logic based on amount similarity and reference matching.
    """
    import pandas as pd
    
    try:
        bank = pd.DataFrame(data["bank"])
        invoices = pd.DataFrame(data["invoices"])
        bills = pd.DataFrame(data["bills"])

        matches, unmatched_bank, unmatched_invoices, unmatched_bills = [], [], [], []
        threshold = data.get("threshold", 0.8)

        for _, b in bank.iterrows():
            best_match = None
            best_score = 0
            match_type = None
            
            # Check invoices
            for _, inv in invoices.iterrows():
                score = 1 - abs(b["amount"] - inv["amount"]) / max(abs(b["amount"]), 1)
                if inv["invoice_no"] in b["reference_no"] or inv["customer"].lower() in b["description"].lower():
                    score += 0.2
                if score > best_score:
                    best_score = score
                    best_match = inv
                    match_type = "invoice"
            
            # Check bills
            for _, bill in bills.iterrows():
                score = 1 - abs(b["amount"] - bill["amount"]) / max(abs(b["amount"]), 1)
                if bill["bill_no"] in b["reference_no"] or bill["vendor"].lower() in b["description"].lower():
                    score += 0.2
                if score > best_score:
                    best_score = score
                    best_match = bill
                    match_type = "bill"
            
            if best_score >= threshold and best_match is not None:
                match_data = {
                    "bank_ref": b["reference_no"],
                    "amount": b["amount"],
                    "score": round(best_score, 2),
                    "reason": "Matched on amount and reference"
                }
                
                if match_type == "invoice":
                    match_data["invoice_no"] = best_match["invoice_no"]
                    match_data["customer"] = best_match["customer"]
                elif match_type == "bill":
                    match_data["bill_no"] = best_match["bill_no"]
                    match_data["vendor"] = best_match["vendor"]
                
                matches.append(match_data)
            else:
                unmatched_bank.append(b.to_dict())

        return {
            "matches": matches,
            "unmatched_bank": unmatched_bank,
            "summary": {"match_rate": len(matches)/len(bank) if len(bank) else 0}
        }
        
    except Exception as e:
        logger.error(f"Simple reconciliation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Reconciliation failed: {str(e)}")


@app.post("/classify", response_model=ClassifyResponse)
async def classify_transaction(request: ClassifyRequest):
    """
    Classify transactions for tax purposes using NLP.
    
    Uses spaCy or transformer models to classify transaction descriptions.
    """
    try:
        if not classify_service or not classify_service.is_loaded():
            raise HTTPException(status_code=503, detail="Classification service not available")
        
        result = await classify_service.classify(
            transaction_description=request.transaction_description,
            amount=request.amount,
            context=request.context
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Classification failed: {e}")
        raise HTTPException(status_code=500, detail=f"Classification failed: {str(e)}")


@app.post("/forecast", response_model=ForecastResponse)
async def forecast_financials(request: ForecastRequest):
    """
    Generate financial forecasts using predictive models.
    
    Predicts tax obligations and cashflow based on historical data.
    """
    try:
        if not forecast_service or not forecast_service.is_loaded():
            raise HTTPException(status_code=503, detail="Forecast service not available")
        
        result = await forecast_service.forecast(
            historical_data=request.historical_data,
            forecast_period=request.forecast_period,
            forecast_type=request.forecast_type
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Forecasting failed: {e}")
        raise HTTPException(status_code=500, detail=f"Forecasting failed: {str(e)}")


@app.post("/anomaly", response_model=AnomalyResponse)
async def detect_anomalies(request: AnomalyRequest):
    """
    Detect anomalies and potential fraud using statistical models.
    
    Analyzes transaction patterns to identify suspicious activities.
    """
    try:
        if not anomaly_service or not anomaly_service.is_loaded():
            raise HTTPException(status_code=503, detail="Anomaly detection service not available")
        
        result = await anomaly_service.detect_anomalies(
            transactions=request.transactions,
            user_profile=request.user_profile,
            detection_rules=request.detection_rules
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Anomaly detection failed: {e}")
        raise HTTPException(status_code=500, detail=f"Anomaly detection failed: {str(e)}")


@app.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest):
    """
    Submit user feedback for AI model improvement.
    
    Stores feedback data for model retraining and improvement.
    """
    try:
        import json
        import os
        from datetime import datetime
        
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Prepare feedback data
        feedback_data = {
            "timestamp": datetime.now().isoformat(),
            "user_id": request.user_id,
            "tenant_id": request.tenant_id,
            "feedback_type": request.feedback_type,
            "model_prediction": request.model_prediction,
            "user_correction": request.user_correction,
            "confidence_score": request.confidence_score,
            "reasoning": request.reasoning,
            "additional_notes": request.additional_notes
        }
        
        # Append to feedback log file
        with open("data/feedback.jsonl", "a") as f:
            f.write(json.dumps(feedback_data) + "\n")
        
        logger.info(f"Feedback received from user {request.user_id} for tenant {request.tenant_id}")
        
        return FeedbackResponse(
            status="success",
            message="Feedback submitted successfully",
            feedback_id=f"fb_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{request.user_id}"
        )
        
    except Exception as e:
        logger.error(f"Feedback submission failed: {e}")
        raise HTTPException(status_code=500, detail=f"Feedback submission failed: {str(e)}")


@app.post("/tax/compliance")
def tax_compliance(data: dict):
    """
    Tax compliance analysis endpoint.
    
    Analyzes trial balance data for tax compliance metrics and anomalies.
    """
    try:
        # Convert trial balance data to DataFrame
        tb = pd.DataFrame(data["trial_balance"])
        
        results = []
        
        # Calculate estimated GST payable
        total_taxable_sales = tb[tb["account_name"].str.contains("Sales", case=False)]["credit"].sum()
        total_taxable_purchases = tb[tb["account_name"].str.contains("Expense|Purchase", case=False)]["debit"].sum()
        estimated_gst = round((total_taxable_sales - total_taxable_purchases) * 0.06, 2)
        results.append({"metric": "Estimated GST Payable", "value": estimated_gst})
        
        # Detect anomalies
        if abs(tb["debit"].sum() - tb["credit"].sum()) > 1:
            results.append({"metric": "Ledger Imbalance", "value": "Debits and credits do not match"})
        
        return {
            "compliance_summary": results, 
            "confidence_score": 0.95
        }
        
    except Exception as e:
        logger.error(f"Tax compliance analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Tax compliance analysis failed: {str(e)}")


@app.post("/tax/forecast")
def forecast_tax(data: dict):
    """
    Tax forecast endpoint.
    
    Predicts next month's tax liability using moving averages on historical data.
    """
    try:
        import pandas as pd
        
        amounts = data.get("historical_liabilities", [])
        if len(amounts) < 3:
            return {"message": "Not enough data", "confidence_score": 0.0}

        df = pd.Series(amounts)
        ma3 = df.rolling(window=3).mean().iloc[-1]
        ma6 = df.rolling(window=min(6, len(df))).mean().iloc[-1]
        next_month = round((ma3 + ma6) / 2, 2)

        reasoning = f"Predicted using moving averages on {len(df)} months of liabilities."
        return {
            "next_month": float(next_month),
            "ma3": float(ma3),
            "ma6": float(ma6),
            "reasoning": reasoning,
            "confidence_score": 0.9
        }
        
    except Exception as e:
        logger.error(f"Tax forecast failed: {e}")
        raise HTTPException(status_code=500, detail=f"Tax forecast failed: {str(e)}")


@app.post("/anomalies/detect")
def detect_anomalies(data: dict):
    """
    Anomaly detection endpoint.
    
    Detects outliers in financial data using statistical methods.
    """
    try:
        import numpy as np
        
        anomalies = []
        sources = data.keys()

        for src in sources:
            arr = np.array(data[src])
            mean = np.mean(arr)
            std = np.std(arr)
            for i, v in enumerate(arr):
                if abs(v - mean) > 2 * std:
                    anomalies.append({
                        "source": src,
                        "index": i,
                        "value": float(v),
                        "mean": round(mean, 2),
                        "std": round(std, 2),
                        "reason": f"Outlier detected in {src}"
                    })

        return {"anomalies": anomalies, "count": len(anomalies), "confidence_score": 0.85}
        
    except Exception as e:
        logger.error(f"Anomaly detection failed: {e}")
        raise HTTPException(status_code=500, detail=f"Anomaly detection failed: {str(e)}")


@app.post("/advisory/recommend")
def advisory_recommend(data: dict):
    """
    Input (example structure):
    {
      "reconciliation": {"match_rate": 0.83, "unmatched_bank": 6, "unmatched_invoices": 4},
      "compliance": {"estimated_gst": 4200.0, "imbalance_flag": false},
      "forecast": {"history":[3000, 3500, 4100, 3800, 4200, 4400], "next_month": 4300},
      "financial_kpis": {"cash_in": 58000, "cash_out": 60500}
    }
    """
    recs = []

    # Simple risk + impact scoring
    def score(importance: float, confidence: float) -> float:
        return round(min(1.0, importance * 0.6 + confidence * 0.4), 2)

    # Cashflow health
    cash_in = data.get("financial_kpis", {}).get("cash_in", 0)
    cash_out = data.get("financial_kpis", {}).get("cash_out", 0)
    if cash_out > cash_in:
      recs.append({
        "category": "Cashflow",
        "title": "Net outflow detected",
        "recommendation": "Negotiate extended payment terms with top 3 vendors and accelerate receivables on invoices > 30 days.",
        "confidence": score(0.8, 0.8),
        "impact": "HIGH",
        "meta": {"cash_in": cash_in, "cash_out": cash_out}
      })

    # Reconciliation quality
    recon = data.get("reconciliation", {})
    mr = recon.get("match_rate", 0)
    if mr < 0.9:
      recs.append({
        "category": "Ops",
        "title": "Reconciliation match rate below target",
        "recommendation": "Review unmatched bank and invoice items. Enable auto-rules for frequent payees to raise match rate above 95%.",
        "confidence": score(0.7, 0.75),
        "impact": "MEDIUM",
        "meta": {"match_rate": mr, "unmatched_bank": recon.get("unmatched_bank", 0)}
      })

    # Compliance readiness
    comp = data.get("compliance", {})
    if comp.get("imbalance_flag"):
      recs.append({
        "category": "Compliance",
        "title": "Ledger imbalance detected",
        "recommendation": "Investigate TB imbalance before BAS filing. Re-run AI ledger check after fixes.",
        "confidence": score(0.9, 0.8),
        "impact": "HIGH",
        "meta": {}
      })

    # Tax forecast preparedness
    f = data.get("forecast", {})
    if f.get("next_month"):
      recs.append({
        "category": "Compliance",
        "title": "Upcoming GST/VAT liability forecast",
        "recommendation": "Set aside cash reserve to cover next month's estimated liability; consider deferring non-critical capex.",
        "confidence": score(0.6, 0.9),
        "impact": "MEDIUM",
        "meta": {"next_month": f["next_month"]}
      })

    return {"insights": recs, "count": len(recs), "reasoning": "Rule-based advisory seeded with risk & impact scoring."}


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Acurio AI Engine",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "reconcile": "/reconcile",
            "reconcile-simple": "/reconcile-simple",
            "classify": "/classify",
            "forecast": "/forecast",
            "anomaly": "/anomaly",
            "anomalies-detect": "/anomalies/detect",
            "feedback": "/feedback",
            "tax-compliance": "/tax/compliance",
            "tax-forecast": "/tax/forecast",
            "advisory-recommend": "/advisory/recommend"
        }
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )
