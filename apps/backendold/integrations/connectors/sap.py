"""
SAP API Connector

This module implements the SAP API connector for fetching financial data
from SAP ERP systems.
"""

import requests
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from .base import BaseConnector


class SAPConnector(BaseConnector):
    """SAP API connector implementation"""
    
    def __init__(self, connector_instance):
        super().__init__(connector_instance)
        self.base_url = None  # Will be set from configuration
        self.auth_type = None  # Will be determined from configuration
        
    def authenticate(self, credentials: Dict[str, Any]) -> bool:
        """
        Authenticate with SAP API
        
        Args:
            credentials: Dictionary containing authentication details
            
        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            self.base_url = credentials.get('base_url')
            self.auth_type = credentials.get('auth_type', 'basic')
            
            if not self.base_url:
                self.log_error("SAP base URL not provided")
                return False
            
            if self.auth_type == 'basic':
                return self._authenticate_basic(credentials)
            elif self.auth_type == 'oauth2':
                return self._authenticate_oauth2(credentials)
            elif self.auth_type == 'api_key':
                return self._authenticate_api_key(credentials)
            else:
                self.log_error(f"Unsupported SAP authentication type: {self.auth_type}")
                return False
                
        except Exception as e:
            self.log_error(f"SAP authentication failed: {str(e)}")
            return False
    
    def _authenticate_basic(self, credentials: Dict[str, Any]) -> bool:
        """Authenticate using basic authentication"""
        try:
            username = credentials.get('username')
            password = credentials.get('password')
            
            if not username or not password:
                return False
            
            # Test authentication with a simple API call
            response = requests.get(
                f"{self.base_url}/sap/opu/odata/sap/API_BILLINGDOCUMENT_SRV/$metadata",
                auth=(username, password),
                timeout=30
            )
            
            return response.status_code == 200
            
        except Exception as e:
            self.log_error(f"SAP basic auth failed: {str(e)}")
            return False
    
    def _authenticate_oauth2(self, credentials: Dict[str, Any]) -> bool:
        """Authenticate using OAuth2"""
        try:
            access_token = credentials.get('access_token')
            
            if not access_token:
                return False
            
            # Test the token
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.base_url}/sap/opu/odata/sap/API_BILLINGDOCUMENT_SRV/$metadata",
                headers=headers,
                timeout=30
            )
            
            return response.status_code == 200
            
        except Exception as e:
            self.log_error(f"SAP OAuth2 auth failed: {str(e)}")
            return False
    
    def _authenticate_api_key(self, credentials: Dict[str, Any]) -> bool:
        """Authenticate using API key"""
        try:
            api_key = credentials.get('api_key')
            
            if not api_key:
                return False
            
            headers = {
                'APIKey': api_key,
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.base_url}/sap/opu/odata/sap/API_BILLINGDOCUMENT_SRV/$metadata",
                headers=headers,
                timeout=30
            )
            
            return response.status_code == 200
            
        except Exception as e:
            self.log_error(f"SAP API key auth failed: {str(e)}")
            return False
    
    def fetch_transactions(self, start_date: datetime, end_date: datetime, 
                          limit: int = 1000) -> List[Dict[str, Any]]:
        """
        Fetch transactions from SAP API
        
        Args:
            start_date: Start date for transaction fetch
            end_date: End date for transaction fetch
            limit: Maximum number of transactions to fetch
            
        Returns:
            List of transaction dictionaries
        """
        try:
            headers = self._get_headers()
            
            # SAP OData endpoint for billing documents
            url = f"{self.base_url}/sap/opu/odata/sap/API_BILLINGDOCUMENT_SRV/A_BillingDocument"
            
            params = {
                '$top': limit,
                '$filter': f"BillingDocumentDate ge datetime'{start_date.isoformat()}' and BillingDocumentDate le datetime'{end_date.isoformat()}'",
                '$expand': 'to_BillingDocumentItem'
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                transactions = []
                
                for item in data.get('value', []):
                    transaction = self._normalize_transaction(item)
                    transactions.append(transaction)
                
                return transactions
            else:
                self.log_error(f"Failed to fetch SAP transactions: {response.status_code}")
                return []
                
        except Exception as e:
            self.log_error(f"Error fetching SAP transactions: {str(e)}")
            return []
    
    def refresh_token(self, refresh_token: str) -> Optional[Dict[str, Any]]:
        """
        Refresh OAuth2 access token (if applicable)
        
        Args:
            refresh_token: The refresh token
            
        Returns:
            Dictionary with new tokens or None if failed
        """
        if self.auth_type != 'oauth2':
            return None
            
        try:
            credentials = self.connector.configuration
            token_url = credentials.get('token_url')
            
            if not token_url:
                return None
            
            data = {
                'grant_type': 'refresh_token',
                'refresh_token': refresh_token,
                'client_id': credentials.get('client_id'),
                'client_secret': credentials.get('client_secret')
            }
            
            response = requests.post(
                token_url,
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
                self.log_error(f"SAP token refresh failed: {response.status_code}")
                return None
                
        except Exception as e:
            self.log_error(f"Error refreshing SAP token: {str(e)}")
            return None
    
    def get_accounts(self) -> List[Dict[str, Any]]:
        """
        Fetch chart of accounts from SAP
        
        Returns:
            List of account dictionaries
        """
        try:
            headers = self._get_headers()
            
            # SAP OData endpoint for GL accounts
            url = f"{self.base_url}/sap/opu/odata/sap/API_GLACCOUNT_SRV/A_GLAccount"
            
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                accounts = []
                
                for item in data.get('value', []):
                    account = {
                        'id': item.get('GLAccount'),
                        'code': item.get('GLAccount'),
                        'name': item.get('GLAccountName'),
                        'type': item.get('AccountType'),
                        'description': item.get('GLAccountLongName'),
                        'is_active': item.get('IsBlockedForPosting') != 'X'
                    }
                    accounts.append(account)
                
                return accounts
            else:
                self.log_error(f"Failed to fetch SAP accounts: {response.status_code}")
                return []
                
        except Exception as e:
            self.log_error(f"Error fetching SAP accounts: {str(e)}")
            return []
    
    def get_customers(self) -> List[Dict[str, Any]]:
        """
        Fetch customers from SAP
        
        Returns:
            List of customer dictionaries
        """
        try:
            headers = self._get_headers()
            
            # SAP OData endpoint for customers
            url = f"{self.base_url}/sap/opu/odata/sap/API_BUSINESS_PARTNER_SRV/A_BusinessPartner"
            
            params = {
                '$filter': "BusinessPartnerCategory eq '1'"  # Customer category
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                customers = []
                
                for item in data.get('value', []):
                    customer = {
                        'id': item.get('BusinessPartner'),
                        'name': item.get('BusinessPartnerName'),
                        'email': item.get('EmailAddress'),
                        'phone': item.get('PhoneNumber'),
                        'address': {
                            'street': item.get('StreetName'),
                            'city': item.get('CityName'),
                            'postal_code': item.get('PostalCode'),
                            'country': item.get('Country')
                        },
                        'is_active': item.get('BusinessPartnerIsBlocked') != 'X'
                    }
                    customers.append(customer)
                
                return customers
            else:
                self.log_error(f"Failed to fetch SAP customers: {response.status_code}")
                return []
                
        except Exception as e:
            self.log_error(f"Error fetching SAP customers: {str(e)}")
            return []
    
    def _get_headers(self) -> Dict[str, str]:
        """Get appropriate headers based on authentication type"""
        credentials = self.connector.configuration
        
        if self.auth_type == 'oauth2':
            return {
                'Authorization': f'Bearer {credentials["access_token"]}',
                'Content-Type': 'application/json'
            }
        elif self.auth_type == 'api_key':
            return {
                'APIKey': credentials['api_key'],
                'Content-Type': 'application/json'
            }
        else:  # basic auth
            return {
                'Content-Type': 'application/json'
            }
    
    def _get_auth(self) -> Optional[tuple]:
        """Get authentication tuple for basic auth"""
        if self.auth_type == 'basic':
            credentials = self.connector.configuration
            return (credentials.get('username'), credentials.get('password'))
        return None
    
    def _normalize_transaction(self, raw_transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize SAP transaction data to standard format
        
        Args:
            raw_transaction: Raw transaction data from SAP API
            
        Returns:
            Normalized transaction dictionary
        """
        return {
            'external_id': raw_transaction.get('BillingDocument'),
            'transaction_date': raw_transaction.get('BillingDocumentDate'),
            'reference': raw_transaction.get('BillingDocument'),
            'description': raw_transaction.get('BillingDocumentType'),
            'total_amount': raw_transaction.get('NetAmount', 0),
            'currency': raw_transaction.get('TransactionCurrency'),
            'status': raw_transaction.get('BillingDocumentStatus'),
            'customer_id': raw_transaction.get('SoldToParty'),
            'customer_name': raw_transaction.get('SoldToPartyName'),
            'raw_data': raw_transaction
        }
    
    def test_connection(self) -> bool:
        """
        Test the connection to SAP API
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            headers = self._get_headers()
            auth = self._get_auth()
            
            # Test with metadata endpoint
            url = f"{self.base_url}/sap/opu/odata/sap/API_BILLINGDOCUMENT_SRV/$metadata"
            
            response = requests.get(
                url, 
                headers=headers, 
                auth=auth,
                timeout=10
            )
            
            return response.status_code == 200
            
        except Exception as e:
            self.log_error(f"SAP connection test failed: {str(e)}")
            return False
