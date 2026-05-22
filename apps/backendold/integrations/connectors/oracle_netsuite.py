"""
Oracle NetSuite API Connector

This module implements the Oracle NetSuite API connector for fetching financial data
from NetSuite ERP systems.
"""

import requests
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from .base import BaseConnector


class OracleNetSuiteConnector(BaseConnector):
    """Oracle NetSuite API connector implementation"""
    
    def __init__(self, connector_instance):
        super().__init__(connector_instance)
        self.base_url = None  # Will be set from configuration
        self.account_id = None  # NetSuite account ID
        
    def authenticate(self, credentials: Dict[str, Any]) -> bool:
        """
        Authenticate with Oracle NetSuite API using Token-Based Authentication (TBA)
        
        Args:
            credentials: Dictionary containing authentication details
            
        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            self.base_url = credentials.get('base_url')
            self.account_id = credentials.get('account_id')
            
            if not self.base_url or not self.account_id:
                self.log_error("NetSuite base URL and account ID are required")
                return False
            
            # Test authentication with a simple API call
            headers = self._get_headers()
            
            response = requests.get(
                f"{self.base_url}/services/rest/record/v1/metadata-catalog",
                headers=headers,
                timeout=30
            )
            
            return response.status_code == 200
            
        except Exception as e:
            self.log_error(f"NetSuite authentication failed: {str(e)}")
            return False
    
    def fetch_transactions(self, start_date: datetime, end_date: datetime, 
                          limit: int = 1000) -> List[Dict[str, Any]]:
        """
        Fetch transactions from NetSuite API
        
        Args:
            start_date: Start date for transaction fetch
            end_date: End date for transaction fetch
            limit: Maximum number of transactions to fetch
            
        Returns:
            List of transaction dictionaries
        """
        try:
            headers = self._get_headers()
            
            # NetSuite RESTlet endpoint for transactions
            url = f"{self.base_url}/services/rest/record/v1/transaction"
            
            # Build query parameters
            query_params = {
                'limit': limit,
                'q': f'trandate ON_OR_AFTER "{start_date.strftime("%m/%d/%Y")}" AND trandate ON_OR_BEFORE "{end_date.strftime("%m/%d/%Y")}"'
            }
            
            response = requests.get(url, headers=headers, params=query_params, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                transactions = []
                
                for item in data.get('items', []):
                    transaction = self._normalize_transaction(item)
                    transactions.append(transaction)
                
                return transactions
            else:
                self.log_error(f"Failed to fetch NetSuite transactions: {response.status_code}")
                return []
                
        except Exception as e:
            self.log_error(f"Error fetching NetSuite transactions: {str(e)}")
            return []
    
    def refresh_token(self, refresh_token: str) -> Optional[Dict[str, Any]]:
        """
        NetSuite doesn't use traditional OAuth2 refresh tokens.
        Token-Based Authentication tokens are long-lived.
        
        Args:
            refresh_token: Not used for NetSuite TBA
            
        Returns:
            None (NetSuite TBA doesn't support token refresh)
        """
        # NetSuite TBA tokens are long-lived and don't need refresh
        return None
    
    def get_accounts(self) -> List[Dict[str, Any]]:
        """
        Fetch chart of accounts from NetSuite
        
        Returns:
            List of account dictionaries
        """
        try:
            headers = self._get_headers()
            
            # NetSuite RESTlet endpoint for accounts
            url = f"{self.base_url}/services/rest/record/v1/account"
            
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                accounts = []
                
                for item in data.get('items', []):
                    account = {
                        'id': item.get('id'),
                        'code': item.get('acctnumber'),
                        'name': item.get('acctname'),
                        'type': item.get('accttype', {}).get('name'),
                        'description': item.get('description'),
                        'is_active': item.get('isinactive') != 'T'
                    }
                    accounts.append(account)
                
                return accounts
            else:
                self.log_error(f"Failed to fetch NetSuite accounts: {response.status_code}")
                return []
                
        except Exception as e:
            self.log_error(f"Error fetching NetSuite accounts: {str(e)}")
            return []
    
    def get_customers(self) -> List[Dict[str, Any]]:
        """
        Fetch customers from NetSuite
        
        Returns:
            List of customer dictionaries
        """
        try:
            headers = self._get_headers()
            
            # NetSuite RESTlet endpoint for customers
            url = f"{self.base_url}/services/rest/record/v1/customer"
            
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                customers = []
                
                for item in data.get('items', []):
                    customer = {
                        'id': item.get('id'),
                        'name': item.get('companyname') or item.get('entityid'),
                        'email': item.get('email'),
                        'phone': item.get('phone'),
                        'address': {
                            'street': item.get('billaddress1'),
                            'city': item.get('billcity'),
                            'state': item.get('billstate'),
                            'postal_code': item.get('billzip'),
                            'country': item.get('billcountry')
                        },
                        'is_active': item.get('isinactive') != 'T'
                    }
                    customers.append(customer)
                
                return customers
            else:
                self.log_error(f"Failed to fetch NetSuite customers: {response.status_code}")
                return []
                
        except Exception as e:
            self.log_error(f"Error fetching NetSuite customers: {str(e)}")
            return []
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers for NetSuite API requests"""
        credentials = self.connector.configuration
        
        # NetSuite Token-Based Authentication headers
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'Authorization': f'Bearer {credentials["access_token"]}',
            'X-NetSuite-Property': f'account={self.account_id}'
        }
        
        # Add additional headers if present
        if credentials.get('consumer_key'):
            headers['X-NetSuite-Consumer-Key'] = credentials['consumer_key']
        if credentials.get('consumer_secret'):
            headers['X-NetSuite-Consumer-Secret'] = credentials['consumer_secret']
        if credentials.get('token_id'):
            headers['X-NetSuite-Token-Id'] = credentials['token_id']
        if credentials.get('token_secret'):
            headers['X-NetSuite-Token-Secret'] = credentials['token_secret']
        
        return headers
    
    def _normalize_transaction(self, raw_transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize NetSuite transaction data to standard format
        
        Args:
            raw_transaction: Raw transaction data from NetSuite API
            
        Returns:
            Normalized transaction dictionary
        """
        return {
            'external_id': raw_transaction.get('id'),
            'transaction_date': raw_transaction.get('trandate'),
            'reference': raw_transaction.get('tranid'),
            'description': raw_transaction.get('memo') or raw_transaction.get('trandate'),
            'total_amount': raw_transaction.get('total'),
            'currency': raw_transaction.get('currency', {}).get('name', 'USD'),
            'status': raw_transaction.get('status'),
            'customer_id': raw_transaction.get('entity', {}).get('id'),
            'customer_name': raw_transaction.get('entity', {}).get('name'),
            'raw_data': raw_transaction
        }
    
    def test_connection(self) -> bool:
        """
        Test the connection to NetSuite API
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            headers = self._get_headers()
            
            # Test with metadata endpoint
            url = f"{self.base_url}/services/rest/record/v1/metadata-catalog"
            
            response = requests.get(url, headers=headers, timeout=10)
            
            return response.status_code == 200
            
        except Exception as e:
            self.log_error(f"NetSuite connection test failed: {str(e)}")
            return False
    
    def get_subsidiaries(self) -> List[Dict[str, Any]]:
        """
        Fetch subsidiaries from NetSuite
        
        Returns:
            List of subsidiary dictionaries
        """
        try:
            headers = self._get_headers()
            
            url = f"{self.base_url}/services/rest/record/v1/subsidiary"
            
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                subsidiaries = []
                
                for item in data.get('items', []):
                    subsidiary = {
                        'id': item.get('id'),
                        'name': item.get('name'),
                        'currency': item.get('currency', {}).get('name'),
                        'is_active': item.get('isinactive') != 'T'
                    }
                    subsidiaries.append(subsidiary)
                
                return subsidiaries
            else:
                self.log_error(f"Failed to fetch NetSuite subsidiaries: {response.status_code}")
                return []
                
        except Exception as e:
            self.log_error(f"Error fetching NetSuite subsidiaries: {str(e)}")
            return []
    
    def get_departments(self) -> List[Dict[str, Any]]:
        """
        Fetch departments from NetSuite
        
        Returns:
            List of department dictionaries
        """
        try:
            headers = self._get_headers()
            
            url = f"{self.base_url}/services/rest/record/v1/department"
            
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                departments = []
                
                for item in data.get('items', []):
                    department = {
                        'id': item.get('id'),
                        'name': item.get('name'),
                        'is_active': item.get('isinactive') != 'T'
                    }
                    departments.append(department)
                
                return departments
            else:
                self.log_error(f"Failed to fetch NetSuite departments: {response.status_code}")
                return []
                
        except Exception as e:
            self.log_error(f"Error fetching NetSuite departments: {str(e)}")
            return []
