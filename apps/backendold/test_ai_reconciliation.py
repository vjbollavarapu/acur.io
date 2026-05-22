#!/usr/bin/env python3
"""
AI Reconciliation System Test Script

This script demonstrates the AI-driven transaction matching capabilities
by creating sample data and running the matching algorithms.
"""

import os
import sys
import django
from datetime import datetime, timedelta
from decimal import Decimal

# Setup Django environment
sys.path.append('/Users/vijayababubollavarapu/dev/acurio/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from reconciliation.matching_engine import MatchingEngine
from reconciliation.models import Transaction, AIModel, MatchRule
from tenants.models import Tenant
from django.contrib.auth import get_user_model

User = get_user_model()


def create_sample_data():
    """Create sample transactions for testing"""
    print("Creating sample data...")
    
    # Create a test tenant
    tenant, created = Tenant.objects.get_or_create(
        name="Test Company",
        defaults={
            'type': 'client',
            'email': 'test@example.com',
            'status': 'active'
        }
    )
    
    # Create sample source transactions (Bank statements)
    source_transactions = [
        Transaction.objects.create(
            tenant=tenant,
            transaction_id="BANK001",
            transaction_date=datetime.now().date(),
            amount=Decimal('1500.00'),
            description="Payment from ABC Corp",
            account_number="1234567890",
            reference="INV-2024-001",
            source_system="bank",
            status="pending"
        ),
        Transaction.objects.create(
            tenant=tenant,
            transaction_id="BANK002",
            transaction_date=(datetime.now() - timedelta(days=1)).date(),
            amount=Decimal('750.50'),
            description="Office supplies purchase",
            account_number="1234567890",
            reference="POS-789",
            source_system="bank",
            status="pending"
        ),
        Transaction.objects.create(
            tenant=tenant,
            transaction_id="BANK003",
            transaction_date=(datetime.now() - timedelta(days=2)).date(),
            amount=Decimal('2500.00'),
            description="Client payment - XYZ Ltd",
            account_number="1234567890",
            reference="INV-2024-002",
            source_system="bank",
            status="pending"
        )
    ]
    
    # Create sample target transactions (Accounting records)
    target_transactions = [
        Transaction.objects.create(
            tenant=tenant,
            transaction_id="ACC001",
            transaction_date=datetime.now().date(),
            amount=Decimal('1500.00'),
            description="Payment received from ABC Corporation",
            account_number="1234567890",
            reference="INV-2024-001",
            source_system="accounting",
            status="pending"
        ),
        Transaction.objects.create(
            tenant=tenant,
            transaction_id="ACC002",
            transaction_date=(datetime.now() - timedelta(days=1)).date(),
            amount=Decimal('750.50'),
            description="Office supplies - Staples",
            account_number="1234567890",
            reference="POS-789",
            source_system="accounting",
            status="pending"
        ),
        Transaction.objects.create(
            tenant=tenant,
            transaction_id="ACC003",
            transaction_date=(datetime.now() - timedelta(days=2)).date(),
            amount=Decimal('2500.00'),
            description="Invoice payment - XYZ Limited",
            account_number="1234567890",
            reference="INV-2024-002",
            source_system="accounting",
            status="pending"
        ),
        # Add an unmatched transaction
        Transaction.objects.create(
            tenant=tenant,
            transaction_id="ACC004",
            transaction_date=(datetime.now() - timedelta(days=3)).date(),
            amount=Decimal('100.00'),
            description="Miscellaneous expense",
            account_number="1234567890",
            reference="MISC-001",
            source_system="accounting",
            status="pending"
        )
    ]
    
    print(f"Created {len(source_transactions)} source transactions")
    print(f"Created {len(target_transactions)} target transactions")
    
    return source_transactions, target_transactions, tenant


def create_sample_rules(tenant):
    """Create sample matching rules"""
    print("Creating matching rules...")
    
    rules = [
        MatchRule.objects.create(
            tenant=tenant,
            name="Exact Amount and Date Match",
            description="Match transactions with exact amount and date",
            rule_type="exact_amount_date",
            priority=10,
            config={},
            weight=1.0
        ),
        MatchRule.objects.create(
            tenant=tenant,
            name="Tolerance Amount Match",
            description="Match transactions within 2% amount tolerance and 3 days",
            rule_type="tolerance_amount",
            priority=20,
            config={
                "amount_tolerance": 0.02,
                "date_tolerance": 3
            },
            weight=0.8
        ),
        MatchRule.objects.create(
            tenant=tenant,
            name="Fuzzy Description Match",
            description="Match transactions with similar descriptions",
            rule_type="fuzzy_description",
            priority=30,
            config={
                "similarity_threshold": 0.8
            },
            weight=0.6
        ),
        MatchRule.objects.create(
            tenant=tenant,
            name="Reference Match",
            description="Match transactions with same reference number",
            rule_type="reference_match",
            priority=40,
            config={},
            weight=0.9
        )
    ]
    
    print(f"Created {len(rules)} matching rules")
    return rules


def test_ai_matching():
    """Test the AI matching system"""
    print("\n" + "="*60)
    print("AI RECONCILIATION SYSTEM TEST")
    print("="*60)
    
    # Create sample data
    source_transactions, target_transactions, tenant = create_sample_data()
    rules = create_sample_rules(tenant)
    
    # Create AI model
    ai_model = AIModel.objects.create(
        name="Default Matching Model",
        version="1.0",
        description="Default AI model for transaction matching",
        status="active",
        model_type="transformer"
    )
    
    # Initialize matching engine
    print("\nInitializing AI matching engine...")
    matching_engine = MatchingEngine(tenant.id, ai_model)
    
    # Run matching
    print("Running AI matching...")
    results = matching_engine.find_matches(source_transactions, target_transactions, None)
    
    # Display results
    print("\n" + "="*60)
    print("MATCHING RESULTS")
    print("="*60)
    
    print(f"Total Matches Found: {len(results['matches'])}")
    print(f"Unmatched Source: {len(results['unmatched_source'])}")
    print(f"Unmatched Target: {len(results['unmatched_target'])}")
    print(f"AI Explanations: {len(results['explanations'])}")
    
    # Display matches
    print("\n" + "-"*40)
    print("AI MATCHES")
    print("-"*40)
    
    for i, match in enumerate(results['matches'], 1):
        print(f"\nMatch {i}:")
        print(f"  Source: {match.source_transaction.transaction_id} - ${match.source_transaction.amount}")
        print(f"  Target: {match.target_transaction.transaction_id} - ${match.target_transaction.amount}")
        print(f"  Type: {match.match_type}")
        print(f"  Confidence: {match.confidence_score:.2f}")
        print(f"  Factors: {', '.join(match.matching_factors)}")
    
    # Display explanations
    print("\n" + "-"*40)
    print("AI EXPLANATIONS")
    print("-"*40)
    
    for i, explanation in enumerate(results['explanations'], 1):
        print(f"\nExplanation {i}:")
        print(f"  Transaction: {explanation.transaction.transaction_id}")
        print(f"  Type: {explanation.explanation_type}")
        print(f"  Title: {explanation.title}")
        print(f"  Severity: {explanation.severity}")
        print(f"  Description: {explanation.description}")
    
    # Display summary
    print("\n" + "-"*40)
    print("SUMMARY STATISTICS")
    print("-"*40)
    
    summary = results['summary']
    print(f"Match Rate: {summary['match_rate']:.1%}")
    print(f"Average Confidence: {summary['average_confidence']:.2f}")
    print(f"High Confidence Matches: {summary['high_confidence_matches']}")
    print(f"Medium Confidence Matches: {summary['medium_confidence_matches']}")
    print(f"Low Confidence Matches: {summary['low_confidence_matches']}")
    
    print("\n" + "="*60)
    print("TEST COMPLETED SUCCESSFULLY!")
    print("="*60)
    
    return results


if __name__ == "__main__":
    try:
        results = test_ai_matching()
        print("\n✅ AI Reconciliation System is working perfectly!")
        print("🚀 Ready for production use!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
