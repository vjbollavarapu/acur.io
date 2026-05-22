"""
Compliance serializers for API endpoints.

Provides serializers for TaxRule, TaxFiling, and TaxCategory models.
"""

from rest_framework import serializers
from decimal import Decimal
from datetime import date, datetime
from .models import TaxRule, TaxFiling, TaxCategory, ComplianceResult, TrialBalance, FinancialReport, ForecastResult


class TaxRuleSerializer(serializers.ModelSerializer):
    """
    Serializer for TaxRule model.
    """
    
    # Computed fields
    is_current = serializers.BooleanField(read_only=True)
    rate_percentage = serializers.SerializerMethodField()
    days_until_expiry = serializers.SerializerMethodField()
    
    class Meta:
        model = TaxRule
        fields = [
            'id', 'country_code', 'jurisdiction', 'rule_name', 'rate', 'rate_percentage',
            'effective_date', 'expiry_date', 'rule_type', 'description',
            'minimum_threshold', 'maximum_threshold', 'ai_category', 'ai_confidence',
            'ai_reasoning', 'is_active', 'last_updated', 'is_current', 'days_until_expiry',
            'metadata', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'ai_category', 'ai_confidence', 'ai_reasoning', 'last_updated',
            'created_at', 'updated_at'
        ]
    
    def get_rate_percentage(self, obj):
        """Get tax rate as percentage."""
        return obj.get_rate_percentage()
    
    def get_days_until_expiry(self, obj):
        """Get days until expiry."""
        if obj.expiry_date:
            today = date.today()
            if obj.expiry_date > today:
                return (obj.expiry_date - today).days
        return None
    
    def validate_country_code(self, value):
        """Validate country code."""
        if len(value) != 2:
            raise serializers.ValidationError("Country code must be 2 characters")
        return value.upper()
    
    def validate_rate(self, value):
        """Validate tax rate."""
        if value < 0 or value > 1:
            raise serializers.ValidationError("Tax rate must be between 0.0000 and 1.0000")
        return value
    
    def validate_effective_date(self, value):
        """Validate effective date."""
        if value > date.today() + datetime.timedelta(days=365):
            raise serializers.ValidationError("Effective date cannot be more than 1 year in the future")
        return value
    
    def validate_expiry_date(self, value):
        """Validate expiry date."""
        if value and value <= self.initial_data.get('effective_date', date.today()):
            raise serializers.ValidationError("Expiry date must be after effective date")
        return value
    
    def validate(self, attrs):
        """Validate tax rule data."""
        # Validate threshold ranges
        min_threshold = attrs.get('minimum_threshold')
        max_threshold = attrs.get('maximum_threshold')
        
        if min_threshold and max_threshold and min_threshold >= max_threshold:
            raise serializers.ValidationError("Minimum threshold must be less than maximum threshold")
        
        return attrs


