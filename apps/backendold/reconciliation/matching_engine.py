"""
AI-Driven Transaction Matching Engine

This module provides comprehensive transaction matching capabilities including:
- Exact matching
- Tolerance-based matching
- Fuzzy string matching
- Machine learning suggestions
- AI explanations for unmatched transactions
"""

import logging
from typing import List, Dict, Tuple, Optional, Any
from datetime import datetime, timedelta
from decimal import Decimal
import difflib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from django.db import models
from django.utils import timezone
from .models import (
    Transaction, AIMatch, AIExplanation, MatchRule, AIModel,
    ReconciliationJob, ReconciliationVersion
)

logger = logging.getLogger(__name__)


class MatchingEngine:
    """
    Main matching engine for transaction reconciliation
    """
    
    def __init__(self, tenant_id: str, ai_model: Optional[AIModel] = None):
        self.tenant_id = tenant_id
        self.ai_model = ai_model
        self.match_rules = self._load_match_rules()
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        
    def _load_match_rules(self) -> List[MatchRule]:
        """Load active match rules for the tenant"""
        return MatchRule.objects.filter(
            tenant_id=self.tenant_id,
            is_active=True
        ).order_by('priority')
    
    def find_matches(self, source_transactions: List[Transaction], 
                    target_transactions: List[Transaction],
                    job: ReconciliationJob) -> Dict[str, Any]:
        """
        Find matches between source and target transactions using multiple strategies
        """
        logger.info(f"Starting matching process for {len(source_transactions)} source and {len(target_transactions)} target transactions")
        
        matches = []
        unmatched_source = []
        unmatched_target = []
        
        # Create index of target transactions for efficient lookup
        target_index = self._create_transaction_index(target_transactions)
        
        for source_tx in source_transactions:
            best_matches = self._find_best_matches(source_tx, target_transactions, target_index)
            
            if best_matches:
                for match_data in best_matches:
                    ai_match = self._create_ai_match(source_tx, match_data, job)
                    matches.append(ai_match)
                    
                    # Remove matched target transaction from consideration
                    if match_data['transaction'] in target_transactions:
                        target_transactions.remove(match_data['transaction'])
            else:
                unmatched_source.append(source_tx)
        
        unmatched_target = target_transactions
        
        # Generate AI explanations for unmatched transactions
        explanations = self._generate_explanations(unmatched_source + unmatched_target, job)
        
        # Create version snapshot
        version = self._create_version_snapshot(job, matches, unmatched_source, unmatched_target, explanations)
        
        return {
            'matches': matches,
            'unmatched_source': unmatched_source,
            'unmatched_target': unmatched_target,
            'explanations': explanations,
            'version': version,
            'summary': self._generate_summary(matches, unmatched_source, unmatched_target)
        }
    
    def _find_best_matches(self, source_tx: Transaction, 
                          target_transactions: List[Transaction],
                          target_index: Dict) -> List[Dict]:
        """Find the best matches for a source transaction"""
        matches = []
        
        for rule in self.match_rules:
            rule_matches = self._apply_match_rule(source_tx, target_transactions, target_index, rule)
            matches.extend(rule_matches)
        
        # Sort by confidence score and return top matches
        matches.sort(key=lambda x: x['confidence_score'], reverse=True)
        
        # Filter by confidence threshold
        threshold = self.ai_model.confidence_threshold if self.ai_model else 0.8
        return [m for m in matches if m['confidence_score'] >= threshold]
    
    def _apply_match_rule(self, source_tx: Transaction, 
                         target_transactions: List[Transaction],
                         target_index: Dict, rule: MatchRule) -> List[Dict]:
        """Apply a specific match rule"""
        matches = []
        
        if rule.rule_type == 'exact_amount_date':
            matches = self._exact_amount_date_match(source_tx, target_transactions, target_index)
        elif rule.rule_type == 'tolerance_amount':
            matches = self._tolerance_amount_match(source_tx, target_transactions, target_index, rule)
        elif rule.rule_type == 'fuzzy_description':
            matches = self._fuzzy_description_match(source_tx, target_transactions, target_index, rule)
        elif rule.rule_type == 'account_match':
            matches = self._account_match(source_tx, target_transactions, target_index, rule)
        elif rule.rule_type == 'reference_match':
            matches = self._reference_match(source_tx, target_transactions, target_index, rule)
        elif rule.rule_type == 'ml_prediction':
            matches = self._ml_prediction_match(source_tx, target_transactions, target_index, rule)
        
        # Update rule usage statistics
        rule.usage_count += 1
        rule.last_used = timezone.now()
        rule.save(update_fields=['usage_count', 'last_used'])
        
        return matches
    
    def _exact_amount_date_match(self, source_tx: Transaction, 
                                target_transactions: List[Transaction],
                                target_index: Dict) -> List[Dict]:
        """Find exact matches based on amount and date"""
        matches = []
        
        # Create key for exact matching
        exact_key = f"{source_tx.amount}_{source_tx.transaction_date}"
        
        if exact_key in target_index:
            for target_tx in target_index[exact_key]:
                confidence = 1.0
                similarity_scores = {
                    'amount': 1.0,
                    'date': 1.0,
                    'description': self._calculate_description_similarity(source_tx.description, target_tx.description)
                }
                
                matches.append({
                    'transaction': target_tx,
                    'match_type': 'exact',
                    'confidence_score': confidence,
                    'similarity_scores': similarity_scores,
                    'matching_factors': ['exact_amount', 'exact_date']
                })
        
        return matches
    
    def _tolerance_amount_match(self, source_tx: Transaction, 
                              target_transactions: List[Transaction],
                              target_index: Dict, rule: MatchRule) -> List[Dict]:
        """Find matches with amount tolerance"""
        matches = []
        config = rule.config
        
        amount_tolerance = config.get('amount_tolerance', 0.02)  # 2% default
        date_tolerance = config.get('date_tolerance', 3)  # 3 days default
        
        # Calculate tolerance range
        tolerance_amount = source_tx.amount * Decimal(str(amount_tolerance))
        min_amount = source_tx.amount - tolerance_amount
        max_amount = source_tx.amount + tolerance_amount
        
        # Date range
        date_range = [source_tx.transaction_date - timedelta(days=date_tolerance),
                     source_tx.transaction_date + timedelta(days=date_tolerance)]
        
        for target_tx in target_transactions:
            # Check amount tolerance
            if min_amount <= target_tx.amount <= max_amount:
                # Check date tolerance
                if date_range[0] <= target_tx.transaction_date <= date_range[1]:
                    # Calculate confidence based on how close the match is
                    amount_diff = abs(float(source_tx.amount - target_tx.amount))
                    date_diff = abs((source_tx.transaction_date - target_tx.transaction_date).days)
                    
                    amount_confidence = 1.0 - (amount_diff / float(tolerance_amount))
                    date_confidence = 1.0 - (date_diff / date_tolerance)
                    
                    confidence = (amount_confidence + date_confidence) / 2.0
                    
                    similarity_scores = {
                        'amount': amount_confidence,
                        'date': date_confidence,
                        'description': self._calculate_description_similarity(source_tx.description, target_tx.description)
                    }
                    
                    matches.append({
                        'transaction': target_tx,
                        'match_type': 'tolerance',
                        'confidence_score': confidence,
                        'similarity_scores': similarity_scores,
                        'matching_factors': ['tolerance_amount', 'tolerance_date'],
                        'amount_tolerance': amount_tolerance,
                        'date_tolerance': date_tolerance
                    })
        
        return matches
    
    def _fuzzy_description_match(self, source_tx: Transaction, 
                               target_transactions: List[Transaction],
                               target_index: Dict, rule: MatchRule) -> List[Dict]:
        """Find matches using fuzzy string matching on descriptions"""
        matches = []
        config = rule.config
        similarity_threshold = config.get('similarity_threshold', 0.8)
        
        source_desc = source_tx.description.lower().strip()
        
        for target_tx in target_transactions:
            target_desc = target_tx.description.lower().strip()
            
            # Calculate string similarity
            similarity = difflib.SequenceMatcher(None, source_desc, target_desc).ratio()
            
            if similarity >= similarity_threshold:
                # Calculate overall confidence
                confidence = similarity * 0.8  # Reduce confidence for fuzzy matches
                
                similarity_scores = {
                    'amount': self._calculate_amount_similarity(source_tx.amount, target_tx.amount),
                    'date': self._calculate_date_similarity(source_tx.transaction_date, target_tx.transaction_date),
                    'description': similarity
                }
                
                matches.append({
                    'transaction': target_tx,
                    'match_type': 'fuzzy',
                    'confidence_score': confidence,
                    'similarity_scores': similarity_scores,
                    'matching_factors': ['fuzzy_description']
                })
        
        return matches
    
    def _account_match(self, source_tx: Transaction, 
                      target_transactions: List[Transaction],
                      target_index: Dict, rule: MatchRule) -> List[Dict]:
        """Find matches based on account information"""
        matches = []
        config = rule.config
        
        if not source_tx.account_number:
            return matches
        
        for target_tx in target_transactions:
            if target_tx.account_number and source_tx.account_number == target_tx.account_number:
                confidence = 0.7  # Lower confidence for account-only matches
                
                similarity_scores = {
                    'amount': self._calculate_amount_similarity(source_tx.amount, target_tx.amount),
                    'date': self._calculate_date_similarity(source_tx.transaction_date, target_tx.transaction_date),
                    'description': self._calculate_description_similarity(source_tx.description, target_tx.description)
                }
                
                matches.append({
                    'transaction': target_tx,
                    'match_type': 'account',
                    'confidence_score': confidence,
                    'similarity_scores': similarity_scores,
                    'matching_factors': ['account_match']
                })
        
        return matches
    
    def _reference_match(self, source_tx: Transaction, 
                        target_transactions: List[Transaction],
                        target_index: Dict, rule: MatchRule) -> List[Dict]:
        """Find matches based on reference numbers"""
        matches = []
        
        if not source_tx.reference:
            return matches
        
        for target_tx in target_transactions:
            if target_tx.reference and source_tx.reference == target_tx.reference:
                confidence = 0.9  # High confidence for reference matches
                
                similarity_scores = {
                    'amount': self._calculate_amount_similarity(source_tx.amount, target_tx.amount),
                    'date': self._calculate_date_similarity(source_tx.transaction_date, target_tx.transaction_date),
                    'description': self._calculate_description_similarity(source_tx.description, target_tx.description)
                }
                
                matches.append({
                    'transaction': target_tx,
                    'match_type': 'reference',
                    'confidence_score': confidence,
                    'similarity_scores': similarity_scores,
                    'matching_factors': ['reference_match']
                })
        
        return matches
    
    def _ml_prediction_match(self, source_tx: Transaction, 
                           target_transactions: List[Transaction],
                           target_index: Dict, rule: MatchRule) -> List[Dict]:
        """Use machine learning to predict matches"""
        matches = []
        
        if not self.ai_model:
            return matches
        
        # This would integrate with the actual ML model
        # For now, we'll use a simplified approach based on multiple factors
        
        for target_tx in target_transactions:
            features = self._extract_features(source_tx, target_tx)
            confidence = self._predict_match_confidence(features)
            
            if confidence >= 0.6:  # ML threshold
                similarity_scores = {
                    'amount': features['amount_similarity'],
                    'date': features['date_similarity'],
                    'description': features['description_similarity']
                }
                
                matches.append({
                    'transaction': target_tx,
                    'match_type': 'ml_suggested',
                    'confidence_score': confidence,
                    'similarity_scores': similarity_scores,
                    'matching_factors': ['ml_prediction']
                })
        
        return matches
    
    def _calculate_description_similarity(self, desc1: str, desc2: str) -> float:
        """Calculate similarity between two descriptions"""
        if not desc1 or not desc2:
            return 0.0
        
        # Use TF-IDF for better text similarity
        try:
            texts = [desc1.lower(), desc2.lower()]
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return float(similarity)
        except:
            # Fallback to simple ratio
            return difflib.SequenceMatcher(None, desc1.lower(), desc2.lower()).ratio()
    
    def _calculate_amount_similarity(self, amount1: Decimal, amount2: Decimal) -> float:
        """Calculate similarity between two amounts"""
        if amount1 == amount2:
            return 1.0
        
        # Calculate percentage difference
        diff = abs(float(amount1 - amount2))
        max_amount = max(float(amount1), float(amount2))
        
        if max_amount == 0:
            return 0.0
        
        similarity = 1.0 - (diff / max_amount)
        return max(0.0, similarity)
    
    def _calculate_date_similarity(self, date1: datetime, date2: datetime) -> float:
        """Calculate similarity between two dates"""
        if date1 == date2:
            return 1.0
        
        # Calculate days difference
        days_diff = abs((date1 - date2).days)
        
        # Exponential decay for date similarity
        similarity = np.exp(-days_diff / 30)  # 30 days half-life
        return float(similarity)
    
    def _extract_features(self, source_tx: Transaction, target_tx: Transaction) -> Dict[str, float]:
        """Extract features for ML prediction"""
        return {
            'amount_similarity': self._calculate_amount_similarity(source_tx.amount, target_tx.amount),
            'date_similarity': self._calculate_date_similarity(source_tx.transaction_date, target_tx.transaction_date),
            'description_similarity': self._calculate_description_similarity(source_tx.description, target_tx.description),
            'account_match': 1.0 if source_tx.account_number == target_tx.account_number else 0.0,
            'reference_match': 1.0 if source_tx.reference == target_tx.reference else 0.0,
            'type_match': 1.0 if source_tx.transaction_type == target_tx.transaction_type else 0.0,
        }
    
    def _predict_match_confidence(self, features: Dict[str, float]) -> float:
        """Predict match confidence using ML model features"""
        # Simplified ML prediction - in real implementation, this would use a trained model
        weights = {
            'amount_similarity': 0.3,
            'date_similarity': 0.2,
            'description_similarity': 0.2,
            'account_match': 0.15,
            'reference_match': 0.1,
            'type_match': 0.05,
        }
        
        confidence = sum(features[key] * weights[key] for key in weights.keys())
        return min(1.0, max(0.0, confidence))
    
    def _create_transaction_index(self, transactions: List[Transaction]) -> Dict[str, List[Transaction]]:
        """Create an index of transactions for efficient lookup"""
        index = {}
        
        for tx in transactions:
            # Index by exact amount + date
            exact_key = f"{tx.amount}_{tx.transaction_date}"
            if exact_key not in index:
                index[exact_key] = []
            index[exact_key].append(tx)
            
            # Index by amount only
            amount_key = str(tx.amount)
            if amount_key not in index:
                index[amount_key] = []
            index[amount_key].append(tx)
        
        return index
    
    def _create_ai_match(self, source_tx: Transaction, match_data: Dict, job: ReconciliationJob) -> AIMatch:
        """Create an AIMatch record"""
        return AIMatch.objects.create(
            tenant_id=self.tenant_id,
            source_transaction=source_tx,
            target_transaction=match_data['transaction'],
            match_type=match_data['match_type'],
            confidence_score=match_data['confidence_score'],
            ai_model=self.ai_model,
            matching_factors=match_data['matching_factors'],
            similarity_scores=match_data['similarity_scores'],
            amount_tolerance=match_data.get('amount_tolerance'),
            date_tolerance=match_data.get('date_tolerance'),
            status='suggested'
        )
    
    def _generate_explanations(self, unmatched_transactions: List[Transaction], job: ReconciliationJob) -> List[AIExplanation]:
        """Generate AI explanations for unmatched transactions"""
        explanations = []
        
        for tx in unmatched_transactions:
            explanation = self._analyze_unmatched_transaction(tx, job)
            if explanation:
                explanations.append(explanation)
        
        return explanations
    
    def _analyze_unmatched_transaction(self, transaction: Transaction, job: ReconciliationJob) -> Optional[AIExplanation]:
        """Analyze why a transaction couldn't be matched"""
        analysis_data = {
            'transaction_data': {
                'amount': float(transaction.amount),
                'date': transaction.transaction_date.isoformat(),
                'description': transaction.description,
                'account': transaction.account_number,
                'reference': transaction.reference
            },
            'analysis_timestamp': timezone.now().isoformat()
        }
        
        # Determine explanation type and severity
        if not transaction.description:
            explanation_type = 'rule_violation'
            title = "Missing Description"
            description = "Transaction lacks a description, making it difficult to match with other records."
            severity = 'medium'
            suggested_actions = ["Add transaction description", "Review source system data quality"]
        
        elif transaction.amount == 0:
            explanation_type = 'anomaly'
            title = "Zero Amount Transaction"
            description = "Transaction has zero amount, which may indicate a data entry error or special transaction type."
            severity = 'high'
            suggested_actions = ["Verify transaction amount", "Check for data entry errors"]
        
        elif not transaction.account_number:
            explanation_type = 'rule_violation'
            title = "Missing Account Information"
            description = "Transaction lacks account information, limiting matching possibilities."
            severity = 'medium'
            suggested_actions = ["Add account number", "Verify source system mapping"]
        
        else:
            explanation_type = 'no_match'
            title = "No Suitable Match Found"
            description = "No matching transaction found in the target system using current matching rules."
            severity = 'low'
            suggested_actions = ["Review matching criteria", "Check for timing differences", "Verify data completeness"]
        
        return AIExplanation.objects.create(
            tenant_id=self.tenant_id,
            transaction=transaction,
            explanation_type=explanation_type,
            title=title,
            description=description,
            severity=severity,
            ai_model=self.ai_model,
            analysis_data=analysis_data,
            suggested_actions=suggested_actions
        )
    
    def _create_version_snapshot(self, job: ReconciliationJob, matches: List[AIMatch], 
                               unmatched_source: List[Transaction], unmatched_target: List[Transaction],
                               explanations: List[AIExplanation]) -> ReconciliationVersion:
        """Create a version snapshot of the reconciliation state"""
        
        # Get next version number
        last_version = ReconciliationVersion.objects.filter(
            reconciliation_job=job
        ).order_by('-version_number').first()
        
        version_number = (last_version.version_number + 1) if last_version else 1
        
        snapshot_data = {
            'matches': [match.id for match in matches],
            'unmatched_source': [tx.id for tx in unmatched_source],
            'unmatched_target': [tx.id for tx in unmatched_target],
            'explanations': [exp.id for exp in explanations],
            'summary': self._generate_summary(matches, unmatched_source, unmatched_target),
            'timestamp': timezone.now().isoformat()
        }
        
        change_summary = {
            'total_matches': len(matches),
            'unmatched_source_count': len(unmatched_source),
            'unmatched_target_count': len(unmatched_target),
            'explanations_generated': len(explanations)
        }
        
        return ReconciliationVersion.objects.create(
            tenant_id=self.tenant_id,
            reconciliation_job=job,
            version_number=version_number,
            description=f"AI Matching Results - {len(matches)} matches found",
            change_summary=change_summary,
            snapshot_data=snapshot_data
        )
    
    def _generate_summary(self, matches: List[AIMatch], unmatched_source: List[Transaction], 
                         unmatched_target: List[Transaction]) -> Dict[str, Any]:
        """Generate summary statistics"""
        total_source = len(matches) + len(unmatched_source)
        total_target = len(matches) + len(unmatched_target)
        
        match_types = {}
        confidence_scores = []
        
        for match in matches:
            match_type = match.match_type
            match_types[match_type] = match_types.get(match_type, 0) + 1
            confidence_scores.append(match.confidence_score)
        
        return {
            'total_source_transactions': total_source,
            'total_target_transactions': total_target,
            'matched_transactions': len(matches),
            'unmatched_source_transactions': len(unmatched_source),
            'unmatched_target_transactions': len(unmatched_target),
            'match_rate': len(matches) / total_source if total_source > 0 else 0,
            'match_types': match_types,
            'average_confidence': np.mean(confidence_scores) if confidence_scores else 0,
            'high_confidence_matches': len([c for c in confidence_scores if c >= 0.8]),
            'medium_confidence_matches': len([c for c in confidence_scores if 0.6 <= c < 0.8]),
            'low_confidence_matches': len([c for c in confidence_scores if c < 0.6])
        }
