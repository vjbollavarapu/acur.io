'use client';

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { 
  Dialog, 
  DialogContent, 
  DialogDescription, 
  DialogHeader, 
  DialogTitle, 
  DialogTrigger 
} from '@/components/ui/dialog';
import { 
  Cloud, 
  CheckCircle, 
  AlertCircle, 
  ExternalLink, 
  Settings,
  RefreshCw,
  Zap,
  Database
} from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface Connector {
  id: string;
  name: string;
  type: string;
  provider: string;
  status: 'connected' | 'disconnected' | 'error';
  lastSync?: string;
  totalRecords?: number;
  healthScore?: number;
  description: string;
  features: string[];
  authType: 'oauth2' | 'api_key' | 'basic' | 'token';
}

interface ApiConnectionsTabProps {
  onConnectionEstablished: (session: any) => void;
}

export default function ApiConnectionsTab({ onConnectionEstablished }: ApiConnectionsTabProps) {
  const [connectors, setConnectors] = useState<Connector[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedConnector, setSelectedConnector] = useState<Connector | null>(null);
  const [authDialogOpen, setAuthDialogOpen] = useState(false);
  const [authData, setAuthData] = useState<any>({});
  const [oauthUrl, setOauthUrl] = useState<string>('');
  const { toast } = useToast();

  useEffect(() => {
    fetchConnectors();
  }, []);

  const fetchConnectors = async () => {
    try {
      setLoading(true);
      // Mock data - replace with actual API call
      const mockConnectors: Connector[] = [
        {
          id: '1',
          name: 'QuickBooks Online',
          type: 'quickbooks',
          provider: 'Intuit',
          status: 'disconnected',
          description: 'Connect to QuickBooks Online to sync transactions, customers, and accounts',
          features: ['Transactions', 'Customers', 'Accounts', 'Invoices', 'Payments'],
          authType: 'oauth2'
        },
        {
          id: '2',
          name: 'Xero',
          type: 'xero',
          provider: 'Xero',
          status: 'connected',
          lastSync: '2024-01-15T10:30:00Z',
          totalRecords: 1247,
          healthScore: 95,
          description: 'Sync financial data from Xero accounting software',
          features: ['Transactions', 'Contacts', 'Chart of Accounts', 'Invoices'],
          authType: 'oauth2'
        },
        {
          id: '3',
          name: 'MYOB',
          type: 'myob',
          provider: 'MYOB',
          status: 'disconnected',
          description: 'Connect to MYOB AccountRight for comprehensive financial data',
          features: ['Transactions', 'Customers', 'Accounts', 'Inventory'],
          authType: 'oauth2'
        },
        {
          id: '4',
          name: 'SAP ERP',
          type: 'sap',
          provider: 'SAP',
          status: 'disconnected',
          description: 'Enterprise resource planning integration with SAP systems',
          features: ['Financial Data', 'Customer Master', 'GL Accounts', 'Cost Centers'],
          authType: 'basic'
        },
        {
          id: '5',
          name: 'Oracle NetSuite',
          type: 'oracle_netsuite',
          provider: 'Oracle',
          status: 'disconnected',
          description: 'Cloud-based ERP integration with NetSuite',
          features: ['Transactions', 'Customers', 'Items', 'Subsidiaries'],
          authType: 'token'
        }
      ];
      setConnectors(mockConnectors);
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to fetch connectors',
        variant: 'destructive'
      });
    } finally {
      setLoading(false);
    }
  };

  const handleConnect = (connector: Connector) => {
    setSelectedConnector(connector);
    setAuthDialogOpen(true);
  };

  const handleOAuthConnect = async (connector: Connector) => {
    try {
      // Generate OAuth URL
      const response = await fetch(`/api/tenant/integrations/oauth/${connector.type}/`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        setOauthUrl(data.auth_url);
        // Open OAuth URL in new window
        window.open(data.auth_url, '_blank', 'width=600,height=700');
      } else {
        throw new Error('Failed to generate OAuth URL');
      }
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to initiate OAuth connection',
        variant: 'destructive'
      });
    }
  };

  const handleApiKeyConnect = async (connector: Connector, apiKey: string) => {
    try {
      const response = await fetch(`/api/tenant/integrations/connectors/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: `${connector.name} Connection`,
          type: connector.type,
          provider: connector.provider,
          configuration: {
            api_key: apiKey
          }
        }),
      });

      if (response.ok) {
        toast({
          title: 'Success',
          description: `${connector.name} connected successfully`,
        });
        setAuthDialogOpen(false);
        fetchConnectors();
        onConnectionEstablished({ type: 'api', connector: connector.name });
      } else {
        throw new Error('Failed to connect');
      }
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to connect with API key',
        variant: 'destructive'
      });
    }
  };

  const handleBasicAuthConnect = async (connector: Connector, credentials: any) => {
    try {
      const response = await fetch(`/api/tenant/integrations/auth/${connector.type}/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          connector_id: connector.id,
          ...credentials
        }),
      });

      if (response.ok) {
        toast({
          title: 'Success',
          description: `${connector.name} connected successfully`,
        });
        setAuthDialogOpen(false);
        fetchConnectors();
        onConnectionEstablished({ type: 'api', connector: connector.name });
      } else {
        throw new Error('Failed to connect');
      }
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to connect with credentials',
        variant: 'destructive'
      });
    }
  };

  const handleSync = async (connector: Connector) => {
    try {
      const response = await fetch(`/api/tenant/integrations/api-sync/${connector.id}/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        toast({
          title: 'Success',
          description: `Data sync initiated for ${connector.name}`,
        });
        onConnectionEstablished({ type: 'api', connector: connector.name });
      } else {
        throw new Error('Failed to sync');
      }
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to initiate data sync',
        variant: 'destructive'
      });
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'connected':
        return <CheckCircle className="h-5 w-5 text-green-600" />;
      case 'error':
        return <AlertCircle className="h-5 w-5 text-red-600" />;
      default:
        return <AlertCircle className="h-5 w-5 text-gray-400" />;
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'connected':
        return <Badge variant="default" className="bg-green-100 text-green-800">Connected</Badge>;
      case 'error':
        return <Badge variant="destructive">Error</Badge>;
      default:
        return <Badge variant="secondary">Disconnected</Badge>;
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center p-8">
        <RefreshCw className="h-6 w-6 animate-spin" />
        <span className="ml-2">Loading connectors...</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-lg font-semibold">API Connections</h3>
          <p className="text-sm text-gray-600">
            Connect to your accounting and ERP systems for real-time data synchronization
          </p>
        </div>
        <Button onClick={fetchConnectors} variant="outline" size="sm">
          <RefreshCw className="h-4 w-4 mr-2" />
          Refresh
        </Button>
      </div>

      {/* Connectors Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {connectors.map((connector) => (
          <Card key={connector.id} className="relative">
            <CardHeader className="pb-3">
              <div className="flex items-start justify-between">
                <div className="flex items-center space-x-3">
                  <div className="p-2 bg-blue-100 rounded-lg">
                    <Cloud className="h-6 w-6 text-blue-600" />
                  </div>
                  <div>
                    <CardTitle className="text-lg">{connector.name}</CardTitle>
                    <CardDescription>{connector.provider}</CardDescription>
                  </div>
                </div>
                {getStatusIcon(connector.status)}
              </div>
            </CardHeader>
            
            <CardContent className="space-y-4">
              <p className="text-sm text-gray-600">{connector.description}</p>
              
              {/* Features */}
              <div>
                <p className="text-xs font-medium text-gray-500 mb-2">Features:</p>
                <div className="flex flex-wrap gap-1">
                  {connector.features.map((feature) => (
                    <Badge key={feature} variant="outline" className="text-xs">
                      {feature}
                    </Badge>
                  ))}
                </div>
              </div>

              {/* Status and Stats */}
              <div className="flex items-center justify-between">
                {getStatusBadge(connector.status)}
                {connector.status === 'connected' && (
                  <div className="text-right">
                    <p className="text-xs text-gray-500">
                      {connector.totalRecords?.toLocaleString()} records
                    </p>
                    <p className="text-xs text-gray-500">
                      Health: {connector.healthScore}%
                    </p>
                  </div>
                )}
              </div>

              {/* Last Sync */}
              {connector.lastSync && (
                <p className="text-xs text-gray-500">
                  Last sync: {new Date(connector.lastSync).toLocaleDateString()}
                </p>
              )}

              {/* Actions */}
              <div className="flex space-x-2">
                {connector.status === 'connected' ? (
                  <>
                    <Button 
                      onClick={() => handleSync(connector)}
                      size="sm" 
                      className="flex-1"
                    >
                      <RefreshCw className="h-4 w-4 mr-2" />
                      Sync Now
                    </Button>
                    <Button variant="outline" size="sm">
                      <Settings className="h-4 w-4" />
                    </Button>
                  </>
                ) : (
                  <Button 
                    onClick={() => handleConnect(connector)}
                    size="sm" 
                    className="flex-1"
                  >
                    <Zap className="h-4 w-4 mr-2" />
                    Connect
                  </Button>
                )}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Authentication Dialog */}
      <Dialog open={authDialogOpen} onOpenChange={setAuthDialogOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Connect to {selectedConnector?.name}</DialogTitle>
            <DialogDescription>
              {selectedConnector?.authType === 'oauth2' && 
                'Click the button below to authorize access to your account.'}
              {selectedConnector?.authType === 'api_key' && 
                'Enter your API key to connect to the service.'}
              {selectedConnector?.authType === 'basic' && 
                'Enter your credentials to connect to the service.'}
            </DialogDescription>
          </DialogHeader>

          <div className="space-y-4">
            {selectedConnector?.authType === 'oauth2' && (
              <Button 
                onClick={() => handleOAuthConnect(selectedConnector)}
                className="w-full"
              >
                <ExternalLink className="h-4 w-4 mr-2" />
                Authorize with {selectedConnector.name}
              </Button>
            )}

            {selectedConnector?.authType === 'api_key' && (
              <div className="space-y-2">
                <Label htmlFor="api-key">API Key</Label>
                <Input
                  id="api-key"
                  type="password"
                  placeholder="Enter your API key"
                  value={authData.apiKey || ''}
                  onChange={(e) => setAuthData({ ...authData, apiKey: e.target.value })}
                />
                <Button 
                  onClick={() => handleApiKeyConnect(selectedConnector, authData.apiKey)}
                  className="w-full"
                  disabled={!authData.apiKey}
                >
                  Connect
                </Button>
              </div>
            )}

            {selectedConnector?.authType === 'basic' && (
              <div className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="base-url">Base URL</Label>
                  <Input
                    id="base-url"
                    placeholder="https://your-sap-instance.com"
                    value={authData.baseUrl || ''}
                    onChange={(e) => setAuthData({ ...authData, baseUrl: e.target.value })}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="username">Username</Label>
                  <Input
                    id="username"
                    placeholder="Enter username"
                    value={authData.username || ''}
                    onChange={(e) => setAuthData({ ...authData, username: e.target.value })}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="password">Password</Label>
                  <Input
                    id="password"
                    type="password"
                    placeholder="Enter password"
                    value={authData.password || ''}
                    onChange={(e) => setAuthData({ ...authData, password: e.target.value })}
                  />
                </div>
                <Button 
                  onClick={() => handleBasicAuthConnect(selectedConnector, authData)}
                  className="w-full"
                  disabled={!authData.baseUrl || !authData.username || !authData.password}
                >
                  Connect
                </Button>
              </div>
            )}
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
