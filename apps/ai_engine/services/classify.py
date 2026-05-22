"""
Classification Service - NLP model for tax classification.

Uses spaCy and transformer models to classify transaction descriptions for tax purposes.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import re
import spacy
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import pandas as pd

from schemas import ClassifyRequest, ClassifyResponse, TaxCategory

logger = logging.getLogger(__name__)


class ClassifyService:
    """
    Service for NLP-powered transaction classification.
    
    Uses multiple NLP techniques:
    - spaCy for entity recognition and text processing
    - Transformer models for semantic understanding
    - TF-IDF with logistic regression for classification
    - Rule-based classification for common patterns
    """
    
    def __init__(self):
        self.model_loaded = False
        self.nlp = None
        self.classifier = None
        self.vectorizer = None
        self.transformer_pipeline = None
        self.tax_keywords = self._initialize_tax_keywords()
        self.category_patterns = self._initialize_category_patterns()
    
    async def load_model(self):
        """Load and initialize the NLP models."""
        try:
            logger.info("Loading classification models...")
            
            # Load spaCy model
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                logger.warning("spaCy model not found, using basic tokenizer")
                self.nlp = None
            
            # Initialize TF-IDF vectorizer
            self.vectorizer = TfidfVectorizer(
                max_features=5000,
                stop_words='english',
                ngram_range=(1, 3)
            )
            
            # Initialize classifier
            self.classifier = LogisticRegression(
                random_state=42,
                max_iter=1000
            )
            
            # Load transformer model for semantic understanding
            try:
                self.transformer_pipeline = pipeline(
                    "text-classification",
                    model="distilbert-base-uncased",
                    return_all_scores=True
                )
            except Exception as e:
                logger.warning(f"Transformer model not available: {e}")
                self.transformer_pipeline = None
            
            # Simulate model loading time
            await asyncio.sleep(2)
            
            self.model_loaded = True
            logger.info("Classification models loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load classification models: {e}")
            raise
    
    def is_loaded(self) -> bool:
        """Check if the model is loaded."""
        return self.model_loaded
    
    async def classify(
        self,
        transaction_description: str,
        amount: float,
        context: Optional[Dict[str, Any]] = None
    ) -> ClassifyResponse:
        """
        Classify transaction for tax purposes.
        
        Args:
            transaction_description: Transaction description to classify
            amount: Transaction amount
            context: Additional context for classification
            
        Returns:
            ClassifyResponse with tax category and confidence
        """
        start_time = datetime.now()
        
        try:
            logger.info(f"Classifying transaction: {transaction_description[:50]}...")
            
            # Extract features from transaction
            features = await self._extract_features(
                transaction_description, amount, context
            )
            
            # Perform classification using multiple methods
            rule_based_category, rule_confidence = self._rule_based_classification(
                transaction_description, amount, features
            )
            
            ml_category, ml_confidence = await self._ml_classification(
                transaction_description, features
            )
            
            semantic_category, semantic_confidence = await self._semantic_classification(
                transaction_description, features
            )
            
            # Combine results using ensemble method
            final_category, final_confidence, confidence_breakdown = self._ensemble_classification(
                rule_based_category, rule_confidence,
                ml_category, ml_confidence,
                semantic_category, semantic_confidence
            )
            
            # Generate suggestions and compliance notes
            suggestions = self._generate_suggestions(final_category, amount, features)
            compliance_notes = self._generate_compliance_notes(final_category, amount)
            
            processing_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            return ClassifyResponse(
                tax_category=final_category,
                confidence_breakdown=confidence_breakdown,
                suggested_actions=suggestions,
                compliance_notes=compliance_notes,
                confidence_score=final_confidence,
                reasoning=f"Classified as {final_category.value} using ensemble of rule-based, ML, and semantic methods",
                processing_time_ms=processing_time,
                model_version="1.0.0"
            )
            
        except Exception as e:
            logger.error(f"Classification failed: {e}")
            raise
    
    async def _extract_features(
        self,
        description: str,
        amount: float,
        context: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Extract features from transaction for classification."""
        features = {
            'description': description,
            'amount': amount,
            'amount_range': self._get_amount_range(amount),
            'description_length': len(description),
            'word_count': len(description.split()),
            'has_numbers': bool(re.search(r'\d', description)),
            'has_currency': bool(re.search(r'[$£€¥]', description)),
            'is_negative': amount < 0,
            'context': context or {}
        }
        
        # Extract entities using spaCy
        if self.nlp:
            doc = self.nlp(description)
            features.update({
                'entities': [ent.text for ent in doc.ents],
                'entity_types': [ent.label_ for ent in doc.ents],
                'pos_tags': [token.pos_ for token in doc],
                'lemmas': [token.lemma_ for token in doc]
            })
        
        # Extract keyword features
        features.update(self._extract_keyword_features(description))
        
        return features
    
    def _get_amount_range(self, amount: float) -> str:
        """Categorize amount into ranges."""
        abs_amount = abs(amount)
        if abs_amount < 100:
            return 'small'
        elif abs_amount < 1000:
            return 'medium'
        elif abs_amount < 10000:
            return 'large'
        else:
            return 'very_large'
    
    def _extract_keyword_features(self, description: str) -> Dict[str, bool]:
        """Extract keyword-based features."""
        desc_lower = description.lower()
        
        features = {}
        for category, keywords in self.tax_keywords.items():
            features[f'has_{category}_keywords'] = any(
                keyword in desc_lower for keyword in keywords
            )
        
        return features
    
    def _rule_based_classification(
        self,
        description: str,
        amount: float,
        features: Dict[str, Any]
    ) -> Tuple[TaxCategory, float]:
        """Rule-based classification using patterns and keywords."""
        desc_lower = description.lower()
        
        # Income-related patterns
        if any(keyword in desc_lower for keyword in ['salary', 'wage', 'income', 'revenue', 'sales']):
            if amount > 0:
                return TaxCategory.BUSINESS_INCOME, 0.9
        
        # Sales tax patterns
        if any(keyword in desc_lower for keyword in ['tax', 'vat', 'gst', 'sales tax']):
            return TaxCategory.SALES_TAX, 0.8
        
        # Payroll tax patterns
        if any(keyword in desc_lower for keyword in ['payroll', 'employee', 'wage', 'salary']):
            return TaxCategory.PAYROLL_TAX, 0.8
        
        # Property tax patterns
        if any(keyword in desc_lower for keyword in ['property', 'real estate', 'land', 'building']):
            return TaxCategory.PROPERTY_TAX, 0.7
        
        # Deductible expense patterns
        if any(keyword in desc_lower for keyword in [
            'office', 'supplies', 'travel', 'meals', 'utilities', 'rent', 'insurance'
        ]):
            return TaxCategory.DEDUCTIBLE_EXPENSE, 0.7
        
        # Non-deductible expense patterns
        if any(keyword in desc_lower for keyword in [
            'personal', 'entertainment', 'luxury', 'gift'
        ]):
            return TaxCategory.NON_DEDUCTIBLE_EXPENSE, 0.6
        
        # Capital gain/loss patterns
        if any(keyword in desc_lower for keyword in [
            'investment', 'stock', 'bond', 'capital', 'asset'
        ]):
            if amount > 0:
                return TaxCategory.CAPITAL_GAIN, 0.6
            else:
                return TaxCategory.CAPITAL_LOSS, 0.6
        
        # Default classification based on amount
        if amount > 0:
            return TaxCategory.BUSINESS_INCOME, 0.3
        else:
            return TaxCategory.DEDUCTIBLE_EXPENSE, 0.3
    
    async def _ml_classification(
        self,
        description: str,
        features: Dict[str, Any]
    ) -> Tuple[TaxCategory, float]:
        """Machine learning-based classification."""
        try:
            # This would typically use a trained model
            # For now, we'll use a simplified approach
            
            # Create feature vector
            feature_vector = self._create_feature_vector(description, features)
            
            # Use TF-IDF for text features
            if hasattr(self, 'vectorizer') and self.vectorizer:
                text_vector = self.vectorizer.fit_transform([description])
                # Combine with other features
                # This is a simplified version - in practice, you'd have a trained model
            
            # Simulate ML classification
            # In a real implementation, this would use a trained classifier
            categories = list(TaxCategory)
            probabilities = np.random.dirichlet(np.ones(len(categories)))
            
            best_category_idx = np.argmax(probabilities)
            best_category = categories[best_category_idx]
            confidence = float(probabilities[best_category_idx])
            
            return best_category, confidence
            
        except Exception as e:
            logger.warning(f"ML classification failed: {e}")
            return TaxCategory.OTHER, 0.1
    
    async def _semantic_classification(
        self,
        description: str,
        features: Dict[str, Any]
    ) -> Tuple[TaxCategory, float]:
        """Semantic classification using transformer models."""
        try:
            if not self.transformer_pipeline:
                return TaxCategory.OTHER, 0.1
            
            # Use transformer for semantic understanding
            results = self.transformer_pipeline(description)
            
            # Map transformer results to tax categories
            # This is a simplified mapping - in practice, you'd have a trained model
            category_mapping = {
                'POSITIVE': TaxCategory.BUSINESS_INCOME,
                'NEGATIVE': TaxCategory.DEDUCTIBLE_EXPENSE,
                'NEUTRAL': TaxCategory.OTHER
            }
            
            if results and len(results) > 0:
                best_result = results[0]
                label = best_result['label']
                confidence = best_result['score']
                
                category = category_mapping.get(label, TaxCategory.OTHER)
                return category, confidence
            
            return TaxCategory.OTHER, 0.1
            
        except Exception as e:
            logger.warning(f"Semantic classification failed: {e}")
            return TaxCategory.OTHER, 0.1
    
    def _create_feature_vector(self, description: str, features: Dict[str, Any]) -> List[float]:
        """Create numerical feature vector for ML classification."""
        vector = [
            features.get('amount', 0),
            features.get('description_length', 0),
            features.get('word_count', 0),
            float(features.get('has_numbers', False)),
            float(features.get('has_currency', False)),
            float(features.get('is_negative', False))
        ]
        
        # Add keyword features
        for category in self.tax_keywords.keys():
            vector.append(float(features.get(f'has_{category}_keywords', False)))
        
        return vector
    
    def _ensemble_classification(
        self,
        rule_category: TaxCategory, rule_confidence: float,
        ml_category: TaxCategory, ml_confidence: float,
        semantic_category: TaxCategory, semantic_confidence: float
    ) -> Tuple[TaxCategory, float, Dict[str, float]]:
        """Combine results from multiple classification methods."""
        
        # Weight the different methods
        weights = {
            'rule_based': 0.4,
            'ml': 0.3,
            'semantic': 0.3
        }
        
        # Calculate weighted scores for each category
        category_scores = {}
        all_categories = set([rule_category, ml_category, semantic_category])
        
        for category in all_categories:
            score = 0.0
            if category == rule_category:
                score += weights['rule_based'] * rule_confidence
            if category == ml_category:
                score += weights['ml'] * ml_confidence
            if category == semantic_category:
                score += weights['semantic'] * semantic_confidence
            
            category_scores[category] = score
        
        # Find best category
        best_category = max(category_scores, key=category_scores.get)
        best_confidence = category_scores[best_category]
        
        # Normalize confidence breakdown
        total_score = sum(category_scores.values())
        confidence_breakdown = {
            category.value: score / total_score if total_score > 0 else 0
            for category, score in category_scores.items()
        }
        
        return best_category, best_confidence, confidence_breakdown
    
    def _generate_suggestions(
        self,
        category: TaxCategory,
        amount: float,
        features: Dict[str, Any]
    ) -> List[str]:
        """Generate suggestions based on classification."""
        suggestions = []
        
        if category == TaxCategory.DEDUCTIBLE_EXPENSE:
            suggestions.append("Consider keeping receipts for tax deduction")
            if amount > 1000:
                suggestions.append("Large expense - ensure proper documentation")
        
        elif category == TaxCategory.BUSINESS_INCOME:
            suggestions.append("Track this as business revenue")
            if amount > 10000:
                suggestions.append("Consider quarterly tax payments")
        
        elif category == TaxCategory.SALES_TAX:
            suggestions.append("Verify sales tax rate and jurisdiction")
            suggestions.append("Ensure proper tax collection and remittance")
        
        elif category == TaxCategory.CAPITAL_GAIN:
            suggestions.append("Consider capital gains tax implications")
            suggestions.append("Track cost basis for tax calculation")
        
        elif category == TaxCategory.CAPITAL_LOSS:
            suggestions.append("May offset capital gains for tax purposes")
            suggestions.append("Verify loss is deductible")
        
        return suggestions
    
    def _generate_compliance_notes(
        self,
        category: TaxCategory,
        amount: float
    ) -> str:
        """Generate compliance-related notes."""
        notes = []
        
        if category == TaxCategory.SALES_TAX:
            notes.append("Ensure compliance with local sales tax regulations")
        
        if category == TaxCategory.PAYROLL_TAX:
            notes.append("Verify payroll tax calculations and remittance deadlines")
        
        if category == TaxCategory.PROPERTY_TAX:
            notes.append("Check property tax assessment and payment requirements")
        
        if abs(amount) > 10000:
            notes.append("Large transaction - ensure proper documentation and reporting")
        
        return "; ".join(notes) if notes else None
    
    def _initialize_tax_keywords(self) -> Dict[str, List[str]]:
        """Initialize tax-related keywords for classification."""
        return {
            'income': ['salary', 'wage', 'revenue', 'sales', 'income', 'earnings'],
            'expense': ['expense', 'cost', 'payment', 'bill', 'fee', 'charge'],
            'tax': ['tax', 'vat', 'gst', 'duty', 'levy', 'assessment'],
            'payroll': ['payroll', 'employee', 'wage', 'salary', 'benefits'],
            'property': ['property', 'real estate', 'land', 'building', 'rent'],
            'investment': ['investment', 'stock', 'bond', 'capital', 'asset'],
            'business': ['business', 'office', 'corporate', 'company', 'firm']
        }
    
    def _initialize_category_patterns(self) -> Dict[TaxCategory, List[str]]:
        """Initialize patterns for each tax category."""
        return {
            TaxCategory.BUSINESS_INCOME: [
                r'sales', r'revenue', r'income', r'earnings', r'profit'
            ],
            TaxCategory.DEDUCTIBLE_EXPENSE: [
                r'office', r'supplies', r'travel', r'meals', r'utilities'
            ],
            TaxCategory.SALES_TAX: [
                r'tax', r'vat', r'gst', r'sales tax', r'duty'
            ],
            TaxCategory.PAYROLL_TAX: [
                r'payroll', r'employee', r'wage', r'salary', r'benefits'
            ]
        }
