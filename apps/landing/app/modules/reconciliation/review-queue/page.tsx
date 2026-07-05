'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Checkbox } from '@/components/ui/checkbox';
import { 
  Eye, 
  CheckCircle, 
  XCircle, 
  Clock, 
  AlertTriangle,
  Filter,
  Search,
  MoreHorizontal,
  User,
  Calendar,
  TrendingUp,
  Brain
} from 'lucide-react';
import { tokenManager, fetchWithTenant } from '@/lib/api';
import { aiOperations } from '@/lib/aiClient';

interface ReviewItem {
  id: string;
  match_id: string;
  transaction: {
    id: string;
    reference_no: string;
    amount: number;
    date: string;
    description: string;
  };
  matched_to: string;
  confidence_score: number;
  ai_reasoning: string;
  decision: 'PENDING' | 'APPROVE' | 'REJECT';
  reviewer?: {
    id: string;
    name: string;
    email: string;
  };
  created_at: string;
  days_in_queue: number;
  is_high_priority: boolean;
}

interface ReviewStats {
  total_items: number;
  pending_items: number;
  approved_items: number;
  rejected_items: number;
  assigned_items: number;
  unassigned_items: number;
  high_priority_items: number;
  average_days_in_queue: number;
}

export default function ReviewQueuePage() {
  const router = useRouter();
  const [reviewItems, setReviewItems] = useState<ReviewItem[]>([]);
  const [stats, setStats] = useState<ReviewStats | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedItems, setSelectedItems] = useState<string[]>([]);
  const [filter, setFilter] = useState<'all' | 'pending' | 'high_priority' | 'assigned_to_me'>('all');
  const [isProcessing, setIsProcessing] = useState(false);

  useEffect(() => {
    if (!tokenManager.isAuthenticated()) {
      router.push('/auth/login');
      return;
    }

    fetchReviewData();
  }, [router, filter]);

  const fetchReviewData = async () => {
    try {
      // Mock data for demonstration - replace with actual API calls
      const mockReviewItems: ReviewItem[] = [
        {
          id: 'review-1',
          match_id: 'match-1',
          transaction: {
            id: 'tx-1',
            reference_no: 'TXN-001',
            amount: 1500.00,
            date: '2024-01-15',
            description: 'Office supplies purchase'
          },
          matched_to: 'INV-001',
          confidence_score: 0.65,
          ai_reasoning: 'Amount matches but description similarity is low (0.65)',
          decision: 'PENDING',
          created_at: '2024-01-15T10:00:00Z',
          days_in_queue: 2,
          is_high_priority: false
        },
        {
          id: 'review-2',
          match_id: 'match-2',
          transaction: {
            id: 'tx-2',
            reference_no: 'TXN-002',
            amount: 2500.00,
            date: '2024-01-16',
            description: 'Software license renewal'
          },
          matched_to: 'INV-002',
          confidence_score: 0.45,
          ai_reasoning: 'Low confidence match due to date discrepancy and amount variance',
          decision: 'PENDING',
          created_at: '2024-01-14T09:30:00Z',
          days_in_queue: 3,
          is_high_priority: true
        }
      ];

      const mockStats: ReviewStats = {
        total_items: 15,
        pending_items: 8,
        approved_items: 5,
        rejected_items: 2,
        assigned_items: 6,
        unassigned_items: 9,
        high_priority_items: 3,
        average_days_in_queue: 2.5
      };

      setReviewItems(mockReviewItems);
      setStats(mockStats);
    } catch (err: any) {
      setError('Failed to load review queue data');
    } finally {
      setIsLoading(false);
    }
  };

  const handleApprove = async (itemId: string) => {
    setIsProcessing(true);
    try {
      // Call API to approve the match
      await fetchWithTenant(`/reconciliation/review-queue/${itemId}/approve/`, {
        method: 'POST'
      });
      
      // Update local state
      setReviewItems(prev => prev.map(item => 
        item.id === itemId 
          ? { ...item, decision: 'APPROVE' as const }
          : item
      ));
    } catch (err: any) {
      setError('Failed to approve match: ' + err.message);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleReject = async (itemId: string) => {
    setIsProcessing(true);
    try {
      // Call API to reject the match
      await fetchWithTenant(`/reconciliation/review-queue/${itemId}/reject/`, {
        method: 'POST'
      });
      
      // Update local state
      setReviewItems(prev => prev.map(item => 
        item.id === itemId 
          ? { ...item, decision: 'REJECT' as const }
          : item
      ));
    } catch (err: any) {
      setError('Failed to reject match: ' + err.message);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleBulkAction = async (action: 'APPROVE' | 'REJECT') => {
    if (selectedItems.length === 0) return;
    
    setIsProcessing(true);
    try {
      await fetchWithTenant('/reconciliation/review-queue/bulk_action/', {
        method: 'POST',
        body: JSON.stringify({
          review_items: selectedItems,
          action: action
        })
      });
      
      // Update local state
      setReviewItems(prev => prev.map(item => 
        selectedItems.includes(item.id)
          ? { ...item, decision: action as any }
          : item
      ));
      
      setSelectedItems([]);
    } catch (err: any) {
      setError(`Failed to ${action.toLowerCase()} items: ` + err.message);
    } finally {
      setIsProcessing(false);
    }
  };

  const getConfidenceColor = (score: number) => {
    if (score >= 0.8) return 'bg-green-100 text-green-800';
    if (score >= 0.6) return 'bg-yellow-100 text-yellow-800';
    return 'bg-red-100 text-red-800';
  };

  const getConfidenceLevel = (score: number) => {
    if (score >= 0.8) return 'High';
    if (score >= 0.6) return 'Medium';
    return 'Low';
  };

  const filteredItems = reviewItems.filter(item => {
    switch (filter) {
      case 'pending': return item.decision === 'PENDING';
      case 'high_priority': return item.is_high_priority;
      case 'assigned_to_me': return item.reviewer?.id === 'current-user';
      default: return true;
    }
  });

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-gray-900 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading review queue...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Review Queue</h1>
          <p className="text-gray-600">Review AI-generated matches that need human validation</p>
        </div>
        <div className="flex space-x-2">
          <Button variant="outline" onClick={() => router.push('/modules/reconciliation')}>
            <Eye className="mr-2 h-4 w-4" />
            Back to Reconciliation
          </Button>
        </div>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Statistics Cards */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Items</CardTitle>
              <Clock className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.total_items}</div>
              <p className="text-xs text-muted-foreground">
                Items in review queue
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Pending</CardTitle>
              <AlertTriangle className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.pending_items}</div>
              <p className="text-xs text-muted-foreground">
                Awaiting review
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">High Priority</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.high_priority_items}</div>
              <p className="text-xs text-muted-foreground">
                Require immediate attention
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Avg. Days</CardTitle>
              <Calendar className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.average_days_in_queue}</div>
              <p className="text-xs text-muted-foreground">
                Days in queue
              </p>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Filters and Bulk Actions */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Review Items</CardTitle>
              <CardDescription>AI-generated matches requiring human validation</CardDescription>
            </div>
            <div className="flex items-center space-x-2">
              <select 
                value={filter} 
                onChange={(e) => setFilter(e.target.value as any)}
                className="px-3 py-2 border rounded-md"
              >
                <option value="all">All Items</option>
                <option value="pending">Pending</option>
                <option value="high_priority">High Priority</option>
                <option value="assigned_to_me">Assigned to Me</option>
              </select>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {selectedItems.length > 0 && (
            <div className="mb-4 p-4 bg-blue-50 rounded-lg">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">
                  {selectedItems.length} item(s) selected
                </span>
                <div className="flex space-x-2">
                  <Button 
                    size="sm" 
                    onClick={() => handleBulkAction('APPROVE')}
                    disabled={isProcessing}
                  >
                    <CheckCircle className="mr-2 h-3 w-3" />
                    Approve All
                  </Button>
                  <Button 
                    size="sm" 
                    variant="destructive"
                    onClick={() => handleBulkAction('REJECT')}
                    disabled={isProcessing}
                  >
                    <XCircle className="mr-2 h-3 w-3" />
                    Reject All
                  </Button>
                </div>
              </div>
            </div>
          )}

          <div className="space-y-4">
            {filteredItems.map((item) => (
              <div key={item.id} className="border rounded-lg p-4">
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-4">
                    <Checkbox
                      checked={selectedItems.includes(item.id)}
                      onCheckedChange={(checked) => {
                        if (checked) {
                          setSelectedItems(prev => [...prev, item.id]);
                        } else {
                          setSelectedItems(prev => prev.filter(id => id !== item.id));
                        }
                      }}
                    />
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-2">
                        <h3 className="font-semibold">Transaction {item.transaction.reference_no}</h3>
                        <Badge className={getConfidenceColor(item.confidence_score)}>
                          {getConfidenceLevel(item.confidence_score)} Confidence
                        </Badge>
                        {item.is_high_priority && (
                          <Badge variant="destructive">High Priority</Badge>
                        )}
                        {item.days_in_queue > 3 && (
                          <Badge variant="outline">Overdue</Badge>
                        )}
                      </div>
                      
                      <div className="grid grid-cols-2 gap-4 mb-3">
                        <div>
                          <p className="text-sm text-gray-600">Transaction</p>
                          <p className="font-medium">${item.transaction.amount.toLocaleString()}</p>
                          <p className="text-sm text-gray-500">{item.transaction.description}</p>
                        </div>
                        <div>
                          <p className="text-sm text-gray-600">Matched to</p>
                          <p className="font-medium">{item.matched_to}</p>
                          <p className="text-sm text-gray-500">Confidence: {Math.round(item.confidence_score * 100)}%</p>
                        </div>
                      </div>

                      <div className="bg-gray-50 p-3 rounded">
                        <p className="text-sm font-medium text-gray-700 mb-1">AI Reasoning:</p>
                        <p className="text-sm text-gray-600">{item.ai_reasoning}</p>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center space-x-2">
                    {item.decision === 'PENDING' ? (
                      <>
                        <Button
                          size="sm"
                          onClick={() => handleApprove(item.id)}
                          disabled={isProcessing}
                          className="bg-green-600 hover:bg-green-700"
                        >
                          <CheckCircle className="mr-2 h-3 w-3" />
                          Approve
                        </Button>
                        <Button
                          size="sm"
                          variant="destructive"
                          onClick={() => handleReject(item.id)}
                          disabled={isProcessing}
                        >
                          <XCircle className="mr-2 h-3 w-3" />
                          Reject
                        </Button>
                      </>
                    ) : (
                      <Badge className={item.decision === 'APPROVE' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}>
                        {item.decision}
                      </Badge>
                    )}
                  </div>
                </div>
              </div>
            ))}

            {filteredItems.length === 0 && (
              <div className="text-center py-8">
                <Brain className="mx-auto h-12 w-12 text-gray-400" />
                <h3 className="mt-2 text-sm font-medium text-gray-900">No review items</h3>
                <p className="mt-1 text-sm text-gray-500">
                  All AI-generated matches have been reviewed.
                </p>
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
