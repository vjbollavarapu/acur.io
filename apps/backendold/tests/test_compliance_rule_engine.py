import pytest
from decimal import Decimal
from unittest.mock import Mock, patch
from datetime import datetime, date

from compliance.models import ComplianceRule, ComplianceCheck, ComplianceReport
from compliance.services.rule_engine import RuleEngine
from compliance.services.ai_compliance import AIComplianceService


@pytest.mark.compliance
@pytest.mark.unit
class TestComplianceRuleEngine:
    """Test compliance rule engine functionality."""
    
    def test_rule_creation(self, tenant):
        """Test compliance rule creation."""
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name="VAT Threshold Rule",
            description="Ensure VAT is applied for amounts over threshold",
            rule_type="validation",
            condition="amount > 100",
            action="require_tax",
            severity="error",
            is_active=True
        )
        
        assert rule.tenant == tenant
        assert rule.name == "VAT Threshold Rule"
        assert rule.condition == "amount > 100"
        assert rule.action == "require_tax"
        assert rule.severity == "error"
        assert rule.is_active is True
    
    def test_simple_condition_evaluation(self, tenant):
        """Test simple condition evaluation."""
        rule_engine = RuleEngine(tenant)
        
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name="Amount Threshold",
            condition="amount > 100",
            action="flag",
            severity="warning"
        )
        
        # Test data that should trigger the rule
        test_data = {"amount": 150}
        result = rule_engine.evaluate_rule(rule, test_data)
        
        assert result['triggered'] is True
        assert result['action'] == "flag"
        assert result['severity'] == "warning"
        
        # Test data that should not trigger the rule
        test_data = {"amount": 50}
        result = rule_engine.evaluate_rule(rule, test_data)
        
        assert result['triggered'] is False
    
    def test_complex_condition_evaluation(self, tenant):
        """Test complex condition evaluation."""
        rule_engine = RuleEngine(tenant)
        
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name="Complex Rule",
            condition="amount > 100 and tax_code == 'VAT' and supplier_type == 'business'",
            action="require_invoice",
            severity="error"
        )
        
        # Test data that should trigger the rule
        test_data = {
            "amount": 150,
            "tax_code": "VAT",
            "supplier_type": "business"
        }
        result = rule_engine.evaluate_rule(rule, test_data)
        
        assert result['triggered'] is True
        assert result['action'] == "require_invoice"
        
        # Test data that should not trigger the rule
        test_data = {
            "amount": 150,
            "tax_code": "EXEMPT",
            "supplier_type": "business"
        }
        result = rule_engine.evaluate_rule(rule, test_data)
        
        assert result['triggered'] is False
    
    def test_date_condition_evaluation(self, tenant):
        """Test date condition evaluation."""
        rule_engine = RuleEngine(tenant)
        
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name="Date Rule",
            condition="date > '2024-01-01'",
            action="flag",
            severity="info"
        )
        
        # Test data that should trigger the rule
        test_data = {"date": date(2024, 6, 1)}
        result = rule_engine.evaluate_rule(rule, test_data)
        
        assert result['triggered'] is True
        
        # Test data that should not trigger the rule
        test_data = {"date": date(2023, 12, 1)}
        result = rule_engine.evaluate_rule(rule, test_data)
        
        assert result['triggered'] is False
    
    def test_string_condition_evaluation(self, tenant):
        """Test string condition evaluation."""
        rule_engine = RuleEngine(tenant)
        
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name="String Rule",
            condition="description contains 'payment'",
            action="categorize",
            severity="info"
        )
        
        # Test data that should trigger the rule
        test_data = {"description": "Payment to supplier"}
        result = rule_engine.evaluate_rule(rule, test_data)
        
        assert result['triggered'] is True
        
        # Test data that should not trigger the rule
        test_data = {"description": "Invoice received"}
        result = rule_engine.evaluate_rule(rule, test_data)
        
        assert result['triggered'] is False
    
    def test_numeric_condition_evaluation(self, tenant):
        """Test numeric condition evaluation."""
        rule_engine = RuleEngine(tenant)
        
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name="Numeric Rule",
            condition="amount >= 1000",
            action="flag_large_transaction",
            severity="warning"
        )
        
        # Test data that should trigger the rule
        test_data = {"amount": Decimal('1500.00')}
        result = rule_engine.evaluate_rule(rule, test_data)
        
        assert result['triggered'] is True
        
        # Test data that should not trigger the rule
        test_data = {"amount": Decimal('500.00')}
        result = rule_engine.evaluate_rule(rule, test_data)
        
        assert result['triggered'] is False
    
    def test_multiple_rules_evaluation(self, tenant):
        """Test evaluation of multiple rules."""
        rule_engine = RuleEngine(tenant)
        
        # Create multiple rules
        rule1 = ComplianceRule.objects.create(
            tenant=tenant,
            name="Amount Rule",
            condition="amount > 100",
            action="flag",
            severity="warning"
        )
        
        rule2 = ComplianceRule.objects.create(
            tenant=tenant,
            name="Tax Rule",
            condition="tax_amount == 0 and amount > 50",
            action="require_tax",
            severity="error"
        )
        
        rule3 = ComplianceRule.objects.create(
            tenant=tenant,
            name="Description Rule",
            condition="description is None",
            action="require_description",
            severity="error"
        )
        
        # Test data that should trigger multiple rules
        test_data = {
            "amount": 150,
            "tax_amount": 0,
            "description": None
        }
        
        results = rule_engine.evaluate_rules([rule1, rule2, rule3], test_data)
        
        assert len(results) == 3
        assert results[0]['triggered'] is True  # Amount rule
        assert results[1]['triggered'] is True  # Tax rule
        assert results[2]['triggered'] is True  # Description rule
    
    def test_rule_priority_evaluation(self, tenant):
        """Test rule priority evaluation."""
        rule_engine = RuleEngine(tenant)
        
        # Create rules with different priorities
        rule1 = ComplianceRule.objects.create(
            tenant=tenant,
            name="High Priority Rule",
            condition="amount > 1000",
            action="flag_critical",
            severity="error",
            priority=1
        )
        
        rule2 = ComplianceRule.objects.create(
            tenant=tenant,
            name="Low Priority Rule",
            condition="amount > 100",
            action="flag_warning",
            severity="warning",
            priority=10
        )
        
        test_data = {"amount": 1500}
        
        # Test that higher priority rules are evaluated first
        results = rule_engine.evaluate_rules_by_priority([rule1, rule2], test_data)
        
        assert len(results) == 2
        assert results[0]['rule'].priority == 1  # Higher priority first
        assert results[1]['rule'].priority == 10  # Lower priority second


