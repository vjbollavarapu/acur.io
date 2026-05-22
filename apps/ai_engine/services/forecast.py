"""
Forecasting Service - Predictive models for tax and cashflow forecasting.

Uses time series analysis and machine learning for financial predictions.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error
import warnings
warnings.filterwarnings('ignore')
from fastapi import APIRouter
import json

from schemas import ForecastRequest, ForecastResponse, ForecastType, Transaction

logger = logging.getLogger(__name__)

app = APIRouter()


class ForecastService:
    """
    Service for predictive financial forecasting.
    
    Uses multiple forecasting techniques:
    - Time series analysis for trend detection
    - Machine learning for pattern recognition
    - Seasonal decomposition for cyclical patterns
    - Statistical models for confidence intervals
    """
    
    def __init__(self):
        self.model_loaded = False
        self.tax_model = None
        self.cashflow_model = None
        self.revenue_model = None
        self.expense_model = None
        self.scaler = StandardScaler()
        self.feature_columns = []
    
    async def load_model(self):
        """Load and initialize the forecasting models."""
        try:
            logger.info("Loading forecasting models...")
            
            # Initialize different models for different forecast types
            self.tax_model = RandomForestRegressor(
                n_estimators=100,
                random_state=42,
                max_depth=10
            )
            
            self.cashflow_model = RandomForestRegressor(
                n_estimators=100,
                random_state=42,
                max_depth=10
            )
            
            self.revenue_model = LinearRegression()
            self.expense_model = LinearRegression()
            
            # Define feature columns for ML models
            self.feature_columns = [
                'amount', 'day_of_week', 'day_of_month', 'month', 'quarter',
                'is_weekend', 'is_month_end', 'is_quarter_end', 'is_year_end',
                'rolling_avg_7d', 'rolling_avg_30d', 'rolling_std_7d',
                'trend_7d', 'trend_30d', 'seasonal_factor'
            ]
            
            # Simulate model loading time
            await asyncio.sleep(1)
            
            self.model_loaded = True
            logger.info("Forecasting models loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load forecasting models: {e}")
            raise
    
    def is_loaded(self) -> bool:
        """Check if the model is loaded."""
        return self.model_loaded
    
    async def forecast(
        self,
        historical_data: List[Transaction],
        forecast_period: int,
        forecast_type: ForecastType
    ) -> ForecastResponse:
        """
        Generate financial forecasts.
        
        Args:
            historical_data: Historical transaction data
            forecast_period: Number of days to forecast
            forecast_type: Type of forecast (tax, cashflow, revenue, expenses)
            
        Returns:
            ForecastResponse with predictions and confidence
        """
        start_time = datetime.now()
        
        try:
            logger.info(f"Generating {forecast_type.value} forecast for {forecast_period} days")
            
            # Prepare data for forecasting
            df = self._prepare_historical_data(historical_data)
            
            if len(df) < 30:
                raise ValueError("Insufficient historical data for forecasting")
            
            # Generate forecast based on type
            if forecast_type == ForecastType.TAX:
                forecast_data, confidence = await self._forecast_tax(df, forecast_period)
            elif forecast_type == ForecastType.CASHFLOW:
                forecast_data, confidence = await self._forecast_cashflow(df, forecast_period)
            elif forecast_type == ForecastType.REVENUE:
                forecast_data, confidence = await self._forecast_revenue(df, forecast_period)
            elif forecast_type == ForecastType.EXPENSES:
                forecast_data, confidence = await self._forecast_expenses(df, forecast_period)
            else:
                raise ValueError(f"Unsupported forecast type: {forecast_type}")
            
            # Generate summary and recommendations
            summary = self._generate_forecast_summary(forecast_data, forecast_type)
            risk_factors = self._identify_risk_factors(df, forecast_data)
            recommendations = self._generate_recommendations(forecast_data, risk_factors)
            
            processing_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            return ForecastResponse(
                forecast_data=forecast_data,
                forecast_summary=summary,
                risk_factors=risk_factors,
                recommendations=recommendations,
                confidence_score=confidence,
                reasoning=f"Generated {forecast_type.value} forecast using time series analysis and ML models",
                processing_time_ms=processing_time,
                model_version="1.0.0"
            )
            
        except Exception as e:
            logger.error(f"Forecasting failed: {e}")
            raise
    
    def _prepare_historical_data(self, transactions: List[Transaction]) -> pd.DataFrame:
        """Prepare historical data for forecasting."""
        data = []
        
        for tx in transactions:
            data.append({
                'date': tx.date,
                'amount': tx.amount,
                'description': tx.description,
                'type': getattr(tx, 'transaction_type', 'unknown')
            })
        
        df = pd.DataFrame(data)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        
        # Add time-based features
        df['day_of_week'] = df['date'].dt.dayofweek
        df['day_of_month'] = df['date'].dt.day
        df['month'] = df['date'].dt.month
        df['quarter'] = df['date'].dt.quarter
        df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
        df['is_month_end'] = (df['day_of_month'] >= 28).astype(int)
        df['is_quarter_end'] = df['month'].isin([3, 6, 9, 12]).astype(int)
        df['is_year_end'] = (df['month'] == 12).astype(int)
        
        # Add rolling statistics
        df['rolling_avg_7d'] = df['amount'].rolling(window=7, min_periods=1).mean()
        df['rolling_avg_30d'] = df['amount'].rolling(window=30, min_periods=1).mean()
        df['rolling_std_7d'] = df['amount'].rolling(window=7, min_periods=1).std()
        
        # Add trend features
        df['trend_7d'] = df['amount'].rolling(window=7, min_periods=1).apply(
            lambda x: np.polyfit(range(len(x)), x, 1)[0] if len(x) > 1 else 0
        )
        df['trend_30d'] = df['amount'].rolling(window=30, min_periods=1).apply(
            lambda x: np.polyfit(range(len(x)), x, 1)[0] if len(x) > 1 else 0
        )
        
        # Add seasonal factors
        df['seasonal_factor'] = self._calculate_seasonal_factor(df)
        
        # Fill NaN values
        df = df.fillna(method='ffill').fillna(0)
        
        return df
    
    def _calculate_seasonal_factor(self, df: pd.DataFrame) -> pd.Series:
        """Calculate seasonal factors for the data."""
        # Simple seasonal factor based on month
        monthly_avg = df.groupby(df['date'].dt.month)['amount'].mean()
        overall_avg = df['amount'].mean()
        seasonal_factors = monthly_avg / overall_avg
        
        return df['date'].dt.month.map(seasonal_factors)
    
    async def _forecast_tax(self, df: pd.DataFrame, forecast_period: int) -> Tuple[List[Dict[str, Any]], float]:
        """Forecast tax obligations."""
        try:
            # Filter for tax-related transactions
            tax_keywords = ['tax', 'vat', 'gst', 'duty', 'levy', 'assessment']
            tax_df = df[df['description'].str.lower().str.contains('|'.join(tax_keywords), na=False)]
            
            if len(tax_df) < 10:
                # Use all transactions if insufficient tax data
                tax_df = df
            
            # Prepare features for ML model
            X, y = self._prepare_ml_features(tax_df)
            
            if len(X) < 5:
                # Fallback to simple trend analysis
                return self._simple_trend_forecast(df, forecast_period, 'tax')
            
            # Train model
            self.tax_model.fit(X, y)
            
            # Generate forecast
            forecast_data = []
            last_date = df['date'].max()
            
            for i in range(forecast_period):
                forecast_date = last_date + timedelta(days=i+1)
                
                # Create features for forecast date
                features = self._create_forecast_features(forecast_date, df)
                
                # Predict amount
                predicted_amount = self.tax_model.predict([features])[0]
                
                # Calculate confidence based on model performance
                confidence = min(0.9, max(0.1, 1.0 - abs(predicted_amount - df['amount'].mean()) / df['amount'].std()))
                
                forecast_data.append({
                    'date': forecast_date.isoformat(),
                    'predicted_amount': float(predicted_amount),
                    'confidence': float(confidence),
                    'category': 'tax_obligation',
                    'description': f'Predicted tax obligation for {forecast_date.strftime("%Y-%m-%d")}'
                })
            
            overall_confidence = np.mean([item['confidence'] for item in forecast_data])
            return forecast_data, float(overall_confidence)
            
        except Exception as e:
            logger.warning(f"Tax forecasting failed: {e}")
            return self._simple_trend_forecast(df, forecast_period, 'tax')
    
    async def _forecast_cashflow(self, df: pd.DataFrame, forecast_period: int) -> Tuple[List[Dict[str, Any]], float]:
        """Forecast cashflow."""
        try:
            # Prepare features for ML model
            X, y = self._prepare_ml_features(df)
            
            if len(X) < 5:
                return self._simple_trend_forecast(df, forecast_period, 'cashflow')
            
            # Train model
            self.cashflow_model.fit(X, y)
            
            # Generate forecast
            forecast_data = []
            last_date = df['date'].max()
            running_balance = df['amount'].sum()  # Simple running balance
            
            for i in range(forecast_period):
                forecast_date = last_date + timedelta(days=i+1)
                
                # Create features for forecast date
                features = self._create_forecast_features(forecast_date, df)
                
                # Predict amount
                predicted_amount = self.cashflow_model.predict([features])[0]
                running_balance += predicted_amount
                
                # Calculate confidence
                confidence = min(0.9, max(0.1, 1.0 - abs(predicted_amount - df['amount'].mean()) / df['amount'].std()))
                
                forecast_data.append({
                    'date': forecast_date.isoformat(),
                    'predicted_amount': float(predicted_amount),
                    'running_balance': float(running_balance),
                    'confidence': float(confidence),
                    'category': 'cashflow',
                    'description': f'Predicted cashflow for {forecast_date.strftime("%Y-%m-%d")}'
                })
            
            overall_confidence = np.mean([item['confidence'] for item in forecast_data])
            return forecast_data, float(overall_confidence)
            
        except Exception as e:
            logger.warning(f"Cashflow forecasting failed: {e}")
            return self._simple_trend_forecast(df, forecast_period, 'cashflow')
    
    async def _forecast_revenue(self, df: pd.DataFrame, forecast_period: int) -> Tuple[List[Dict[str, Any]], float]:
        """Forecast revenue."""
        try:
            # Filter for positive amounts (revenue)
            revenue_df = df[df['amount'] > 0]
            
            if len(revenue_df) < 5:
                return self._simple_trend_forecast(df, forecast_period, 'revenue')
            
            # Use linear regression for revenue forecasting
            X, y = self._prepare_ml_features(revenue_df)
            self.revenue_model.fit(X, y)
            
            # Generate forecast
            forecast_data = []
            last_date = df['date'].max()
            
            for i in range(forecast_period):
                forecast_date = last_date + timedelta(days=i+1)
                features = self._create_forecast_features(forecast_date, df)
                predicted_amount = self.revenue_model.predict([features])[0]
                
                # Ensure positive revenue
                predicted_amount = max(0, predicted_amount)
                
                confidence = min(0.9, max(0.1, 1.0 - abs(predicted_amount - revenue_df['amount'].mean()) / revenue_df['amount'].std()))
                
                forecast_data.append({
                    'date': forecast_date.isoformat(),
                    'predicted_amount': float(predicted_amount),
                    'confidence': float(confidence),
                    'category': 'revenue',
                    'description': f'Predicted revenue for {forecast_date.strftime("%Y-%m-%d")}'
                })
            
            overall_confidence = np.mean([item['confidence'] for item in forecast_data])
            return forecast_data, float(overall_confidence)
            
        except Exception as e:
            logger.warning(f"Revenue forecasting failed: {e}")
            return self._simple_trend_forecast(df, forecast_period, 'revenue')
    
    async def _forecast_expenses(self, df: pd.DataFrame, forecast_period: int) -> Tuple[List[Dict[str, Any]], float]:
        """Forecast expenses."""
        try:
            # Filter for negative amounts (expenses)
            expense_df = df[df['amount'] < 0]
            
            if len(expense_df) < 5:
                return self._simple_trend_forecast(df, forecast_period, 'expenses')
            
            # Use linear regression for expense forecasting
            X, y = self._prepare_ml_features(expense_df)
            self.expense_model.fit(X, y)
            
            # Generate forecast
            forecast_data = []
            last_date = df['date'].max()
            
            for i in range(forecast_period):
                forecast_date = last_date + timedelta(days=i+1)
                features = self._create_forecast_features(forecast_date, df)
                predicted_amount = self.expense_model.predict([features])[0]
                
                # Ensure negative expenses
                predicted_amount = min(0, predicted_amount)
                
                confidence = min(0.9, max(0.1, 1.0 - abs(predicted_amount - expense_df['amount'].mean()) / expense_df['amount'].std()))
                
                forecast_data.append({
                    'date': forecast_date.isoformat(),
                    'predicted_amount': float(predicted_amount),
                    'confidence': float(confidence),
                    'category': 'expenses',
                    'description': f'Predicted expenses for {forecast_date.strftime("%Y-%m-%d")}'
                })
            
            overall_confidence = np.mean([item['confidence'] for item in forecast_data])
            return forecast_data, float(overall_confidence)
            
        except Exception as e:
            logger.warning(f"Expense forecasting failed: {e}")
            return self._simple_trend_forecast(df, forecast_period, 'expenses')
    
    def _prepare_ml_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare features for ML models."""
        # Select relevant features
        feature_cols = [col for col in self.feature_columns if col in df.columns]
        X = df[feature_cols].values
        
        # Handle any remaining NaN values
        X = np.nan_to_num(X)
        
        # Target variable is the amount
        y = df['amount'].values
        
        return X, y
    
    def _create_forecast_features(self, forecast_date: datetime, df: pd.DataFrame) -> List[float]:
        """Create features for a specific forecast date."""
        features = []
        
        # Time-based features
        features.extend([
            forecast_date.dayofweek,
            forecast_date.day,
            forecast_date.month,
            forecast_date.quarter,
            int(forecast_date.weekday() >= 5),  # is_weekend
            int(forecast_date.day >= 28),  # is_month_end
            int(forecast_date.month in [3, 6, 9, 12]),  # is_quarter_end
            int(forecast_date.month == 12),  # is_year_end
        ])
        
        # Historical statistics
        features.extend([
            df['amount'].mean(),
            df['amount'].mean(),  # rolling_avg_30d
            df['amount'].std(),
        ])
        
        # Trend features
        if len(df) > 7:
            recent_trend = np.polyfit(range(7), df['amount'].tail(7), 1)[0]
        else:
            recent_trend = 0
        
        if len(df) > 30:
            long_trend = np.polyfit(range(30), df['amount'].tail(30), 1)[0]
        else:
            long_trend = 0
        
        features.extend([recent_trend, long_trend])
        
        # Seasonal factor
        monthly_avg = df.groupby(df['date'].dt.month)['amount'].mean()
        overall_avg = df['amount'].mean()
        seasonal_factor = monthly_avg.get(forecast_date.month, overall_avg) / overall_avg
        features.append(seasonal_factor)
        
        return features
    
    def _simple_trend_forecast(
        self, 
        df: pd.DataFrame, 
        forecast_period: int, 
        category: str
    ) -> Tuple[List[Dict[str, Any]], float]:
        """Simple trend-based forecasting fallback."""
        forecast_data = []
        last_date = df['date'].max()
        
        # Calculate simple trend
        if len(df) > 1:
            trend = np.polyfit(range(len(df)), df['amount'], 1)[0]
        else:
            trend = 0
        
        # Calculate average amount
        avg_amount = df['amount'].mean()
        
        for i in range(forecast_period):
            forecast_date = last_date + timedelta(days=i+1)
            predicted_amount = avg_amount + (trend * (i + 1))
            
            forecast_data.append({
                'date': forecast_date.isoformat(),
                'predicted_amount': float(predicted_amount),
                'confidence': 0.5,  # Lower confidence for simple method
                'category': category,
                'description': f'Simple trend forecast for {forecast_date.strftime("%Y-%m-%d")}'
            })
        
        return forecast_data, 0.5
    
    def _generate_forecast_summary(
        self, 
        forecast_data: List[Dict[str, Any]], 
        forecast_type: ForecastType
    ) -> Dict[str, Any]:
        """Generate forecast summary."""
        amounts = [item['predicted_amount'] for item in forecast_data]
        confidences = [item['confidence'] for item in forecast_data]
        
        return {
            'forecast_type': forecast_type.value,
            'period_days': len(forecast_data),
            'total_predicted': sum(amounts),
            'average_daily': np.mean(amounts),
            'min_daily': min(amounts),
            'max_daily': max(amounts),
            'average_confidence': np.mean(confidences),
            'trend': 'increasing' if amounts[-1] > amounts[0] else 'decreasing',
            'volatility': np.std(amounts)
        }
    
    def _identify_risk_factors(
        self, 
        historical_df: pd.DataFrame, 
        forecast_data: List[Dict[str, Any]]
    ) -> List[str]:
        """Identify potential risk factors."""
        risk_factors = []
        
        # Check for high volatility
        amounts = [item['predicted_amount'] for item in forecast_data]
        if np.std(amounts) > np.mean(amounts) * 0.5:
            risk_factors.append("High volatility in predicted amounts")
        
        # Check for negative trends
        if len(amounts) > 1 and amounts[-1] < amounts[0]:
            risk_factors.append("Declining trend in predictions")
        
        # Check for low confidence
        confidences = [item['confidence'] for item in forecast_data]
        if np.mean(confidences) < 0.6:
            risk_factors.append("Low confidence in predictions")
        
        # Check for insufficient historical data
        if len(historical_df) < 30:
            risk_factors.append("Limited historical data for accurate forecasting")
        
        return risk_factors
    
    def _generate_recommendations(
        self, 
        forecast_data: List[Dict[str, Any]], 
        risk_factors: List[str]
    ) -> List[str]:
        """Generate recommendations based on forecast."""
        recommendations = []
        
        amounts = [item['predicted_amount'] for item in forecast_data]
        total_predicted = sum(amounts)
        
        if total_predicted > 0:
            recommendations.append("Consider setting aside funds for predicted obligations")
        
        if len(risk_factors) > 0:
            recommendations.append("Monitor actual results closely due to identified risk factors")
        
        if np.std(amounts) > np.mean(amounts) * 0.3:
            recommendations.append("Consider implementing cash flow management strategies")
        
        if np.mean([item['confidence'] for item in forecast_data]) < 0.7:
            recommendations.append("Gather more historical data to improve forecast accuracy")
        
        return recommendations

# Feedback endpoint moved to main.py for proper FastAPI integration

import numpy as np
def simple_forecast(amounts):
    avg = np.mean(amounts[-3:]) if len(amounts)>=3 else np.mean(amounts)
    return {"next_month": round(avg,2)}
