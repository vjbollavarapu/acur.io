import pytest
from decimal import Decimal
from unittest.mock import Mock, patch
from datetime import datetime, date

from reconciliation.models import Transaction, ReconciliationMatch, ReconciliationSession
from reconciliation.services.matching_service import MatchingService
from reconciliation.services.ai_matching import AIMatchingService


@pytest.mark.reconciliation
@pytest.mark.unit
class TestTransactionMatching:
    """Test transaction matching logic."""
    
    def test_exact_amount_match(self, tenant):
        """Test exact amount matching."""
        matching_service = MatchingService(tenant)
        
        # Create bank transaction
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        # Create system transaction with exact amount
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        matches = matching_service.find_exact_matches(bank_txn)
        
        assert len(matches) == 1
        assert matches[0] == system_txn
    
    def test_tolerance_based_match(self, tenant):
        """Test tolerance-based matching."""
        matching_service = MatchingService(tenant)
        
        # Create bank transaction
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        # Create system transaction within tolerance (2%)
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('98.50'),  # Within 2% tolerance
            reference="SYS001",
            source="system"
        )
        
        matches = matching_service.find_tolerance_matches(bank_txn, tolerance_percentage=2.0)
        
        assert len(matches) == 1
        assert matches[0] == system_txn
    
    def test_tolerance_based_match_outside_tolerance(self, tenant):
        """Test tolerance-based matching outside tolerance."""
        matching_service = MatchingService(tenant)
        
        # Create bank transaction
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        # Create system transaction outside tolerance
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('95.00'),  # Outside 2% tolerance
            reference="SYS001",
            source="system"
        )
        
        matches = matching_service.find_tolerance_matches(bank_txn, tolerance_percentage=2.0)
        
        assert len(matches) == 0
    
    def test_fuzzy_string_match(self, tenant):
        """Test fuzzy string matching."""
        matching_service = MatchingService(tenant)
        
        # Create bank transaction
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Amazon Payment",
            amount=Decimal('50.00'),
            reference="BANK001",
            source="bank"
        )
        
        # Create system transaction with similar description
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Amazon Pay",  # Similar to "Amazon Payment"
            amount=Decimal('50.00'),
            reference="SYS001",
            source="system"
        )
        
        matches = matching_service.find_fuzzy_matches(bank_txn, threshold=0.8)
        
        assert len(matches) == 1
        assert matches[0] == system_txn
    
    def test_fuzzy_string_match_low_similarity(self, tenant):
        """Test fuzzy string matching with low similarity."""
        matching_service = MatchingService(tenant)
        
        # Create bank transaction
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Amazon Payment",
            amount=Decimal('50.00'),
            reference="BANK001",
            source="bank"
        )
        
        # Create system transaction with very different description
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Grocery Store",  # Very different from "Amazon Payment"
            amount=Decimal('50.00'),
            reference="SYS001",
            source="system"
        )
        
        matches = matching_service.find_fuzzy_matches(bank_txn, threshold=0.8)
        
        assert len(matches) == 0
    
    def test_date_range_matching(self, tenant):
        """Test matching within date range."""
        matching_service = MatchingService(tenant)
        
        # Create bank transaction
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        # Create system transaction within date range
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 3),  # Within 3-day range
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        matches = matching_service.find_date_range_matches(bank_txn, days_range=3)
        
        assert len(matches) == 1
        assert matches[0] == system_txn
    
    def test_date_range_matching_outside_range(self, tenant):
        """Test matching outside date range."""
        matching_service = MatchingService(tenant)
        
        # Create bank transaction
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        # Create system transaction outside date range
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 10),  # Outside 3-day range
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        matches = matching_service.find_date_range_matches(bank_txn, days_range=3)
        
        assert len(matches) == 0
    
    def test_combined_matching_criteria(self, tenant):
        """Test matching with combined criteria."""
        matching_service = MatchingService(tenant)
        
        # Create bank transaction
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Amazon Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        # Create system transaction matching multiple criteria
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 2),  # Within date range
            description="Amazon Pay",  # Fuzzy match
            amount=Decimal('99.50'),  # Within tolerance
            reference="SYS001",
            source="system"
        )
        
        matches = matching_service.find_combined_matches(
            bank_txn,
            tolerance_percentage=1.0,
            fuzzy_threshold=0.8,
            days_range=3
        )
        
        assert len(matches) == 1
        assert matches[0] == system_txn


