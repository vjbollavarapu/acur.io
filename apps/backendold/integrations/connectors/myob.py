"""
MYOB API Connector

This module implements the MYOB API connector for fetching financial data
from MYOB accounting software.
"""

import requests
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from .base import BaseConnector


class MYOBConnector(BaseConnector):
    """MYOB API connector implementation"""
    
    def __init__(self, connector_instance):
        super().__init__(connector_instance)
        self.base_url = "https://api.myob.com/accountright"
        self.auth_url = "https://secure.myob.com/oauth2/account/authorize"
        self.token_url = "https://secure.myob.com/oauth2/v1/authorize"
        
    def authenticate(self, credentials: Dict[str, Any]) -> bool:
        """
        Authenticate with MYOB API using OAuth2
        
        Args:
            credentials: Dictionary containing client_id, client_secret, etc.
            
        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            # For OAuth2 flow, this would typically be handled by the OAuth view
            # This method validates existing tokens
            if not credentials.get('access_token'):
                return False
                
            # Test the token by making a simple API call
            headers = {
                'Authorization': f'Bearer {credentials["access_token"]}',
                'x-myobapi-key': credentials.get('api_key', ''),
                'x-myobapi-version': 'v2',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.base_url}/companyfile",
                headers=headers,
                timeout=30
            )
            
            return response.status_code == 200
            
        except Exception as e:
            self.log_error(f"MYOB authentication failed: {str(e)}")
            return False
    
    def fetch_transactions(self, start_date: datetime, end_date: datetime, 
                          limit: int = 1000) -> List[Dict[str, Any]]:
        """
        Fetch transactions from MYOB API
        
        Args:
            start_date: Start date for transaction fetch
            end_date: End date for transaction fetch
            limit: Maximum number of transactions to fetch
            
        Returns:
            List of transaction dictionaries
        """
        try:
            credentials = self.connector.configuration
            headers = {
                'Authorization': f'Bearer {credentials["access_token"]}',
                'x-myobapi-key': credentials.get('api_key', ''),
                'x-myobapi-version': 'v2',
                'Content-Type': 'application/json'
            }
            
            # MYOB API endpoint for transactions
            url = f"{self.base_url}/companyfile/{credentials.get('company_file_id')}/Sale/Invoice"
            
            params = {
                'limit': limit,
                'from': start_date.isoformat(),
                'to': end_date.isoformat()
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                transactions = []
                
                for item in data.get('Items', []):
                    transaction = self._normalize_transaction(item)
                    transactions.append(transaction)
                
                return transactions
            else:
                self.log_error(f"Failed to fetch MYOB transactions: {response.status_code}")
                return []
                
        except Exception as e:
            self.log_error(f"Error fetching MYOB transactions: {str(e)}")
            return []
    
    def refresh_token(self, refresh_token: str) -> Optional[Dict[str, Any]]:
        """
        Refresh OAuth2 access token
        
        Args:
            refresh_token: The refresh token
            
        Returns:
            Dictionary with new tokens or None if failed
        """
        try:
            credentials = self.connector.configuration
            
            data = {
                'grant_type': 'refresh_token',
                'refresh_token': refresh_token,
                'client_id': credentials.get('client_id'),
                'client_secret': credentials.get('client_secret')
            }
            
            response = requests.post(
                self.token_url,
                data=data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                timeout=30
            )
            
            if response.status_code == 200:
                token_data = response.json()
                return {
                    'access_token': token_data.get('access_token'),
                    'refresh_token': token_data.get('refresh_token'),
                    'expires_in': token_data.get('expires_in'),
                    'token_type': token_data.get('token_type', 'Bearer')
                }
            else:
                self.log_error(f"Token refresh failed: {response.status_code}")
                return None
                
        except Exception as e:
            self.log_error(f"Error refreshing MYOB token: {str(e)}")
            return None
    
    def get_accounts(self) -> List[Dict[str, Any]]:
        """
        Fetch chart of accounts from MYOB
        
        Returns:
            List of account dictionaries
        """
        try:
            credentials = self.connector.configuration
            headers = {
                'Authorization': f'Bearer {credentials["access_token"]}',
                'x-myobapi-key': credentials.get('api_key', ''),
                'x-myobapi-version': 'v2',
                'Content-Type': 'application/json'
            }
            
            url = f"{self.base_url}/companyfile/{credentials.get('company_file_id')}/GeneralLedger/Account"
            
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                accounts = []
                
                for item in data.get('Items', []):
                    account = {
                        'id': item.get('UID'),
                        'code': item.get('DisplayID'),
                        'name': item.get('Name'),
                        'type': item.get('Type'),
                        'description': item.get('Description'),
                        'is_active': item.get('IsActive', True)
                    }
                    accounts.append(account)
                
                return accounts
            else:
                self.log_error(f"Failed to fetch MYOB accounts: {response.status_code}")
                return []
                
        except Exception as e:
            self.log_error(f"Error fetching MYOB accounts: {str(e)}")
            return []
    
    def get_customers(self) -> List[Dict[str, Any]]:
        """
        Fetch customers from MYOB
        
        Returns:
            List of customer dictionaries
        """
        try:
            credentials = self.connector.configuration
            headers = {
                'Authorization': f'Bearer {credentials["access_token"]}',
                'x-myobapi-key': credentials.get('api_key', ''),
                'x-myobapi-version': 'v2',
                'Content-Type': 'application/json'
            }
            
            url = f"{self.base_url}/companyfile/{credentials.get('company_file_id')}/Contact/Customer"
            
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                customers = []
                
                for item in data.get('Items', []):
                    customer = {
                        'id': item.get('UID'),
                        'name': item.get('Name'),
                        'email': item.get('Email'),
                        'phone': item.get('Phone1'),
                        'address': item.get('Addresses', [{}])[0] if item.get('Addresses') else {},
                        'is_active': item.get('IsIndividual', False)
                    }
                    customers.append(customer)
                
                return customers
            else:
                self.log_error(f"Failed to fetch MYOB customers: {response.status_code}")
                return []
                
        except Exception as e:
            self.log_error(f"Error fetching MYOB customers: {str(e)}")
            return []
    
    def _normalize_transaction(self, raw_transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize MYOB transaction data to standard format
        
        Args:
            raw_transaction: Raw transaction data from MYOB API
            
        Returns:
            Normalized transaction dictionary
        """
        return {
            'external_id': raw_transaction.get('UID'),
            'transaction_date': raw_transaction.get('Date'),
            'reference': raw_transaction.get('Number'),
            'description': raw_transaction.get('Customer', {}).get('Name', ''),
            'total_amount': raw_transaction.get('TotalAmount', 0),
            'currency': raw_transaction.get('CurrencyCode', 'AUD'),
            'status': raw_transaction.get('Status'),
            'customer_id': raw_transaction.get('Customer', {}).get('UID'),
            'customer_name': raw_transaction.get('Customer', {}).get('Name'),
            'raw_data': raw_transaction
        }
    
    def test_connection(self) -> bool:
        """
        Test the connection to MYOB API
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            credentials = self.connector.configuration
            headers = {
                'Authorization': f'Bearer {credentials["access_token"]}',
                'x-myobapi-key': credentials.get('api_key', ''),
                'x-myobapi-version': 'v2',
                'Content-Type': 'application/json'
            }
            
            # Test with a simple API call
            url = f"{self.base_url}/companyfile"
            response = requests.get(url, headers=headers, timeout=10)
            
            return response.status_code == 200
            
        except Exception as e:
            self.log_error(f"MYOB connection test failed: {str(e)}")
            return False
