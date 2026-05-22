"""
QuickBooks Online API connector
"""
import requests
from typing import Dict, List, Any, Optional
from datetime import datetime, date
from .base import BaseConnector, StandardTransactionSchema


class QuickBooksConnector(BaseConnector):
    """QuickBooks Online API connector"""
    
    BASE_URL = "https://sandbox-quickbooks.api.intuit.com"  # Use production URL for live
    API_VERSION = "v3"
    
    def __init__(self, connector, credentials):
        super().__init__(connector, credentials)
        self.access_token = credentials.get('access_token')
        self.refresh_token = credentials.get('refresh_token')
        self.realm_id = credentials.get('realm_id')
        self.client_id = credentials.get('client_id')
        self.client_secret = credentials.get('client_secret')
    
    def authenticate(self) -> bool:
        """Authenticate with QuickBooks using OAuth2"""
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
            self.logger.error(f"QuickBooks authentication failed: {str(e)}")
            return False
    
    def _refresh_access_token(self) -> bool:
        """Refresh the access token using refresh token"""
        try:
            url = "https://oauth.platform.intuit.com/oauth2/v1/tokens/bearer"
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
            'Content-Type': 'application/json'
        }
    
    def test_connection(self) -> Dict[str, Any]:
        """Test the connection to QuickBooks"""
        try:
            url = f"{self.BASE_URL}/{self.API_VERSION}/company/{self.realm_id}/companyinfo/{self.realm_id}"
            headers = self._get_headers()
            
            start_time = datetime.now()
            response = requests.get(url, headers=headers)
            end_time = datetime.now()
            
            response_time = (end_time - start_time).total_seconds()
            
            if response.status_code == 200:
                return {
                    'success': True,
                    'response_time': response_time,
                    'company_info': response.json()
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
        """Fetch transactions from QuickBooks"""
        try:
            # Format dates for QuickBooks API
            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')
            
            # Fetch Journal Entries
            journal_entries = self._fetch_journal_entries(start_date_str, end_date_str)
            
            # Fetch Bills
            bills = self._fetch_bills(start_date_str, end_date_str)
            
            # Fetch Invoices
            invoices = self._fetch_invoices(start_date_str, end_date_str)
            
            # Combine and normalize all transactions
            all_transactions = journal_entries + bills + invoices
            normalized_transactions = []
            
            for transaction in all_transactions:
                normalized = self.normalize_transaction(transaction)
                if normalized:
                    normalized_transactions.append(normalized)
            
            return normalized_transactions
        except Exception as e:
            self.logger.error(f"Failed to fetch transactions: {str(e)}")
            return []
    
    def _fetch_journal_entries(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """Fetch journal entries from QuickBooks"""
        url = f"{self.BASE_URL}/{self.API_VERSION}/company/{self.realm_id}/journalentries"
        headers = self._get_headers()
        params = {
            'start_date': start_date,
            'end_date': end_date
        }
        
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        
        data = response.json()
        return data.get('QueryResponse', {}).get('JournalEntry', [])
    
    def _fetch_bills(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """Fetch bills from QuickBooks"""
        url = f"{self.BASE_URL}/{self.API_VERSION}/company/{self.realm_id}/bills"
        headers = self._get_headers()
        params = {
            'start_date': start_date,
            'end_date': end_date
        }
        
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        
        data = response.json()
        return data.get('QueryResponse', {}).get('Bill', [])
    
    def _fetch_invoices(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """Fetch invoices from QuickBooks"""
        url = f"{self.BASE_URL}/{self.API_VERSION}/company/{self.realm_id}/invoices"
        headers = self._get_headers()
        params = {
            'start_date': start_date,
            'end_date': end_date
        }
        
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        
        data = response.json()
        return data.get('QueryResponse', {}).get('Invoice', [])
    
    def fetch_accounts(self) -> List[Dict[str, Any]]:
        """Fetch chart of accounts from QuickBooks"""
        try:
            url = f"{self.BASE_URL}/{self.API_VERSION}/company/{self.realm_id}/accounts"
            headers = self._get_headers()
            
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            return data.get('QueryResponse', {}).get('Account', [])
        except Exception as e:
            self.logger.error(f"Failed to fetch accounts: {str(e)}")
            return []
    
    def normalize_transaction(self, raw_transaction: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Normalize QuickBooks transaction to standard schema"""
        try:
            transaction_type = raw_transaction.get('@type', '')
            
            if transaction_type == 'JournalEntry':
                return self._normalize_journal_entry(raw_transaction)
            elif transaction_type == 'Bill':
                return self._normalize_bill(raw_transaction)
            elif transaction_type == 'Invoice':
                return self._normalize_invoice(raw_transaction)
            else:
                return None
        except Exception as e:
            self.logger.error(f"Failed to normalize transaction: {str(e)}")
            return None
    
    def _normalize_journal_entry(self, journal_entry: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize journal entry to standard schema"""
        line_items = journal_entry.get('Line', [])
        normalized_transactions = []
        
        for line in line_items:
            if line.get('DetailType') == 'JournalEntryLineDetail':
                detail = line.get('JournalEntryLineDetail', {})
                account = detail.get('AccountRef', {})
                
                transaction = {
                    'transaction_date': StandardTransactionSchema.normalize_date(
                        journal_entry.get('TxnDate')
                    ),
                    'account_code': account.get('value', ''),
                    'account_name': account.get('name', ''),
                    'description': line.get('Description', ''),
                    'reference': journal_entry.get('DocNumber', ''),
                    'debit_amount': StandardTransactionSchema.normalize_amount(
                        line.get('Amount') if line.get('PostingType') == 'Debit' else 0
                    ),
                    'credit_amount': StandardTransactionSchema.normalize_amount(
                        line.get('Amount') if line.get('PostingType') == 'Credit' else 0
                    ),
                    'source_system': 'QuickBooks',
                    'source_id': journal_entry.get('Id', ''),
                    'created_at': datetime.now(),
                    'updated_at': datetime.now()
                }
                
                normalized_transactions.append(transaction)
        
        return normalized_transactions[0] if normalized_transactions else None
    
    def _normalize_bill(self, bill: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize bill to standard schema"""
        line_items = bill.get('Line', [])
        total_amount = StandardTransactionSchema.normalize_amount(bill.get('TotalAmt', 0))
        
        # Create a single transaction for the bill
        transaction = {
            'transaction_date': StandardTransactionSchema.normalize_date(
                bill.get('TxnDate')
            ),
            'account_code': 'AP',  # Accounts Payable
            'account_name': 'Accounts Payable',
            'description': f"Bill from {bill.get('VendorRef', {}).get('name', 'Unknown Vendor')}",
            'reference': bill.get('DocNumber', ''),
            'debit_amount': total_amount,
            'credit_amount': 0,
            'source_system': 'QuickBooks',
            'source_id': bill.get('Id', ''),
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        
        return transaction
    
    def _normalize_invoice(self, invoice: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize invoice to standard schema"""
        total_amount = StandardTransactionSchema.normalize_amount(invoice.get('TotalAmt', 0))
        
        # Create a single transaction for the invoice
        transaction = {
            'transaction_date': StandardTransactionSchema.normalize_date(
                invoice.get('TxnDate')
            ),
            'account_code': 'AR',  # Accounts Receivable
            'account_name': 'Accounts Receivable',
            'description': f"Invoice to {invoice.get('CustomerRef', {}).get('name', 'Unknown Customer')}",
            'reference': invoice.get('DocNumber', ''),
            'debit_amount': 0,
            'credit_amount': total_amount,
            'source_system': 'QuickBooks',
            'source_id': invoice.get('Id', ''),
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        
        return transaction
