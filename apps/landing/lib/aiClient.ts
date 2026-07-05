/**
 * AI Engine Client for Acurio Frontend
 * 
 * Provides typed client for AI Engine microservice endpoints.
 */

import { ApiError } from './api';

// AI Engine Types
export interface ReconcileRequest {
  bank_transactions: Array<{
    id: string;
    amount: number;
    date: string;
    description: string;
    reference?: string;
  }>;
  invoices: Array<{
    id: string;
    amount: number;
    date: string;
    description: string;
    reference?: string;
  }>;
  receipts?: Array<{
    id: string;
    amount: number;
    date: string;
    description: string;
    reference?: string;
  }>;
}

export interface ReconcileResponse {
  status: 'SUCCESS' | 'ERROR';
  result: {
    matches: Array<{
      transaction_id: string;
      matched_to: string;
      confidence_score: number;
      reasoning: string;
    }>;
  };
  confidence_score: number;
  reasoning: string;
}

export interface ClassifyRequest {
  transaction_description: string;
  amount: number;
  context?: {
    merchant?: string;
    category?: string;
    date?: string;
  };
}

export interface ClassifyResponse {
  status: 'SUCCESS' | 'ERROR';
  result: {
    category: string;
    subcategory?: string;
    tax_rate: number;
    deductible: boolean;
    confidence_score: number;
  };
  confidence_score: number;
  reasoning: string;
}

export interface ForecastRequest {
  transactions: Array<{
    amount: number;
    date: string;
    category: string;
    type: 'revenue' | 'expense';
  }>;
  tax_filings?: Array<{
    amount: number;
    date: string;
    type: string;
  }>;
  forecast_period: number; // days
}

export interface ForecastResponse {
  status: 'SUCCESS' | 'ERROR';
  result: {
    forecast_period: number;
    predicted_tax_liability: number;
    confidence_interval: {
      lower: number;
      upper: number;
    };
    trends: string[];
  };
  confidence_score: number;
  reasoning: string;
}

export interface AnomalyRequest {
  transactions: Array<{
    id: string;
    amount: number;
    date: string;
    description: string;
    category?: string;
  }>;
  detection_sensitivity?: number; // 0.0 to 1.0
}

export interface AnomalyResponse {
  status: 'SUCCESS' | 'ERROR';
  result: {
    anomalies: Array<{
      transaction_id: string;
      anomaly_type: string;
      severity: 'low' | 'medium' | 'high';
      description: string;
      confidence_score: number;
    }>;
    risk_score: number;
  };
  confidence_score: number;
  reasoning: string;
}

export interface HealthResponse {
  status: 'healthy' | 'unhealthy';
  version: string;
  uptime: number;
  services: {
    reconcile: boolean;
    classify: boolean;
    forecast: boolean;
    anomaly: boolean;
  };
}

// AI Client Class
class AiClient {
  private baseURL: string;

  constructor() {
    this.baseURL = process.env.NEXT_PUBLIC_AI_URL || 'http://localhost:8001';
  }

  private async makeRequest<T>(
    endpoint: string,
    data?: any,
    method: 'GET' | 'POST' = 'POST'
  ): Promise<T> {
    const url = `${this.baseURL}${endpoint}`;
    
    const options: RequestInit = {
      method,
      headers: {
        'Content-Type': 'application/json',
      },
    };

    if (data && method === 'POST') {
      options.body = JSON.stringify(data);
    }

    try {
      const response = await fetch(url, options);
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new ApiError(
          response.status,
          errorData.message || `AI Engine error: ${response.statusText}`,
          errorData
        );
      }

      return await response.json();
    } catch (error) {
      if (error instanceof ApiError) {
        throw error;
      }
      throw new ApiError(0, 'AI Engine connection failed', error);
    }
  }

  // Reconciliation
  async reconcile(data: ReconcileRequest): Promise<ReconcileResponse> {
    return this.makeRequest<ReconcileResponse>('/reconcile', data);
  }

  // Tax Classification
  async classify(data: ClassifyRequest): Promise<ClassifyResponse> {
    return this.makeRequest<ClassifyResponse>('/classify', data);
  }

  // Tax Forecasting
  async forecast(data: ForecastRequest): Promise<ForecastResponse> {
    return this.makeRequest<ForecastResponse>('/forecast', data);
  }

  // Anomaly Detection
  async detectAnomalies(data: AnomalyRequest): Promise<AnomalyResponse> {
    return this.makeRequest<AnomalyResponse>('/anomaly', data);
  }

  // Health Check
  async health(): Promise<HealthResponse> {
    return this.makeRequest<HealthResponse>('/health', undefined, 'GET');
  }
}

// Create singleton instance
const aiClient = new AiClient();

// Export typed helpers
export const ai = {
  reconcile: (data: ReconcileRequest) => aiClient.reconcile(data),
  classify: (data: ClassifyRequest) => aiClient.classify(data),
  forecast: (data: ForecastRequest) => aiClient.forecast(data),
  detectAnomalies: (data: AnomalyRequest) => aiClient.detectAnomalies(data),
  health: () => aiClient.health(),
};

// Convenience methods for common use cases
export const aiHelpers = {
  // Quick reconciliation for a single transaction
  reconcileTransaction: async (
    transaction: ReconcileRequest['bank_transactions'][0],
    invoices: ReconcileRequest['invoices']
  ) => {
    return ai.reconcile({
      bank_transactions: [transaction],
      invoices,
    });
  },

  // Classify a single transaction
  classifyTransaction: async (
    description: string,
    amount: number,
    context?: ClassifyRequest['context']
  ) => {
    return ai.classify({
      transaction_description: description,
      amount,
      context,
    });
  },

  // Get tax forecast for current period
  getTaxForecast: async (
    transactions: ForecastRequest['transactions'],
    days: number = 30
  ) => {
    return ai.forecast({
      transactions,
      forecast_period: days,
    });
  },

  // Check for anomalies in recent transactions
  checkAnomalies: async (
    transactions: AnomalyRequest['transactions'],
    sensitivity: number = 0.5
  ) => {
    return ai.detectAnomalies({
      transactions,
      detection_sensitivity: sensitivity,
    });
  },
};

// Export the main AI client instance
export default aiClient;

// Export aiOperations for external use
export const aiOperations = {
  reconcileTransactions: (data: ReconcileRequest) => aiClient.reconcile(data),
  classifyTransaction: (data: ClassifyRequest) => aiClient.classify(data),
  generateCashflowForecast: (data: ForecastRequest) => aiClient.forecast(data),
  detectAnomalies: (data: AnomalyRequest) => aiClient.detectAnomalies(data),
  healthCheck: () => aiClient.health(),
};