@pytest.mark.reconciliation
@pytest.mark.unit
class TestAIMatching:
    """Test AI-powered matching logic."""
    
    @patch('reconciliation.services.ai_matching.OpenAI')
    def test_ai_matching_success(self, mock_openai, tenant):
        """Test successful AI matching."""
        ai_service = AIMatchingService(tenant)
        
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '{"match": true, "confidence": 0.95, "reason": "High similarity in description and amount"}'
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        # Create transactions
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Payment to ABC Corp",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Invoice payment ABC Corporation",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        result = ai_service.evaluate_match(bank_txn, system_txn)
        
        assert result['match'] is True
        assert result['confidence'] == 0.95
        assert 'similarity' in result['reason']
    
    @patch('reconciliation.services.ai_matching.OpenAI')
    def test_ai_matching_no_match(self, mock_openai, tenant):
        """Test AI matching with no match."""
        ai_service = AIMatchingService(tenant)
        
        # Mock OpenAI response for no match
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '{"match": false, "confidence": 0.2, "reason": "Different amounts and descriptions"}'
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        # Create transactions
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Grocery Store Payment",
            amount=Decimal('50.00'),
            reference="BANK001",
            source="bank"
        )
        
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Office Supplies",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        result = ai_service.evaluate_match(bank_txn, system_txn)
        
        assert result['match'] is False
        assert result['confidence'] == 0.2
    
    @patch('reconciliation.services.ai_matching.OpenAI')
    def test_ai_matching_api_error(self, mock_openai, tenant):
        """Test AI matching with API error."""
        ai_service = AIMatchingService(tenant)
        
        # Mock OpenAI API error
        mock_openai.return_value.chat.completions.create.side_effect = Exception("API Error")
        
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        result = ai_service.evaluate_match(bank_txn, system_txn)
        
        assert result['match'] is False
        assert result['confidence'] == 0.0
        assert 'error' in result['reason'].lower()


@pytest.mark.reconciliation
@pytest.mark.unit
class TestReconciliationSession:
    """Test reconciliation session management."""
    
    def test_reconciliation_session_creation(self, tenant, user):
        """Test reconciliation session creation."""
        session = ReconciliationSession.objects.create(
            tenant=tenant,
            created_by=user,
            status='processing'
        )
        
        assert session.tenant == tenant
        assert session.created_by == user
        assert session.status == 'processing'
    
    def test_reconciliation_session_status_transitions(self, tenant, user):
        """Test reconciliation session status transitions."""
        session = ReconciliationSession.objects.create(
            tenant=tenant,
            created_by=user,
            status='processing'
        )
        
        # Test status transitions
        session.status = 'completed'
        session.save()
        assert session.status == 'completed'
        
        session.status = 'failed'
        session.save()
        assert session.status == 'failed'
    
    def test_reconciliation_session_metrics(self, tenant, user):
        """Test reconciliation session metrics calculation."""
        session = ReconciliationSession.objects.create(
            tenant=tenant,
            created_by=user,
            status='completed'
        )
        
        # Create transactions
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        # Create match
        ReconciliationMatch.objects.create(
            session=session,
            bank_transaction=bank_txn,
            system_transaction=system_txn,
            match_type='exact',
            confidence_score=1.0,
            status='matched'
        )
        
        # Create unmatched transaction
        unmatched_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Unmatched Transaction",
            amount=Decimal('50.00'),
            reference="UNMATCHED001",
            source="bank"
        )
        
        metrics = session.calculate_metrics()
        
        assert metrics['total_transactions'] == 2
        assert metrics['matched_transactions'] == 1
        assert metrics['unmatched_transactions'] == 1
        assert metrics['match_rate'] == 0.5


