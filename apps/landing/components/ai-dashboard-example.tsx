/**
 * Example AI Dashboard Component
 * 
 * Demonstrates how to use the API service layer and AI hooks
 * in a React component.
 */

'use client';

import { useState, useEffect } from 'react';
import { useAuth } from '@/lib/hooks/useAuth';
import { useReconciliation, useTaxClassification, useTaxForecasting, useAnomalyDetection } from '@/lib/hooks/useAI';
import { reconciliationApi } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Loader2, CheckCircle, AlertTriangle, TrendingUp, Shield } from 'lucide-react';

export function AIDashboardExample() {
  const { user, isAuthenticated, isLoading: authLoading } = useAuth();
  const reconciliation = useReconciliation();
  const classification = useTaxClassification();
  const forecasting = useTaxForecasting();
  const anomalyDetection = useAnomalyDetection();

  const [transactions, setTransactions] = useState<any[]>([]);
  const [reconcileResults, setReconcileResults] = useState<any>(null);
  const [classifyResults, setClassifyResults] = useState<any>(null);
  const [forecastResults, setForecastResults] = useState<any>(null);
  const [anomalyResults, setAnomalyResults] = useState<any>(null);

  // Load transactions on mount
  useEffect(() => {
    if (isAuthenticated) {
      loadTransactions();
    }
  }, [isAuthenticated]);

  const loadTransactions = async () => {
    try {
      const response = await reconciliationApi.getTransactions();
      setTransactions(response.data);
    } catch (error) {
      console.error('Failed to load transactions:', error);
    }
  };

  const handleReconcile = async () => {
    try {
      const bankTransactions = transactions.filter(t => t.source === 'BANK');
      const invoices = transactions.filter(t => t.source === 'INVOICE');
      
      const result = await reconciliation.reconcileTransactions(
        bankTransactions,
        invoices
      );
      setReconcileResults(result);
    } catch (error) {
      console.error('Reconciliation failed:', error);
    }
  };

  const handleClassify = async () => {
    try {
      const transaction = transactions[0]; // Use first transaction as example
      if (transaction) {
        const result = await classification.classifyTransaction(
          transaction.description || 'Sample transaction',
          parseFloat(transaction.amount),
          { merchant: 'Sample Merchant' }
        );
        setClassifyResults(result);
      }
    } catch (error) {
      console.error('Classification failed:', error);
    }
  };

  const handleForecast = async () => {
    try {
      const result = await forecasting.forecastTax(transactions, 30);
      setForecastResults(result);
    } catch (error) {
      console.error('Forecasting failed:', error);
    }
  };

  const handleDetectAnomalies = async () => {
    try {
      const result = await anomalyDetection.detectTransactionAnomalies(
        transactions,
        0.3
      );
      setAnomalyResults(result);
    } catch (error) {
      console.error('Anomaly detection failed:', error);
    }
  };

  if (authLoading) {
    return (
      <div className="flex items-center justify-center p-8">
        <Loader2 className="h-8 w-8 animate-spin" />
        <span className="ml-2">Loading...</span>
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <Alert>
        <AlertTriangle className="h-4 w-4" />
        <AlertDescription>
          Please log in to access AI features.
        </AlertDescription>
      </Alert>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">AI Dashboard</h1>
          <p className="text-gray-600">Welcome back, {user?.first_name}!</p>
        </div>
        <div className="text-sm text-gray-500">
          {transactions.length} transactions loaded
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Reconciliation Card */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center">
              <CheckCircle className="h-5 w-5 mr-2" />
              Reconciliation
            </CardTitle>
            <CardDescription>
              AI-powered transaction matching
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button 
              onClick={handleReconcile}
              disabled={reconciliation.isProcessing || transactions.length === 0}
              className="w-full"
            >
              {reconciliation.isProcessing ? (
                <Loader2 className="h-4 w-4 animate-spin mr-2" />
              ) : null}
              Run Reconciliation
            </Button>
            {reconciliation.error && (
              <Alert className="mt-2">
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription>{reconciliation.error}</AlertDescription>
              </Alert>
            )}
            {reconcileResults && (
              <div className="mt-2 text-sm text-green-600">
                {reconcileResults.result?.matches?.length || 0} matches found
              </div>
            )}
          </CardContent>
        </Card>

        {/* Classification Card */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center">
              <Shield className="h-5 w-5 mr-2" />
              Classification
            </CardTitle>
            <CardDescription>
              Automatic tax categorization
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button 
              onClick={handleClassify}
              disabled={classification.isProcessing || transactions.length === 0}
              className="w-full"
            >
              {classification.isProcessing ? (
                <Loader2 className="h-4 w-4 animate-spin mr-2" />
              ) : null}
              Classify Transaction
            </Button>
            {classification.error && (
              <Alert className="mt-2">
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription>{classification.error}</AlertDescription>
              </Alert>
            )}
            {classifyResults && (
              <div className="mt-2 text-sm text-blue-600">
                Category: {classifyResults.result?.category}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Forecasting Card */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center">
              <TrendingUp className="h-5 w-5 mr-2" />
              Forecasting
            </CardTitle>
            <CardDescription>
              Tax liability predictions
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button 
              onClick={handleForecast}
              disabled={forecasting.isProcessing || transactions.length === 0}
              className="w-full"
            >
              {forecasting.isProcessing ? (
                <Loader2 className="h-4 w-4 animate-spin mr-2" />
              ) : null}
              Generate Forecast
            </Button>
            {forecasting.error && (
              <Alert className="mt-2">
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription>{forecasting.error}</AlertDescription>
              </Alert>
            )}
            {forecastResults && (
              <div className="mt-2 text-sm text-purple-600">
                Predicted: ${forecastResults.result?.predicted_tax_liability?.toFixed(2)}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Anomaly Detection Card */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center">
              <AlertTriangle className="h-5 w-5 mr-2" />
              Anomaly Detection
            </CardTitle>
            <CardDescription>
              Fraud and anomaly detection
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button 
              onClick={handleDetectAnomalies}
              disabled={anomalyDetection.isProcessing || transactions.length === 0}
              className="w-full"
            >
              {anomalyDetection.isProcessing ? (
                <Loader2 className="h-4 w-4 animate-spin mr-2" />
              ) : null}
              Detect Anomalies
            </Button>
            {anomalyDetection.error && (
              <Alert className="mt-2">
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription>{anomalyDetection.error}</AlertDescription>
              </Alert>
            )}
            {anomalyResults && (
              <div className="mt-2 text-sm text-orange-600">
                {anomalyResults.result?.anomalies?.length || 0} anomalies found
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Results Display */}
      {(reconcileResults || classifyResults || forecastResults || anomalyResults) && (
        <Card>
          <CardHeader>
            <CardTitle>AI Results</CardTitle>
            <CardDescription>
              Latest AI operation results
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {reconcileResults && (
                <div>
                  <h4 className="font-semibold text-green-600">Reconciliation Results</h4>
                  <pre className="text-xs bg-gray-100 p-2 rounded overflow-auto">
                    {JSON.stringify(reconcileResults, null, 2)}
                  </pre>
                </div>
              )}
              
              {classifyResults && (
                <div>
                  <h4 className="font-semibold text-blue-600">Classification Results</h4>
                  <pre className="text-xs bg-gray-100 p-2 rounded overflow-auto">
                    {JSON.stringify(classifyResults, null, 2)}
                  </pre>
                </div>
              )}
              
              {forecastResults && (
                <div>
                  <h4 className="font-semibold text-purple-600">Forecast Results</h4>
                  <pre className="text-xs bg-gray-100 p-2 rounded overflow-auto">
                    {JSON.stringify(forecastResults, null, 2)}
                  </pre>
                </div>
              )}
              
              {anomalyResults && (
                <div>
                  <h4 className="font-semibold text-orange-600">Anomaly Detection Results</h4>
                  <pre className="text-xs bg-gray-100 p-2 rounded overflow-auto">
                    {JSON.stringify(anomalyResults, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
