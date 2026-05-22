"""
Export utilities for generating CSV and PDF reports from various data sources.
"""

import csv
import io
from datetime import datetime, timedelta
from typing import List, Dict, Any
from django.http import HttpResponse
from django.utils import timezone
from django.template.loader import render_to_string
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import logging

logger = logging.getLogger(__name__)

# Acurio brand colors
ACURIO_BLUE = colors.HexColor('#2F80ED')
ACURIO_GREEN = colors.HexColor('#00B894')
ACURIO_DARK = colors.HexColor('#2D3436')
ACURIO_LIGHT_GRAY = colors.HexColor('#F8F9FA')

class ReportExporter:
    """Base class for report exporters with common functionality."""
    
    def __init__(self, tenant_id: str, days: int = 90):
        self.tenant_id = tenant_id
        self.days = days
        self.start_date = timezone.now() - timedelta(days=days)
        self.end_date = timezone.now()
        
    def get_tenant_name(self) -> str:
        """Get tenant name for the report."""
        try:
            from accounts.models import Tenant
            tenant = Tenant.objects.get(id=self.tenant_id)
            return tenant.name
        except Tenant.DoesNotExist:
            return "Unknown Tenant"
    
    def format_date(self, date_obj) -> str:
        """Format date for display."""
        if isinstance(date_obj, str):
            return date_obj
        return date_obj.strftime('%Y-%m-%d %H:%M') if date_obj else 'N/A'

class AdvisoryExporter(ReportExporter):
    """Exporter for advisory insights data."""
    
    def get_advisory_data(self) -> List[Dict[str, Any]]:
        """Fetch advisory insights data for the tenant."""
        try:
            from advisory.models import AdvisoryInsight
            insights = AdvisoryInsight.objects.filter(
                tenant_id=self.tenant_id,
                created_at__gte=self.start_date,
                created_at__lte=self.end_date
            ).order_by('-created_at')
            
            return [
                {
                    'id': str(insight.id),
                    'title': insight.title,
                    'category': insight.category,
                    'recommendation': insight.recommendation,
                    'confidence': f"{insight.confidence:.1%}",
                    'impact': insight.impact,
                    'created_at': self.format_date(insight.created_at),
                    'meta': str(insight.meta) if insight.meta else ''
                }
                for insight in insights
            ]
        except Exception as e:
            logger.error(f"Error fetching advisory data: {e}")
            return []
    
    def to_csv(self) -> HttpResponse:
        """Export advisory insights to CSV format."""
        data = self.get_advisory_data()
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="advisory_insights_{self.tenant_id}_{self.days}days.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'ID', 'Title', 'Category', 'Recommendation', 'Confidence', 
            'Impact', 'Created At', 'Metadata'
        ])
        
        for insight in data:
            writer.writerow([
                insight['id'],
                insight['title'],
                insight['category'],
                insight['recommendation'],
                insight['confidence'],
                insight['impact'],
                insight['created_at'],
                insight['meta']
            ])
        
        return response
    
    def to_pdf(self) -> HttpResponse:
        """Export advisory insights to PDF format."""
        data = self.get_advisory_data()
        tenant_name = self.get_tenant_name()
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="advisory_insights_{self.tenant_id}_{self.days}days.pdf"'
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        # Define styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=ACURIO_BLUE,
            alignment=TA_CENTER,
            spaceAfter=30
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=ACURIO_DARK,
            spaceAfter=12
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            textColor=ACURIO_DARK,
            spaceAfter=6
        )
        
        # Build PDF content
        story = []
        
        # Header
        story.append(Paragraph("AcurIO", title_style))
        story.append(Paragraph(f"Advisory Insights Report", heading_style))
        story.append(Paragraph(f"Tenant: {tenant_name}", normal_style))
        story.append(Paragraph(f"Date Range: {self.start_date.strftime('%Y-%m-%d')} to {self.end_date.strftime('%Y-%m-%d')}", normal_style))
        story.append(Paragraph(f"Generated: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}", normal_style))
        story.append(Spacer(1, 20))
        
        # Summary
        story.append(Paragraph(f"Total Insights: {len(data)}", heading_style))
        
        # Category breakdown
        categories = {}
        for insight in data:
            cat = insight['category']
            categories[cat] = categories.get(cat, 0) + 1
        
        if categories:
            story.append(Paragraph("Category Breakdown:", heading_style))
            for category, count in categories.items():
                story.append(Paragraph(f"• {category}: {count} insights", normal_style))
            story.append(Spacer(1, 20))
        
        # Insights table
        if data:
            story.append(Paragraph("Advisory Insights:", heading_style))
            
            # Create table data
            table_data = [['Title', 'Category', 'Confidence', 'Impact', 'Created']]
            for insight in data[:50]:  # Limit to first 50 for readability
                table_data.append([
                    insight['title'][:50] + '...' if len(insight['title']) > 50 else insight['title'],
                    insight['category'],
                    insight['confidence'],
                    insight['impact'],
                    insight['created_at'][:10]  # Date only
                ])
            
            table = Table(table_data, colWidths=[2*inch, 1*inch, 0.8*inch, 0.8*inch, 1*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), ACURIO_BLUE),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(table)
            
            if len(data) > 50:
                story.append(Spacer(1, 12))
                story.append(Paragraph(f"... and {len(data) - 50} more insights", normal_style))
        
        # Footer
        story.append(PageBreak())
        story.append(Paragraph("Generated by AcurIO Compliance Intelligence", 
                              ParagraphStyle('Footer', parent=styles['Normal'], 
                                           fontSize=8, textColor=ACURIO_DARK, alignment=TA_CENTER)))
        
        doc.build(story)
        pdf = buffer.getvalue()
        buffer.close()
        response.write(pdf)
        
        return response