@pytest.mark.reconciliation
@pytest.mark.unit
class TestReconciliationMatch:
    """Test reconciliation match models."""
    
    def test_reconciliation_match_creation(self, tenant, user):
        """Test reconciliation match creation."""
        session = ReconciliationSession.objects.create(
            tenant=tenant,
            created_by=user,
            status='completed'
        )
        
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        match = ReconciliationMatch.objects.create(
            session=session,
            bank_transaction=bank_txn,
            system_transaction=system_txn,
            match_type='exact',
            confidence_score=1.0,
            status='matched'
        )
        
        assert match.session == session
        assert match.bank_transaction == bank_txn
        assert match.system_transaction == system_txn
        assert match.match_type == 'exact'
        assert match.confidence_score == 1.0
        assert match.status == 'matched'
    
    def test_reconciliation_match_status_transitions(self, tenant, user):
        """Test reconciliation match status transitions."""
        session = ReconciliationSession.objects.create(
            tenant=tenant,
            created_by=user,
            status='completed'
        )
        
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        match = ReconciliationMatch.objects.create(
            session=session,
            bank_transaction=bank_txn,
            system_transaction=system_txn,
            match_type='exact',
            confidence_score=1.0,
            status='matched'
        )
        
        # Test status transitions
        match.status = 'reviewed'
        match.save()
        assert match.status == 'reviewed'
        
        match.status = 'rejected'
        match.save()
        assert match.status == 'rejected'


@pytest.mark.reconciliation
@pytest.mark.integration
class TestReconciliationIntegration:
    """Integration tests for reconciliation functionality."""
    
    def test_full_reconciliation_workflow(self, tenant, user, authenticated_client):
        """Test complete reconciliation workflow via API."""
        # Create test transactions
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        # Test reconciliation via API
        response = authenticated_client.post('/api/tenant/reconciliation/run/', {
            'start_date': '2024-01-01',
            'end_date': '2024-01-31',
            'matching_criteria': {
                'exact_match': True,
                'tolerance_match': True,
                'fuzzy_match': True,
                'ai_match': False
            }
        })
        
        assert response.status_code == 201
        assert response.data['success'] is True
        
        # Verify reconciliation session was created
        session = ReconciliationSession.objects.filter(tenant=tenant).first()
        assert session is not None
        assert session.status == 'completed'
        
        # Verify matches were created
        matches = ReconciliationMatch.objects.filter(session=session)
        assert matches.count() == 1
        assert matches.first().status == 'matched'
    
    def test_reconciliation_with_manual_override(self, tenant, user, authenticated_client):
        """Test reconciliation with manual override."""
        # Create test transactions
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Different Description",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        # Create reconciliation session
        session = ReconciliationSession.objects.create(
            tenant=tenant,
            created_by=user,
            status='completed'
        )
        
        # Create match
        match = ReconciliationMatch.objects.create(
            session=session,
            bank_transaction=bank_txn,
            system_transaction=system_txn,
            match_type='manual',
            confidence_score=0.5,
            status='pending'
        )
        
        # Test manual override via API
        response = authenticated_client.patch(
            f'/api/tenant/reconciliation/matches/{match.id}/',
            {'status': 'matched', 'manual_override': True}
        )
        
        assert response.status_code == 200
        assert response.data['status'] == 'matched'
        assert response.data['manual_override'] is True
    
    def test_reconciliation_report_generation(self, tenant, user, authenticated_client):
        """Test reconciliation report generation."""
        # Create test reconciliation session
        session = ReconciliationSession.objects.create(
            tenant=tenant,
            created_by=user,
            status='completed'
        )
        
        # Create test matches
        bank_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="BANK001",
            source="bank"
        )
        
        system_txn = Transaction.objects.create(
            tenant=tenant,
            date=date(2024, 1, 1),
            description="Test Payment",
            amount=Decimal('100.00'),
            reference="SYS001",
            source="system"
        )
        
        ReconciliationMatch.objects.create(
            session=session,
            bank_transaction=bank_txn,
            system_transaction=system_txn,
            match_type='exact',
            confidence_score=1.0,
            status='matched'
        )
        
        # Test report generation via API
        response = authenticated_client.get(f'/api/tenant/reconciliation/sessions/{session.id}/report/')
        
        assert response.status_code == 200
        assert 'metrics' in response.data
        assert 'matches' in response.data
        assert response.data['metrics']['total_transactions'] == 1
        assert response.data['metrics']['matched_transactions'] == 1
