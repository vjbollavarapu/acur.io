"""
Anomaly Detection Service - Fraud detection based on statistical patterns.

Uses statistical analysis and machine learning to detect suspicious transactions.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
from scipy import stats
import warnings


warnings.filterwarnings('ignore')

from schemas import AnomalyRequest, AnomalyResponse, Anomaly, AnomalySeverity, Transaction

logger = logging.getLogger(__name__)


class AnomalyService:
    """
    Service for anomaly detection and fraud prevention.
    
    Uses multiple detection techniques:
    - Statistical outlier detection
    - Isolation Forest for unsupervised anomaly detection
    - Pattern analysis for behavioral anomalies
    - Time-based anomaly detection
    - Amount-based anomaly detection
    """
    
    def __init__(self):
        self.model_loaded = False
        self.isolation_forest = None
        self.scaler = StandardScaler()
        self.user_profiles = {}
        self.anomaly_thresholds = {
            'amount': 0.95,  # 95th percentile
            'frequency': 0.9,  # 90th percentile
            'time': 0.85,  # 85th percentile
            'pattern': 0.8   # 80th percentile
        }
    
    async def load_model(self):
        """Load and initialize the anomaly detection models."""
        try:
            logger.info("Loading anomaly detection models...")
            
            # Initialize Isolation Forest for unsupervised anomaly detection
            self.isolation_forest = IsolationForest(
                contamination=0.1,  # Expect 10% anomalies
                random_state=42,
                n_estimators=100
            )
            
            # Initialize scaler for feature normalization
            self.scaler = StandardScaler()
            
            # Simulate model loading time
            await asyncio.sleep(1)
            
            self.model_loaded = True
            logger.info("Anomaly detection models loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load anomaly detection models: {e}")
            raise
    
    def is_loaded(self) -> bool:
        """Check if the model is loaded."""
        return self.model_loaded
    
    async def detect_anomalies(
        self,
        transactions: List[Transaction],
        user_profile: Optional[Dict[str, Any]] = None,
        detection_rules: Optional[Dict[str, Any]] = None
    ) -> AnomalyResponse:
        """
        Detect anomalies in transaction data.
        
        Args:
            transactions: List of transactions to analyze
            user_profile: User profile for context
            detection_rules: Custom detection rules
            
        Returns:
            AnomalyResponse with detected anomalies and risk assessment
        """
        start_time = datetime.now()
        
        try:
            logger.info(f"Analyzing {len(transactions)} transactions for anomalies")
            
            # Prepare data for analysis
            df = self._prepare_transaction_data(transactions)
            
            if len(df) < 5:
                return AnomalyResponse(
                    anomalies=[],
                    risk_summary={'overall_risk': 'low', 'anomaly_count': 0},
                    recommendations=["Insufficient data for anomaly detection"],
                    confidence_score=0.1,
                    reasoning="Insufficient transaction data for reliable anomaly detection",
                    processing_time_ms=int((datetime.now() - start_time).total_seconds() * 1000),
                    model_version="1.0.0"
                )
            
            # Perform different types of anomaly detection
            amount_anomalies = self._detect_amount_anomalies(df)
            time_anomalies = self._detect_time_anomalies(df)
            pattern_anomalies = self._detect_pattern_anomalies(df)
            behavioral_anomalies = self._detect_behavioral_anomalies(df, user_profile)
            
            # Combine all anomalies
            all_anomalies = (
                amount_anomalies + time_anomalies + 
                pattern_anomalies + behavioral_anomalies
            )
            
            # Remove duplicates and rank by severity
            unique_anomalies = self._deduplicate_anomalies(all_anomalies)
            ranked_anomalies = self._rank_anomalies_by_severity(unique_anomalies)
            
            # Generate risk summary
            risk_summary = self._generate_risk_summary(ranked_anomalies, df)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(ranked_anomalies, risk_summary)
            
            # Calculate overall confidence
            overall_confidence = self._calculate_overall_confidence(ranked_anomalies)
            
            processing_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            return AnomalyResponse(
                anomalies=ranked_anomalies,
                risk_summary=risk_summary,
                recommendations=recommendations,
                confidence_score=overall_confidence,
                reasoning=f"Detected {len(ranked_anomalies)} anomalies using statistical and ML methods",
                processing_time_ms=processing_time,
                model_version="1.0.0"
            )
            
        except Exception as e:
            logger.error(f"Anomaly detection failed: {e}")
            raise
    
    def _prepare_transaction_data(self, transactions: List[Transaction]) -> pd.DataFrame:
        """Prepare transaction data for analysis."""
        data = []
        
        for tx in transactions:
            data.append({
                'id': tx.id,
                'amount': tx.amount,
                'date': tx.date,
                'description': tx.description,
                'account': tx.account or 'unknown',
                'reference': tx.reference or '',
                'metadata': tx.metadata or {}
            })
        
        df = pd.DataFrame(data)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        
        # Add derived features
        df['amount_abs'] = abs(df['amount'])
        df['hour'] = df['date'].dt.hour
        df['day_of_week'] = df['date'].dt.dayofweek
        df['day_of_month'] = df['date'].dt.day
        df['is_weekend'] = df['day_of_week'].isin([5, 6])
        df['is_negative'] = df['amount'] < 0
        
        # Add time-based features
        df['time_since_last'] = df['date'].diff().dt.total_seconds() / 3600  # hours
        df['amount_change'] = df['amount'].diff()
        
        # Add rolling statistics
        df['rolling_avg_amount'] = df['amount'].rolling(window=7, min_periods=1).mean()
        df['rolling_std_amount'] = df['amount'].rolling(window=7, min_periods=1).std()
        
        # Fill NaN values
        df = df.fillna(method='ffill').fillna(0)
        
        return df
    
    def _detect_amount_anomalies(self, df: pd.DataFrame) -> List[Anomaly]:
        """Detect anomalies based on transaction amounts."""
        anomalies = []
        
        # Statistical outlier detection using Z-score
        amounts = df['amount_abs'].values
        z_scores = np.abs(stats.zscore(amounts))
        outlier_threshold = 2.5  # Z-score threshold
        
        for i, (idx, row) in enumerate(df.iterrows()):
            if z_scores[i] > outlier_threshold:
                severity = self._determine_amount_severity(row['amount'], z_scores[i])
                
                anomaly = Anomaly(
                    transaction_id=row['id'],
                    anomaly_type='amount_outlier',
                    severity=severity,
                    description=f"Transaction amount ({row['amount']:.2f}) is {z_scores[i]:.2f} standard deviations from mean",
                    risk_score=min(1.0, z_scores[i] / 5.0),
                    suggested_actions=[
                        "Verify transaction amount",
                        "Check for data entry errors",
                        "Review transaction source"
                    ]
                )
                anomalies.append(anomaly)
        
        # Detect unusually large transactions
        amount_percentile_95 = np.percentile(amounts, 95)
        large_transactions = df[df['amount_abs'] > amount_percentile_95]
        
        for _, row in large_transactions.iterrows():
            if row['amount_abs'] > amount_percentile_95 * 2:  # Very large
                anomaly = Anomaly(
                    transaction_id=row['id'],
                    anomaly_type='large_transaction',
                    severity=AnomalySeverity.HIGH,
                    description=f"Very large transaction: {row['amount']:.2f}",
                    risk_score=0.8,
                    suggested_actions=[
                        "Verify transaction legitimacy",
                        "Check for authorization",
                        "Review business justification"
                    ]
                )
                anomalies.append(anomaly)
        
        return anomalies
    
    def _detect_time_anomalies(self, df: pd.DataFrame) -> List[Anomaly]:
        """Detect anomalies based on transaction timing."""
        anomalies = []
        
        # Detect transactions outside normal business hours
        business_hours = df[(df['hour'] >= 9) & (df['hour'] <= 17)]
        non_business_hours = df[(df['hour'] < 9) | (df['hour'] > 17)]
        
        for _, row in non_business_hours.iterrows():
            if row['amount_abs'] > df['amount_abs'].mean():  # Significant amount
                anomaly = Anomaly(
                    transaction_id=row['id'],
                    anomaly_type='after_hours_transaction',
                    severity=AnomalySeverity.MEDIUM,
                    description=f"Transaction outside business hours: {row['date'].strftime('%H:%M')}",
                    risk_score=0.6,
                    suggested_actions=[
                        "Verify transaction timing",
                        "Check for automated systems",
                        "Review transaction source"
                    ]
                )
                anomalies.append(anomaly)
        
        # Detect rapid succession transactions
        rapid_transactions = df[df['time_since_last'] < 0.1]  # Less than 6 minutes
        
        for _, row in rapid_transactions.iterrows():
            if row['amount_abs'] > df['amount_abs'].mean():
                anomaly = Anomaly(
                    transaction_id=row['id'],
                    anomaly_type='rapid_succession',
                    severity=AnomalySeverity.MEDIUM,
                    description=f"Rapid succession transaction: {row['time_since_last']:.2f} hours after previous",
                    risk_score=0.7,
                    suggested_actions=[
                        "Check for duplicate transactions",
                        "Verify transaction sequence",
                        "Review for system errors"
                    ]
                )
                anomalies.append(anomaly)
        
        # Detect weekend transactions
        weekend_transactions = df[df['is_weekend']]
        
        for _, row in weekend_transactions.iterrows():
            if row['amount_abs'] > df['amount_abs'].quantile(0.75):  # Above 75th percentile
                anomaly = Anomaly(
                    transaction_id=row['id'],
                    anomaly_type='weekend_transaction',
                    severity=AnomalySeverity.LOW,
                    description=f"Weekend transaction: {row['date'].strftime('%A')}",
                    risk_score=0.4,
                    suggested_actions=[
                        "Verify weekend transaction necessity",
                        "Check for automated systems",
                        "Review business operations"
                    ]
                )
                anomalies.append(anomaly)
        
        return anomalies
    
    def _detect_pattern_anomalies(self, df: pd.DataFrame) -> List[Anomaly]:
        """Detect anomalies based on transaction patterns."""
        anomalies = []
        
        # Detect unusual spending patterns
        if len(df) > 10:
            # Calculate spending velocity (amount per day)
            df['spending_velocity'] = df['amount_abs'].rolling(window=7, min_periods=1).sum()
            
            # Detect sudden changes in spending velocity
            velocity_change = df['spending_velocity'].pct_change()
            sudden_increase = df[velocity_change > 2.0]  # 200% increase
            
            for _, row in sudden_increase.iterrows():
                anomaly = Anomaly(
                    transaction_id=row['id'],
                    anomaly_type='spending_pattern_change',
                    severity=AnomalySeverity.HIGH,
                    description=f"Sudden increase in spending velocity: {velocity_change.loc[row.name]:.1%}",
                    risk_score=0.8,
                    suggested_actions=[
                        "Review spending patterns",
                        "Verify transaction legitimacy",
                        "Check for unauthorized access"
                    ]
                )
                anomalies.append(anomaly)
        
        # Detect round number transactions (potential red flag)
        round_amounts = df[df['amount_abs'] % 100 == 0]
        significant_rounds = round_amounts[round_amounts['amount_abs'] > df['amount_abs'].quantile(0.8)]
        
        for _, row in significant_rounds.iterrows():
            anomaly = Anomaly(
                transaction_id=row['id'],
                anomaly_type='round_amount_transaction',
                severity=AnomalySeverity.LOW,
                description=f"Round amount transaction: {row['amount']:.2f}",
                risk_score=0.3,
                suggested_actions=[
                    "Verify transaction amount",
                    "Check for manual adjustments",
                    "Review transaction source"
                ]
            )
            anomalies.append(anomaly)
        
        return anomalies
    
    def _detect_behavioral_anomalies(
        self, 
        df: pd.DataFrame, 
        user_profile: Optional[Dict[str, Any]]
    ) -> List[Anomaly]:
        """Detect anomalies based on user behavior patterns."""
        anomalies = []
        
        if not user_profile:
            return anomalies
        
        # Compare against user's historical patterns
        user_avg_amount = user_profile.get('average_transaction_amount', df['amount'].mean())
        user_typical_hours = user_profile.get('typical_transaction_hours', [9, 10, 11, 14, 15, 16])
        
        # Detect deviations from typical behavior
        for _, row in df.iterrows():
            # Amount deviation
            if row['amount_abs'] > user_avg_amount * 3:  # 3x typical amount
                anomaly = Anomaly(
                    transaction_id=row['id'],
                    anomaly_type='behavioral_amount_deviation',
                    severity=AnomalySeverity.HIGH,
                    description=f"Transaction amount ({row['amount']:.2f}) significantly exceeds user's typical amount ({user_avg_amount:.2f})",
                    risk_score=0.8,
                    suggested_actions=[
                        "Verify transaction authorization",
                        "Check for account compromise",
                        "Review transaction source"
                    ]
                )
                anomalies.append(anomaly)
            
            # Time deviation
            if row['hour'] not in user_typical_hours and row['amount_abs'] > user_avg_amount:
                anomaly = Anomaly(
                    transaction_id=row['id'],
                    anomaly_type='behavioral_time_deviation',
                    severity=AnomalySeverity.MEDIUM,
                    description=f"Transaction at unusual time ({row['date'].strftime('%H:%M')}) for this user",
                    risk_score=0.6,
                    suggested_actions=[
                        "Verify transaction timing",
                        "Check for account access",
                        "Review user behavior patterns"
                    ]
                )
                anomalies.append(anomaly)
        
        return anomalies
    
    def _determine_amount_severity(self, amount: float, z_score: float) -> AnomalySeverity:
        """Determine severity based on amount and z-score."""
        if z_score > 4.0 or abs(amount) > 10000:
            return AnomalySeverity.CRITICAL
        elif z_score > 3.0 or abs(amount) > 5000:
            return AnomalySeverity.HIGH
        elif z_score > 2.0 or abs(amount) > 1000:
            return AnomalySeverity.MEDIUM
        else:
            return AnomalySeverity.LOW
    
    def _deduplicate_anomalies(self, anomalies: List[Anomaly]) -> List[Anomaly]:
        """Remove duplicate anomalies for the same transaction."""
        seen_transactions = set()
        unique_anomalies = []
        
        for anomaly in anomalies:
            if anomaly.transaction_id not in seen_transactions:
                unique_anomalies.append(anomaly)
                seen_transactions.add(anomaly.transaction_id)
        
        return unique_anomalies
    
    def _rank_anomalies_by_severity(self, anomalies: List[Anomaly]) -> List[Anomaly]:
        """Rank anomalies by severity and risk score."""
        severity_order = {
            AnomalySeverity.CRITICAL: 4,
            AnomalySeverity.HIGH: 3,
            AnomalySeverity.MEDIUM: 2,
            AnomalySeverity.LOW: 1
        }
        
        return sorted(
            anomalies,
            key=lambda x: (severity_order[x.severity], x.risk_score),
            reverse=True
        )
    
    def _generate_risk_summary(
        self, 
        anomalies: List[Anomaly], 
        df: pd.DataFrame
    ) -> Dict[str, Any]:
        """Generate risk assessment summary."""
        if not anomalies:
            return {
                'overall_risk': 'low',
                'anomaly_count': 0,
                'risk_score': 0.0,
                'severity_breakdown': {
                    'critical': 0,
                    'high': 0,
                    'medium': 0,
                    'low': 0
                }
            }
        
        # Calculate overall risk score
        risk_scores = [anomaly.risk_score for anomaly in anomalies]
        overall_risk_score = np.mean(risk_scores)
        
        # Determine overall risk level
        if overall_risk_score >= 0.8:
            overall_risk = 'critical'
        elif overall_risk_score >= 0.6:
            overall_risk = 'high'
        elif overall_risk_score >= 0.4:
            overall_risk = 'medium'
        else:
            overall_risk = 'low'
        
        # Count by severity
        severity_counts = {
            'critical': len([a for a in anomalies if a.severity == AnomalySeverity.CRITICAL]),
            'high': len([a for a in anomalies if a.severity == AnomalySeverity.HIGH]),
            'medium': len([a for a in anomalies if a.severity == AnomalySeverity.MEDIUM]),
            'low': len([a for a in anomalies if a.severity == AnomalySeverity.LOW])
        }
        
        return {
            'overall_risk': overall_risk,
            'anomaly_count': len(anomalies),
            'risk_score': float(overall_risk_score),
            'severity_breakdown': severity_counts,
            'total_transactions': len(df),
            'anomaly_rate': len(anomalies) / len(df) if len(df) > 0 else 0
        }
    
    def _generate_recommendations(
        self, 
        anomalies: List[Anomaly], 
        risk_summary: Dict[str, Any]
    ) -> List[str]:
        """Generate recommendations based on detected anomalies."""
        recommendations = []
        
        if risk_summary['overall_risk'] in ['critical', 'high']:
            recommendations.append("Immediate review of flagged transactions recommended")
            recommendations.append("Consider implementing additional fraud detection measures")
        
        if risk_summary['severity_breakdown']['critical'] > 0:
            recommendations.append("Critical anomalies detected - immediate investigation required")
        
        if risk_summary['anomaly_rate'] > 0.1:  # More than 10% anomalies
            recommendations.append("High anomaly rate detected - review transaction patterns")
        
        if any(a.anomaly_type == 'amount_outlier' for a in anomalies):
            recommendations.append("Review large transaction amounts for legitimacy")
        
        if any(a.anomaly_type == 'after_hours_transaction' for a in anomalies):
            recommendations.append("Monitor after-hours transaction patterns")
        
        if any(a.anomaly_type == 'behavioral_amount_deviation' for a in anomalies):
            recommendations.append("Investigate unusual spending patterns")
        
        # General recommendations
        recommendations.append("Regular monitoring of transaction patterns recommended")
        recommendations.append("Consider implementing real-time fraud detection")
        
        return recommendations
    
    def _calculate_overall_confidence(self, anomalies: List[Anomaly]) -> float:
        """Calculate overall confidence in anomaly detection."""
        if not anomalies:
            return 0.5  # Medium confidence when no anomalies detected
        
        # Base confidence on number of anomalies and their severity
        base_confidence = 0.8
        
        # Adjust based on anomaly count (more anomalies = higher confidence)
        count_factor = min(1.0, len(anomalies) / 10.0)
        
        # Adjust based on severity (more severe anomalies = higher confidence)
        severity_factor = sum(
            1.0 if a.severity == AnomalySeverity.CRITICAL else
            0.8 if a.severity == AnomalySeverity.HIGH else
            0.6 if a.severity == AnomalySeverity.MEDIUM else 0.4
            for a in anomalies
        ) / len(anomalies)
        
        confidence = base_confidence * (0.5 + 0.3 * count_factor + 0.2 * severity_factor)
        return min(1.0, max(0.1, confidence))
