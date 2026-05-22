"""
PDF file importer with OCR support
"""
import fitz  # PyMuPDF
import pdfplumber
import pytesseract
from PIL import Image
import io
import re
from typing import Dict, List, Any, Optional, Iterator
from .base import BaseImporter


class PDFImporter(BaseImporter):
    """PDF file importer with table extraction and OCR support"""
    
    SUPPORTED_EXTENSIONS = ['pdf']
    SUPPORTED_MIME_TYPES = ['application/pdf']
    
    def __init__(self, file_path: str, import_config: Dict[str, Any] = None):
        super().__init__(file_path, import_config)
        self.extraction_method = self.import_config.get('extraction_method', 'auto')  # auto, table, ocr, text
        self.ocr_language = self.import_config.get('ocr_language', 'eng')
        self.table_settings = self.import_config.get('table_settings', {})
        self.page_range = self.import_config.get('page_range', None)  # (start, end) or None for all
    
    def get_file_info(self) -> Dict[str, Any]:
        """Get basic information about the PDF file"""
        try:
            # Get PDF info using PyMuPDF
            doc = fitz.open(self.file_path)
            
            page_count = len(doc)
            page_info = []
            
            # Analyze first few pages
            for page_num in range(min(3, page_count)):
                page = doc[page_num]
                page_info.append({
                    'page_number': page_num + 1,
                    'width': page.rect.width,
                    'height': page.rect.height,
                    'has_text': len(page.get_text()) > 0,
                    'has_images': len(page.get_images()) > 0
                })
            
            doc.close()
            
            return {
                'file_type': 'PDF',
                'page_count': page_count,
                'page_info': page_info,
                'extraction_method': self.extraction_method,
                'ocr_language': self.ocr_language
            }
        except Exception as e:
            self.logger.error(f"Error getting file info: {str(e)}")
            return {
                'file_type': 'PDF',
                'error': str(e)
            }
    
    def parse_file(self) -> Iterator[Dict[str, Any]]:
        """Parse the PDF file and yield raw data rows"""
        try:
            if self.extraction_method == 'auto':
                # Try table extraction first, then OCR if needed
                try:
                    yield from self._extract_tables()
                except Exception as e:
                    self.logger.warning(f"Table extraction failed, trying OCR: {str(e)}")
                    yield from self._extract_with_ocr()
            elif self.extraction_method == 'table':
                yield from self._extract_tables()
            elif self.extraction_method == 'ocr':
                yield from self._extract_with_ocr()
            elif self.extraction_method == 'text':
                yield from self._extract_text()
            else:
                raise ValueError(f"Unknown extraction method: {self.extraction_method}")
                
        except Exception as e:
            self.logger.error(f"Error parsing PDF file: {str(e)}")
            raise
    
    def _extract_tables(self) -> Iterator[Dict[str, Any]]:
        """Extract data from PDF tables using pdfplumber"""
        try:
            with pdfplumber.open(self.file_path) as pdf:
                pages_to_process = self._get_pages_to_process(pdf.pages)
                
                for page_num in pages_to_process:
                    page = pdf.pages[page_num]
                    
                    # Extract tables from the page
                    tables = page.extract_tables(self.table_settings)
                    
                    for table in tables:
                        if not table:
                            continue
                        
                        # Convert table to list of dictionaries
                        if len(table) > 1:  # Has header and data
                            headers = [str(cell).strip() if cell else f"Column_{i}" for i, cell in enumerate(table[0])]
                            
                            for row in table[1:]:
                                if any(cell for cell in row):  # Skip empty rows
                                    row_data = {}
                                    for i, cell in enumerate(row):
                                        if i < len(headers):
                                            row_data[headers[i]] = str(cell).strip() if cell else ''
                                    
                                    yield row_data
                        else:
                            # Single row table, treat as data
                            row = table[0]
                            if any(cell for cell in row):
                                row_data = {}
                                for i, cell in enumerate(row):
                                    row_data[f"Column_{i}"] = str(cell).strip() if cell else ''
                                yield row_data
                                
        except Exception as e:
            self.logger.error(f"Error extracting tables: {str(e)}")
            raise
    
    def _extract_with_ocr(self) -> Iterator[Dict[str, Any]]:
        """Extract data using OCR"""
        try:
            doc = fitz.open(self.file_path)
            pages_to_process = self._get_pages_to_process(doc)
            
            for page_num in pages_to_process:
                page = doc[page_num]
                
                # Convert page to image
                mat = fitz.Matrix(2, 2)  # Scale factor for better OCR
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                
                # Perform OCR
                image = Image.open(io.BytesIO(img_data))
                ocr_text = pytesseract.image_to_string(image, lang=self.ocr_language)
                
                # Parse OCR text into structured data
                yield from self._parse_ocr_text(ocr_text)
            
            doc.close()
            
        except Exception as e:
            self.logger.error(f"Error extracting with OCR: {str(e)}")
            raise
    
    def _extract_text(self) -> Iterator[Dict[str, Any]]:
        """Extract plain text from PDF"""
        try:
            doc = fitz.open(self.file_path)
            pages_to_process = self._get_pages_to_process(doc)
            
            for page_num in pages_to_process:
                page = doc[page_num]
                text = page.get_text()
                
                # Parse text into structured data
                yield from self._parse_text(text)
            
            doc.close()
            
        except Exception as e:
            self.logger.error(f"Error extracting text: {str(e)}")
            raise
    
    def _get_pages_to_process(self, pages) -> List[int]:
        """Get list of page numbers to process"""
        if self.page_range:
            start, end = self.page_range
            return list(range(start - 1, min(end, len(pages))))
        else:
            return list(range(len(pages)))
    
    def _parse_ocr_text(self, text: str) -> Iterator[Dict[str, Any]]:
        """Parse OCR text into structured data"""
        lines = text.split('\n')
        current_row = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_row:
                    yield current_row
                    current_row = {}
                continue
            
            # Try to identify data patterns
            # Look for date patterns
            date_match = re.search(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', line)
            if date_match:
                current_row['transaction_date'] = date_match.group()
            
            # Look for amount patterns
            amount_match = re.search(r'[\d,]+\.?\d*', line)
            if amount_match:
                amount = amount_match.group().replace(',', '')
                if 'debit' in line.lower() or 'dr' in line.lower():
                    current_row['debit_amount'] = amount
                elif 'credit' in line.lower() or 'cr' in line.lower():
                    current_row['credit_amount'] = amount
                else:
                    # Default to description if no clear indicator
                    current_row['description'] = line
            
            # Look for account patterns
            if re.match(r'^[A-Z0-9]+$', line) and len(line) <= 10:
                current_row['account_code'] = line
            elif 'account' in line.lower():
                current_row['account_name'] = line
            
            # Default to description
            if not any(key in current_row for key in ['transaction_date', 'debit_amount', 'credit_amount', 'account_code', 'account_name']):
                current_row['description'] = line
        
        # Yield the last row if it exists
        if current_row:
            yield current_row
    
    def _parse_text(self, text: str) -> Iterator[Dict[str, Any]]:
        """Parse plain text into structured data"""
        # Similar to OCR parsing but with cleaner text
        yield from self._parse_ocr_text(text)
    
    def detect_table_structure(self) -> Dict[str, Any]:
        """Detect table structure in the PDF"""
        try:
            with pdfplumber.open(self.file_path) as pdf:
                page = pdf.pages[0]  # Analyze first page
                
                # Extract tables with different settings
                table_settings = [
                    {},  # Default settings
                    {"vertical_strategy": "lines", "horizontal_strategy": "lines"},
                    {"vertical_strategy": "text", "horizontal_strategy": "text"},
                    {"vertical_strategy": "explicit", "horizontal_strategy": "explicit"}
                ]
                
                best_tables = []
                for settings in table_settings:
                    tables = page.extract_tables(settings)
                    if tables:
                        best_tables.append({
                            'settings': settings,
                            'table_count': len(tables),
                            'sample_table': tables[0][:3] if tables[0] else []  # First 3 rows
                        })
                
                return {
                    'detected_tables': best_tables,
                    'recommended_settings': best_tables[0]['settings'] if best_tables else {}
                }
                
        except Exception as e:
            self.logger.error(f"Error detecting table structure: {str(e)}")
            return {'error': str(e)}
    
    def get_extraction_preview(self, method: str = None) -> Dict[str, Any]:
        """Get preview of extracted data using specified method"""
        if method:
            original_method = self.extraction_method
            self.extraction_method = method
        
        try:
            sample_data = []
            count = 0
            
            for row in self.parse_file():
                if count >= 5:  # Get first 5 rows
                    break
                sample_data.append(row)
                count += 1
            
            return {
                'method': self.extraction_method,
                'sample_data': sample_data,
                'row_count': count
            }
            
        except Exception as e:
            return {
                'method': self.extraction_method,
                'error': str(e)
            }
        finally:
            if method:
                self.extraction_method = original_method
    
    def validate_pdf_structure(self) -> Dict[str, Any]:
        """Validate PDF structure for data extraction"""
        errors = []
        warnings = []
        
        try:
            file_info = self.get_file_info()
            
            if 'error' in file_info:
                errors.append(f"PDF file error: {file_info['error']}")
                return {'valid': False, 'errors': errors, 'warnings': warnings}
            
            page_count = file_info.get('page_count', 0)
            if page_count == 0:
                errors.append("PDF file is empty")
                return {'valid': False, 'errors': errors, 'warnings': warnings}
            
            # Check if pages have text
            pages_with_text = sum(1 for page in file_info.get('page_info', []) if page.get('has_text', False))
            if pages_with_text == 0:
                warnings.append("No text found in PDF, OCR may be required")
            
            # Check if pages have images
            pages_with_images = sum(1 for page in file_info.get('page_info', []) if page.get('has_images', False))
            if pages_with_images > 0:
                warnings.append("PDF contains images, OCR may be required for text extraction")
            
            # Test table extraction
            try:
                table_structure = self.detect_table_structure()
                if not table_structure.get('detected_tables'):
                    warnings.append("No tables detected, text extraction may be required")
            except Exception as e:
                warnings.append(f"Table detection failed: {str(e)}")
            
            return {
                'valid': len(errors) == 0,
                'errors': errors,
                'warnings': warnings,
                'page_count': page_count,
                'pages_with_text': pages_with_text,
                'pages_with_images': pages_with_images
            }
            
        except Exception as e:
            return {
                'valid': False,
                'errors': [f"Error validating PDF structure: {str(e)}"],
                'warnings': []
            }
