/**
 * AI Operations Hook for Acurio Frontend
 * 
 * Provides AI operations state and methods for React components.
 */

import { useState, useCallback } from 'react';
import { ai, aiHelpers } from '../aiClient';
import type { 
  ReconcileRequest, 
  ReconcileResponse,
  ClassifyRequest,
  ClassifyResponse,
  ForecastRequest,
  ForecastResponse,
  AnomalyRequest,
  AnomalyResponse,
  HealthResponse
} from '../aiClient';

interface AIState {
  isProcessing: boolean;
  error: string | null;
  lastResult: any;
}

interface AIActions {
  reconcile: (data: ReconcileRequest) => Promise<ReconcileResponse>;
  classify: (data: ClassifyRequest) => Promise<ClassifyResponse>;
  forecast: (data: ForecastRequest) => Promise<ForecastResponse>;
  detectAnomalies: (data: AnomalyRequest) => Promise<AnomalyResponse>;
  checkHealth: () => Promise<HealthResponse>;
  clearError: () => void;
}

export function useAI(): AIState & AIActions {
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastResult, setLastResult] = useState<any>(null);

  const executeAI = useCallback(async <T>(
    operation: () => Promise<T>
  ): Promise<T> => {
    try {
      setIsProcessing(true);
      setError(null);
      
      const result = await operation();
      setLastResult(result);
      
      return result;
    } catch (error: any) {
      const errorMessage = error.message || 'AI operation failed';
      setError(errorMessage);
      throw error;
    } finally {
      setIsProcessing(false);
    }
  }, []);

  const reconcile = useCallback(async (data: ReconcileRequest): Promise<ReconcileResponse> => {
    return executeAI(() => ai.reconcile(data));
  }, [executeAI]);

  const classify = useCallback(async (data: ClassifyRequest): Promise<ClassifyResponse> => {
    return executeAI(() => ai.classify(data));
  }, [executeAI]);

  const forecast = useCallback(async (data: ForecastRequest): Promise<ForecastResponse> => {
    return executeAI(() => ai.forecast(data));
  }, [executeAI]);

  const detectAnomalies = useCallback(async (data: AnomalyRequest): Promise<AnomalyResponse> => {
    return executeAI(() => ai.detectAnomalies(data));
  }, [executeAI]);

  const checkHealth = useCallback(async (): Promise<HealthResponse> => {
    return executeAI(() => ai.health());
  }, [executeAI]);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    // State
    isProcessing,
    error,
    lastResult,
    
    // Actions
    reconcile,
    classify,
    forecast,
    detectAnomalies,
    checkHealth,
    clearError,
  };
}

// Specialized hooks for common AI operations

export function useReconciliation() {
  const ai = useAI();
  
  const reconcileTransactions = useCallback(async (
    bankTransactions: any[],
    invoices: any[],
    receipts?: any[]
  ) => {
    const data: ReconcileRequest = {
      bank_transactions: bankTransactions.map(t => ({
        id: t.id,
        amount: parseFloat(t.amount),
        date: t.txn_date,
        description: t.description || '',
        reference: t.reference_no,
      })),
      invoices: invoices.map(t => ({
        id: t.id,
        amount: parseFloat(t.amount),
        date: t.txn_date,
        description: t.description || '',
        reference: t.reference_no,
      })),
      receipts: receipts?.map(t => ({
        id: t.id,
        amount: parseFloat(t.amount),
        date: t.txn_date,
        description: t.description || '',
        reference: t.reference_no,
      })),
    };

    return ai.reconcile(data);
  }, [ai]);

  return {
    ...ai,
    reconcileTransactions,
  };
}

export function useTaxClassification() {
  const ai = useAI();
  
  const classifyTransaction = useCallback(async (
    description: string,
    amount: number,
    context?: ClassifyRequest['context']
  ) => {
    return aiHelpers.classifyTransaction(description, amount, context);
  }, [ai]);

  return {
    ...ai,
    classifyTransaction,
  };
}

export function useTaxForecasting() {
  const ai = useAI();
  
  const forecastTax = useCallback(async (
    transactions: any[],
    days: number = 30
  ) => {
    const data: ForecastRequest = {
      transactions: transactions.map(t => ({
        amount: parseFloat(t.amount),
        date: t.txn_date,
        category: t.category || 'general',
        type: parseFloat(t.amount) > 0 ? 'revenue' : 'expense',
      })),
      forecast_period: days,
    };

    return ai.forecast(data);
  }, [ai]);

  return {
    ...ai,
    forecastTax,
  };
}

export function useAnomalyDetection() {
  const ai = useAI();
  
  const detectTransactionAnomalies = useCallback(async (
    transactions: any[],
    sensitivity: number = 0.5
  ) => {
    const data: AnomalyRequest = {
      transactions: transactions.map(t => ({
        id: t.id,
        amount: parseFloat(t.amount),
        date: t.txn_date,
        description: t.description || '',
        category: t.category || 'general',
      })),
      detection_sensitivity: sensitivity,
    };

    return ai.detectAnomalies(data);
  }, [ai]);

  return {
    ...ai,
    detectTransactionAnomalies,
  };
}
