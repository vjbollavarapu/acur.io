"""
Compliance views for tax rules and filings management.

Provides ViewSets with automatic tenant filtering and AI integration.
"""

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Avg, Sum, Max
from django.utils import timezone
from datetime import date, timedelta
from decimal import Decimal
import pandas as pd
import json
import uuid

from core.views import TenantFilteredViewSet
from .models import TaxRule, TaxFiling, TaxCategory, TrialBalance, FinancialReport, ComplianceResult, ForecastResult
from .serializers import (
    TaxRuleSerializer, TaxFilingSerializer, TaxCategorySerializer,
    TaxFilingCreateSerializer, TaxFilingSubmitSerializer, TaxFilingReviewSerializer,
    TaxRuleBulkCreateSerializer, TaxFilingBulkCreateSerializer,
    ComplianceResultSerializer, ComplianceResultCreateSerializer, ComplianceResultReviewSerializer,
    ForecastResultSerializer
)
from core.ai_helpers import trigger_tax_classification, get_task_status


class TaxRuleViewSet(TenantFilteredViewSet):
    """
    ViewSet for tax rule management with tenant filtering.
    
    Automatically filters by tenant_id and provides AI integration.
    """
    
    queryset = TaxRule.objects.all()
    serializer_class = TaxRuleSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['rule_name', 'description', 'jurisdiction', 'country_code']
    filterset_fields = ['country_code', 'jurisdiction', 'rule_type', 'is_active']
    ordering_fields = ['effective_date', 'rate', 'rule_name', 'last_updated']
    ordering = ['-effective_date']
    
    def perform_create(self, serializer):
        """Create tax rule with tenant context."""
        serializer.save(
            tenant_id=self.request.tenant_id,
            created_by=self.request.user
        )
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active tax rules."""
        queryset = self.get_queryset().filter(is_active=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def current(self, request):
        """Get currently effective tax rules."""
        today = date.today()
        queryset = self.get_queryset().filter(
            is_active=True,
            effective_date__lte=today
        ).filter(
            Q(expiry_date__isnull=True) | Q(expiry_date__gt=today)
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_country(self, request):
        """Get tax rules grouped by country."""
        country_code = request.query_params.get('country_code')
        if not country_code:
            return Response(
                {'error': 'country_code parameter is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset().filter(country_code=country_code.upper())
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_jurisdiction(self, request):
        """Get tax rules by jurisdiction."""
        jurisdiction = request.query_params.get('jurisdiction')
        if not jurisdiction:
            return Response(
                {'error': 'jurisdiction parameter is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset().filter(jurisdiction__icontains=jurisdiction)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def calculate_tax(self, request, pk=None):
        """Calculate tax for a given amount using this rule."""
        tax_rule = self.get_object()
        amount = request.data.get('amount')
        
        if not amount:
            return Response(
                {'error': 'amount is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            amount = Decimal(str(amount))
            tax_amount = tax_rule.calculate_tax(amount)
            
            return Response({
                'tax_rule': TaxRuleSerializer(tax_rule).data,
                'base_amount': amount,
                'tax_amount': tax_amount,
                'effective_rate': float(tax_rule.rate),
                'rate_percentage': tax_rule.get_rate_percentage()
            })
        except (ValueError, TypeError):
            return Response(
                {'error': 'Invalid amount format'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """Bulk create tax rules."""
        serializer = TaxRuleBulkCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            result = serializer.save()
            return Response({
                'message': f'Created {result["created_count"]} rules, updated {result["updated_count"]} rules',
                'created_count': result['created_count'],
                'updated_count': result['updated_count']
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get tax rule statistics."""
        queryset = self.get_queryset()
        
        stats = {
            'total_rules': queryset.count(),
            'active_rules': queryset.filter(is_active=True).count(),
            'current_rules': queryset.filter(
                is_active=True,
                effective_date__lte=date.today()
            ).filter(
                Q(expiry_date__isnull=True) | Q(expiry_date__gt=date.today())
            ).count(),
            'by_country': {},
            'by_jurisdiction': {},
            'by_rule_type': {},
            'average_rate': queryset.aggregate(avg_rate=Avg('rate'))['avg_rate'] or 0.0
        }
        
        # Country breakdown
        countries = queryset.values_list('country_code', flat=True).distinct()
        for country in countries:
            stats['by_country'][country] = queryset.filter(country_code=country).count()
        
        # Jurisdiction breakdown
        jurisdictions = queryset.values_list('jurisdiction', flat=True).distinct()
        for jurisdiction in jurisdictions:
            stats['by_jurisdiction'][jurisdiction] = queryset.filter(jurisdiction=jurisdiction).count()
        
        # Rule type breakdown
        rule_types = queryset.values_list('rule_type', flat=True).distinct()
        for rule_type in rule_types:
            stats['by_rule_type'][rule_type] = queryset.filter(rule_type=rule_type).count()
        
        return Response(stats)


