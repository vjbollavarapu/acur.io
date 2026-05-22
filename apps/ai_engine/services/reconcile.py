"""
Reconciliation Service - ML model for transaction matching.

Uses machine learning to match bank transactions with invoices and receipts.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import pandas as pd
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from schemas import (
    BankTransaction, Invoice, Receipt, MatchingRule, Match,
    ReconcileRequest, ReconcileResponse
)

logger = logging.getLogger(__name__)


class ReconcileService:
    """
    Service for ML-powered transaction reconciliation.
    
    Uses multiple ML techniques to match transactions:
    - Text similarity for descriptions
    - Amount matching with tolerance
    - Date proximity analysis
    - Pattern recognition
    """
    
    def __init__(self):
        self.model_loaded = False
        self.vectorizer = None
        self.classifier = None
        self.scaler = None
        self.matching_weights = {
            'amount': 0.4,
            'description': 0.3,
            'date': 0.2,
            'pattern': 0.1
        }
    
    async def load_model(self):
        """Load and initialize the ML model."""
        try:
            logger.info("Loading reconciliation model...")
            
            # Initialize text vectorizer for description matching
            self.vectorizer = TfidfVectorizer(
                max_features=1000,
                stop_words='english',
                ngram_range=(1, 2)
            )
            
            # Initialize classifier for pattern recognition
            self.classifier = RandomForestClassifier(
                n_estimators=100,
                random_state=42
            )
            
            # Initialize scaler for numerical features
            self.scaler = StandardScaler()
            
            # Simulate model loading time
            await asyncio.sleep(1)
            
            self.model_loaded = True
            logger.info("Reconciliation model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load reconciliation model: {e}")
            raise
    
    def is_loaded(self) -> bool:
        """Check if the model is loaded."""
        return self.model_loaded
    
    async def reconcile(
        self,
        bank_transactions: List[BankTransaction],
        invoices: List[Invoice],
        receipts: List[Receipt],
        matching_rules: Optional[List[MatchingRule]] = None
    ) -> ReconcileResponse:
        """
        Reconcile transactions using ML models.
        
        Args:
            bank_transactions: List of bank transactions
            invoices: List of invoices
            receipts: List of receipts
            matching_rules: Optional custom matching rules
            
        Returns:
            ReconcileResponse with matches and confidence scores
        """
        start_time = datetime.now()
        
        try:
            logger.info(f"Starting reconciliation for {len(bank_transactions)} bank transactions")
            
            # Prepare data for matching
            all_targets = self._prepare_target_transactions(invoices, receipts)
            
            # Perform ML-based matching
            matches = await self._perform_ml_matching(
                bank_transactions, all_targets, matching_rules
            )
            
            # Get unmatched transactions
            matched_bank_ids = {match.source_transaction_id for match in matches}
            unmatched_transactions = [
                tx.id for tx in bank_transactions 
                if tx.id not in matched_bank_ids
            ]
            
            # Calculate overall confidence
            overall_confidence = self._calculate_overall_confidence(matches)
            
            # Generate reconciliation summary
            summary = self._generate_reconciliation_summary(
                bank_transactions, matches, unmatched_transactions
            )
            
            processing_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            return ReconcileResponse(
                matches=matches,
                unmatched_transactions=unmatched_transactions,
                reconciliation_summary=summary,
                confidence_score=overall_confidence,
                reasoning=f"ML-based reconciliation completed with {len(matches)} matches found",
                processing_time_ms=processing_time,
                model_version="1.0.0"
            )
            
        except Exception as e:
            logger.error(f"Reconciliation failed: {e}")
            raise
    
    def _prepare_target_transactions(
        self, 
        invoices: List[Invoice], 
        receipts: List[Receipt]
    ) -> List[Dict[str, Any]]:
        """Prepare target transactions for matching."""
        targets = []
        
        # Add invoices
        for invoice in invoices:
            targets.append({
                'id': invoice.id,
                'type': 'invoice',
                'amount': invoice.amount,
                'date': invoice.date,
                'description': invoice.description,
                'reference': invoice.invoice_number,
                'vendor': invoice.vendor,
                'metadata': invoice.metadata or {}
            })
        
        # Add receipts
        for receipt in receipts:
            targets.append({
                'id': receipt.id,
                'type': 'receipt',
                'amount': receipt.amount,
                'date': receipt.date,
                'description': receipt.description,
                'reference': receipt.receipt_number,
                'merchant': receipt.merchant,
                'metadata': receipt.metadata or {}
            })
        
        return targets
    
    async def _perform_ml_matching(
        self,
        bank_transactions: List[BankTransaction],
        target_transactions: List[Dict[str, Any]],
        matching_rules: Optional[List[MatchingRule]] = None
    ) -> List[Match]:
        """Perform ML-based transaction matching."""
        matches = []
        
        for bank_tx in bank_transactions:
            best_match = None
            best_score = 0.0
            
            for target_tx in target_transactions:
                # Calculate multiple similarity scores
                amount_score = self._calculate_amount_similarity(
                    bank_tx.amount, target_tx['amount']
                )
                
                description_score = await self._calculate_description_similarity(
                    bank_tx.description, target_tx['description']
                )
                
                date_score = self._calculate_date_similarity(
                    bank_tx.date, target_tx['date']
                )
                
                pattern_score = self._calculate_pattern_similarity(
                    bank_tx, target_tx
                )
                
                # Weighted combination of scores
                total_score = (
                    amount_score * self.matching_weights['amount'] +
                    description_score * self.matching_weights['description'] +
                    date_score * self.matching_weights['date'] +
                    pattern_score * self.matching_weights['pattern']
                )
                
                # Apply custom matching rules if provided
                if matching_rules:
                    total_score = self._apply_matching_rules(
                        bank_tx, target_tx, total_score, matching_rules
                    )
                
                if total_score > best_score and total_score > 0.7:  # Threshold
                    best_score = total_score
                    best_match = target_tx
            
            if best_match:
                match = Match(
                    source_transaction_id=bank_tx.id,
                    target_transaction_id=best_match['id'],
                    match_score=best_score,
                    match_reason=self._generate_match_reason(
                        bank_tx, best_match, best_score
                    ),
                    matching_criteria={
                        'amount_similarity': amount_score,
                        'description_similarity': description_score,
                        'date_similarity': date_score,
                        'pattern_similarity': pattern_score
                    }
                )
                matches.append(match)
        
        return matches
    
    def _calculate_amount_similarity(self, amount1: float, amount2: float) -> float:
        """Calculate amount similarity with tolerance."""
        if amount1 == 0 and amount2 == 0:
            return 1.0
        
        if amount1 == 0 or amount2 == 0:
            return 0.0
        
        # Use percentage difference with tolerance
        diff = abs(amount1 - amount2) / max(amount1, amount2)
        tolerance = 0.05  # 5% tolerance
        
        if diff <= tolerance:
            return 1.0 - (diff / tolerance)
        else:
            return 0.0
    
    async def _calculate_description_similarity(
        self, desc1: str, desc2: str
    ) -> float:
        """Calculate text similarity using TF-IDF."""
        try:
            # Clean and normalize descriptions
            desc1_clean = self._clean_description(desc1)
            desc2_clean = self._clean_description(desc2)
            
            if not desc1_clean or not desc2_clean:
                return 0.0
            
            # Use TF-IDF for text similarity
            texts = [desc1_clean, desc2_clean]
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            return float(similarity)
            
        except Exception as e:
            logger.warning(f"Description similarity calculation failed: {e}")
            return 0.0
    
    def _calculate_date_similarity(self, date1: datetime, date2: datetime) -> float:
        """Calculate date proximity similarity."""
        try:
            # Calculate days difference
            days_diff = abs((date1 - date2).days)
            
            # Use exponential decay for date similarity
            if days_diff == 0:
                return 1.0
            elif days_diff <= 7:
                return 0.9
            elif days_diff <= 30:
                return 0.7
            elif days_diff <= 90:
                return 0.5
            else:
                return 0.1
                
        except Exception as e:
            logger.warning(f"Date similarity calculation failed: {e}")
            return 0.0
    
    def _calculate_pattern_similarity(
        self, bank_tx: BankTransaction, target_tx: Dict[str, Any]
    ) -> float:
        """Calculate pattern-based similarity."""
        try:
            # Extract patterns from transaction data
            bank_patterns = self._extract_transaction_patterns(bank_tx)
            target_patterns = self._extract_transaction_patterns(target_tx)
            
            # Calculate pattern similarity
            common_patterns = set(bank_patterns) & set(target_patterns)
            total_patterns = set(bank_patterns) | set(target_patterns)
            
            if not total_patterns:
                return 0.0
            
            return len(common_patterns) / len(total_patterns)
            
        except Exception as e:
            logger.warning(f"Pattern similarity calculation failed: {e}")
            return 0.0
    
    def _extract_transaction_patterns(self, transaction) -> List[str]:
        """Extract patterns from transaction data."""
        patterns = []
        
        # Amount patterns
        if hasattr(transaction, 'amount'):
            amount = transaction.amount
            if amount < 100:
                patterns.append('small_amount')
            elif amount < 1000:
                patterns.append('medium_amount')
            else:
                patterns.append('large_amount')
        
        # Time patterns
        if hasattr(transaction, 'date'):
            date = transaction.date
            if date.weekday() < 5:  # Weekday
                patterns.append('weekday')
            else:
                patterns.append('weekend')
            
            if date.hour < 12:
                patterns.append('morning')
            elif date.hour < 18:
                patterns.append('afternoon')
            else:
                patterns.append('evening')
        
        # Description patterns
        if hasattr(transaction, 'description'):
            desc = transaction.description.lower()
            if any(word in desc for word in ['payment', 'transfer', 'deposit']):
                patterns.append('payment_keywords')
            if any(word in desc for word in ['refund', 'return', 'credit']):
                patterns.append('refund_keywords')
        
        return patterns
    
    def _apply_matching_rules(
        self,
        bank_tx: BankTransaction,
        target_tx: Dict[str, Any],
        base_score: float,
        matching_rules: List[MatchingRule]
    ) -> float:
        """Apply custom matching rules to adjust scores."""
        adjusted_score = base_score
        
        for rule in matching_rules:
            if rule.rule_type == 'amount_tolerance':
                amount_diff = abs(bank_tx.amount - target_tx['amount'])
                if amount_diff <= rule.tolerance:
                    adjusted_score += rule.weight * 0.1
            
            elif rule.rule_type == 'date_range':
                days_diff = abs((bank_tx.date - target_tx['date']).days)
                if days_diff <= rule.tolerance:
                    adjusted_score += rule.weight * 0.1
        
        return min(adjusted_score, 1.0)
    
    def _clean_description(self, description: str) -> str:
        """Clean and normalize transaction description."""
        if not description:
            return ""
        
        # Remove special characters and normalize
        cleaned = re.sub(r'[^\w\s]', ' ', description.lower())
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        return cleaned
    
    def _generate_match_reason(
        self, bank_tx: BankTransaction, target_tx: Dict[str, Any], score: float
    ) -> str:
        """Generate human-readable match reason."""
        reasons = []
        
        if abs(bank_tx.amount - target_tx['amount']) < 0.01:
            reasons.append("exact amount match")
        
        if abs((bank_tx.date - target_tx['date']).days) <= 1:
            reasons.append("date proximity")
        
        if score > 0.8:
            reasons.append("high overall similarity")
        
        return f"Matched based on: {', '.join(reasons)}"
    
    def _calculate_overall_confidence(self, matches: List[Match]) -> float:
        """Calculate overall confidence score."""
        if not matches:
            return 0.0
        
        scores = [match.match_score for match in matches]
        return sum(scores) / len(scores)
    
    def _generate_reconciliation_summary(
        self,
        bank_transactions: List[BankTransaction],
        matches: List[Match],
        unmatched_transactions: List[str]
    ) -> Dict[str, Any]:
        """Generate reconciliation summary."""
        total_amount = sum(tx.amount for tx in bank_transactions)
        matched_amount = sum(
            tx.amount for tx in bank_transactions 
            if tx.id in [m.source_transaction_id for m in matches]
        )
        
        return {
            'total_transactions': len(bank_transactions),
            'matched_transactions': len(matches),
            'unmatched_transactions': len(unmatched_transactions),
            'match_rate': len(matches) / len(bank_transactions) if bank_transactions else 0,
            'total_amount': total_amount,
            'matched_amount': matched_amount,
            'unmatched_amount': total_amount - matched_amount,
            'high_confidence_matches': len([m for m in matches if m.match_score > 0.9]),
            'medium_confidence_matches': len([m for m in matches if 0.7 <= m.match_score <= 0.9]),
            'low_confidence_matches': len([m for m in matches if m.match_score < 0.7])
        }

    def match_transactions(bank_df, invoice_df, threshold=0.8):
        ref_vec = TfidfVectorizer().fit_transform(
            bank_df['reference_no'].astype(str).tolist() + invoice_df['reference_no'].astype(str).tolist()
        )
        sims = cosine_similarity(ref_vec[:len(bank_df)], ref_vec[len(bank_df):])
        matches = []
        for i, row in enumerate(sims):
            j = row.argmax()
            score = row[j]
            if score >= threshold:
                matches.append({
                    "bank_ref": bank_df.iloc[i]['reference_no'],
                    "invoice_ref": invoice_df.iloc[j]['reference_no'],
                    "confidence_score": float(score),
                    "reasoning": f"Cosine similarity {score:.2f}"
                })
        return matches
