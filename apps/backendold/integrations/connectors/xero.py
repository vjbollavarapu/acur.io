"""
Xero API connector
"""
import requests
from typing import Dict, List, Any, Optional
from datetime import datetime, date
from .base import BaseConnector, StandardTransactionSchema


class XeroConnector(BaseConnector):
    """Xero API connector"""
    
    BASE_URL = "https://api.xero.com"
    API_VERSION = "api.xro/2.0"
    
    def __init__(self, connector, credentials):
        super().__init__(connector, credentials)
        self.access_token = credentials.get('access_token')
        self.refresh_token = credentials.get('refresh_token')
        self.tenant_id = credentials.get('tenant_id')
        self.client_id = credentials.get('client_id')
        self.client_secret = credentials.get('client_secret')
    
    def authenticate(self) -> bool:
        """Authenticate with Xero using OAuth2"""
        try:
            # Check if access token is valid
            if self.access_token:
                test_result = self.test_connection()
                if test_result.get('success'):
                    return True
            
            # Try to refresh token
            if self.refresh_token:
                return self._refresh_access_token()
            
            return False
        except Exception as e:
            self.logger.error(f"Xero authentication failed: {str(e)}")
            return False
    
    def _refresh_access_token(self) -> bool:
        """Refresh the access token using refresh token"""
        try:
            url = "https://identity.xero.com/connect/token"
            data = {
                'grant_type': 'refresh_token',
                'refresh_token': self.refresh_token
            }
            auth = (self.client_id, self.client_secret)
            
            response = requests.post(url, data=data, auth=auth)
            response.raise_for_status()
            
            token_data = response.json()
            self.access_token = token_data['access_token']
            
            # Update credentials in database
            self.credentials['access_token'] = self.access_token
            if 'refresh_token' in token_data:
                self.credentials['refresh_token'] = token_data['refresh_token']
            
            return True
        except Exception as e:
            self.logger.error(f"Token refresh failed: {str(e)}")
            return False
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers for API requests"""
        return {
            'Authorization': f'Bearer {self.access_token}',
            'Accept': 'application/json',
            'Content-Type': 'application/json',
            'Xero-tenant-id': self.tenant_id
        }
    
    def test_connection(self) -> Dict[str, Any]:
        """Test the connection to Xero"""
        try:
            url = f"{self.BASE_URL}/{self.API_VERSION}/Organisation"
            headers = self._get_headers()
            
            start_time = datetime.now()
            response = requests.get(url, headers=headers)
            end_time = datetime.now()
            
            response_time = (end_time - start_time).total_seconds()
            
            if response.status_code == 200:
                return {
                    'success': True,
                    'response_time': response_time,
                    'organisation_info': response.json()
                }
            else:
                return {
                    'success': False,
                    'error': f"HTTP {response.status_code}: {response.text}",
                    'response_time': response_time
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'response_time': 0
            }
    
    def fetch_transactions(self, start_date: date, end_date: date, **kwargs) -> List[Dict[str, Any]]:
        """Fetch transactions from Xero"""
        try:
            # Format dates for Xero API
            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')
            
            # Fetch Manual Journals
            manual_journals = self._fetch_manual_journals(start_date_str, end_date_str)
            
            # Fetch Bank Transactions
            bank_transactions = self._fetch_bank_transactions(start_date_str, end_date_str)
            
            # Fetch Invoices
            invoices = self._fetch_invoices(start_date_str, end_date_str)
            
            # Combine and normalize all transactions
            all_transactions = manual_journals + bank_transactions + invoices
            normalized_transactions = []
            
            for transaction in all_transactions:
                normalized = self.normalize_transaction(transaction)
                if normalized:
                    normalized_transactions.append(normalized)
            
            return normalized_transactions
        except Exception as e:
            self.logger.error(f"Failed to fetch transactions: {str(e)}")
            return []
    
    def _fetch_manual_journals(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """Fetch manual journals from Xero"""
        url = f"{self.BASE_URL}/{self.API_VERSION}/ManualJournals"
        headers = self._get_headers()
        params = {
            'where': f"Date >= DateTime({start_date}) AND Date <= DateTime({end_date})"
        }
        
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        
        data = response.json()
        return data.get('ManualJournals', [])
    
    def _fetch_bank_transactions(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """Fetch bank transactions from Xero"""
        url = f"{self.BASE_URL}/{self.API_VERSION}/BankTransactions"
        headers = self._get_headers()
        params = {
            'where': f"Date >= DateTime({start_date}) AND Date <= DateTime({end_date})"
        }
        
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        
        data = response.json()
        return data.get('BankTransactions', [])
    
    def _fetch_invoices(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """Fetch invoices from Xero"""
        url = f"{self.BASE_URL}/{self.API_VERSION}/Invoices"
        headers = self._get_headers()
        params = {
            'where': f"Date >= DateTime({start_date}) AND Date <= DateTime({end_date})"
        }
        
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        
        data = response.json()
        return data.get('Invoices', [])
    
    def fetch_accounts(self) -> List[Dict[str, Any]]:
        """Fetch chart of accounts from Xero"""
        try:
            url = f"{self.BASE_URL}/{self.API_VERSION}/Accounts"
            headers = self._get_headers()
            
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            return data.get('Accounts', [])
        except Exception as e:
            self.logger.error(f"Failed to fetch accounts: {str(e)}")
            return []
    
    def normalize_transaction(self, raw_transaction: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Normalize Xero transaction to standard schema"""
        try:
            # Determine transaction type based on available fields
            if 'JournalLines' in raw_transaction:
                return self._normalize_manual_journal(raw_transaction)
            elif 'LineItems' in raw_transaction:
                return self._normalize_bank_transaction(raw_transaction)
            elif 'Type' in raw_transaction and raw_transaction['Type'] in ['ACCREC', 'ACCPAY']:
                return self._normalize_invoice(raw_transaction)
            else:
                return None
        except Exception as e:
            self.logger.error(f"Failed to normalize transaction: {str(e)}")
            return None
    
    def _normalize_manual_journal(self, journal: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize manual journal to standard schema"""
        journal_lines = journal.get('JournalLines', [])
        normalized_transactions = []
        
        for line in journal_lines:
            account = line.get('AccountCode', {})
            
            transaction = {
                'transaction_date': StandardTransactionSchema.normalize_date(
                    journal.get('Date')
                ),
                'account_code': account.get('Code', ''),
                'account_name': account.get('Name', ''),
                'description': line.get('Description', ''),
                'reference': journal.get('Narration', ''),
                'debit_amount': StandardTransactionSchema.normalize_amount(
                    line.get('GrossAmount') if line.get('LineType') == 'Debit' else 0
                ),
                'credit_amount': StandardTransactionSchema.normalize_amount(
                    line.get('GrossAmount') if line.get('LineType') == 'Credit' else 0
                ),
                'source_system': 'Xero',
                'source_id': journal.get('ManualJournalID', ''),
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            }
            
            normalized_transactions.append(transaction)
        
        return normalized_transactions[0] if normalized_transactions else None
    
    def _normalize_bank_transaction(self, bank_transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize bank transaction to standard schema"""
        line_items = bank_transaction.get('LineItems', [])
        total_amount = StandardTransactionSchema.normalize_amount(bank_transaction.get('Total', 0))
        
        # Determine if it's a debit or credit based on type
        transaction_type = bank_transaction.get('Type', '')
        is_debit = transaction_type in ['RECEIVE', 'RECEIVEOVERPAYMENT']
        
        transaction = {
            'transaction_date': StandardTransactionSchema.normalize_date(
                bank_transaction.get('Date')
            ),
            'account_code': 'BANK',
            'account_name': 'Bank Account',
            'description': bank_transaction.get('Reference', ''),
            'reference': bank_transaction.get('BankTransactionID', ''),
            'debit_amount': total_amount if is_debit else 0,
            'credit_amount': total_amount if not is_debit else 0,
            'source_system': 'Xero',
            'source_id': bank_transaction.get('BankTransactionID', ''),
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        
        return transaction
    
    def _normalize_invoice(self, invoice: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize invoice to standard schema"""
        total_amount = StandardTransactionSchema.normalize_amount(invoice.get('Total', 0))
        invoice_type = invoice.get('Type', '')
        
        # Determine if it's a debit or credit
        is_debit = invoice_type == 'ACCPAY'  # Accounts Payable (Bill)
        
        transaction = {
            'transaction_date': StandardTransactionSchema.normalize_date(
                invoice.get('Date')
            ),
            'account_code': 'AR' if invoice_type == 'ACCREC' else 'AP',
            'account_name': 'Accounts Receivable' if invoice_type == 'ACCREC' else 'Accounts Payable',
            'description': f"Invoice {invoice.get('InvoiceNumber', '')}",
            'reference': invoice.get('InvoiceNumber', ''),
            'debit_amount': total_amount if is_debit else 0,
            'credit_amount': total_amount if not is_debit else 0,
            'source_system': 'Xero',
            'source_id': invoice.get('InvoiceID', ''),
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        
        return transaction