class DecisionExporter(ReportExporter):
    """Exporter for decision log data."""
    
    def get_decision_data(self) -> List[Dict[str, Any]]:
        """Fetch decision log data for the tenant."""
        try:
            from decisionlog.models import DecisionLog
            decisions = DecisionLog.objects.filter(
                tenant_id=self.tenant_id,
                created_at__gte=self.start_date,
                created_at__lte=self.end_date
            ).select_related('acted_by').order_by('-created_at')
            
            return [
                {
                    'id': str(decision.id),
                    'insight_id': str(decision.insight_id) if decision.insight_id else '',
                    'category': decision.category,
                    'action_taken': decision.action_taken,
                    'result': decision.result,
                    'acted_by': decision.acted_by.get_full_name() if decision.acted_by else 'System',
                    'acted_by_email': decision.acted_by.email if decision.acted_by else '',
                    'created_at': self.format_date(decision.created_at)
                }
                for decision in decisions
            ]
        except Exception as e:
            logger.error(f"Error fetching decision data: {e}")
            return []
    
    def to_csv(self) -> HttpResponse:
        """Export decision logs to CSV format."""
        data = self.get_decision_data()
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="decision_logs_{self.tenant_id}_{self.days}days.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'ID', 'Insight ID', 'Category', 'Action Taken', 'Result', 
            'Acted By', 'Email', 'Created At'
        ])
        
        for decision in data:
            writer.writerow([
                decision['id'],
                decision['insight_id'],
                decision['category'],
                decision['action_taken'],
                decision['result'],
                decision['acted_by'],
                decision['acted_by_email'],
                decision['created_at']
            ])
        
        return response
    
    def to_pdf(self) -> HttpResponse:
        """Export decision logs to PDF format."""
        data = self.get_decision_data()
        tenant_name = self.get_tenant_name()
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="decision_logs_{self.tenant_id}_{self.days}days.pdf"'
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        # Define styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=ACURIO_BLUE,
            alignment=TA_CENTER,
            spaceAfter=30
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=ACURIO_DARK,
            spaceAfter=12
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            textColor=ACURIO_DARK,
            spaceAfter=6
        )
        
        # Build PDF content
        story = []
        
        # Header
        story.append(Paragraph("AcurIO", title_style))
        story.append(Paragraph(f"Decision Log Report", heading_style))
        story.append(Paragraph(f"Tenant: {tenant_name}", normal_style))
        story.append(Paragraph(f"Date Range: {self.start_date.strftime('%Y-%m-%d')} to {self.end_date.strftime('%Y-%m-%d')}", normal_style))
        story.append(Paragraph(f"Generated: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}", normal_style))
        story.append(Spacer(1, 20))
        
        # Summary
        story.append(Paragraph(f"Total Decisions: {len(data)}", heading_style))
        
        # Category breakdown
        categories = {}
        for decision in data:
            cat = decision['category']
            categories[cat] = categories.get(cat, 0) + 1
        
        if categories:
            story.append(Paragraph("Category Breakdown:", heading_style))
            for category, count in categories.items():
                story.append(Paragraph(f"• {category}: {count} decisions", normal_style))
            story.append(Spacer(1, 20))
        
        # Decisions table
        if data:
            story.append(Paragraph("Decision Log:", heading_style))
            
            # Create table data
            table_data = [['Action Taken', 'Category', 'Acted By', 'Created']]
            for decision in data[:50]:  # Limit to first 50 for readability
                table_data.append([
                    decision['action_taken'][:40] + '...' if len(decision['action_taken']) > 40 else decision['action_taken'],
                    decision['category'],
                    decision['acted_by'],
                    decision['created_at'][:10]  # Date only
                ])
            
            table = Table(table_data, colWidths=[2.5*inch, 1*inch, 1.5*inch, 1*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), ACURIO_GREEN),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(table)
            
            if len(data) > 50:
                story.append(Spacer(1, 12))
                story.append(Paragraph(f"... and {len(data) - 50} more decisions", normal_style))
        
        # Footer
        story.append(PageBreak())
        story.append(Paragraph("Generated by AcurIO Compliance Intelligence", 
                              ParagraphStyle('Footer', parent=styles['Normal'], 
                                           fontSize=8, textColor=ACURIO_DARK, alignment=TA_CENTER)))
        
        doc.build(story)
        pdf = buffer.getvalue()
        buffer.close()
        response.write(pdf)
        
        return response

# Convenience functions for direct use
def advisory_to_csv(tenant_id: str, days: int = 90) -> HttpResponse:
    """Export advisory insights to CSV."""
    exporter = AdvisoryExporter(tenant_id, days)
    return exporter.to_csv()

def advisory_to_pdf(tenant_id: str, days: int = 90) -> HttpResponse:
    """Export advisory insights to PDF."""
    exporter = AdvisoryExporter(tenant_id, days)
    return exporter.to_pdf()

def decisions_to_csv(tenant_id: str, days: int = 90) -> HttpResponse:
    """Export decision logs to CSV."""
    exporter = DecisionExporter(tenant_id, days)
    return exporter.to_csv()

def decisions_to_pdf(tenant_id: str, days: int = 90) -> HttpResponse:
    """Export decision logs to PDF."""
    exporter = DecisionExporter(tenant_id, days)
    return exporter.to_pdf()
