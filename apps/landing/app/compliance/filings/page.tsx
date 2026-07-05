'use client';

import { useState } from 'react';
import { AuthenticatedHeader } from '@/components/authenticated-header';
import { DashboardSidebar } from '@/components/dashboard-sidebar';
import { TaxFilingForm } from '@/components/tax-filing-form';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { 
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { 
  RefreshCw, 
  Search, 
  Plus, 
  MoreHorizontal,
  Edit,
  Trash2,
  Eye,
  CheckCircle,
  AlertTriangle,
  Loader2,
  Filter,
  Download,
  Send,
  Calendar,
  DollarSign
} from 'lucide-react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { toast } from 'sonner';

// Types
interface TaxFiling {
  id: string;
  period: string;
  jurisdiction: string;
  tax_type: string;
  liability_amount: string;
  status: 'draft' | 'submitted' | 'approved' | 'rejected';
  due_date: string;
  submitted_date?: string;
  description?: string;
  created_at: string;
  updated_at: string;
  tenant_id: string;
}

interface TaxFilingsResponse {
  count: number;
  next: string | null;
  previous: string | null;
  results: TaxFiling[];
}

// Query keys
const QUERY_KEYS = {
  taxFilings: ['compliance', 'tax-filings'] as const,
  taxFilingsList: (filters?: any) => [...QUERY_KEYS.taxFilings, 'list', filters] as const,
};

// API functions
const fetchTaxFilings = async (): Promise<TaxFiling[]> => {
  try {
    const response = await api.get<TaxFilingsResponse>('/compliance/tax/filings/');
    return response.data.results;
  } catch (error: any) {
    console.error('Failed to fetch tax filings:', error);
    throw new Error(error.message || 'Failed to fetch tax filings');
  }
};

const createTaxFiling = async (filingData: Partial<TaxFiling>): Promise<TaxFiling> => {
  try {
    const response = await api.post<TaxFiling>('/compliance/tax/filings/', filingData);
    return response.data;
  } catch (error: any) {
    console.error('Failed to create tax filing:', error);
    throw new Error(error.message || 'Failed to create tax filing');
  }
};

const updateTaxFiling = async (id: string, filingData: Partial<TaxFiling>): Promise<TaxFiling> => {
  try {
    const response = await api.patch<TaxFiling>(`/compliance/tax/filings/${id}/`, filingData);
    return response.data;
  } catch (error: any) {
    console.error('Failed to update tax filing:', error);
    throw new Error(error.message || 'Failed to update tax filing');
  }
};

const submitTaxFiling = async (id: string): Promise<TaxFiling> => {
  try {
    const response = await api.patch<TaxFiling>(`/compliance/tax/filings/${id}/submit/`, {
      status: 'submitted'
    });
    return response.data;
  } catch (error: any) {
    console.error('Failed to submit tax filing:', error);
    throw new Error(error.message || 'Failed to submit tax filing');
  }
};

const deleteTaxFiling = async (id: string): Promise<void> => {
  try {
    await api.del(`/compliance/tax/filings/${id}/`);
  } catch (error: any) {
    console.error('Failed to delete tax filing:', error);
    throw new Error(error.message || 'Failed to delete tax filing');
  }
};

// Main Tax Filings Component
export default function TaxFilingsPage() {
  const queryClient = useQueryClient();
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [jurisdictionFilter, setJurisdictionFilter] = useState('');
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [selectedFiling, setSelectedFiling] = useState<TaxFiling | null>(null);
  const [isSubmitting, setIsSubmitting] = useState<string | null>(null);
  const [isDeleting, setIsDeleting] = useState<string | null>(null);

  // Fetch tax filings with TanStack Query
  const {
    data: taxFilings = [],
    isLoading,
    isError,
    error,
    refetch,
    isFetching,
  } = useQuery({
    queryKey: QUERY_KEYS.taxFilingsList(),
    queryFn: fetchTaxFilings,
    staleTime: 2 * 60 * 1000, // 2 minutes
    gcTime: 5 * 60 * 1000, // 5 minutes
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });

  // Filter tax filings based on search and filters
  const filteredFilings = taxFilings.filter(filing => {
    const matchesSearch = searchTerm === '' || 
      filing.period.toLowerCase().includes(searchTerm.toLowerCase()) ||
      filing.jurisdiction.toLowerCase().includes(searchTerm.toLowerCase()) ||
      filing.tax_type.toLowerCase().includes(searchTerm.toLowerCase()) ||
      filing.description?.toLowerCase().includes(searchTerm.toLowerCase());
    
    const matchesStatus = statusFilter === '' || filing.status === statusFilter;
    const matchesJurisdiction = jurisdictionFilter === '' || filing.jurisdiction === jurisdictionFilter;
    
    return matchesSearch && matchesStatus && matchesJurisdiction;
  });

  // Handle refresh
  const handleRefresh = async () => {
    try {
      await refetch();
      toast.success('Tax filings refreshed successfully');
    } catch (error) {
      toast.error('Failed to refresh tax filings');
    }
  };

  // Handle add filing
  const handleAddFiling = async (filingData: Partial<TaxFiling>) => {
    try {
      await createTaxFiling(filingData);
      await queryClient.invalidateQueries({ queryKey: QUERY_KEYS.taxFilings });
      setIsAddModalOpen(false);
      toast.success('Tax filing created successfully');
    } catch (error: any) {
      toast.error(error.message || 'Failed to create tax filing');
    }
  };

  // Handle edit filing
  const handleEditFiling = async (filingData: Partial<TaxFiling>) => {
    if (!selectedFiling) return;
    
    try {
      await updateTaxFiling(selectedFiling.id, filingData);
      await queryClient.invalidateQueries({ queryKey: QUERY_KEYS.taxFilings });
      setIsEditModalOpen(false);
      setSelectedFiling(null);
      toast.success('Tax filing updated successfully');
    } catch (error: any) {
      toast.error(error.message || 'Failed to update tax filing');
    }
  };

  // Handle submit filing
  const handleSubmitFiling = async (id: string) => {
    setIsSubmitting(id);
    try {
      await submitTaxFiling(id);
      await queryClient.invalidateQueries({ queryKey: QUERY_KEYS.taxFilings });
      toast.success('Tax filing submitted successfully');
    } catch (error: any) {
      toast.error(error.message || 'Failed to submit tax filing');
    } finally {
      setIsSubmitting(null);
    }
  };

  // Handle delete filing
  const handleDeleteFiling = async (id: string) => {
    setIsDeleting(id);
    try {
      await deleteTaxFiling(id);
      await queryClient.invalidateQueries({ queryKey: QUERY_KEYS.taxFilings });
      toast.success('Tax filing deleted successfully');
    } catch (error: any) {
      toast.error(error.message || 'Failed to delete tax filing');
    } finally {
      setIsDeleting(null);
    }
  };

  // Get unique jurisdictions for filter
  const jurisdictions = [...new Set(taxFilings.map(filing => filing.jurisdiction))];

  // Get status badge variant
  const getStatusBadgeVariant = (status: string) => {
    switch (status) {
      case 'submitted': return 'default';
      case 'approved': return 'default';
      case 'draft': return 'secondary';
      case 'rejected': return 'destructive';
      default: return 'outline';
    }
  };

  // Get status display name
  const getStatusDisplayName = (status: string) => {
    switch (status) {
      case 'draft': return 'Draft';
      case 'submitted': return 'Submitted';
      case 'approved': return 'Approved';
      case 'rejected': return 'Rejected';
      default: return status;
    }
  };

  // Get status icon
  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'submitted': return <CheckCircle className="h-4 w-4 text-green-600" />;
      case 'approved': return <CheckCircle className="h-4 w-4 text-green-600" />;
      case 'draft': return <AlertTriangle className="h-4 w-4 text-yellow-600" />;
      case 'rejected': return <AlertTriangle className="h-4 w-4 text-red-600" />;
      default: return <AlertTriangle className="h-4 w-4 text-gray-600" />;
    }
  };

  // Format date
  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  };

  // Format amount
  const formatAmount = (amount: string) => {
    const numAmount = parseFloat(amount);
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(numAmount);
  };

  // Calculate statistics
  const stats = {
    total: taxFilings.length,
    draft: taxFilings.filter(f => f.status === 'draft').length,
    submitted: taxFilings.filter(f => f.status === 'submitted').length,
    approved: taxFilings.filter(f => f.status === 'approved').length,
    rejected: taxFilings.filter(f => f.status === 'rejected').length,
    totalLiability: taxFilings.reduce((sum, f) => sum + parseFloat(f.liability_amount), 0),
  };

  return (
    <div className="min-h-screen bg-background">
      <AuthenticatedHeader />
      <div className="flex">
        <DashboardSidebar />
        <main className="flex-1 p-6 w-full">
          <div className="w-full space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
              <div>
                <h1 className="text-3xl font-bold text-gray-900">Tax Filings</h1>
                <p className="text-gray-600 mt-1">
                  Manage tax filings and submissions for different jurisdictions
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
                <Button onClick={() => setIsAddModalOpen(true)}>
                  <Plus className="mr-2 h-4 w-4" />
                  Add Filing
                </Button>
              </div>
            </div>

            {/* Statistics Cards */}
            <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-gray-500">Total Filings</p>
                      <p className="text-2xl font-bold text-gray-900">{stats.total}</p>
                    </div>
                    <div className="h-8 w-8 bg-blue-100 rounded-full flex items-center justify-center">
                      <Calendar className="h-4 w-4 text-blue-600" />
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-gray-500">Draft</p>
                      <p className="text-2xl font-bold text-yellow-600">{stats.draft}</p>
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
                      <p className="text-sm font-medium text-gray-500">Submitted</p>
                      <p className="text-2xl font-bold text-blue-600">{stats.submitted}</p>
                    </div>
                    <div className="h-8 w-8 bg-blue-100 rounded-full flex items-center justify-center">
                      <Send className="h-4 w-4 text-blue-600" />
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-gray-500">Approved</p>
                      <p className="text-2xl font-bold text-green-600">{stats.approved}</p>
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
                      <p className="text-sm font-medium text-gray-500">Total Liability</p>
                      <p className="text-2xl font-bold text-gray-900">
                        {formatAmount(stats.totalLiability.toString())}
                      </p>
                    </div>
                    <div className="h-8 w-8 bg-gray-100 rounded-full flex items-center justify-center">
                      <DollarSign className="h-4 w-4 text-gray-600" />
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
                  Filter tax filings by status, jurisdiction, or search term
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Search</label>
                    <div className="relative">
                      <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                      <Input
                        placeholder="Search filings..."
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
                      <option value="draft">Draft</option>
                      <option value="submitted">Submitted</option>
                      <option value="approved">Approved</option>
                      <option value="rejected">Rejected</option>
                    </select>
                  </div>
                  
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Jurisdiction</label>
                    <select
                      value={jurisdictionFilter}
                      onChange={(e) => setJurisdictionFilter(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md"
                    >
                      <option value="">All Jurisdictions</option>
                      {jurisdictions.map(jurisdiction => (
                        <option key={jurisdiction} value={jurisdiction}>
                          {jurisdiction}
                        </option>
                      ))}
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
                          setJurisdictionFilter('');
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
                  <p className="text-gray-500">Loading tax filings...</p>
                </div>
              </div>
            )}

            {/* Error State */}
            {isError && (
              <Alert variant="destructive">
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription>
                  {error?.message || 'Failed to load tax filings. Please try again.'}
                </AlertDescription>
              </Alert>
            )}

            {/* Tax Filings Table */}
            {!isLoading && !isError && (
              <Card>
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <div>
                      <CardTitle className="text-lg">Tax Filings</CardTitle>
                      <CardDescription>
                        {filteredFilings.length} filings found
                      </CardDescription>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="rounded-md border">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Period</TableHead>
                          <TableHead>Jurisdiction</TableHead>
                          <TableHead>Tax Type</TableHead>
                          <TableHead>Liability</TableHead>
                          <TableHead>Due Date</TableHead>
                          <TableHead>Status</TableHead>
                          <TableHead>Description</TableHead>
                          <TableHead className="w-12"></TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {filteredFilings.map((filing) => (
                          <TableRow key={filing.id}>
                            <TableCell className="font-medium">
                              {filing.period}
                            </TableCell>
                            <TableCell>{filing.jurisdiction}</TableCell>
                            <TableCell>{filing.tax_type}</TableCell>
                            <TableCell className="font-mono">
                              {formatAmount(filing.liability_amount)}
                            </TableCell>
                            <TableCell>{formatDate(filing.due_date)}</TableCell>
                            <TableCell>
                              <div className="flex items-center space-x-2">
                                {getStatusIcon(filing.status)}
                                <Badge variant={getStatusBadgeVariant(filing.status)}>
                                  {getStatusDisplayName(filing.status)}
                                </Badge>
                              </div>
                            </TableCell>
                            <TableCell className="max-w-xs truncate">
                              {filing.description || 'No description'}
                            </TableCell>
                            <TableCell>
                              <DropdownMenu>
                                <DropdownMenuTrigger asChild>
                                  <Button variant="ghost" size="sm">
                                    <MoreHorizontal className="h-4 w-4" />
                                  </Button>
                                </DropdownMenuTrigger>
                                <DropdownMenuContent align="end">
                                  {filing.status === 'draft' && (
                                    <DropdownMenuItem 
                                      onClick={() => handleSubmitFiling(filing.id)}
                                      disabled={isSubmitting === filing.id}
                                    >
                                      {isSubmitting === filing.id ? (
                                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                                      ) : (
                                        <Send className="mr-2 h-4 w-4" />
                                      )}
                                      Submit Filing
                                    </DropdownMenuItem>
                                  )}
                                  <DropdownMenuItem onClick={() => {
                                    setSelectedFiling(filing);
                                    setIsEditModalOpen(true);
                                  }}>
                                    <Edit className="mr-2 h-4 w-4" />
                                    Edit
                                  </DropdownMenuItem>
                                  <DropdownMenuItem>
                                    <Eye className="mr-2 h-4 w-4" />
                                    View Details
                                  </DropdownMenuItem>
                                  <DropdownMenuItem 
                                    className="text-red-600"
                                    onClick={() => handleDeleteFiling(filing.id)}
                                    disabled={isDeleting === filing.id}
                                  >
                                    {isDeleting === filing.id ? (
                                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                                    ) : (
                                      <Trash2 className="mr-2 h-4 w-4" />
                                    )}
                                    Delete
                                  </DropdownMenuItem>
                                </DropdownMenuContent>
                              </DropdownMenu>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Empty State */}
            {!isLoading && !isError && filteredFilings.length === 0 && (
              <Card className="text-center py-12">
                <CardContent>
                  <AlertTriangle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <CardTitle className="text-xl mb-2">No tax filings found</CardTitle>
                  <CardDescription className="mb-6">
                    {taxFilings.length === 0 
                      ? 'No tax filings available. Create your first tax filing to get started.'
                      : 'No tax filings match your current filters. Try adjusting your search criteria.'
                    }
                  </CardDescription>
                  <Button onClick={() => setIsAddModalOpen(true)}>
                    <Plus className="mr-2 h-4 w-4" />
                    Add First Filing
                  </Button>
                </CardContent>
              </Card>
            )}
          </div>
        </main>
      </div>

      {/* Add Filing Modal */}
      <Dialog open={isAddModalOpen} onOpenChange={setIsAddModalOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Add Tax Filing</DialogTitle>
            <DialogDescription>
              Create a new tax filing for a specific period and jurisdiction
            </DialogDescription>
          </DialogHeader>
          <TaxFilingForm
            onSubmit={handleAddFiling}
            onCancel={() => setIsAddModalOpen(false)}
          />
        </DialogContent>
      </Dialog>

      {/* Edit Filing Modal */}
      <Dialog open={isEditModalOpen} onOpenChange={setIsEditModalOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Edit Tax Filing</DialogTitle>
            <DialogDescription>
              Update the tax filing details
            </DialogDescription>
          </DialogHeader>
          <TaxFilingForm
            initialData={selectedFiling}
            onSubmit={handleEditFiling}
            onCancel={() => {
              setIsEditModalOpen(false);
              setSelectedFiling(null);
            }}
          />
        </DialogContent>
      </Dialog>
    </div>
  );
}