@pytest.mark.compliance
@pytest.mark.unit
class TestComplianceCheck:
    """Test compliance check functionality."""
    
    def test_compliance_check_creation(self, tenant):
        """Test compliance check creation."""
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name="Test Rule",
            condition="amount > 100",
            action="flag",
            severity="warning"
        )
        
        check = ComplianceCheck.objects.create(
            tenant=tenant,
            rule=rule,
            transaction_data={"amount": 150},
            status="pending"
        )
        
        assert check.tenant == tenant
        assert check.rule == rule
        assert check.transaction_data["amount"] == 150
        assert check.status == "pending"
    
    def test_compliance_check_execution(self, tenant):
        """Test compliance check execution."""
        rule_engine = RuleEngine(tenant)
        
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name="Test Rule",
            condition="amount > 100",
            action="flag",
            severity="warning"
        )
        
        check = ComplianceCheck.objects.create(
            tenant=tenant,
            rule=rule,
            transaction_data={"amount": 150},
            status="pending"
        )
        
        result = rule_engine.execute_check(check)
        
        assert result['status'] == "completed"
        assert result['triggered'] is True
        assert result['action'] == "flag"
        assert result['severity'] == "warning"
    
    def test_compliance_check_failure(self, tenant):
        """Test compliance check execution failure."""
        rule_engine = RuleEngine(tenant)
        
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name="Invalid Rule",
            condition="invalid_condition",
            action="flag",
            severity="warning"
        )
        
        check = ComplianceCheck.objects.create(
            tenant=tenant,
            rule=rule,
            transaction_data={"amount": 150},
            status="pending"
        )
        
        result = rule_engine.execute_check(check)
        
        assert result['status'] == "failed"
        assert result['error'] is not None


