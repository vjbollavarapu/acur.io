"""
AI Reconciliation Engine

AI-powered transaction matching and reconciliation engine.
"""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import pandas as pd
from datetime import datetime, timedelta
from decimal import Decimal
import re
from typing import List, Dict, Any, Optional
from .models import Transaction


class AIReconciliationEngine:
    """
    AI-powered reconciliation engine for matching transactions
    """
    
    def __init__(self, model_name: str = 'default', confidence_threshold: float = 0.8):
        self.model_name = model_name
        self.confidence_threshold = confidence_threshold
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.scaler = StandardScaler()
        
    def find_matches(self, source_transaction: Transaction, target_transactions, config: Dict = None) -> List[Dict]:
        """
        Find best matches for a source transaction using AI
        """
        if not target_transactions.exists():
            return []
        
        matches = []
        
        for target_txn in target_transactions:
            # Calculate similarity score
            similarity_score = self.calculate_similarity(source_transaction, target_txn, config)
            
            if similarity_score >= self.confidence_threshold:
                matches.append({
                    'transaction': target_txn,
                    'confidence': similarity_score,
                    'analysis': self.analyze_match(source_transaction, target_txn)
                })
        
        # Sort by confidence score
        matches.sort(key=lambda x: x['confidence'], reverse=True)
        
        return matches
    
    def calculate_similarity(self, source: Transaction, target: Transaction, config: Dict = None) -> float:
        """
        Calculate similarity score between two transactions
        """
        scores = []
        
        # Amount similarity (exact match gets highest score)
        amount_score = self._calculate_amount_similarity(source.amount, target.amount)
        scores.append(('amount', amount_score, 0.4))  # 40% weight
        
        # Date similarity
        date_score = self._calculate_date_similarity(source.transaction_date, target.transaction_date)
        scores.append(('date', date_score, 0.2))  # 20% weight
        
        # Description similarity
        desc_score = self._calculate_text_similarity(source.description, target.description)
        scores.append(('description', desc_score, 0.2))  # 20% weight
        
        # Reference similarity
        ref_score = self._calculate_text_similarity(source.reference, target.reference)
        scores.append(('reference', ref_score, 0.1))  # 10% weight
        
        # Account similarity
        account_score = self._calculate_account_similarity(source, target)
        scores.append(('account', account_score, 0.1))  # 10% weight
        
        # Calculate weighted average
        total_score = sum(score * weight for _, score, weight in scores)
        
        return min(total_score, 1.0)
    
    def _calculate_amount_similarity(self, amount1: Decimal, amount2: Decimal) -> float:
        """Calculate amount similarity score"""
        if amount1 == amount2:
            return 1.0
        
        # Check for opposite signs (debit vs credit)
        if (amount1 > 0 and amount2 < 0) or (amount1 < 0 and amount2 > 0):
            if abs(amount1) == abs(amount2):
                return 0.9  # High score for opposite amounts
        
        # Calculate percentage difference
        if amount1 != 0:
            diff_percent = abs(float(amount1 - amount2)) / abs(float(amount1))
            if diff_percent <= 0.01:  # Within 1%
                return 0.8
            elif diff_percent <= 0.05:  # Within 5%
                return 0.6
            elif diff_percent <= 0.1:  # Within 10%
                return 0.4
        
        return 0.0
    
    def _calculate_date_similarity(self, date1, date2) -> float:
        """Calculate date similarity score"""
        if date1 == date2:
            return 1.0
        
        # Calculate days difference
        days_diff = abs((date1 - date2).days)
        
        if days_diff == 0:
            return 1.0
        elif days_diff == 1:
            return 0.9
        elif days_diff <= 3:
            return 0.7
        elif days_diff <= 7:
            return 0.5
        elif days_diff <= 30:
            return 0.3
        else:
            return 0.0
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity using TF-IDF and cosine similarity"""
        if not text1 or not text2:
            return 0.0
        
        # Clean and normalize text
        text1_clean = self._clean_text(text1)
        text2_clean = self._clean_text(text2)
        
        if not text1_clean or not text2_clean:
            return 0.0
        
        # Exact match
        if text1_clean == text2_clean:
            return 1.0
        
        # Partial match
        if text1_clean in text2_clean or text2_clean in text1_clean:
            return 0.8
        
        # TF-IDF similarity
        try:
            texts = [text1_clean, text2_clean]
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return similarity
        except:
            return 0.0
    
    def _calculate_account_similarity(self, source: Transaction, target: Transaction) -> float:
        """Calculate account similarity score"""
        if source.account_number and target.account_number:
            if source.account_number == target.account_number:
                return 1.0
        
        if source.account_name and target.account_name:
            return self._calculate_text_similarity(source.account_name, target.account_name)
        
        return 0.0
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text for comparison"""
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters and extra spaces
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def analyze_match(self, source: Transaction, target: Transaction) -> Dict[str, Any]:
        """
        Provide detailed analysis of why transactions match
        """
        analysis = {
            'match_factors': [],
            'confidence_breakdown': {},
            'warnings': [],
            'recommendations': []
        }
        
        # Amount analysis
        if source.amount == target.amount:
            analysis['match_factors'].append('Exact amount match')
            analysis['confidence_breakdown']['amount'] = 1.0
        elif abs(source.amount) == abs(target.amount):
            analysis['match_factors'].append('Opposite amount match (debit/credit)')
            analysis['confidence_breakdown']['amount'] = 0.9
        else:
            diff_percent = abs(float(source.amount - target.amount)) / abs(float(source.amount)) * 100
            analysis['warnings'].append(f'Amount difference: {diff_percent:.1f}%')
            analysis['confidence_breakdown']['amount'] = max(0, 1 - diff_percent / 100)
        
        # Date analysis
        days_diff = abs((source.transaction_date - target.transaction_date).days)
        if days_diff == 0:
            analysis['match_factors'].append('Same transaction date')
            analysis['confidence_breakdown']['date'] = 1.0
        elif days_diff <= 1:
            analysis['match_factors'].append('Transaction dates within 1 day')
            analysis['confidence_breakdown']['date'] = 0.9
        else:
            analysis['warnings'].append(f'Date difference: {days_diff} days')
            analysis['confidence_breakdown']['date'] = max(0, 1 - days_diff / 30)
        
        # Description analysis
        desc_similarity = self._calculate_text_similarity(source.description, target.description)
        if desc_similarity > 0.8:
            analysis['match_factors'].append('High description similarity')
        elif desc_similarity > 0.5:
            analysis['match_factors'].append('Moderate description similarity')
        else:
            analysis['warnings'].append('Low description similarity')
        analysis['confidence_breakdown']['description'] = desc_similarity
        
        # Recommendations
        if analysis['confidence_breakdown'].get('amount', 0) < 0.8:
            analysis['recommendations'].append('Verify amount match manually')
        
        if analysis['confidence_breakdown'].get('date', 0) < 0.7:
            analysis['recommendations'].append('Check for timing differences')
        
        if desc_similarity < 0.5:
            analysis['recommendations'].append('Review transaction descriptions')
        
        return analysis
    
    def suggest_matches(self, unmatched_transactions: List[Transaction], config: Dict = None) -> Dict[str, List[Dict]]:
        """
        Suggest potential matches for unmatched transactions
        """
        suggestions = {}
        
        for transaction in unmatched_transactions:
            # Find all other unmatched transactions as potential matches
            potential_matches = [t for t in unmatched_transactions if t.id != transaction.id]
            
            matches = self.find_matches(transaction, potential_matches, config)
            if matches:
                suggestions[str(transaction.id)] = matches[:5]  # Top 5 suggestions
        
        return suggestions
    
    def detect_anomalies(self, transactions: List[Transaction]) -> List[Dict[str, Any]]:
        """
        Detect anomalous transactions using AI analysis
        """
        anomalies = []
        
        for transaction in transactions:
            anomaly_score = 0.0
            anomaly_reasons = []
            
            # Check for unusual amounts
            amounts = [float(t.amount) for t in transactions if t.id != transaction.id]
            if amounts:
                mean_amount = np.mean(amounts)
                std_amount = np.std(amounts)
                
                if std_amount > 0:
                    z_score = abs(float(transaction.amount) - mean_amount) / std_amount
                    if z_score > 3:  # More than 3 standard deviations
                        anomaly_score += 0.4
                        anomaly_reasons.append(f'Unusual amount (Z-score: {z_score:.2f})')
            
            # Check for duplicate transactions
            duplicates = [t for t in transactions if t.id != transaction.id and 
                         t.amount == transaction.amount and 
                         abs((t.transaction_date - transaction.transaction_date).days) <= 1]
            
            if duplicates:
                anomaly_score += 0.3
                anomaly_reasons.append(f'Potential duplicate transaction')
            
            # Check for future dates
            if transaction.transaction_date > datetime.now().date():
                anomaly_score += 0.5
                anomaly_reasons.append('Future transaction date')
            
            # Check for suspicious descriptions
            suspicious_keywords = ['test', 'duplicate', 'error', 'refund', 'void']
            if any(keyword in transaction.description.lower() for keyword in suspicious_keywords):
                anomaly_score += 0.2
                anomaly_reasons.append('Suspicious description keywords')
            
            if anomaly_score > 0.5:  # Threshold for flagging
                anomalies.append({
                    'transaction_id': str(transaction.id),
                    'anomaly_score': anomaly_score,
                    'reasons': anomaly_reasons,
                    'transaction': transaction
                })
        
        return anomalies
