import io
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from django.conf import settings
from django.http import HttpResponse
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows

logger = logging.getLogger(__name__)


class ExportService:
    """Service for exporting data to PDF and Excel formats"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom styles for PDF generation"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        # Header style
        self.styles.add(ParagraphStyle(
            name='CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=14,
            spaceAfter=12,
            textColor=colors.darkblue
        ))
        
        # Subheader style
        self.styles.add(ParagraphStyle(
            name='CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=12,
            spaceAfter=8,
            textColor=colors.darkgreen
        ))
    
    def export_to_pdf(self, 
                     data: Dict[str, Any], 
                     template: str = 'default',
                     filename: str = None) -> HttpResponse:
        """
        Export data to PDF format
        
        Args:
            data: Dictionary containing report data
            template: Template name for PDF layout
            filename: Output filename
            
        Returns:
            HttpResponse with PDF content
        """
        try:
            if not filename:
                filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            
            # Create response
            response = HttpResponse(content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            # Create PDF document
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
            
            # Build PDF content
            story = []
            
            # Add title
            title = data.get('title', 'Report')
            story.append(Paragraph(title, self.styles['CustomTitle']))
            story.append(Spacer(1, 12))
            
            # Add metadata
            if 'metadata' in data:
                metadata = data['metadata']
                story.append(Paragraph("Report Information", self.styles['CustomHeading1']))
                
                metadata_table = self._create_metadata_table(metadata)
                story.append(metadata_table)
                story.append(Spacer(1, 12))
            
            # Add summary
            if 'summary' in data:
                story.append(Paragraph("Summary", self.styles['CustomHeading1']))
                story.append(Paragraph(data['summary'], self.styles['Normal']))
                story.append(Spacer(1, 12))
            
            # Add charts/images
            if 'charts' in data:
                story.append(Paragraph("Charts", self.styles['CustomHeading1']))
                for chart in data['charts']:
                    if chart.get('type') == 'image' and chart.get('data'):
                        # Add chart image (base64 encoded)
                        img = Image(chart['data'], width=6*inch, height=4*inch)
                        story.append(img)
                        story.append(Spacer(1, 12))
            
            # Add tables
            if 'tables' in data:
                story.append(Paragraph("Data Tables", self.styles['CustomHeading1']))
                for table_data in data['tables']:
                    table = self._create_data_table(table_data)
                    story.append(table)
                    story.append(Spacer(1, 12))
            
            # Add detailed sections
            if 'sections' in data:
                for section in data['sections']:
                    story.append(Paragraph(section.get('title', ''), self.styles['CustomHeading2']))
                    story.append(Paragraph(section.get('content', ''), self.styles['Normal']))
                    story.append(Spacer(1, 8))
            
            # Add footer
            story.append(Spacer(1, 20))
            footer_text = f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            story.append(Paragraph(footer_text, self.styles['Normal']))
            
            # Build PDF
            doc.build(story)
            
            # Get PDF content
            pdf_content = buffer.getvalue()
            buffer.close()
            
            response.write(pdf_content)
            return response
            
        except Exception as e:
            logger.error(f"Error generating PDF: {str(e)}")
            raise
    
    def export_to_excel(self, 
                       data: Dict[str, Any], 
                       filename: str = None) -> HttpResponse:
        """
        Export data to Excel format
        
        Args:
            data: Dictionary containing report data
            filename: Output filename
            
        Returns:
            HttpResponse with Excel content
        """
        try:
            if not filename:
                filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            # Create workbook
            workbook = openpyxl.Workbook()
            
            # Remove default sheet
            workbook.remove(workbook.active)
            
            # Add summary sheet
            if 'summary' in data or 'metadata' in data:
                summary_sheet = workbook.create_sheet("Summary")
                self._add_summary_to_excel(summary_sheet, data)
            
            # Add data sheets
            if 'tables' in data:
                for i, table_data in enumerate(data['tables']):
                    sheet_name = table_data.get('name', f'Data_{i+1}')
                    if len(sheet_name) > 31:  # Excel sheet name limit
                        sheet_name = sheet_name[:31]
                    
                    sheet = workbook.create_sheet(sheet_name)
                    self._add_table_to_excel(sheet, table_data)
            
            # Add charts sheet
            if 'charts' in data:
                charts_sheet = workbook.create_sheet("Charts")
                self._add_charts_to_excel(charts_sheet, data['charts'])
            
            # Add detailed sections
            if 'sections' in data:
                for section in data['sections']:
                    section_name = section.get('title', 'Section')
                    if len(section_name) > 31:
                        section_name = section_name[:31]
                    
                    sheet = workbook.create_sheet(section_name)
                    self._add_section_to_excel(sheet, section)
            
            # Save workbook
            buffer = io.BytesIO()
            workbook.save(buffer)
            buffer.seek(0)
            
            response.write(buffer.getvalue())
            buffer.close()
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating Excel: {str(e)}")
            raise
    
    def export_to_csv(self, 
                     data: Dict[str, Any], 
                     filename: str = None) -> HttpResponse:
        """
        Export data to CSV format
        
        Args:
            data: Dictionary containing report data
            filename: Output filename
            
        Returns:
            HttpResponse with CSV content
        """
        try:
            if not filename:
                filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            # Create response
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            # Get first table data
            if 'tables' in data and data['tables']:
                table_data = data['tables'][0]
                df = pd.DataFrame(table_data.get('data', []))
                
                # Write CSV
                df.to_csv(response, index=False)
            else:
                # Write empty CSV with headers
                response.write("No data available\n")
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating CSV: {str(e)}")
            raise
    
    def _create_metadata_table(self, metadata: Dict[str, Any]) -> Table:
        """Create metadata table for PDF"""
        data = []
        for key, value in metadata.items():
            data.append([key.replace('_', ' ').title(), str(value)])
        
        table = Table(data, colWidths=[2*inch, 3*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        return table
    
    def _create_data_table(self, table_data: Dict[str, Any]) -> Table:
        """Create data table for PDF"""
        data = table_data.get('data', [])
        headers = table_data.get('headers', [])
        
        if not data:
            return Table([['No data available']])
        
        # Prepare table data
        table_rows = []
        if headers:
            table_rows.append(headers)
        
        for row in data:
            if isinstance(row, dict):
                table_rows.append([str(row.get(header, '')) for header in headers])
            else:
                table_rows.append([str(cell) for cell in row])
        
        # Create table
        table = Table(table_rows)
        
        # Style the table
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ])
        
        table.setStyle(style)
        return table
    
    def _add_summary_to_excel(self, sheet, data: Dict[str, Any]):
        """Add summary information to Excel sheet"""
        row = 1
        
        # Add title
        if 'title' in data:
            sheet.cell(row=row, column=1, value=data['title'])
            sheet.cell(row=row, column=1).font = Font(size=16, bold=True)
            row += 2
        
        # Add metadata
        if 'metadata' in data:
            sheet.cell(row=row, column=1, value="Report Information")
            sheet.cell(row=row, column=1).font = Font(size=14, bold=True)
            row += 1
            
            for key, value in data['metadata'].items():
                sheet.cell(row=row, column=1, value=key.replace('_', ' ').title())
                sheet.cell(row=row, column=2, value=str(value))
                row += 1
            
            row += 1
        
        # Add summary
        if 'summary' in data:
            sheet.cell(row=row, column=1, value="Summary")
            sheet.cell(row=row, column=1).font = Font(size=14, bold=True)
            row += 1
            
            sheet.cell(row=row, column=1, value=data['summary'])
            row += 2
    
    def _add_table_to_excel(self, sheet, table_data: Dict[str, Any]):
        """Add table data to Excel sheet"""
        data = table_data.get('data', [])
        headers = table_data.get('headers', [])
        
        if not data:
            sheet.cell(row=1, column=1, value="No data available")
            return
        
        # Add headers
        if headers:
            for col, header in enumerate(headers, 1):
                cell = sheet.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
            
            row_start = 2
        else:
            row_start = 1
        
        # Add data
        for row_idx, row in enumerate(data, row_start):
            if isinstance(row, dict):
                for col_idx, header in enumerate(headers, 1):
                    sheet.cell(row=row_idx, column=col_idx, value=row.get(header, ''))
            else:
                for col_idx, cell_value in enumerate(row, 1):
                    sheet.cell(row=row_idx, column=col_idx, value=cell_value)
        
        # Auto-adjust column widths
        for column in sheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            sheet.column_dimensions[column_letter].width = adjusted_width
    
    def _add_charts_to_excel(self, sheet, charts: List[Dict[str, Any]]):
        """Add chart information to Excel sheet"""
        row = 1
        
        for chart in charts:
            sheet.cell(row=row, column=1, value=chart.get('title', 'Chart'))
            sheet.cell(row=row, column=1).font = Font(size=14, bold=True)
            row += 1
            
            sheet.cell(row=row, column=1, value=chart.get('description', ''))
            row += 2
    
    def _add_section_to_excel(self, sheet, section: Dict[str, Any]):
        """Add section content to Excel sheet"""
        row = 1
        
        # Add title
        if 'title' in section:
            sheet.cell(row=row, column=1, value=section['title'])
            sheet.cell(row=row, column=1).font = Font(size=14, bold=True)
            row += 2
        
        # Add content
        if 'content' in section:
            sheet.cell(row=row, column=1, value=section['content'])
            row += 2
        
        # Add data if present
        if 'data' in section:
            data = section['data']
            if isinstance(data, list) and data:
                if isinstance(data[0], dict):
                    headers = list(data[0].keys())
                    # Add headers
                    for col, header in enumerate(headers, 1):
                        cell = sheet.cell(row=row, column=col, value=header)
                        cell.font = Font(bold=True)
                    row += 1
                    
                    # Add data
                    for item in data:
                        for col, header in enumerate(headers, 1):
                            sheet.cell(row=row, column=col, value=item.get(header, ''))
                        row += 1
                else:
                    for item in data:
                        sheet.cell(row=row, column=1, value=str(item))
                        row += 1


# Global instance
export_service = ExportService()