class TaxFilingSerializer(serializers.ModelSerializer):
    """
    Serializer for TaxFiling model.
    """
    
    # Computed fields
    is_overdue = serializers.BooleanField(read_only=True)
    is_due_soon = serializers.SerializerMethodField()
    balance_due = serializers.SerializerMethodField()
    is_fully_paid = serializers.BooleanField(read_only=True)
    reviewed_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = TaxFiling
        fields = [
            'id', 'period_start', 'period_end', 'liability_amount', 'filing_status',
            'submitted_at', 'filing_type', 'tax_year', 'jurisdiction', 'country_code',
            'payment_amount', 'payment_date', 'payment_method', 'filing_reference',
            'due_date', 'extension_date', 'reviewed_by', 'reviewed_by_name', 'reviewed_at',
            'review_notes', 'ai_processed', 'ai_confidence', 'ai_reasoning',
            'is_overdue', 'is_due_soon', 'balance_due', 'is_fully_paid', 'metadata',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'submitted_at', 'reviewed_by', 'reviewed_at', 'ai_processed',
            'ai_confidence', 'ai_reasoning', 'created_at', 'updated_at'
        ]
    
    def get_is_due_soon(self, obj):
        """Check if filing is due soon."""
        return obj.is_due_soon()
    
    def get_balance_due(self, obj):
        """Get remaining balance due."""
        return obj.get_balance_due()
    
    def get_reviewed_by_name(self, obj):
        """Get the name of the user who reviewed this filing."""
        if obj.reviewed_by:
            return f"{obj.reviewed_by.first_name} {obj.reviewed_by.last_name}".strip() or obj.reviewed_by.username
        return None
    
    def validate_liability_amount(self, value):
        """Validate liability amount."""
        if value < 0:
            raise serializers.ValidationError("Liability amount cannot be negative")
        return value
    
    def validate_payment_amount(self, value):
        """Validate payment amount."""
        if value < 0:
            raise serializers.ValidationError("Payment amount cannot be negative")
        return value
    
    def validate_period_start(self, value):
        """Validate period start date."""
        if value > date.today():
            raise serializers.ValidationError("Period start date cannot be in the future")
        return value
    
    def validate_period_end(self, value):
        """Validate period end date."""
        if value > date.today():
            raise serializers.ValidationError("Period end date cannot be in the future")
        return value
    
    def validate(self, attrs):
        """Validate tax filing data."""
        # Validate period dates
        period_start = attrs.get('period_start')
        period_end = attrs.get('period_end')
        
        if period_start and period_end and period_start >= period_end:
            raise serializers.ValidationError("Period start date must be before period end date")
        
        # Validate payment amount vs liability
        liability_amount = attrs.get('liability_amount', 0)
        payment_amount = attrs.get('payment_amount', 0)
        
        if payment_amount > liability_amount:
            raise serializers.ValidationError("Payment amount cannot exceed liability amount")
        
        return attrs


class TaxCategorySerializer(serializers.ModelSerializer):
    """
    Serializer for TaxCategory model.
    """
    
    # Computed fields
    is_parent = serializers.BooleanField(read_only=True)
    is_child = serializers.BooleanField(read_only=True)
    subcategory_count = serializers.SerializerMethodField()
    all_keywords = serializers.SerializerMethodField()
    
    class Meta:
        model = TaxCategory
        fields = [
            'id', 'name', 'description', 'category_code', 'parent_category',
            'keywords', 'rules', 'is_deductible', 'tax_rate', 'is_active',
            'is_parent', 'is_child', 'subcategory_count', 'all_keywords',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at'
        ]
    
    def get_subcategory_count(self, obj):
        """Get number of subcategories."""
        return obj.subcategories.count()
    
    def get_all_keywords(self, obj):
        """Get all keywords including parent categories."""
        return obj.get_all_keywords()
    
    def validate_category_code(self, value):
        """Validate category code."""
        if not value or len(value) < 2:
            raise serializers.ValidationError("Category code must be at least 2 characters")
        return value.upper()
    
    def validate_parent_category(self, value):
        """Validate parent category."""
        if value and value.tenant_id != self.context.get('request').tenant_id:
            raise serializers.ValidationError("Parent category must belong to the same tenant")
        return value
    
    def validate(self, attrs):
        """Validate tax category data."""
        # Validate parent category hierarchy
        parent_category = attrs.get('parent_category')
        if parent_category and parent_category.parent_category:
            raise serializers.ValidationError("Cannot create more than 2 levels of categories")
        
        return attrs


class TaxFilingCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating tax filings.
    """
    
    class Meta:
        model = TaxFiling
        fields = [
            'period_start', 'period_end', 'liability_amount', 'filing_type',
            'tax_year', 'jurisdiction', 'country_code', 'due_date', 'extension_date'
        ]
    
    def validate_tax_year(self, value):
        """Validate tax year."""
        current_year = date.today().year
        if value < current_year - 5 or value > current_year + 1:
            raise serializers.ValidationError("Tax year must be within 5 years of current year")
        return value


class TaxFilingSubmitSerializer(serializers.Serializer):
    """
    Serializer for submitting tax filings.
    """
    
    payment_amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        required=False,
        default=Decimal('0.00')
    )
    payment_date = serializers.DateField(required=False)
    payment_method = serializers.CharField(max_length=50, required=False)
    filing_reference = serializers.CharField(max_length=100, required=False)
    
    def validate_payment_amount(self, value):
        """Validate payment amount."""
        if value < 0:
            raise serializers.ValidationError("Payment amount cannot be negative")
        return value


class TaxFilingReviewSerializer(serializers.Serializer):
    """
    Serializer for reviewing tax filings.
    """
    
    action = serializers.ChoiceField(choices=['approve', 'reject'])
    notes = serializers.CharField(required=False, allow_blank=True)
    
    def validate_notes(self, value):
        """Validate review notes."""
        if not value and self.initial_data.get('action') == 'reject':
            raise serializers.ValidationError("Notes are required when rejecting a filing")
        return value


class TaxRuleBulkCreateSerializer(serializers.Serializer):
    """
    Serializer for bulk creating tax rules.
    """
    
    tax_rules = TaxRuleSerializer(many=True)
    overwrite_existing = serializers.BooleanField(default=False)
    
    def validate_tax_rules(self, value):
        """Validate tax rules list."""
        if not value:
            raise serializers.ValidationError("Tax rules list cannot be empty")
        return value
    
    def create(self, validated_data):
        """Create multiple tax rules."""
        tax_rules_data = validated_data['tax_rules']
        overwrite_existing = validated_data['overwrite_existing']
        
        # Get tenant context
        tenant_id = self.context.get('request').tenant_id if hasattr(self.context.get('request'), 'tenant_id') else None
        user = self.context.get('request').user if hasattr(self.context.get('request'), 'user') else None
        
        created_rules = []
        updated_rules = []
        
        for rule_data in tax_rules_data:
            # Check if rule already exists
            existing_rule = TaxRule.objects.filter(
                tenant_id=tenant_id,
                country_code=rule_data['country_code'],
                jurisdiction=rule_data['jurisdiction'],
                rule_name=rule_data['rule_name'],
                effective_date=rule_data['effective_date']
            ).first()
            
            if existing_rule and overwrite_existing:
                # Update existing rule
                for key, value in rule_data.items():
                    setattr(existing_rule, key, value)
                existing_rule.updated_by = user
                existing_rule.save()
                updated_rules.append(existing_rule)
            elif not existing_rule:
                # Create new rule
                rule = TaxRule.objects.create(
                    tenant_id=tenant_id,
                    created_by=user,
                    **rule_data
                )
                created_rules.append(rule)
        
        return {
            'created_rules': created_rules,
            'updated_rules': updated_rules,
            'created_count': len(created_rules),
            'updated_count': len(updated_rules)
        }


class TaxFilingBulkCreateSerializer(serializers.Serializer):
    """
    Serializer for bulk creating tax filings.
    """
    
    tax_filings = TaxFilingCreateSerializer(many=True)
    batch_name = serializers.CharField(required=False, allow_blank=True)
    
    def validate_tax_filings(self, value):
        """Validate tax filings list."""
        if not value:
            raise serializers.ValidationError("Tax filings list cannot be empty")
        return value
    
    def create(self, validated_data):
        """Create multiple tax filings."""
        tax_filings_data = validated_data['tax_filings']
        batch_name = validated_data.get('batch_name', '')
        
        # Get tenant context
        tenant_id = self.context.get('request').tenant_id if hasattr(self.context.get('request'), 'tenant_id') else None
        user = self.context.get('request').user if hasattr(self.context.get('request'), 'user') else None
        
        created_filings = []
        for filing_data in tax_filings_data:
            filing = TaxFiling.objects.create(
                tenant_id=tenant_id,
                created_by=user,
                **filing_data
            )
            created_filings.append(filing)
        
        return {
            'filings': created_filings,
            'count': len(created_filings)
        }


class ComplianceResultSerializer(serializers.ModelSerializer):
    """
    Serializer for ComplianceResult model.
    """
    
    # Computed fields
    estimated_gst = serializers.SerializerMethodField()
    has_anomalies = serializers.BooleanField(read_only=True)
    anomalies = serializers.SerializerMethodField()
    confidence_level = serializers.SerializerMethodField()
    reviewed_by_name = serializers.SerializerMethodField()
    processing_time_seconds = serializers.SerializerMethodField()
    
    class Meta:
        model = ComplianceResult
        fields = [
            'id', 'report_date', 'summary', 'confidence_score', 'confidence_level',
            'remarks', 'analysis_type', 'ai_engine_version', 'processing_time',
            'processing_time_seconds', 'is_reviewed', 'reviewed_by', 'reviewed_by_name',
            'reviewed_at', 'review_notes', 'estimated_gst', 'has_anomalies', 'anomalies',
            'metadata', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'summary', 'confidence_score', 'ai_engine_version', 'processing_time',
            'reviewed_at', 'created_at', 'updated_at'
        ]
    
    def get_estimated_gst(self, obj):
        """Get estimated GST payable from the analysis."""
        return obj.get_estimated_gst()
    
    def get_has_anomalies(self, obj):
        """Check if the analysis detected any anomalies."""
        return obj.has_anomalies()
    
    def get_anomalies(self, obj):
        """Get list of detected anomalies."""
        return obj.get_anomalies()
    
    def get_confidence_level(self, obj):
        """Get confidence level as string."""
        if obj.is_high_confidence():
            return 'high'
        elif obj.is_medium_confidence():
            return 'medium'
        else:
            return 'low'
    
    def get_reviewed_by_name(self, obj):
        """Get the name of the user who reviewed this result."""
        if obj.reviewed_by:
            return f"{obj.reviewed_by.first_name} {obj.reviewed_by.last_name}".strip() or obj.reviewed_by.username
        return None
    
    def get_processing_time_seconds(self, obj):
        """Get processing time in seconds."""
        if obj.processing_time:
            return obj.processing_time.total_seconds()
        return None
    
    def validate_confidence_score(self, value):
        """Validate confidence score."""
        if not 0.0 <= value <= 1.0:
            raise serializers.ValidationError("Confidence score must be between 0.0 and 1.0")
        return value
    
    def validate_report_date(self, value):
        """Validate report date."""
        if value > date.today():
            raise serializers.ValidationError("Report date cannot be in the future")
        return value


class ComplianceResultCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating compliance results.
    """
    
    class Meta:
        model = ComplianceResult
        fields = [
            'report_date', 'analysis_type', 'remarks'
        ]
    
    def validate_report_date(self, value):
        """Validate report date."""
        if value > date.today():
            raise serializers.ValidationError("Report date cannot be in the future")
        return value


