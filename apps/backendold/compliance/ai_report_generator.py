"""
AI Report Generator for Compliance App

This module generates AI-powered tax-ready reports including:
- VAT/GST summaries
- Income tax estimations
- Filing checklists with risk scores
- Compliance scorecards
"""

import logging
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import json

from django.db import transaction
from django.utils import timezone
from django.conf import settings
from django.template.loader import render_to_string
from django.http import HttpResponse

from .models import (
    TaxJurisdiction, TaxRule, TaxCode, TaxRuleEngine,
    AIComplianceReport, ComplianceRiskScore, FilingChecklist
)
from .tax_rule_engine import TaxRuleEngine as TaxEngine

logger = logging.getLogger(__name__)


@dataclass
class ReportSummary:
    """Report summary data structure"""
    total_amount: Decimal
    total_tax: Decimal
    effective_rate: Decimal
    transaction_count: int
    risk_score: float
    confidence_score: float


@dataclass
class ReportFinding:
    """Individual finding in a report"""
    category: str
    severity: str
    description: str
    impact: str
    recommendation: str
    confidence: float


class AIReportGenerator:
    """
    AI-powered report generator for compliance and tax reports
    """
    
    def __init__(self, tenant_id: str, jurisdiction_code: str):
        self.tenant_id = tenant_id
        self.jurisdiction_code = jurisdiction_code
        self.jurisdiction = self._get_jurisdiction()
        self.tax_engine = TaxEngine(tenant_id, jurisdiction_code)
        
    def _get_jurisdiction(self) -> TaxJurisdiction:
        """Get tax jurisdiction"""
        try:
            return TaxJurisdiction.objects.get(code=self.jurisdiction_code)
        except TaxJurisdiction.DoesNotExist:
            raise ValueError(f"Jurisdiction {self.jurisdiction_code} not found")
    
    def generate_vat_summary_report(self, 
                                   tax_period_start: datetime,
                                   tax_period_end: datetime,
                                   entity_data: Dict[str, Any]) -> AIComplianceReport:
        """
        Generate VAT summary report
        
        Args:
            tax_period_start: Start of tax period
            tax_period_end: End of tax period
            entity_data: Entity transaction data
            
        Returns:
            AIComplianceReport with VAT summary
        """
        logger.info(f"Generating VAT summary report for {self.jurisdiction_code}")
        
        # Calculate VAT summary
        vat_summary = self._calculate_vat_summary(entity_data)
        
        # Generate AI analysis
        ai_analysis = self._analyze_vat_data(entity_data, vat_summary)
        
        # Create report
        report = AIComplianceReport.objects.create(
            name=f"VAT Summary Report - {tax_period_start.strftime('%Y-%m')}",
            report_type='vat_summary',
            jurisdiction=self.jurisdiction,
            tax_period_start=tax_period_start.date(),
            tax_period_end=tax_period_end.date(),
            ai_model_used='vat_analysis_v1',
            confidence_score=ai_analysis['confidence_score'],
            analysis_data=ai_analysis['analysis_data'],
            summary=vat_summary,
            detailed_findings=ai_analysis['findings'],
            recommendations=ai_analysis['recommendations'],
            risk_scores=ai_analysis['risk_scores'],
            status='completed',
            tenant_id=self.tenant_id
        )
        
        return report
    
    def generate_gst_summary_report(self, 
                                   tax_period_start: datetime,
                                   tax_period_end: datetime,
                                   entity_data: Dict[str, Any]) -> AIComplianceReport:
        """
        Generate GST summary report
        
        Args:
            tax_period_start: Start of tax period
            tax_period_end: End of tax period
            entity_data: Entity transaction data
            
        Returns:
            AIComplianceReport with GST summary
        """
        logger.info(f"Generating GST summary report for {self.jurisdiction_code}")
        
        # Calculate GST summary
        gst_summary = self._calculate_gst_summary(entity_data)
        
        # Generate AI analysis
        ai_analysis = self._analyze_gst_data(entity_data, gst_summary)
        
        # Create report
        report = AIComplianceReport.objects.create(
            name=f"GST Summary Report - {tax_period_start.strftime('%Y-%m')}",
            report_type='gst_summary',
            jurisdiction=self.jurisdiction,
            tax_period_start=tax_period_start.date(),
            tax_period_end=tax_period_end.date(),
            ai_model_used='gst_analysis_v1',
            confidence_score=ai_analysis['confidence_score'],
            analysis_data=ai_analysis['analysis_data'],
            summary=gst_summary,
            detailed_findings=ai_analysis['findings'],
            recommendations=ai_analysis['recommendations'],
            risk_scores=ai_analysis['risk_scores'],
            status='completed',
            tenant_id=self.tenant_id
        )
        
        return report
    
    def generate_income_tax_estimation(self, 
                                      tax_year: int,
                                      entity_data: Dict[str, Any]) -> AIComplianceReport:
        """
        Generate income tax estimation report
        
        Args:
            tax_year: Tax year for estimation
            entity_data: Entity income and deduction data
            
        Returns:
            AIComplianceReport with income tax estimation
        """
        logger.info(f"Generating income tax estimation for {tax_year}")
        
        # Calculate income tax estimation
        tax_estimation = self._calculate_income_tax(entity_data, tax_year)
        
        # Generate AI analysis
        ai_analysis = self._analyze_income_tax_data(entity_data, tax_estimation)
        
        # Create report
        report = AIComplianceReport.objects.create(
            name=f"Income Tax Estimation - {tax_year}",
            report_type='income_tax_estimation',
            jurisdiction=self.jurisdiction,
            tax_period_start=datetime(tax_year, 1, 1).date(),
            tax_period_end=datetime(tax_year, 12, 31).date(),
            ai_model_used='income_tax_analysis_v1',
            confidence_score=ai_analysis['confidence_score'],
            analysis_data=ai_analysis['analysis_data'],
            summary=tax_estimation,
            detailed_findings=ai_analysis['findings'],
            recommendations=ai_analysis['recommendations'],
            risk_scores=ai_analysis['risk_scores'],
            status='completed',
            tenant_id=self.tenant_id
        )
        
        return report
    
    def generate_filing_checklist(self, 
                                 filing_type: str,
                                 tax_period_start: datetime,
                                 tax_period_end: datetime,
                                 entity_data: Dict[str, Any]) -> Tuple[AIComplianceReport, FilingChecklist]:
        """
        Generate filing checklist with risk scores
        
        Args:
            filing_type: Type of filing (vat, gst, income_tax, etc.)
            tax_period_start: Start of tax period
            tax_period_end: End of tax period
            entity_data: Entity data for checklist
            
        Returns:
            Tuple of (AIComplianceReport, FilingChecklist)
        """
        logger.info(f"Generating filing checklist for {filing_type}")
        
        # Generate checklist items
        checklist_items = self._generate_checklist_items(filing_type, entity_data)
        
        # Calculate risk scores for each item
        risk_analysis = self._analyze_checklist_risks(checklist_items, entity_data)
        
        # Create filing checklist
        due_date = self._calculate_filing_due_date(filing_type, tax_period_end)
        
        filing_checklist = FilingChecklist.objects.create(
            name=f"{filing_type.title()} Filing Checklist - {tax_period_start.strftime('%Y-%m')}",
            checklist_type=f"{filing_type}_filing",
            jurisdiction=self.jurisdiction,
            filing_period_start=tax_period_start.date(),
            filing_period_end=tax_period_end.date(),
            due_date=due_date,
            checklist_items=checklist_items,
            completion_percentage=self._calculate_completion_percentage(checklist_items),
            overall_risk_score=risk_analysis['overall_risk_score'],
            risk_factors=risk_analysis['risk_factors'],
            status='draft',
            tenant_id=self.tenant_id
        )
        
        # Create AI report
        ai_report = AIComplianceReport.objects.create(
            name=f"Filing Checklist Report - {filing_type.title()}",
            report_type='filing_checklist',
            jurisdiction=self.jurisdiction,
            tax_period_start=tax_period_start.date(),
            tax_period_end=tax_period_end.date(),
            ai_model_used='checklist_analysis_v1',
            confidence_score=risk_analysis['confidence_score'],
            analysis_data=risk_analysis['analysis_data'],
            summary=risk_analysis['summary'],
            detailed_findings=risk_analysis['findings'],
            recommendations=risk_analysis['recommendations'],
            risk_scores=risk_analysis['risk_scores'],
            status='completed',
            tenant_id=self.tenant_id
        )
        
        return ai_report, filing_checklist
    
    def _calculate_vat_summary(self, entity_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate VAT summary from entity data"""
        transactions = entity_data.get('transactions', [])
        
        vat_summary = {
            'total_sales': Decimal('0.00'),
            'total_purchases': Decimal('0.00'),
            'vat_on_sales': Decimal('0.00'),
            'vat_on_purchases': Decimal('0.00'),
            'net_vat_payable': Decimal('0.00'),
            'vat_rates_used': {},
            'transaction_breakdown': []
        }
        
        for transaction in transactions:
            amount = Decimal(str(transaction.get('amount', 0)))
            transaction_type = transaction.get('type', 'unknown')
            vat_rate = transaction.get('vat_rate', 0)
            
            if transaction_type in ['sale', 'revenue']:
                vat_summary['total_sales'] += amount
                vat_amount = amount * Decimal(str(vat_rate))
                vat_summary['vat_on_sales'] += vat_amount
                
                vat_summary['vat_rates_used'][str(vat_rate)] = vat_summary['vat_rates_used'].get(str(vat_rate), 0) + float(amount)
                
            elif transaction_type in ['purchase', 'expense']:
                vat_summary['total_purchases'] += amount
                vat_amount = amount * Decimal(str(vat_rate))
                vat_summary['vat_on_purchases'] += vat_amount
            
            vat_summary['transaction_breakdown'].append({
                'id': transaction.get('id'),
                'type': transaction_type,
                'amount': float(amount),
                'vat_rate': vat_rate,
                'vat_amount': float(amount * Decimal(str(vat_rate)))
            })
        
        vat_summary['net_vat_payable'] = vat_summary['vat_on_sales'] - vat_summary['vat_on_purchases']
        
        return vat_summary
    
    def _calculate_gst_summary(self, entity_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate GST summary from entity data"""
        transactions = entity_data.get('transactions', [])
        
        gst_summary = {
            'total_sales': Decimal('0.00'),
            'total_purchases': Decimal('0.00'),
            'gst_on_sales': Decimal('0.00'),
            'gst_on_purchases': Decimal('0.00'),
            'net_gst_payable': Decimal('0.00'),
            'gst_rates_used': {},
            'transaction_breakdown': []
        }
        
        for transaction in transactions:
            amount = Decimal(str(transaction.get('amount', 0)))
            transaction_type = transaction.get('type', 'unknown')
            gst_rate = transaction.get('gst_rate', 0)
            
            if transaction_type in ['sale', 'revenue']:
                gst_summary['total_sales'] += amount
                gst_amount = amount * Decimal(str(gst_rate))
                gst_summary['gst_on_sales'] += gst_amount
                
                gst_summary['gst_rates_used'][str(gst_rate)] = gst_summary['gst_rates_used'].get(str(gst_rate), 0) + float(amount)
                
            elif transaction_type in ['purchase', 'expense']:
                gst_summary['total_purchases'] += amount
                gst_amount = amount * Decimal(str(gst_rate))
                gst_summary['gst_on_purchases'] += gst_amount
            
            gst_summary['transaction_breakdown'].append({
                'id': transaction.get('id'),
                'type': transaction_type,
                'amount': float(amount),
                'gst_rate': gst_rate,
                'gst_amount': float(amount * Decimal(str(gst_rate)))
            })
        
        gst_summary['net_gst_payable'] = gst_summary['gst_on_sales'] - gst_summary['gst_on_purchases']
        
        return gst_summary
    
    def _calculate_income_tax(self, entity_data: Dict[str, Any], tax_year: int) -> Dict[str, Any]:
        """Calculate income tax estimation"""
        income_data = entity_data.get('income', {})
        deduction_data = entity_data.get('deductions', {})
        
        # Calculate taxable income
        gross_income = Decimal(str(income_data.get('gross_income', 0)))
        total_deductions = Decimal(str(deduction_data.get('total_deductions', 0)))
        taxable_income = gross_income - total_deductions
        
        # Calculate tax using rule engine
        tax_calculation = self.tax_engine.calculate_tax('income', taxable_income, {
            'tax_year': tax_year,
            'filing_status': entity_data.get('filing_status', 'single'),
            'entity_type': entity_data.get('entity_type', 'individual')
        })
        
        # Calculate effective tax rate
        effective_rate = (tax_calculation.tax_amount / gross_income * 100) if gross_income > 0 else Decimal('0.00')
        
        return {
            'gross_income': float(gross_income),
            'total_deductions': float(total_deductions),
            'taxable_income': float(taxable_income),
            'estimated_tax': float(tax_calculation.tax_amount),
            'effective_tax_rate': float(effective_rate),
            'marginal_tax_rate': float(tax_calculation.effective_rate),
            'deduction_breakdown': deduction_data.get('breakdown', {}),
            'tax_brackets_applied': tax_calculation.breakdown
        }
    
    def _generate_checklist_items(self, filing_type: str, entity_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate checklist items for filing"""
        
        checklist_templates = {
            'vat': [
                {
                    'id': 'vat_001',
                    'category': 'Data Collection',
                    'item': 'Collect all sales invoices',
                    'description': 'Ensure all sales transactions are documented with proper invoices',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 10
                },
                {
                    'id': 'vat_002',
                    'category': 'Data Collection',
                    'item': 'Collect all purchase invoices',
                    'description': 'Ensure all purchase transactions are documented with proper invoices',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 10
                },
                {
                    'id': 'vat_003',
                    'category': 'Calculation',
                    'item': 'Calculate VAT on sales',
                    'description': 'Calculate VAT liability on all taxable sales',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 15
                },
                {
                    'id': 'vat_004',
                    'category': 'Calculation',
                    'item': 'Calculate VAT on purchases',
                    'description': 'Calculate VAT credit on all eligible purchases',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 15
                },
                {
                    'id': 'vat_005',
                    'category': 'Review',
                    'item': 'Review VAT calculations',
                    'description': 'Review and verify all VAT calculations for accuracy',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 20
                },
                {
                    'id': 'vat_006',
                    'category': 'Filing',
                    'item': 'Complete VAT return form',
                    'description': 'Complete and submit VAT return form',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 25
                },
                {
                    'id': 'vat_007',
                    'category': 'Payment',
                    'item': 'Pay VAT liability',
                    'description': 'Pay any VAT liability due',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 30
                }
            ],
            'gst': [
                {
                    'id': 'gst_001',
                    'category': 'Data Collection',
                    'item': 'Collect all sales invoices',
                    'description': 'Ensure all sales transactions are documented with proper invoices',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 10
                },
                {
                    'id': 'gst_002',
                    'category': 'Data Collection',
                    'item': 'Collect all purchase invoices',
                    'description': 'Ensure all purchase transactions are documented with proper invoices',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 10
                },
                {
                    'id': 'gst_003',
                    'category': 'Calculation',
                    'item': 'Calculate GST on sales',
                    'description': 'Calculate GST liability on all taxable sales',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 15
                },
                {
                    'id': 'gst_004',
                    'category': 'Calculation',
                    'item': 'Calculate GST on purchases',
                    'description': 'Calculate GST credit on all eligible purchases',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 15
                },
                {
                    'id': 'gst_005',
                    'category': 'Review',
                    'item': 'Review GST calculations',
                    'description': 'Review and verify all GST calculations for accuracy',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 20
                },
                {
                    'id': 'gst_006',
                    'category': 'Filing',
                    'item': 'Complete GST return form',
                    'description': 'Complete and submit GST return form',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 25
                },
                {
                    'id': 'gst_007',
                    'category': 'Payment',
                    'item': 'Pay GST liability',
                    'description': 'Pay any GST liability due',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 30
                }
            ],
            'income_tax': [
                {
                    'id': 'it_001',
                    'category': 'Income Documentation',
                    'item': 'Collect all income statements',
                    'description': 'Gather all income statements (W-2, 1099, etc.)',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 15
                },
                {
                    'id': 'it_002',
                    'category': 'Deduction Documentation',
                    'item': 'Collect deduction receipts',
                    'description': 'Gather all receipts for deductible expenses',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 15
                },
                {
                    'id': 'it_003',
                    'category': 'Calculation',
                    'item': 'Calculate taxable income',
                    'description': 'Calculate total taxable income after deductions',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 20
                },
                {
                    'id': 'it_004',
                    'category': 'Calculation',
                    'item': 'Calculate tax liability',
                    'description': 'Calculate total tax liability using tax brackets',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 25
                },
                {
                    'id': 'it_005',
                    'category': 'Review',
                    'item': 'Review tax calculations',
                    'description': 'Review and verify all tax calculations',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 20
                },
                {
                    'id': 'it_006',
                    'category': 'Filing',
                    'item': 'Complete tax return',
                    'description': 'Complete and file tax return',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 30
                },
                {
                    'id': 'it_007',
                    'category': 'Payment',
                    'item': 'Pay tax liability',
                    'description': 'Pay any tax liability due',
                    'required': True,
                    'status': 'pending',
                    'risk_weight': 35
                }
            ]
        }
        
        return checklist_templates.get(filing_type, [])
    
    def _analyze_vat_data(self, entity_data: Dict[str, Any], vat_summary: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze VAT data using AI"""
        findings = []
        recommendations = []
        risk_scores = {}
        
        # Analyze VAT rate consistency
        vat_rates = list(vat_summary['vat_rates_used'].keys())
        if len(vat_rates) > 3:
            findings.append({
                'category': 'Data Quality',
                'severity': 'medium',
                'description': 'Multiple VAT rates detected, ensure correct rate application',
                'impact': 'Potential calculation errors',
                'recommendation': 'Review VAT rate application for consistency',
                'confidence': 0.85
            })
            recommendations.append('Standardize VAT rate application across transactions')
        
        # Analyze transaction volume
        transaction_count = len(vat_summary['transaction_breakdown'])
        if transaction_count < 10:
            findings.append({
                'category': 'Data Completeness',
                'severity': 'low',
                'description': 'Low transaction volume detected',
                'impact': 'Limited data for analysis',
                'recommendation': 'Verify all transactions are included',
                'confidence': 0.90
            })
        
        # Analyze VAT liability
        net_vat = vat_summary['net_vat_payable']
        if net_vat < 0:
            findings.append({
                'category': 'VAT Liability',
                'severity': 'high',
                'description': 'Negative VAT liability - potential refund situation',
                'impact': 'Cash flow consideration',
                'recommendation': 'Verify all input VAT claims are valid',
                'confidence': 0.95
            })
            recommendations.append('Review input VAT claims for validity')
        
        # Calculate risk scores
        risk_scores = {
            'data_quality': 25.0,
            'calculation_accuracy': 20.0,
            'compliance_risk': 30.0,
            'cash_flow_risk': 15.0 if net_vat < 0 else 5.0
        }
        
        return {
            'confidence_score': 0.85,
            'analysis_data': {
                'transaction_count': transaction_count,
                'vat_rates_count': len(vat_rates),
                'net_vat_liability': float(net_vat)
            },
            'findings': findings,
            'recommendations': recommendations,
            'risk_scores': risk_scores
        }
    
    def _analyze_gst_data(self, entity_data: Dict[str, Any], gst_summary: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze GST data using AI"""
        findings = []
        recommendations = []
        risk_scores = {}
        
        # Similar analysis to VAT but GST-specific
        gst_rates = list(gst_summary['gst_rates_used'].keys())
        if len(gst_rates) > 2:
            findings.append({
                'category': 'Data Quality',
                'severity': 'medium',
                'description': 'Multiple GST rates detected, ensure correct rate application',
                'impact': 'Potential calculation errors',
                'recommendation': 'Review GST rate application for consistency',
                'confidence': 0.85
            })
            recommendations.append('Standardize GST rate application across transactions')
        
        # Analyze GST liability
        net_gst = gst_summary['net_gst_payable']
        if net_gst < 0:
            findings.append({
                'category': 'GST Liability',
                'severity': 'high',
                'description': 'Negative GST liability - potential refund situation',
                'impact': 'Cash flow consideration',
                'recommendation': 'Verify all input GST claims are valid',
                'confidence': 0.95
            })
            recommendations.append('Review input GST claims for validity')
        
        # Calculate risk scores
        risk_scores = {
            'data_quality': 25.0,
            'calculation_accuracy': 20.0,
            'compliance_risk': 30.0,
            'cash_flow_risk': 15.0 if net_gst < 0 else 5.0
        }
        
        return {
            'confidence_score': 0.85,
            'analysis_data': {
                'transaction_count': len(gst_summary['transaction_breakdown']),
                'gst_rates_count': len(gst_rates),
                'net_gst_liability': float(net_gst)
            },
            'findings': findings,
            'recommendations': recommendations,
            'risk_scores': risk_scores
        }
    
    def _analyze_income_tax_data(self, entity_data: Dict[str, Any], tax_estimation: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze income tax data using AI"""
        findings = []
        recommendations = []
        risk_scores = {}
        
        # Analyze effective tax rate
        effective_rate = tax_estimation['effective_tax_rate']
        if effective_rate < 10:
            findings.append({
                'category': 'Tax Planning',
                'severity': 'medium',
                'description': 'Low effective tax rate detected',
                'impact': 'Potential underpayment risk',
                'recommendation': 'Review deduction claims and tax planning strategies',
                'confidence': 0.80
            })
            recommendations.append('Consider tax planning strategies to optimize liability')
        
        # Analyze deduction ratio
        deductions = tax_estimation['total_deductions']
        gross_income = tax_estimation['gross_income']
        deduction_ratio = (deductions / gross_income * 100) if gross_income > 0 else 0
        
        if deduction_ratio > 50:
            findings.append({
                'category': 'Deduction Analysis',
                'severity': 'high',
                'description': 'High deduction ratio detected',
                'impact': 'Potential audit risk',
                'recommendation': 'Ensure all deductions are properly documented',
                'confidence': 0.90
            })
            recommendations.append('Strengthen documentation for all deductions')
        
        # Calculate risk scores
        risk_scores = {
            'underpayment_risk': 40.0 if effective_rate < 10 else 20.0,
            'audit_risk': 50.0 if deduction_ratio > 50 else 25.0,
            'documentation_risk': 30.0,
            'calculation_risk': 15.0
        }
        
        return {
            'confidence_score': 0.88,
            'analysis_data': {
                'effective_tax_rate': effective_rate,
                'deduction_ratio': deduction_ratio,
                'taxable_income': tax_estimation['taxable_income']
            },
            'findings': findings,
            'recommendations': recommendations,
            'risk_scores': risk_scores
        }
    
    def _analyze_checklist_risks(self, checklist_items: List[Dict[str, Any]], entity_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze risks for checklist items"""
        findings = []
        recommendations = []
        risk_factors = []
        
        # Calculate overall risk score
        total_risk_weight = sum(item.get('risk_weight', 0) for item in checklist_items)
        pending_items = [item for item in checklist_items if item.get('status') == 'pending']
        pending_risk_weight = sum(item.get('risk_weight', 0) for item in pending_items)
        
        overall_risk_score = (pending_risk_weight / total_risk_weight * 100) if total_risk_weight > 0 else 0
        
        # Analyze critical items
        critical_items = [item for item in checklist_items if item.get('risk_weight', 0) >= 25]
        pending_critical = [item for item in critical_items if item.get('status') == 'pending']
        
        if pending_critical:
            findings.append({
                'category': 'Critical Items',
                'severity': 'high',
                'description': f'{len(pending_critical)} critical items pending',
                'impact': 'High compliance risk',
                'recommendation': 'Complete critical items immediately',
                'confidence': 0.95
            })
            recommendations.append('Prioritize completion of high-risk checklist items')
        
        # Analyze completion timeline
        completion_percentage = len([item for item in checklist_items if item.get('status') == 'completed']) / len(checklist_items) * 100
        
        if completion_percentage < 50:
            findings.append({
                'category': 'Progress',
                'severity': 'medium',
                'description': 'Low completion percentage',
                'impact': 'Filing delay risk',
                'recommendation': 'Accelerate checklist completion',
                'confidence': 0.85
            })
            recommendations.append('Increase focus on checklist completion')
        
        # Risk factors
        risk_factors = [
            {
                'factor': 'pending_critical_items',
                'risk_score': len(pending_critical) * 10,
                'description': f'{len(pending_critical)} critical items pending'
            },
            {
                'factor': 'low_completion',
                'risk_score': max(0, 50 - completion_percentage),
                'description': f'{completion_percentage:.1f}% completion rate'
            }
        ]
        
        return {
            'overall_risk_score': overall_risk_score,
            'confidence_score': 0.90,
            'analysis_data': {
                'total_items': len(checklist_items),
                'pending_items': len(pending_items),
                'critical_pending': len(pending_critical),
                'completion_percentage': completion_percentage
            },
            'findings': findings,
            'recommendations': recommendations,
            'risk_factors': risk_factors,
            'summary': {
                'status': 'high_risk' if overall_risk_score > 70 else 'medium_risk' if overall_risk_score > 40 else 'low_risk',
                'priority_actions': len(pending_critical),
                'estimated_completion_time': len(pending_items) * 2  # hours
            }
        }
    
    def _calculate_filing_due_date(self, filing_type: str, tax_period_end: datetime) -> datetime:
        """Calculate filing due date based on type and period"""
        # Default due dates (can be customized per jurisdiction)
        due_date_rules = {
            'vat': 30,  # days after period end
            'gst': 28,  # days after period end
            'income_tax': 90,  # days after period end
            'corporate_tax': 120  # days after period end
        }
        
        days_to_add = due_date_rules.get(filing_type, 30)
        return tax_period_end + timedelta(days=days_to_add)
    
    def _calculate_completion_percentage(self, checklist_items: List[Dict[str, Any]]) -> float:
        """Calculate completion percentage for checklist"""
        if not checklist_items:
            return 0.0
        
        completed_items = len([item for item in checklist_items if item.get('status') == 'completed'])
        return (completed_items / len(checklist_items)) * 100
    
    def export_report_to_pdf(self, report: AIComplianceReport) -> HttpResponse:
        """Export report to PDF format"""
        # This would integrate with a PDF generation library like ReportLab
        # For now, return a placeholder response
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{report.name}.pdf"'
        
        # In a real implementation, you would:
        # 1. Generate PDF content using ReportLab or similar
        # 2. Include report data, charts, and formatting
        # 3. Return the PDF content
        
        response.write(b'PDF content would be generated here')
        return response
    
    def export_report_to_excel(self, report: AIComplianceReport) -> HttpResponse:
        """Export report to Excel format"""
        # This would integrate with openpyxl or xlsxwriter
        # For now, return a placeholder response
        
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename="{report.name}.xlsx"'
        
        # In a real implementation, you would:
        # 1. Create Excel workbook using openpyxl
        # 2. Add sheets for summary, findings, recommendations
        # 3. Format data and add charts
        # 4. Return the Excel content
        
        response.write(b'Excel content would be generated here')
        return response
