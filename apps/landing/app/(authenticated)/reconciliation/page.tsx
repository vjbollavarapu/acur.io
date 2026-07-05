'use client';

import { useState, useMemo } from 'react';
import { TransactionTable } from '@/components/transaction-table';
import { MatchResultModal } from '@/components/match-result-modal';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  RefreshCw, 
  Search, 
  Play, 
  CheckCircle, 
  AlertTriangle,
  Loader2,
  Filter,
  Download
} from 'lucide-react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { toast } from 'sonner';

// Types
interface Transaction {
  id: string;
  source: 'BANK' | 'INVOICE' | 'RECEIPT' | 'PAYROLL';
  reference_no: string;
  amount: string;
  currency: string;
  txn_date: string;
  description?: string;
  status: 'unmatched' | 'matched' | 'review' | 'rejected';
  created_at: string;
  updated_at: string;
  tenant_id: string;
}

interface MatchResult {
  id: string;
  transaction: string;
  matched_to: string;
  confidence_score: number;
  ai_reasoning: string;
  status: 'MATCHED' | 'REVIEW' | 'REJECTED';
  created_at: string;
  updated_at: string;
}

interface ReconciliationResponse {
  status: 'SUCCESS' | 'ERROR';
  result: {
    matches: MatchResult[];
    unmatched_transactions: string[];
    total_processed: number;
    confidence_distribution: {
      high: number;
      medium: number;
      low: number;
    };
  };
  confidence_score: number;
  reasoning: string;
}

interface TransactionsResponse {
  count: number;
  next: string | null;
  previous: string | null;
  results: Transaction[];
}

// Query keys
const QUERY_KEYS = {
  transactions: ['reconciliation', 'transactions'] as const,
  transactionsList: (filters?: any) => [...QUERY_KEYS.transactions, 'list', filters] as const,
};

// API functions
const fetchTransactions = async (): Promise<Transaction[]> => {
  try {
    const response = await api.get<TransactionsResponse>('/reconciliation/transactions/');
    return response.data.results;
  } catch (error: any) {
    console.error('Failed to fetch transactions:', error);
    throw new Error(error.message || 'Failed to fetch transactions');
  }
};

const runReconciliation = async (): Promise<ReconciliationResponse> => {
  try {
    const response = await api.post<ReconciliationResponse>('/reconciliation/transactions/run_reconciliation/');
    return response.data;
  } catch (error: any) {
    console.error('Failed to run reconciliation:', error);
    throw new Error(error.message || 'Failed to run reconciliation');
  }
};