class ComplianceResultReviewSerializer(serializers.Serializer):
    """
    Serializer for reviewing compliance results.
    """
    
    action = serializers.ChoiceField(choices=['approve', 'reject'])
    notes = serializers.CharField(required=False, allow_blank=True)
    
    def validate_notes(self, value):
        """Validate review notes."""
        if not value and self.initial_data.get('action') == 'reject':
            raise serializers.ValidationError("Notes are required when rejecting a result")
        return value


class TrialBalanceSerializer(serializers.ModelSerializer):
    """
    Serializer for TrialBalance model.
    """
    
    # Computed fields
    balance = serializers.SerializerMethodField()
    balance_type = serializers.SerializerMethodField()
    
    class Meta:
        model = TrialBalance
        fields = [
            'id', 'as_of', 'account_code', 'account_name', 'debit', 'credit',
            'balance', 'balance_type', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_balance(self, obj):
        """Calculate net balance (debit - credit)."""
        return float(obj.debit - obj.credit)
    
    def get_balance_type(self, obj):
        """Determine if account has debit or credit balance."""
        balance = obj.debit - obj.credit
        if balance > 0:
            return 'debit'
        elif balance < 0:
            return 'credit'
        else:
            return 'balanced'
    
    def validate_debit(self, value):
        """Validate debit amount."""
        if value < 0:
            raise serializers.ValidationError("Debit amount cannot be negative")
        return value
    
    def validate_credit(self, value):
        """Validate credit amount."""
        if value < 0:
            raise serializers.ValidationError("Credit amount cannot be negative")
        return value


class FinancialReportSerializer(serializers.ModelSerializer):
    """
    Serializer for FinancialReport model.
    """
    
    # Computed fields
    data_points = serializers.SerializerMethodField()
    is_balance_sheet = serializers.SerializerMethodField()
    is_profit_loss = serializers.SerializerMethodField()
    
    class Meta:
        model = FinancialReport
        fields = [
            'id', 'report_type', 'as_of', 'title', 'description', 'currency',
            'is_final', 'prepared_by', 'reviewed_by', 'reviewed_at',
            'data', 'data_points', 'is_balance_sheet', 'is_profit_loss',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'reviewed_at']
    
    def get_data_points(self, obj):
        """Get number of data points in the report."""
        if obj.data:
            return len(obj.data)
        return 0
    
    def get_is_balance_sheet(self, obj):
        """Check if this is a balance sheet report."""
        return obj.report_type == 'BalanceSheet'
    
    def get_is_profit_loss(self, obj):
        """Check if this is a profit & loss report."""
        return obj.report_type == 'ProfitLoss'
    
    def validate_as_of(self, value):
        """Validate report date."""
        if value > date.today():
            raise serializers.ValidationError("Report date cannot be in the future")
        return value
    
    def validate_data(self, value):
        """Validate report data."""
        if not isinstance(value, dict):
            raise serializers.ValidationError("Data must be a valid JSON object")
        return value


class ForecastResultSerializer(serializers.ModelSerializer):
    """
    Serializer for ForecastResult model.
    """
    
    # Computed fields
    confidence_level = serializers.SerializerMethodField()
    is_high_confidence = serializers.SerializerMethodField()
    is_medium_confidence = serializers.SerializerMethodField()
    is_low_confidence = serializers.SerializerMethodField()
    
    class Meta:
        model = ForecastResult
        fields = [
            'id', 'report_date', 'forecast_amount', 'ma3', 'ma6',
            'confidence_score', 'reasoning', 'confidence_level',
            'is_high_confidence', 'is_medium_confidence', 'is_low_confidence',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'report_date', 'created_at', 'updated_at']
    
    def get_confidence_level(self, obj):
        """Get confidence level as string."""
        if obj.is_high_confidence():
            return 'high'
        elif obj.is_medium_confidence():
            return 'medium'
        else:
            return 'low'
    
    def get_is_high_confidence(self, obj):
        """Check if high confidence."""
        return obj.is_high_confidence()
    
    def get_is_medium_confidence(self, obj):
        """Check if medium confidence."""
        return obj.is_medium_confidence()
    
    def get_is_low_confidence(self, obj):
        """Check if low confidence."""
        return obj.is_low_confidence()
    
    def validate_confidence_score(self, value):
        """Validate confidence score."""
        if not 0.0 <= value <= 1.0:
            raise serializers.ValidationError("Confidence score must be between 0.0 and 1.0")
        return value
    
    def validate_forecast_amount(self, value):
        """Validate forecast amount."""
        if value < 0:
            raise serializers.ValidationError("Forecast amount cannot be negative")
        return value
