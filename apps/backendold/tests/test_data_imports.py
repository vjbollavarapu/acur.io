import pytest
import pandas as pd
from io import BytesIO, StringIO
from unittest.mock import Mock, patch, mock_open
from decimal import Decimal
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile

from integrations.models import DataImport, ImportSession
from integrations.services.csv_importer import CSVImporter
from integrations.services.excel_importer import ExcelImporter
from integrations.services.json_importer import JSONImporter
from integrations.services.pdf_importer import PDFImporter


@pytest.mark.data_import
@pytest.mark.unit
class TestCSVImporter:
    """Test CSV import functionality."""
    
    def test_csv_import_success(self, tenant, sample_csv_data):
        """Test successful CSV import."""
        importer = CSVImporter(tenant)
        
        # Create a CSV file
        csv_file = SimpleUploadedFile(
            "test.csv",
            sample_csv_data.encode('utf-8'),
            content_type="text/csv"
        )
        
        result = importer.import_data(csv_file)
        
        assert result['success'] is True
        assert result['records_imported'] == 3
        assert result['errors'] == []
        
        # Check that data was imported
        import_session = ImportSession.objects.filter(tenant=tenant).first()
        assert import_session is not None
        assert import_session.status == 'completed'
    
    def test_csv_import_with_errors(self, tenant):
        """Test CSV import with validation errors."""
        importer = CSVImporter(tenant)
        
        # Create CSV with invalid data
        invalid_csv = """Date,Description,Amount,Account,Category
invalid-date,Test Transaction,invalid-amount,Checking,Income
2024-01-01,Test Transaction 2,50.00,Checking,Expense"""
        
        csv_file = SimpleUploadedFile(
            "test_invalid.csv",
            invalid_csv.encode('utf-8'),
            content_type="text/csv"
        )
        
        result = importer.import_data(csv_file)
        
        assert result['success'] is False
        assert result['records_imported'] == 1  # Only one valid record
        assert len(result['errors']) > 0
        
        # Check that import session was created with error status
        import_session = ImportSession.objects.filter(tenant=tenant).first()
        assert import_session.status == 'failed'
    
    def test_csv_import_empty_file(self, tenant):
        """Test CSV import with empty file."""
        importer = CSVImporter(tenant)
        
        csv_file = SimpleUploadedFile(
            "empty.csv",
            b"",
            content_type="text/csv"
        )
        
        result = importer.import_data(csv_file)
        
        assert result['success'] is False
        assert result['records_imported'] == 0
        assert 'Empty file' in str(result['errors'])
    
    def test_csv_import_missing_headers(self, tenant):
        """Test CSV import with missing required headers."""
        importer = CSVImporter(tenant)
        
        # CSV missing required headers
        invalid_csv = """Date,Description
2024-01-01,Test Transaction"""
        
        csv_file = SimpleUploadedFile(
            "test_missing_headers.csv",
            invalid_csv.encode('utf-8'),
            content_type="text/csv"
        )
        
        result = importer.import_data(csv_file)
        
        assert result['success'] is False
        assert 'Missing required headers' in str(result['errors'])
    
    def test_csv_data_validation(self, tenant):
        """Test CSV data validation."""
        importer = CSVImporter(tenant)
        
        # Test various data validation scenarios
        test_cases = [
            {
                'data': 'Date,Description,Amount,Account,Category\n2024-01-01,Test,100.50,Checking,Income',
                'expected_valid': True
            },
            {
                'data': 'Date,Description,Amount,Account,Category\ninvalid-date,Test,100,Checking,Income',
                'expected_valid': False
            },
            {
                'data': 'Date,Description,Amount,Account,Category\n2024-01-01,Test,invalid-amount,Checking,Income',
                'expected_valid': False
            },
            {
                'data': 'Date,Description,Amount,Account,Category\n2024-01-01,,100,Checking,Income',
                'expected_valid': False  # Empty description
            }
        ]
        
        for case in test_cases:
            csv_file = SimpleUploadedFile(
                "test.csv",
                case['data'].encode('utf-8'),
                content_type="text/csv"
            )
            
            result = importer.import_data(csv_file)
            assert result['success'] == case['expected_valid']