// Main Reconciliation Component
export default function ReconciliationPage() {
  const queryClient = useQueryClient();
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [sourceFilter, setSourceFilter] = useState('');
  const [isReconciling, setIsReconciling] = useState(false);
  const [matchResults, setMatchResults] = useState<MatchResult[]>([]);
  const [isMatchModalOpen, setIsMatchModalOpen] = useState(false);

  // Fetch transactions with TanStack Query
  const {
    data: transactions = [],
    isLoading,
    isError,
    error,
    refetch,
    isFetching,
  } = useQuery({
    queryKey: QUERY_KEYS.transactionsList(),
    queryFn: fetchTransactions,
    staleTime: 2 * 60 * 1000, // 2 minutes
    gcTime: 5 * 60 * 1000, // 5 minutes
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });

  // Filter transactions based on search and filters
  const filteredTransactions = useMemo(() => {
    return transactions.filter(transaction => {
      const matchesSearch = searchTerm === '' || 
        transaction.reference_no.toLowerCase().includes(searchTerm.toLowerCase()) ||
        transaction.description?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        transaction.amount.includes(searchTerm);
      
      const matchesStatus = statusFilter === '' || transaction.status === statusFilter;
      const matchesSource = sourceFilter === '' || transaction.source === sourceFilter;
      
      return matchesSearch && matchesStatus && matchesSource;
    });
  }, [transactions, searchTerm, statusFilter, sourceFilter]);

  // Handle refresh
  const handleRefresh = async () => {
    try {
      await refetch();
      toast.success('Transactions refreshed successfully');
    } catch (error) {
      toast.error('Failed to refresh transactions');
    }
  };

  // Handle reconciliation
  const handleReconciliation = async () => {
    setIsReconciling(true);
    try {
      const result = await runReconciliation();
      
      if (result.status === 'SUCCESS') {
        setMatchResults(result.result.matches);
        setIsMatchModalOpen(true);
        toast.success('Reconciliation completed successfully');
        
        // Refresh transactions to get updated statuses
        await refetch();
      } else {
        toast.error('Reconciliation failed');
      }
    } catch (error: any) {
      console.error('Reconciliation failed:', error);
      toast.error(error.message || 'Failed to run reconciliation');
    } finally {
      setIsReconciling(false);
    }
  };

  // Calculate statistics
  const stats = {
    total: transactions.length,
    matched: transactions.filter(t => t.status === 'matched').length,
    unmatched: transactions.filter(t => t.status === 'unmatched').length,
    review: transactions.filter(t => t.status === 'review').length,
  };

  return (
    <div className="w-full space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Transaction Reconciliation</h1>
          <p className="text-gray-600 mt-1">
            AI-powered transaction matching and reconciliation
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <Button
            variant="outline"
            onClick={handleRefresh}
            disabled={isFetching}
          >
            {isFetching ? (
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            ) : (
              <RefreshCw className="mr-2 h-4 w-4" />
            )}
            Refresh
          </Button>
          <Button
            onClick={handleReconciliation}
            disabled={isReconciling || transactions.length === 0}
          >
            {isReconciling ? (
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            ) : (
              <Play className="mr-2 h-4 w-4" />
            )}
            Run Reconciliation
          </Button>
        </div>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Total Transactions</p>
                <p className="text-2xl font-bold text-gray-900">{stats.total}</p>
              </div>
              <div className="h-8 w-8 bg-blue-100 rounded-full flex items-center justify-center">
                <CheckCircle className="h-4 w-4 text-blue-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Matched</p>
                <p className="text-2xl font-bold text-green-600">{stats.matched}</p>
              </div>
              <div className="h-8 w-8 bg-green-100 rounded-full flex items-center justify-center">
                <CheckCircle className="h-4 w-4 text-green-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Unmatched</p>
                <p className="text-2xl font-bold text-yellow-600">{stats.unmatched}</p>
              </div>
              <div className="h-8 w-8 bg-yellow-100 rounded-full flex items-center justify-center">
                <AlertTriangle className="h-4 w-4 text-yellow-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Review</p>
                <p className="text-2xl font-bold text-red-600">{stats.review}</p>
              </div>
              <div className="h-8 w-8 bg-red-100 rounded-full flex items-center justify-center">
                <AlertTriangle className="h-4 w-4 text-red-600" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filters */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Filters</CardTitle>
          <CardDescription>
            Filter transactions by status, source, or search term
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="space-y-2">
              <label className="text-sm font-medium">Search</label>
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <Input
                  placeholder="Search transactions..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            
            <div className="space-y-2">
              <label className="text-sm font-medium">Status</label>
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              >
                <option value="">All Statuses</option>
                <option value="matched">Matched</option>
                <option value="unmatched">Unmatched</option>
                <option value="review">Review</option>
                <option value="rejected">Rejected</option>
              </select>
            </div>
            
            <div className="space-y-2">
              <label className="text-sm font-medium">Source</label>
              <select
                value={sourceFilter}
                onChange={(e) => setSourceFilter(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              >
                <option value="">All Sources</option>
                <option value="BANK">Bank</option>
                <option value="INVOICE">Invoice</option>
                <option value="RECEIPT">Receipt</option>
                <option value="PAYROLL">Payroll</option>
              </select>
            </div>
            
            <div className="space-y-2">
              <label className="text-sm font-medium">Actions</label>
              <div className="flex space-x-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setSearchTerm('');
                    setStatusFilter('');
                    setSourceFilter('');
                  }}
                >
                  Clear
                </Button>
                <Button variant="outline" size="sm">
                  <Download className="h-4 w-4" />
                </Button>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Loading State */}
      {isLoading && (
        <div className="flex items-center justify-center py-12">
          <div className="text-center">
            <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4" />
            <p className="text-gray-500">Loading transactions...</p>
          </div>
        </div>
      )}

      {/* Error State */}
      {isError && (
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            {error?.message || 'Failed to load transactions. Please try again.'}
          </AlertDescription>
        </Alert>
      )}

      {/* Transactions Table */}
      {!isLoading && !isError && (
        <TransactionTable 
          transactions={filteredTransactions}
          onRefresh={handleRefresh}
        />
      )}

      {/* Empty State */}
      {!isLoading && !isError && filteredTransactions.length === 0 && (
        <Card className="text-center py-12">
          <CardContent>
            <AlertTriangle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <CardTitle className="text-xl mb-2">No transactions found</CardTitle>
            <CardDescription className="mb-6">
              {transactions.length === 0 
                ? 'No transactions available. Import some transactions to get started.'
                : 'No transactions match your current filters. Try adjusting your search criteria.'
              }
            </CardDescription>
            <Button onClick={handleRefresh}>
              <RefreshCw className="mr-2 h-4 w-4" />
              Refresh
            </Button>
          </CardContent>
        </Card>
      )}

      {/* Match Result Modal */}
      <MatchResultModal
        isOpen={isMatchModalOpen}
        onClose={() => setIsMatchModalOpen(false)}
        matchResults={matchResults}
      />
    </div>
  );
}