@pytest.mark.compliance
@pytest.mark.unit
class TestAIComplianceService:
    """Test AI-powered compliance functionality."""
    
    @patch('compliance.services.ai_compliance.OpenAI')
    def test_ai_compliance_check_success(self, mock_openai, tenant):
        """Test successful AI compliance check."""
        ai_service = AIComplianceService(tenant)
        
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''
        {
            "compliance_status": "non_compliant",
            "issues": [
                {
                    "type": "missing_vat",
                    "severity": "error",
                    "message": "VAT should be applied for this transaction",
                    "suggestion": "Add VAT calculation"
                }
            ],
            "confidence": 0.95
        }
        '''
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        transaction_data = {
            "amount": 150,
            "tax_amount": 0,
            "supplier_type": "business",
            "description": "Business expense"
        }
        
        result = ai_service.check_compliance(transaction_data)
        
        assert result['compliance_status'] == "non_compliant"
        assert len(result['issues']) == 1
        assert result['issues'][0]['type'] == "missing_vat"
        assert result['confidence'] == 0.95
    
    @patch('compliance.services.ai_compliance.OpenAI')
    def test_ai_compliance_check_compliant(self, mock_openai, tenant):
        """Test AI compliance check for compliant transaction."""
        ai_service = AIComplianceService(tenant)
        
        # Mock OpenAI response for compliant transaction
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''
        {
            "compliance_status": "compliant",
            "issues": [],
            "confidence": 0.98
        }
        '''
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        transaction_data = {
            "amount": 100,
            "tax_amount": 20,
            "tax_code": "VAT",
            "supplier_type": "business",
            "description": "Business expense with VAT"
        }
        
        result = ai_service.check_compliance(transaction_data)
        
        assert result['compliance_status'] == "compliant"
        assert len(result['issues']) == 0
        assert result['confidence'] == 0.98
    
    @patch('compliance.services.ai_compliance.OpenAI')
    def test_ai_compliance_check_api_error(self, mock_openai, tenant):
        """Test AI compliance check with API error."""
        ai_service = AIComplianceService(tenant)
        
        # Mock OpenAI API error
        mock_openai.return_value.chat.completions.create.side_effect = Exception("API Error")
        
        transaction_data = {"amount": 100}
        
        result = ai_service.check_compliance(transaction_data)
        
        assert result['compliance_status'] == "error"
        assert 'error' in result
        assert result['confidence'] == 0.0
    
    @patch('compliance.services.ai_compliance.OpenAI')
    def test_ai_compliance_batch_check(self, mock_openai, tenant):
        """Test AI compliance batch check."""
        ai_service = AIComplianceService(tenant)
        
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''
        {
            "compliance_status": "non_compliant",
            "issues": [
                {
                    "type": "missing_vat",
                    "severity": "error",
                    "message": "VAT should be applied",
                    "suggestion": "Add VAT calculation"
                }
            ],
            "confidence": 0.95
        }
        '''
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        transactions = [
            {"amount": 150, "tax_amount": 0},
            {"amount": 200, "tax_amount": 0},
            {"amount": 50, "tax_amount": 10}
        ]
        
        results = ai_service.batch_check_compliance(transactions)
        
        assert len(results) == 3
        assert all(result['compliance_status'] == "non_compliant" for result in results)
        assert all(len(result['issues']) == 1 for result in results)


@pytest.mark.compliance
@pytest.mark.unit
class TestComplianceReport:
    """Test compliance report functionality."""
    
    def test_compliance_report_creation(self, tenant, user):
        """Test compliance report creation."""
        report = ComplianceReport.objects.create(
            tenant=tenant,
            created_by=user,
            report_type="monthly",
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            status="generated"
        )
        
        assert report.tenant == tenant
        assert report.created_by == user
        assert report.report_type == "monthly"
        assert report.period_start == date(2024, 1, 1)
        assert report.period_end == date(2024, 1, 31)
        assert report.status == "generated"
    
    def test_compliance_report_metrics(self, tenant, user):
        """Test compliance report metrics calculation."""
        report = ComplianceReport.objects.create(
            tenant=tenant,
            created_by=user,
            report_type="monthly",
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            status="generated"
        )
        
        # Create test rules
        rule1 = ComplianceRule.objects.create(
            tenant=tenant,
            name="Rule 1",
            condition="amount > 100",
            action="flag",
            severity="warning"
        )
        
        rule2 = ComplianceRule.objects.create(
            tenant=tenant,
            name="Rule 2",
            condition="tax_amount == 0",
            action="require_tax",
            severity="error"
        )
        
        # Create test checks
        ComplianceCheck.objects.create(
            tenant=tenant,
            rule=rule1,
            transaction_data={"amount": 150},
            status="completed",
            triggered=True,
            report=report
        )
        
        ComplianceCheck.objects.create(
            tenant=tenant,
            rule=rule2,
            transaction_data={"amount": 200, "tax_amount": 0},
            status="completed",
            triggered=True,
            report=report
        )
        
        ComplianceCheck.objects.create(
            tenant=tenant,
            rule=rule1,
            transaction_data={"amount": 50},
            status="completed",
            triggered=False,
            report=report
        )
        
        metrics = report.calculate_metrics()
        
        assert metrics['total_checks'] == 3
        assert metrics['triggered_checks'] == 2
        assert metrics['passed_checks'] == 1
        assert metrics['compliance_rate'] == 1/3
        assert metrics['error_count'] == 1
        assert metrics['warning_count'] == 1
    
    def test_compliance_report_export(self, tenant, user):
        """Test compliance report export."""
        report = ComplianceReport.objects.create(
            tenant=tenant,
            created_by=user,
            report_type="monthly",
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            status="generated"
        )
        
        # Create test data
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name="Test Rule",
            condition="amount > 100",
            action="flag",
            severity="warning"
        )
        
        ComplianceCheck.objects.create(
            tenant=tenant,
            rule=rule,
            transaction_data={"amount": 150},
            status="completed",
            triggered=True,
            report=report
        )
        
        # Test PDF export
        pdf_data = report.export_to_pdf()
        assert pdf_data is not None
        assert len(pdf_data) > 0
        
        # Test Excel export
        excel_data = report.export_to_excel()
        assert excel_data is not None
        assert len(excel_data) > 0


@pytest.mark.compliance
@pytest.mark.integration
class TestComplianceIntegration:
    """Integration tests for compliance functionality."""
    
    def test_full_compliance_check_workflow(self, tenant, user, authenticated_client):
        """Test complete compliance check workflow via API."""
        # Create compliance rule
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name="VAT Threshold Rule",
            condition="amount > 100 and tax_amount == 0",
            action="require_tax",
            severity="error"
        )
        
        # Test compliance check via API
        response = authenticated_client.post('/api/tenant/compliance/check/', {
            'transaction_data': {
                'amount': 150,
                'tax_amount': 0,
                'supplier_type': 'business',
                'description': 'Business expense'
            },
            'rule_ids': [rule.id]
        })
        
        assert response.status_code == 201
        assert response.data['success'] is True
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['triggered'] is True
        assert response.data['results'][0]['severity'] == 'error'
    
    def test_compliance_report_generation(self, tenant, user, authenticated_client):
        """Test compliance report generation via API."""
        # Create test compliance data
        rule = ComplianceRule.objects.create(
            tenant=tenant,
            name="Test Rule",
            condition="amount > 100",
            action="flag",
            severity="warning"
        )
        
        report = ComplianceReport.objects.create(
            tenant=tenant,
            created_by=user,
            report_type="monthly",
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            status="generated"
        )
        
        ComplianceCheck.objects.create(
            tenant=tenant,
            rule=rule,
            transaction_data={"amount": 150},
            status="completed",
            triggered=True,
            report=report
        )
        
        # Test report retrieval via API
        response = authenticated_client.get(f'/api/tenant/compliance/reports/{report.id}/')
        
        assert response.status_code == 200
        assert response.data['id'] == report.id
        assert response.data['status'] == 'generated'
        assert 'metrics' in response.data
    
    def test_ai_compliance_check_api(self, tenant, user, authenticated_client):
        """Test AI compliance check via API."""
        # Mock AI service response
        with patch('compliance.services.ai_compliance.AIComplianceService.check_compliance') as mock_check:
            mock_check.return_value = {
                'compliance_status': 'non_compliant',
                'issues': [
                    {
                        'type': 'missing_vat',
                        'severity': 'error',
                        'message': 'VAT should be applied',
                        'suggestion': 'Add VAT calculation'
                    }
                ],
                'confidence': 0.95
            }
            
            response = authenticated_client.post('/api/tenant/compliance/ai-check/', {
                'transaction_data': {
                    'amount': 150,
                    'tax_amount': 0,
                    'supplier_type': 'business',
                    'description': 'Business expense'
                }
            })
            
            assert response.status_code == 200
            assert response.data['compliance_status'] == 'non_compliant'
            assert len(response.data['issues']) == 1
            assert response.data['confidence'] == 0.95
    
    def test_compliance_rule_management_api(self, tenant, user, authenticated_client):
        """Test compliance rule management via API."""
        # Test rule creation
        response = authenticated_client.post('/api/tenant/compliance/rules/', {
            'name': 'Test Rule',
            'description': 'Test compliance rule',
            'condition': 'amount > 100',
            'action': 'flag',
            'severity': 'warning'
        })
        
        assert response.status_code == 201
        assert response.data['name'] == 'Test Rule'
        assert response.data['condition'] == 'amount > 100'
        
        rule_id = response.data['id']
        
        # Test rule update
        response = authenticated_client.patch(f'/api/tenant/compliance/rules/{rule_id}/', {
            'severity': 'error'
        })
        
        assert response.status_code == 200
        assert response.data['severity'] == 'error'
        
        # Test rule listing
        response = authenticated_client.get('/api/tenant/compliance/rules/')
        
        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]['name'] == 'Test Rule'