@pytest.mark.data_import
@pytest.mark.unit
class TestExcelImporter:
    """Test Excel import functionality."""
    
    def test_excel_import_success(self, tenant, sample_excel_data):
        """Test successful Excel import."""
        importer = ExcelImporter(tenant)
        
        excel_file = SimpleUploadedFile(
            "test.xlsx",
            sample_excel_data,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        
        result = importer.import_data(excel_file)
        
        assert result['success'] is True
        assert result['records_imported'] == 3
        assert result['errors'] == []
    
    def test_excel_import_multiple_sheets(self, tenant):
        """Test Excel import with multiple sheets."""
        importer = ExcelImporter(tenant)
        
        # Create Excel with multiple sheets
        with BytesIO() as buffer:
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                # Sheet 1
                pd.DataFrame({
                    'Date': ['2024-01-01', '2024-01-02'],
                    'Description': ['Transaction 1', 'Transaction 2'],
                    'Amount': [100, -50],
                    'Account': ['Checking', 'Checking'],
                    'Category': ['Income', 'Expense']
                }).to_excel(writer, sheet_name='Sheet1', index=False)
                
                # Sheet 2
                pd.DataFrame({
                    'Date': ['2024-01-03'],
                    'Description': ['Transaction 3'],
                    'Amount': [25.50],
                    'Account': ['Savings'],
                    'Category': ['Income']
                }).to_excel(writer, sheet_name='Sheet2', index=False)
            
            excel_file = SimpleUploadedFile(
                "test_multi.xlsx",
                buffer.getvalue(),
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        
        result = importer.import_data(excel_file, sheet_name='Sheet2')
        
        assert result['success'] is True
        assert result['records_imported'] == 1  # Only Sheet2 data
    
    def test_excel_import_invalid_file(self, tenant):
        """Test Excel import with invalid file."""
        importer = ExcelImporter(tenant)
        
        # Create invalid Excel file
        invalid_file = SimpleUploadedFile(
            "test_invalid.xlsx",
            b"invalid excel content",
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        
        result = importer.import_data(invalid_file)
        
        assert result['success'] is False
        assert 'Invalid Excel file' in str(result['errors'])


@pytest.mark.data_import
@pytest.mark.unit
class TestJSONImporter:
    """Test JSON import functionality."""
    
    def test_json_import_success(self, tenant):
        """Test successful JSON import."""
        importer = JSONImporter(tenant)
        
        json_data = """[
            {
                "date": "2024-01-01",
                "description": "Test Transaction 1",
                "amount": 100.00,
                "account": "Checking",
                "category": "Income"
            },
            {
                "date": "2024-01-02",
                "description": "Test Transaction 2",
                "amount": -50.00,
                "account": "Checking",
                "category": "Expense"
            }
        ]"""
        
        json_file = SimpleUploadedFile(
            "test.json",
            json_data.encode('utf-8'),
            content_type="application/json"
        )
        
        result = importer.import_data(json_file)
        
        assert result['success'] is True
        assert result['records_imported'] == 2
        assert result['errors'] == []
    
    def test_json_import_invalid_format(self, tenant):
        """Test JSON import with invalid format."""
        importer = JSONImporter(tenant)
        
        invalid_json = '{"invalid": "json format"}'
        
        json_file = SimpleUploadedFile(
            "test_invalid.json",
            invalid_json.encode('utf-8'),
            content_type="application/json"
        )
        
        result = importer.import_data(json_file)
        
        assert result['success'] is False
        assert 'Invalid JSON format' in str(result['errors'])


@pytest.mark.data_import
@pytest.mark.unit
class TestPDFImporter:
    """Test PDF import functionality."""
    
    @patch('integrations.services.pdf_importer.pdfplumber')
    @patch('integrations.services.pdf_importer.pytesseract')
    def test_pdf_import_with_tables(self, mock_tesseract, mock_pdfplumber, tenant):
        """Test PDF import with structured tables."""
        importer = PDFImporter(tenant)
        
        # Mock PDF with table
        mock_pdf = Mock()
        mock_page = Mock()
        mock_table = Mock()
        mock_table.extract_table.return_value = [
            ['Date', 'Description', 'Amount', 'Account'],
            ['2024-01-01', 'Test Transaction', '100.00', 'Checking'],
            ['2024-01-02', 'Test Expense', '-50.00', 'Checking']
        ]
        mock_page.extract_table.return_value = [mock_table]
        mock_pdf.pages = [mock_page]
        mock_pdfplumber.open.return_value = mock_pdf
        
        # Create PDF file
        pdf_file = SimpleUploadedFile(
            "test.pdf",
            b"mock pdf content",
            content_type="application/pdf"
        )
        
        result = importer.import_data(pdf_file)
        
        assert result['success'] is True
        assert result['records_imported'] == 2
        assert result['errors'] == []
    
    @patch('integrations.services.pdf_importer.pdfplumber')
    @patch('integrations.services.pdf_importer.pytesseract')
    def test_pdf_import_with_ocr(self, mock_tesseract, mock_pdfplumber, tenant):
        """Test PDF import using OCR for scanned documents."""
        importer = PDFImporter(tenant)
        
        # Mock PDF without tables
        mock_pdf = Mock()
        mock_page = Mock()
        mock_page.extract_table.return_value = []  # No tables found
        mock_page.extract_text.return_value = """
        Date: 2024-01-01
        Description: Test Transaction
        Amount: 100.00
        Account: Checking
        """
        mock_pdf.pages = [mock_page]
        mock_pdfplumber.open.return_value = mock_pdf
        
        # Mock OCR
        mock_tesseract.image_to_string.return_value = """
        Date: 2024-01-01
        Description: Test Transaction
        Amount: 100.00
        Account: Checking
        """
        
        pdf_file = SimpleUploadedFile(
            "test_scan.pdf",
            b"mock scanned pdf content",
            content_type="application/pdf"
        )
        
        result = importer.import_data(pdf_file, use_ocr=True)
        
        assert result['success'] is True
        assert result['records_imported'] == 1
        assert result['errors'] == []
    
    def test_pdf_import_invalid_file(self, tenant):
        """Test PDF import with invalid file."""
        importer = PDFImporter(tenant)
        
        invalid_file = SimpleUploadedFile(
            "test_invalid.pdf",
            b"invalid pdf content",
            content_type="application/pdf"
        )
        
        result = importer.import_data(invalid_file)
        
        assert result['success'] is False
        assert 'Invalid PDF file' in str(result['errors'])


@pytest.mark.data_import
@pytest.mark.unit
class TestDataImportModels:
    """Test data import models."""
    
    def test_data_import_creation(self, tenant, user):
        """Test DataImport model creation."""
        import_session = ImportSession.objects.create(
            tenant=tenant,
            created_by=user,
            import_type='csv',
            status='processing'
        )
        
        data_import = DataImport.objects.create(
            import_session=import_session,
            raw_data={'date': '2024-01-01', 'amount': 100.00},
            normalized_data={'date': '2024-01-01', 'amount': Decimal('100.00')},
            validation_status='valid'
        )
        
        assert data_import.import_session == import_session
        assert data_import.validation_status == 'valid'
        assert data_import.raw_data['amount'] == 100.00
        assert data_import.normalized_data['amount'] == Decimal('100.00')
    
    def test_import_session_status_transitions(self, tenant, user):
        """Test ImportSession status transitions."""
        import_session = ImportSession.objects.create(
            tenant=tenant,
            created_by=user,
            import_type='csv',
            status='processing'
        )
        
        # Test status transitions
        assert import_session.status == 'processing'
        
        import_session.status = 'completed'
        import_session.save()
        assert import_session.status == 'completed'
        
        import_session.status = 'failed'
        import_session.save()
        assert import_session.status == 'failed'
    
    def test_import_session_metadata(self, tenant, user):
        """Test ImportSession metadata handling."""
        metadata = {
            'file_name': 'test.csv',
            'file_size': 1024,
            'total_records': 100,
            'valid_records': 95,
            'invalid_records': 5
        }
        
        import_session = ImportSession.objects.create(
            tenant=tenant,
            created_by=user,
            import_type='csv',
            status='completed',
            metadata=metadata
        )
        
        assert import_session.metadata['file_name'] == 'test.csv'
        assert import_session.metadata['total_records'] == 100
        assert import_session.metadata['valid_records'] == 95


@pytest.mark.data_import
@pytest.mark.integration
class TestDataImportIntegration:
    """Integration tests for data import functionality."""
    
    def test_full_csv_import_workflow(self, tenant, user, authenticated_client):
        """Test complete CSV import workflow via API."""
        csv_data = """Date,Description,Amount,Account,Category
2024-01-01,Test Transaction 1,100.00,Checking,Income
2024-01-02,Test Transaction 2,-50.00,Checking,Expense"""
        
        csv_file = SimpleUploadedFile(
            "test.csv",
            csv_data.encode('utf-8'),
            content_type="text/csv"
        )
        
        # Test import via API
        response = authenticated_client.post(
            '/api/tenant/integrations/import/csv/',
            {'file': csv_file},
            format='multipart'
        )
        
        assert response.status_code == 201
        assert response.data['success'] is True
        assert response.data['records_imported'] == 2
        
        # Verify import session was created
        import_session = ImportSession.objects.filter(tenant=tenant).first()
        assert import_session is not None
        assert import_session.status == 'completed'
        
        # Verify data imports were created
        data_imports = DataImport.objects.filter(import_session=import_session)
        assert data_imports.count() == 2
    
    def test_import_with_validation_errors(self, tenant, user, authenticated_client):
        """Test import with validation errors."""
        csv_data = """Date,Description,Amount,Account,Category
invalid-date,Test Transaction,invalid-amount,Checking,Income
2024-01-01,Test Transaction 2,50.00,Checking,Expense"""
        
        csv_file = SimpleUploadedFile(
            "test_invalid.csv",
            csv_data.encode('utf-8'),
            content_type="text/csv"
        )
        
        response = authenticated_client.post(
            '/api/tenant/integrations/import/csv/',
            {'file': csv_file},
            format='multipart'
        )
        
        assert response.status_code == 400
        assert response.data['success'] is False
        assert len(response.data['errors']) > 0
    
    def test_import_session_listing(self, tenant, user, authenticated_client):
        """Test import session listing."""
        # Create test import sessions
        ImportSession.objects.create(
            tenant=tenant,
            created_by=user,
            import_type='csv',
            status='completed'
        )
        
        ImportSession.objects.create(
            tenant=tenant,
            created_by=user,
            import_type='excel',
            status='failed'
        )
        
        response = authenticated_client.get('/api/tenant/integrations/imports/')
        
        assert response.status_code == 200
        assert len(response.data) == 2
        
        # Test filtering by status
        response = authenticated_client.get('/api/tenant/integrations/imports/?status=completed')
        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]['status'] == 'completed'