class TaxFilingViewSet(TenantFilteredViewSet):
    """
    ViewSet for tax filing management with tenant filtering.
    
    Automatically filters by tenant_id and provides filing workflow.
    """
    
    queryset = TaxFiling.objects.all()
    serializer_class = TaxFilingSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['jurisdiction', 'filing_reference', 'country_code']
    filterset_fields = ['filing_status', 'country_code', 'jurisdiction', 'tax_year', 'filing_type']
    ordering_fields = ['period_start', 'due_date', 'liability_amount', 'created_at']
    ordering = ['-period_start']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'create':
            return TaxFilingCreateSerializer
        elif self.action == 'submit':
            return TaxFilingSubmitSerializer
        elif self.action == 'review':
            return TaxFilingReviewSerializer
        elif self.action == 'bulk_create':
            return TaxFilingBulkCreateSerializer
        return TaxFilingSerializer
    
    def perform_create(self, serializer):
        """Create tax filing with tenant context."""
        serializer.save(
            tenant_id=self.request.tenant_id,
            created_by=self.request.user
        )
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get pending tax filings."""
        queryset = self.get_queryset().filter(filing_status='pending')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """Get overdue tax filings."""
        today = date.today()
        queryset = self.get_queryset().filter(
            filing_status__in=['pending', 'under_review'],
            due_date__lt=today
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def due_soon(self, request):
        """Get tax filings due soon."""
        days = int(request.query_params.get('days', 30))
        today = date.today()
        due_date = today + timedelta(days=days)
        
        queryset = self.get_queryset().filter(
            filing_status__in=['pending', 'under_review'],
            due_date__lte=due_date,
            due_date__gte=today
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def submitted(self, request):
        """Get submitted tax filings."""
        queryset = self.get_queryset().filter(filing_status='submitted')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def approved(self, request):
        """Get approved tax filings."""
        queryset = self.get_queryset().filter(filing_status='approved')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        """Submit a tax filing."""
        tax_filing = self.get_object()
        
        if tax_filing.filing_status != 'pending':
            return Response(
                {'error': 'Only pending filings can be submitted'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = TaxFilingSubmitSerializer(data=request.data)
        if serializer.is_valid():
            # Update filing with submission data
            tax_filing.payment_amount = serializer.validated_data.get('payment_amount', Decimal('0.00'))
            tax_filing.payment_date = serializer.validated_data.get('payment_date')
            tax_filing.payment_method = serializer.validated_data.get('payment_method')
            tax_filing.filing_reference = serializer.validated_data.get('filing_reference')
            tax_filing.submit(user=request.user)
            
            return Response({
                'message': 'Tax filing submitted successfully',
                'filing': TaxFilingSerializer(tax_filing).data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def review(self, request, pk=None):
        """Review a tax filing (approve or reject)."""
        tax_filing = self.get_object()
        
        if tax_filing.filing_status not in ['submitted', 'under_review']:
            return Response(
                {'error': 'Only submitted or under review filings can be reviewed'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = TaxFilingReviewSerializer(data=request.data)
        if serializer.is_valid():
            action = serializer.validated_data['action']
            notes = serializer.validated_data.get('notes', '')
            
            if action == 'approve':
                tax_filing.approve(user=request.user, notes=notes)
                message = 'Tax filing approved'
            else:
                tax_filing.reject(user=request.user, notes=notes)
                message = 'Tax filing rejected'
            
            return Response({
                'message': message,
                'filing': TaxFilingSerializer(tax_filing).data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """Bulk create tax filings."""
        serializer = TaxFilingBulkCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            result = serializer.save()
            return Response({
                'message': f'Created {result["count"]} tax filings',
                'filings': TaxFilingSerializer(result['filings'], many=True).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get tax filing statistics."""
        queryset = self.get_queryset()
        
        stats = {
            'total_filings': queryset.count(),
            'pending_filings': queryset.filter(filing_status='pending').count(),
            'submitted_filings': queryset.filter(filing_status='submitted').count(),
            'approved_filings': queryset.filter(filing_status='approved').count(),
            'rejected_filings': queryset.filter(filing_status='rejected').count(),
            'overdue_filings': queryset.filter(
                filing_status__in=['pending', 'under_review'],
                due_date__lt=date.today()
            ).count(),
            'total_liability': queryset.aggregate(total=Sum('liability_amount'))['total'] or Decimal('0.00'),
            'total_payments': queryset.aggregate(total=Sum('payment_amount'))['total'] or Decimal('0.00'),
            'by_status': {},
            'by_country': {},
            'by_jurisdiction': {},
            'by_tax_year': {}
        }
        
        # Status breakdown
        for status, _ in TaxFiling.FILING_STATUS_CHOICES:
            stats['by_status'][status] = queryset.filter(filing_status=status).count()
        
        # Country breakdown
        countries = queryset.values_list('country_code', flat=True).distinct()
        for country in countries:
            stats['by_country'][country] = queryset.filter(country_code=country).count()
        
        # Jurisdiction breakdown
        jurisdictions = queryset.values_list('jurisdiction', flat=True).distinct()
        for jurisdiction in jurisdictions:
            stats['by_jurisdiction'][jurisdiction] = queryset.filter(jurisdiction=jurisdiction).count()
        
        # Tax year breakdown
        tax_years = queryset.values_list('tax_year', flat=True).distinct()
        for tax_year in tax_years:
            stats['by_tax_year'][str(tax_year)] = queryset.filter(tax_year=tax_year).count()
        
        return Response(stats)
    
    @action(detail=False, methods=['post'])
    def run_ai_classification(self, request):
        """Run AI classification for tax categorization."""
        transaction_description = request.data.get('transaction_description')
        amount = request.data.get('amount')
        context = request.data.get('context', {})
        
        if not transaction_description:
            return Response(
                {'error': 'transaction_description is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Prepare payload for AI Engine
        payload = {
            'transaction_description': transaction_description,
            'amount': amount or 0.0,
            'context': context
        }
        
        # Trigger AI classification
        result = trigger_tax_classification(
            transaction_description=transaction_description,
            amount=amount or 0.0,
            tenant_id=request.tenant_id,
            user_id=str(request.user.id),
            context=context,
            async_task=True
        )
        
        return Response({
            'message': 'AI classification started',
            'task_id': result['task_id'],
            'transaction_description': transaction_description
        }, status=status.HTTP_202_ACCEPTED)


class TaxCategoryViewSet(TenantFilteredViewSet):
    """
    ViewSet for tax category management with tenant filtering.
    
    Manages tax categories for AI-powered categorization.
    """
    
    queryset = TaxCategory.objects.all()
    serializer_class = TaxCategorySerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description', 'category_code']
    filterset_fields = ['is_active', 'is_deductible', 'parent_category']
    ordering_fields = ['name', 'category_code', 'created_at']
    ordering = ['name']
    
    def perform_create(self, serializer):
        """Create tax category with tenant context."""
        serializer.save(
            tenant_id=self.request.tenant_id,
            created_by=self.request.user
        )
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active tax categories."""
        queryset = self.get_queryset().filter(is_active=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def deductible(self, request):
        """Get deductible tax categories."""
        queryset = self.get_queryset().filter(is_deductible=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def parents(self, request):
        """Get parent tax categories (no parent)."""
        queryset = self.get_queryset().filter(parent_category__isnull=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def subcategories(self, request, pk=None):
        """Get subcategories of this tax category."""
        tax_category = self.get_object()
        subcategories = tax_category.subcategories.all()
        serializer = self.get_serializer(subcategories, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get tax category statistics."""
        queryset = self.get_queryset()
        
        stats = {
            'total_categories': queryset.count(),
            'active_categories': queryset.filter(is_active=True).count(),
            'deductible_categories': queryset.filter(is_deductible=True).count(),
            'parent_categories': queryset.filter(parent_category__isnull=True).count(),
            'child_categories': queryset.filter(parent_category__isnull=False).count(),
            'average_tax_rate': queryset.filter(tax_rate__isnull=False).aggregate(
                avg_rate=Avg('tax_rate')
            )['avg_rate'] or 0.0
        }
        
        return Response(stats)


class ComplianceFileUploadView(APIView):
    """
    File upload view for compliance data.
    
    Handles CSV/Excel file uploads for Trial Balance, Balance Sheet, and P&L data.
    """
    
    permission_classes = [IsAuthenticated]
    
    def post(self, request, report_type):
        """
        Upload compliance data file.
        
        Args:
            report_type: Type of report (trial_balance, balance_sheet, profit_loss)
        """
        # Validate report type
        valid_types = ['trial_balance', 'balance_sheet', 'profit_loss']
        if report_type not in valid_types:
            return Response(
                {'error': f'Invalid report type. Must be one of: {", ".join(valid_types)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if file is provided
        if 'file' not in request.FILES:
            return Response(
                {'error': 'No file provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        file = request.FILES['file']
        
        # Validate file type
        allowed_extensions = ['.csv', '.xlsx', '.xls']
        file_extension = file.name.lower().split('.')[-1]
        if f'.{file_extension}' not in allowed_extensions:
            return Response(
                {'error': f'Invalid file type. Allowed: {", ".join(allowed_extensions)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Get tenant_id from user's active membership
            from accounts.models import Membership
            membership = Membership.objects.filter(
                user=request.user,
                is_active=True
            ).first()
            
            if not membership:
                return Response(
                    {'error': 'No active tenant membership found'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            tenant_id = membership.tenant_id
            
            # Parse file based on extension
            if file_extension == 'csv':
                df = pd.read_csv(file)
            else:  # xlsx or xls
                df = pd.read_excel(file)
            
            # Process based on report type
            if report_type == 'trial_balance':
                return self._process_trial_balance(df, tenant_id, request.user)
            elif report_type == 'balance_sheet':
                return self._process_balance_sheet(df, tenant_id, request.user)
            elif report_type == 'profit_loss':
                return self._process_profit_loss(df, tenant_id, request.user)
                
        except Exception as e:
            return Response(
                {'error': f'Error processing file: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _process_trial_balance(self, df, tenant_id, user):
        """Process trial balance data."""
        # Expected columns: AccountCode, AccountName, Debit, Credit
        required_columns = ['AccountCode', 'AccountName', 'Debit', 'Credit']
        
        # Check if required columns exist
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return Response(
                {'error': f'Missing required columns: {", ".join(missing_columns)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        created_count = 0
        errors = []
        
        # Get current date for as_of field
        as_of_date = date.today()
        
        for index, row in df.iterrows():
            try:
                # Clean and validate data
                account_code = str(row['AccountCode']).strip()
                account_name = str(row['AccountName']).strip()
                debit = Decimal(str(row['Debit']).replace(',', '')) if pd.notna(row['Debit']) else Decimal('0.00')
                credit = Decimal(str(row['Credit']).replace(',', '')) if pd.notna(row['Credit']) else Decimal('0.00')
                
                # Validate required fields
                if not account_code or not account_name:
                    errors.append(f'Row {index + 2}: AccountCode and AccountName are required')
                    continue
                
                # Create TrialBalance entry
                TrialBalance.objects.create(
                    tenant_id=tenant_id,
                    as_of=as_of_date,
                    account_code=account_code,
                    account_name=account_name,
                    debit=debit,
                    credit=credit,
                    created_by=user
                )
                created_count += 1
                
            except Exception as e:
                errors.append(f'Row {index + 2}: {str(e)}')
        
        return Response({
            'message': f'Successfully processed {created_count} trial balance entries',
            'created_count': created_count,
            'errors': errors[:10] if errors else []  # Limit errors to first 10
        }, status=status.HTTP_201_CREATED)
    
    def _process_balance_sheet(self, df, tenant_id, user):
        """Process balance sheet data."""
        # Expected columns: Account, Category, Amount
        required_columns = ['Account', 'Category', 'Amount']
        
        # Check if required columns exist
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return Response(
                {'error': f'Missing required columns: {", ".join(missing_columns)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Process data into structured format
        assets = []
        liabilities = []
        equity = []
        
        for index, row in df.iterrows():
            try:
                account = str(row['Account']).strip()
                category = str(row['Category']).strip().lower()
                amount = float(row['Amount']) if pd.notna(row['Amount']) else 0.0
                
                if not account:
                    continue
                
                item = {'name': account, 'amount': amount}
                
                if category in ['asset', 'assets']:
                    assets.append(item)
                elif category in ['liability', 'liabilities']:
                    liabilities.append(item)
                elif category in ['equity', 'owner_equity', 'stockholders_equity']:
                    equity.append(item)
                else:
                    # Default to assets if category is unclear
                    assets.append(item)
                    
            except Exception as e:
                continue  # Skip problematic rows
        
        # Create FinancialReport
        report_data = {
            'assets': assets,
            'liabilities': liabilities,
            'equity': equity
        }
        
        FinancialReport.objects.create(
            tenant_id=tenant_id,
            report_type='BalanceSheet',
            as_of=date.today(),
            title=f'Balance Sheet - {date.today().strftime("%B %Y")}',
            description='Uploaded balance sheet data',
            currency='USD',
            data=report_data,
            prepared_by=user,
            created_by=user
        )
        
        return Response({
            'message': 'Successfully created balance sheet report',
            'assets_count': len(assets),
            'liabilities_count': len(liabilities),
            'equity_count': len(equity)
        }, status=status.HTTP_201_CREATED)
    
    def _process_profit_loss(self, df, tenant_id, user):
        """Process profit & loss data."""
        # Expected columns: Account, Category, Amount
        required_columns = ['Account', 'Category', 'Amount']
        
        # Check if required columns exist
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return Response(
                {'error': f'Missing required columns: {", ".join(missing_columns)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Process data into structured format
        revenue = []
        cost_of_sales = []
        expenses = []
        net_income = 0.0
        
        for index, row in df.iterrows():
            try:
                account = str(row['Account']).strip()
                category = str(row['Category']).strip().lower()
                amount = float(row['Amount']) if pd.notna(row['Amount']) else 0.0
                
                if not account:
                    continue
                
                item = {'name': account, 'amount': amount}
                
                if category in ['revenue', 'income', 'sales']:
                    revenue.append(item)
                elif category in ['cost_of_sales', 'cogs', 'cost_of_goods_sold']:
                    cost_of_sales.append(item)
                elif category in ['expense', 'expenses', 'operating_expense']:
                    expenses.append(item)
                else:
                    # Default to expenses if category is unclear
                    expenses.append(item)
                    
            except Exception as e:
                continue  # Skip problematic rows
        
        # Calculate net income
        total_revenue = sum(item['amount'] for item in revenue)
        total_cogs = sum(item['amount'] for item in cost_of_sales)
        total_expenses = sum(item['amount'] for item in expenses)
        net_income = total_revenue - total_cogs - total_expenses
        
        # Create FinancialReport
        report_data = {
            'revenue': revenue,
            'cost_of_sales': cost_of_sales,
            'expenses': expenses,
            'net_income': net_income
        }
        
        FinancialReport.objects.create(
            tenant_id=tenant_id,
            report_type='ProfitLoss',
            as_of=date.today(),
            title=f'Profit & Loss Statement - {date.today().strftime("%B %Y")}',
            description='Uploaded profit & loss data',
            currency='USD',
            data=report_data,
            prepared_by=user,
            created_by=user
        )
        
        return Response({
            'message': 'Successfully created profit & loss report',
            'revenue_count': len(revenue),
            'cost_of_sales_count': len(cost_of_sales),
            'expenses_count': len(expenses),
            'net_income': net_income
        }, status=status.HTTP_201_CREATED)


class ComplianceResultViewSet(TenantFilteredViewSet):
    """
    ViewSet for compliance result management with tenant filtering.
    
    Manages tax analysis results and compliance reports.
    """
    
    queryset = ComplianceResult.objects.all()
    serializer_class = ComplianceResultSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['remarks', 'analysis_type', 'ai_engine_version']
    filterset_fields = ['analysis_type', 'is_reviewed', 'confidence_score', 'report_date']
    ordering_fields = ['report_date', 'confidence_score', 'created_at']
    ordering = ['-report_date', '-created_at']
    
    def perform_create(self, serializer):
        """Create compliance result with tenant context."""
        serializer.save(
            tenant_id=self.request.tenant_id,
            created_by=self.request.user
        )
    
    @action(detail=False, methods=['get'])
    def high_confidence(self, request):
        """Get high confidence results (>= 0.8)."""
        queryset = self.get_queryset().filter(confidence_score__gte=0.8)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def with_anomalies(self, request):
        """Get results with detected anomalies."""
        queryset = self.get_queryset()
        results_with_anomalies = []
        for result in queryset:
            if result.has_anomalies():
                results_with_anomalies.append(result)
        
        serializer = self.get_serializer(results_with_anomalies, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def unreviewed(self, request):
        """Get unreviewed results."""
        queryset = self.get_queryset().filter(is_reviewed=False)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def review(self, request, pk=None):
        """Review a compliance result (approve or reject)."""
        compliance_result = self.get_object()
        
        if compliance_result.is_reviewed:
            return Response(
                {'error': 'This result has already been reviewed'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = ComplianceResultReviewSerializer(data=request.data)
        if serializer.is_valid():
            action = serializer.validated_data['action']
            notes = serializer.validated_data.get('notes', '')
            
            compliance_result.mark_as_reviewed(user=request.user, notes=notes)
            
            message = f'Compliance result {action}ed successfully'
            return Response({
                'message': message,
                'result': ComplianceResultSerializer(compliance_result).data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get compliance result statistics."""
        queryset = self.get_queryset()
        
        stats = {
            'total_results': queryset.count(),
            'reviewed_results': queryset.filter(is_reviewed=True).count(),
            'unreviewed_results': queryset.filter(is_reviewed=False).count(),
            'high_confidence_results': queryset.filter(confidence_score__gte=0.8).count(),
            'medium_confidence_results': queryset.filter(confidence_score__gte=0.5, confidence_score__lt=0.8).count(),
            'low_confidence_results': queryset.filter(confidence_score__lt=0.5).count(),
            'average_confidence': queryset.aggregate(avg_confidence=Avg('confidence_score'))['avg_confidence'] or 0.0,
            'by_analysis_type': {},
            'by_month': {}
        }
        
        # Analysis type breakdown
        analysis_types = queryset.values_list('analysis_type', flat=True).distinct()
        for analysis_type in analysis_types:
            stats['by_analysis_type'][analysis_type] = queryset.filter(analysis_type=analysis_type).count()
        
        # Monthly breakdown (SQLite compatible)
        from django.db import connection
        
        # Get tenant_id from the queryset
        tenant_id = queryset.first().tenant_id if queryset.exists() else None
        
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT strftime('%%Y-%%m', report_date) as month, COUNT(*) as count
                FROM compliance_complianceresult 
                WHERE tenant_id = %s
                GROUP BY strftime('%%Y-%%m', report_date)
                ORDER BY month
            """, [str(tenant_id)])
            
            for row in cursor.fetchall():
                month_str = row[0]
                stats['by_month'][month_str] = row[1]
        
        return Response(stats)


class TaxAnalysisView(APIView):
    """
    Tax analysis view for running AI-powered compliance analysis.
    
    Fetches latest trial balance data and runs tax compliance analysis.
    """
    
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Run tax compliance analysis.
        
        Fetches latest trial balance data for the tenant and runs AI analysis.
        """
        try:
            # Get tenant_id from user's active membership
            from accounts.models import Membership
            membership = Membership.objects.filter(
                user=request.user,
                is_active=True
            ).first()
            
            if not membership:
                return Response(
                    {'error': 'No active tenant membership found'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            tenant_id = membership.tenant_id
            
            # Get latest trial balance data
            latest_trial_balance = TrialBalance.objects.filter(
                tenant_id=tenant_id
            ).order_by('-as_of').first()
            
            if not latest_trial_balance:
                return Response(
                    {'error': 'No trial balance data found for this tenant'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Get all trial balance entries for the latest date
            trial_balance_entries = TrialBalance.objects.filter(
                tenant_id=tenant_id,
                as_of=latest_trial_balance.as_of
            ).values('account_code', 'account_name', 'debit', 'credit')
            
            # Convert to list for AI Engine and convert Decimal to float
            trial_balance_data = []
            for entry in trial_balance_entries:
                trial_balance_data.append({
                    'account_code': entry['account_code'],
                    'account_name': entry['account_name'],
                    'debit': float(entry['debit']),
                    'credit': float(entry['credit'])
                })
            
            if not trial_balance_data:
                return Response(
                    {'error': 'No trial balance entries found for the latest date'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Prepare payload for AI Engine
            payload = {
                'trial_balance': trial_balance_data
            }
            
            # Record start time
            start_time = timezone.now()
            
            # Call AI Engine
            import requests
            from django.conf import settings
            
            ai_engine_url = getattr(settings, 'AI_ENGINE_URL', 'http://localhost:8001')
            response = requests.post(
                f'{ai_engine_url}/tax/compliance',
                json=payload,
                timeout=30
            )
            
            if response.status_code != 200:
                return Response(
                    {'error': f'AI Engine error: {response.text}'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
            
            # Record end time
            end_time = timezone.now()
            processing_time = end_time - start_time
            
            # Parse AI Engine response
            ai_result = response.json()
            
            # Create compliance result
            compliance_result = ComplianceResult.objects.create(
                tenant_id=tenant_id,
                report_date=latest_trial_balance.as_of,
                summary=ai_result,
                confidence_score=ai_result.get('confidence_score', 0.95),
                analysis_type='tax_compliance',
                processing_time=processing_time,
                ai_engine_version='1.0.0',
                remarks=request.data.get('remarks', ''),
                created_by=request.user
            )
            
            # Return result
            return Response({
                'message': 'Tax analysis completed successfully',
                'result_id': str(compliance_result.id),
                'report_date': compliance_result.report_date,
                'confidence_score': compliance_result.confidence_score,
                'summary': ai_result.get('compliance_summary', []),
                'processing_time_seconds': processing_time.total_seconds(),
                'result': ComplianceResultSerializer(compliance_result).data
            }, status=status.HTTP_201_CREATED)
            
        except requests.exceptions.RequestException as e:
            return Response(
                {'error': f'Failed to connect to AI Engine: {str(e)}'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except Exception as e:
            return Response(
                {'error': f'Tax analysis failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class TrialBalanceViewSet(TenantFilteredViewSet):
    """
    ViewSet for managing trial balance entries.
    
    Provides CRUD operations for trial balance data with tenant isolation.
    """
    queryset = TrialBalance.objects.all()
    serializer_class = None  # Will be set dynamically
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['as_of', 'account_code', 'account_name']
    search_fields = ['account_code', 'account_name']
    ordering_fields = ['as_of', 'account_code', 'account_name', 'debit', 'credit']
    ordering = ['-as_of', 'account_code']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        from .serializers import TrialBalanceSerializer
        return TrialBalanceSerializer
    
    def perform_create(self, serializer):
        """Create trial balance entry with tenant context."""
        serializer.save(
            tenant_id=self.request.tenant_id,
            created_by=self.request.user
        )
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get trial balance summary statistics."""
        queryset = self.get_queryset()
        
        # Calculate totals
        total_debits = queryset.aggregate(total=Sum('debit'))['total'] or Decimal('0')
        total_credits = queryset.aggregate(total=Sum('credit'))['total'] or Decimal('0')
        balance = total_debits - total_credits
        
        # Get latest date
        latest_date = queryset.aggregate(latest=Max('as_of'))['latest']
        
        return Response({
            'total_debits': float(total_debits),
            'total_credits': float(total_credits),
            'balance': float(balance),
            'is_balanced': balance == 0,
            'latest_date': latest_date,
            'entry_count': queryset.count()
        })


class FinancialReportViewSet(TenantFilteredViewSet):
    """
    ViewSet for managing financial reports.
    
    Provides CRUD operations for financial reports with tenant isolation.
    """
    queryset = FinancialReport.objects.all()
    serializer_class = None  # Will be set dynamically
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['report_type', 'as_of', 'is_final', 'currency']
    search_fields = ['title', 'description']
    ordering_fields = ['as_of', 'title', 'created_at']
    ordering = ['-as_of', '-created_at']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        from .serializers import FinancialReportSerializer
        return FinancialReportSerializer
    
    def perform_create(self, serializer):
        """Create financial report with tenant context."""
        serializer.save(
            tenant_id=self.request.tenant_id,
            created_by=self.request.user
        )
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get financial reports grouped by type."""
        queryset = self.get_queryset()
        
        # Group by report type
        reports_by_type = {}
        for report in queryset:
            report_type = report.report_type
            if report_type not in reports_by_type:
                reports_by_type[report_type] = []
            reports_by_type[report_type].append({
                'id': str(report.id),
                'title': report.title,
                'as_of': report.as_of,
                'is_final': report.is_final,
                'currency': report.currency,
                'data_points': len(report.data) if report.data else 0
            })
        
        return Response(reports_by_type)
    
    @action(detail=False, methods=['get'])
    def latest(self, request):
        """Get the latest financial report for each type."""
        queryset = self.get_queryset()
        
        latest_reports = {}
        for report_type in queryset.values_list('report_type', flat=True).distinct():
            latest = queryset.filter(report_type=report_type).order_by('-as_of').first()
            if latest:
                latest_reports[report_type] = {
                    'id': str(latest.id),
                    'title': latest.title,
                    'as_of': latest.as_of,
                    'is_final': latest.is_final,
                    'currency': latest.currency,
                    'data_points': len(latest.data) if latest.data else 0
                }
        
        return Response(latest_reports)


class ForecastResultViewSet(TenantFilteredViewSet):
    """
    ViewSet for ForecastResult model.
    
    Provides CRUD operations for tax forecast results with tenant isolation.
    """
    queryset = ForecastResult.objects.all()
    serializer_class = ForecastResultSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['report_date', 'confidence_score']
    search_fields = ['reasoning']
    ordering_fields = ['report_date', 'forecast_amount', 'confidence_score', 'created_at']
    ordering = ['-report_date', '-created_at']

    def perform_create(self, serializer):
        serializer.save(
            tenant_id=self.request.tenant_id,
            created_by=self.request.user
        )

    @action(detail=False, methods=['get'])
    def high_confidence(self, request):
        """Get high confidence forecasts (>= 0.8)."""
        queryset = self.get_queryset().filter(confidence_score__gte=0.8)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def latest(self, request):
        """Get the latest forecast result."""
        latest = self.get_queryset().first()
        if latest:
            serializer = self.get_serializer(latest)
            return Response(serializer.data)
        return Response({"message": "No forecast results found"})

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get forecast statistics."""
        queryset = self.get_queryset()
        
        if not queryset.exists():
            return Response({"message": "No forecast data available"})
        
        stats = {
            'total_forecasts': queryset.count(),
            'average_forecast': float(queryset.aggregate(avg=Avg('forecast_amount'))['avg'] or 0),
            'average_confidence': float(queryset.aggregate(avg=Avg('confidence_score'))['avg'] or 0),
            'high_confidence_count': queryset.filter(confidence_score__gte=0.8).count(),
            'latest_forecast': queryset.first().forecast_amount if queryset.exists() else 0,
            'forecast_trend': 'increasing' if queryset.count() > 1 and 
                             queryset.first().forecast_amount > queryset.last().forecast_amount else 'stable'
        }
        
        return Response(stats)


class TaxForecastView(APIView):
    """
    Tax forecast endpoint.
    
    Generates tax liability forecasts using AI analysis of historical compliance data.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Generate tax forecast based on historical compliance results."""
        try:
            # Get tenant ID from user's active membership
            from accounts.models import Membership
            membership = Membership.objects.filter(
                user=request.user, 
                is_active=True
            ).first()
            
            if not membership:
                return Response(
                    {"error": "No active tenant membership found"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            tenant_id = membership.tenant_id
            
            # Query ComplianceResult for last 6 months (or all if less than 6 months available)
            six_months_ago = timezone.now().date() - timedelta(days=180)
            compliance_results = ComplianceResult.objects.filter(
                tenant_id=tenant_id,
                report_date__gte=six_months_ago,
                analysis_type='scheduled_tax_compliance'
            ).order_by('report_date')
            
            # If no results in last 6 months, get all available results
            if not compliance_results.exists():
                compliance_results = ComplianceResult.objects.filter(
                    tenant_id=tenant_id,
                    analysis_type='scheduled_tax_compliance'
                ).order_by('report_date')
            
            if not compliance_results.exists():
                return Response(
                    {"error": "No historical compliance data found for forecasting"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Extract "Estimated GST Payable" values
            historical_liabilities = []
            for result in compliance_results:
                gst_amount = result.get_estimated_gst()
                if gst_amount > 0:  # Only include positive GST amounts
                    historical_liabilities.append(gst_amount)
            
            if len(historical_liabilities) < 3:
                return Response(
                    {"error": "Insufficient historical data for forecasting (need at least 3 data points)"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Send to AI Engine
            import requests
            from django.conf import settings
            
            ai_engine_url = getattr(settings, 'AI_ENGINE_URL', 'http://localhost:8001')
            
            payload = {
                "historical_liabilities": historical_liabilities
            }
            
            response = requests.post(
                f"{ai_engine_url}/tax/forecast",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            ai_result = response.json()
            
            # Save result in ForecastResult model
            forecast_result = ForecastResult.objects.create(
                tenant_id=tenant_id,
                forecast_amount=Decimal(str(ai_result['next_month'])),
                ma3=Decimal(str(ai_result['ma3'])),
                ma6=Decimal(str(ai_result['ma6'])),
                confidence_score=ai_result['confidence_score'],
                reasoning=ai_result['reasoning'],
                created_by=request.user
            )
            
            # Return the forecast data
            serializer = ForecastResultSerializer(forecast_result)
            
            return Response({
                "status": "success",
                "message": "Tax forecast generated successfully",
                "forecast": serializer.data,
                "historical_data_points": len(historical_liabilities)
            }, status=status.HTTP_201_CREATED)
            
        except requests.exceptions.RequestException as e:
            return Response(
                {"error": f"Failed to connect to AI engine: {str(e)}"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except Exception as e:
            return Response(
                {"error": f"Tax forecast generation failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )