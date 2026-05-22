"""
Pydantic schemas for AI Engine request/response models.

Defines data models for all AI service endpoints with validation.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Dict, Any, Optional, Union
from datetime import datetime, date
from enum import Enum


# Enums
class ForecastType(str, Enum):
    TAX = "tax"
    CASHFLOW = "cashflow"
    REVENUE = "revenue"
    EXPENSES = "expenses"


class AnomalySeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TaxCategory(str, Enum):
    BUSINESS_INCOME = "business_income"
    SALES_TAX = "sales_tax"
    PAYROLL_TAX = "payroll_tax"
    PROPERTY_TAX = "property_tax"
    DEDUCTIBLE_EXPENSE = "deductible_expense"
    NON_DEDUCTIBLE_EXPENSE = "non_deductible_expense"
    CAPITAL_GAIN = "capital_gain"
    CAPITAL_LOSS = "capital_loss"
    OTHER = "other"


# Base models
class BaseResponse(BaseModel):
    """Base response model with common fields."""
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence score between 0 and 1")
    reasoning: str = Field(..., description="Human-readable explanation of the AI decision")
    processing_time_ms: Optional[int] = Field(None, description="Processing time in milliseconds")
    model_version: Optional[str] = Field(None, description="Version of the AI model used")


# Transaction models
class Transaction(BaseModel):
    """Base transaction model."""
    id: str = Field(..., description="Unique transaction identifier")
    amount: float = Field(..., description="Transaction amount")
    date: datetime = Field(..., description="Transaction date")
    description: str = Field(..., description="Transaction description")
    account: Optional[str] = Field(None, description="Account identifier")
    reference: Optional[str] = Field(None, description="Transaction reference")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional transaction metadata")


class BankTransaction(Transaction):
    """Bank transaction model."""
    bank_account: str = Field(..., description="Bank account identifier")
    transaction_type: str = Field(..., description="Type of bank transaction")
    balance: Optional[float] = Field(None, description="Account balance after transaction")


class Invoice(Transaction):
    """Invoice model."""
    invoice_number: str = Field(..., description="Invoice number")
    vendor: str = Field(..., description="Vendor name")
    due_date: Optional[date] = Field(None, description="Invoice due date")
    tax_amount: Optional[float] = Field(None, description="Tax amount on invoice")
    line_items: Optional[List[Dict[str, Any]]] = Field(None, description="Invoice line items")


class Receipt(Transaction):
    """Receipt model."""
    receipt_number: str = Field(..., description="Receipt number")
    merchant: str = Field(..., description="Merchant name")
    category: Optional[str] = Field(None, description="Expense category")
    tax_deductible: Optional[bool] = Field(None, description="Whether expense is tax deductible")


class MatchingRule(BaseModel):
    """Transaction matching rule."""
    rule_id: str = Field(..., description="Unique rule identifier")
    rule_type: str = Field(..., description="Type of matching rule")
    field_mappings: Dict[str, str] = Field(..., description="Field mappings for matching")
    tolerance: float = Field(0.0, ge=0.0, le=1.0, description="Matching tolerance")
    weight: float = Field(1.0, ge=0.0, le=1.0, description="Rule weight in matching algorithm")


class Match(BaseModel):
    """Transaction match result."""
    source_transaction_id: str = Field(..., description="Source transaction ID")
    target_transaction_id: str = Field(..., description="Target transaction ID")
    match_score: float = Field(..., ge=0.0, le=1.0, description="Match confidence score")
    match_reason: str = Field(..., description="Reason for the match")
    matching_criteria: Dict[str, Any] = Field(..., description="Criteria used for matching")


# Request models
class ReconcileRequest(BaseModel):
    """Request model for transaction reconciliation."""
    bank_transactions: List[BankTransaction] = Field(..., description="List of bank transactions")
    invoices: List[Invoice] = Field(..., description="List of invoices")
    receipts: List[Receipt] = Field(..., description="List of receipts")
    matching_rules: Optional[List[MatchingRule]] = Field(None, description="Custom matching rules")
    tenant_id: Optional[str] = Field(None, description="Tenant identifier for context")


class ClassifyRequest(BaseModel):
    """Request model for transaction classification."""
    transaction_description: str = Field(..., description="Transaction description to classify")
    amount: float = Field(..., description="Transaction amount")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context for classification")
    tenant_id: Optional[str] = Field(None, description="Tenant identifier for context")


class ForecastRequest(BaseModel):
    """Request model for financial forecasting."""
    historical_data: List[Transaction] = Field(..., description="Historical transaction data")
    forecast_period: int = Field(..., ge=1, le=365, description="Forecast period in days")
    forecast_type: ForecastType = Field(..., description="Type of forecast to generate")
    tenant_id: Optional[str] = Field(None, description="Tenant identifier for context")


class AnomalyRequest(BaseModel):
    """Request model for anomaly detection."""
    transactions: List[Transaction] = Field(..., description="Transactions to analyze")
    user_profile: Optional[Dict[str, Any]] = Field(None, description="User profile for context")
    detection_rules: Optional[Dict[str, Any]] = Field(None, description="Custom detection rules")
    tenant_id: Optional[str] = Field(None, description="Tenant identifier for context")


# Response models
class ReconcileResponse(BaseResponse):
    """Response model for transaction reconciliation."""
    matches: List[Match] = Field(..., description="List of transaction matches")
    unmatched_transactions: List[str] = Field(..., description="List of unmatched transaction IDs")
    reconciliation_summary: Dict[str, Any] = Field(..., description="Summary of reconciliation results")


class ClassifyResponse(BaseResponse):
    """Response model for transaction classification."""
    tax_category: TaxCategory = Field(..., description="Predicted tax category")
    confidence_breakdown: Dict[str, float] = Field(..., description="Confidence scores for each category")
    suggested_actions: List[str] = Field(..., description="Suggested actions based on classification")
    compliance_notes: Optional[str] = Field(None, description="Compliance-related notes")


class ForecastResponse(BaseResponse):
    """Response model for financial forecasting."""
    forecast_data: List[Dict[str, Any]] = Field(..., description="Forecasted data points")
    forecast_summary: Dict[str, Any] = Field(..., description="Summary of forecast results")
    risk_factors: List[str] = Field(..., description="Identified risk factors")
    recommendations: List[str] = Field(..., description="Recommendations based on forecast")


class Anomaly(BaseModel):
    """Anomaly detection result."""
    transaction_id: str = Field(..., description="Transaction ID with anomaly")
    anomaly_type: str = Field(..., description="Type of anomaly detected")
    severity: AnomalySeverity = Field(..., description="Severity level of anomaly")
    description: str = Field(..., description="Description of the anomaly")
    risk_score: float = Field(..., ge=0.0, le=1.0, description="Risk score for the anomaly")
    suggested_actions: List[str] = Field(..., description="Suggested actions to address anomaly")


class AnomalyResponse(BaseResponse):
    """Response model for anomaly detection."""
    anomalies: List[Anomaly] = Field(..., description="List of detected anomalies")
    risk_summary: Dict[str, Any] = Field(..., description="Summary of risk assessment")
    recommendations: List[str] = Field(..., description="General recommendations")


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str = Field(..., description="Overall health status")
    services: Dict[str, bool] = Field(..., description="Status of individual services")
    message: str = Field(..., description="Health status message")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")


# Validation methods for existing request classes
def validate_reconcile_request(cls, v):
    """Validate reconcile request data."""
    if not v.bank_transactions and not v.invoices and not v.receipts:
        raise ValueError("At least one transaction list must be provided")
    return v


def validate_classify_request(cls, v):
    """Validate classify request data."""
    if not v.transaction_description.strip():
        raise ValueError("Transaction description cannot be empty")
    if v.amount <= 0:
        raise ValueError("Transaction amount must be positive")
    return v


def validate_forecast_request(cls, v):
    """Validate forecast request data."""
    if len(v.historical_data) < 30:
        raise ValueError("At least 30 days of historical data required for forecasting")
    return v


def validate_anomaly_request(cls, v):
    """Validate anomaly request data."""
    if len(v.transactions) < 5:
        raise ValueError("At least 5 transactions required for anomaly detection")
    return v


# Feedback schemas
class FeedbackRequest(BaseModel):
    """Request schema for user feedback submission."""
    user_id: str = Field(..., description="User ID who submitted feedback")
    tenant_id: str = Field(..., description="Tenant ID for context")
    feedback_type: str = Field(..., description="Type of feedback (correction, improvement, etc.)")
    model_prediction: Dict[str, Any] = Field(..., description="Original model prediction")
    user_correction: Dict[str, Any] = Field(..., description="User's correction or feedback")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Model confidence score")
    reasoning: str = Field(..., description="AI reasoning for the prediction")
    additional_notes: Optional[str] = Field(None, description="Additional user notes")


class FeedbackResponse(BaseModel):
    """Response schema for feedback submission."""
    status: str = Field(..., description="Submission status")
    message: str = Field(..., description="Response message")
    feedback_id: str = Field(..., description="Unique feedback identifier")
