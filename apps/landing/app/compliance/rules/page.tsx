'use client';

import { useState } from 'react';
import { AuthenticatedHeader } from '@/components/authenticated-header';
import { DashboardSidebar } from '@/components/dashboard-sidebar';
import { TaxRuleForm } from '@/components/tax-rule-form';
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
  Download
} from 'lucide-react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { toast } from 'sonner';

// Types
interface TaxRule {
  id: string;
  jurisdiction: string;
  tax_type: string;
  rate: number;
  effective_date: string;
  expiry_date?: string;
  description: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  tenant_id: string;
}

interface TaxRulesResponse {
  count: number;
  next: string | null;
  previous: string | null;
  results: TaxRule[];
}

// Query keys
const QUERY_KEYS = {
  taxRules: ['compliance', 'tax-rules'] as const,
  taxRulesList: (filters?: any) => [...QUERY_KEYS.taxRules, 'list', filters] as const,
};

// API functions
const fetchTaxRules = async (): Promise<TaxRule[]> => {
  try {
    const response = await api.get<TaxRulesResponse>('/compliance/tax/rules/');
    return response.data.results;
  } catch (error: any) {
    console.error('Failed to fetch tax rules:', error);
    throw new Error(error.message || 'Failed to fetch tax rules');
  }
};

const createTaxRule = async (ruleData: Partial<TaxRule>): Promise<TaxRule> => {
  try {
    const response = await api.post<TaxRule>('/compliance/tax/rules/', ruleData);
    return response.data;
  } catch (error: any) {
    console.error('Failed to create tax rule:', error);
    throw new Error(error.message || 'Failed to create tax rule');
  }
};

const updateTaxRule = async (id: string, ruleData: Partial<TaxRule>): Promise<TaxRule> => {
  try {
    const response = await api.patch<TaxRule>(`/compliance/tax/rules/${id}/`, ruleData);
    return response.data;
  } catch (error: any) {
    console.error('Failed to update tax rule:', error);
    throw new Error(error.message || 'Failed to update tax rule');
  }
};

const deleteTaxRule = async (id: string): Promise<void> => {
  try {
    await api.del(`/compliance/tax/rules/${id}/`);
  } catch (error: any) {
    console.error('Failed to delete tax rule:', error);
    throw new Error(error.message || 'Failed to delete tax rule');
  }
};

// Main Tax Rules Component
export default function TaxRulesPage() {
  const queryClient = useQueryClient();
  const [searchTerm, setSearchTerm] = useState('');
  const [jurisdictionFilter, setJurisdictionFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [selectedRule, setSelectedRule] = useState<TaxRule | null>(null);
  const [isDeleting, setIsDeleting] = useState<string | null>(null);

  // Fetch tax rules with TanStack Query
  const {
    data: taxRules = [],
    isLoading,
    isError,
    error,
    refetch,
    isFetching,
  } = useQuery({
    queryKey: QUERY_KEYS.taxRulesList(),
    queryFn: fetchTaxRules,
    staleTime: 5 * 60 * 1000, // 5 minutes
    gcTime: 10 * 60 * 1000, // 10 minutes
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });

  // Filter tax rules based on search and filters
  const filteredRules = taxRules.filter(rule => {
    const matchesSearch = searchTerm === '' || 
      rule.jurisdiction.toLowerCase().includes(searchTerm.toLowerCase()) ||
      rule.tax_type.toLowerCase().includes(searchTerm.toLowerCase()) ||
      rule.description.toLowerCase().includes(searchTerm.toLowerCase());
    
    const matchesJurisdiction = jurisdictionFilter === '' || rule.jurisdiction === jurisdictionFilter;
    const matchesStatus = statusFilter === '' || 
      (statusFilter === 'active' && rule.is_active) ||
      (statusFilter === 'inactive' && !rule.is_active);
    
    return matchesSearch && matchesJurisdiction && matchesStatus;
  });

  // Handle refresh
  const handleRefresh = async () => {
    try {
      await refetch();
      toast.success('Tax rules refreshed successfully');
    } catch (error) {
      toast.error('Failed to refresh tax rules');
    }
  };

  // Handle add rule
  const handleAddRule = async (ruleData: Partial<TaxRule>) => {
    try {
      await createTaxRule(ruleData);
      await queryClient.invalidateQueries({ queryKey: QUERY_KEYS.taxRules });
      setIsAddModalOpen(false);
      toast.success('Tax rule created successfully');
    } catch (error: any) {
      toast.error(error.message || 'Failed to create tax rule');
    }
  };

  // Handle edit rule
  const handleEditRule = async (ruleData: Partial<TaxRule>) => {
    if (!selectedRule) return;
    
    try {
      await updateTaxRule(selectedRule.id, ruleData);
      await queryClient.invalidateQueries({ queryKey: QUERY_KEYS.taxRules });
      setIsEditModalOpen(false);
      setSelectedRule(null);
      toast.success('Tax rule updated successfully');
    } catch (error: any) {
      toast.error(error.message || 'Failed to update tax rule');
    }
  };

  // Handle delete rule
  const handleDeleteRule = async (id: string) => {
    setIsDeleting(id);
    try {
      await deleteTaxRule(id);
      await queryClient.invalidateQueries({ queryKey: QUERY_KEYS.taxRules });
      toast.success('Tax rule deleted successfully');
    } catch (error: any) {
      toast.error(error.message || 'Failed to delete tax rule');
    } finally {
      setIsDeleting(null);
    }
  };

  // Get unique jurisdictions for filter
  const jurisdictions = [...new Set(taxRules.map(rule => rule.jurisdiction))];

  // Get status badge variant
  const getStatusBadgeVariant = (isActive: boolean) => {
    return isActive ? 'default' : 'secondary';
  };

  // Get status display name
  const getStatusDisplayName = (isActive: boolean) => {
    return isActive ? 'Active' : 'Inactive';
  };

  // Format date
  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  };

  // Format rate
  const formatRate = (rate: number) => {
    return `${(rate * 100).toFixed(2)}%`;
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
                <h1 className="text-3xl font-bold text-gray-900">Tax Rules</h1>
                <p className="text-gray-600 mt-1">
                  Manage tax rules and regulations for different jurisdictions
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
                  Add Rule
                </Button>
              </div>
            </div>

            {/* Statistics Cards */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-gray-500">Total Rules</p>
                      <p className="text-2xl font-bold text-gray-900">{taxRules.length}</p>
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
                      <p className="text-sm font-medium text-gray-500">Active Rules</p>
                      <p className="text-2xl font-bold text-green-600">
                        {taxRules.filter(r => r.is_active).length}
                      </p>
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
                      <p className="text-sm font-medium text-gray-500">Jurisdictions</p>
                      <p className="text-2xl font-bold text-blue-600">{jurisdictions.length}</p>
                    </div>
                    <div className="h-8 w-8 bg-blue-100 rounded-full flex items-center justify-center">
                      <AlertTriangle className="h-4 w-4 text-blue-600" />
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-gray-500">Inactive Rules</p>
                      <p className="text-2xl font-bold text-gray-600">
                        {taxRules.filter(r => !r.is_active).length}
                      </p>
                    </div>
                    <div className="h-8 w-8 bg-gray-100 rounded-full flex items-center justify-center">
                      <AlertTriangle className="h-4 w-4 text-gray-600" />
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
                  Filter tax rules by jurisdiction, status, or search term
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Search</label>
                    <div className="relative">
                      <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                      <Input
                        placeholder="Search rules..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                        className="pl-10"
                      />
                    </div>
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
                    <label className="text-sm font-medium">Status</label>
                    <select
                      value={statusFilter}
                      onChange={(e) => setStatusFilter(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md"
                    >
                      <option value="">All Statuses</option>
                      <option value="active">Active</option>
                      <option value="inactive">Inactive</option>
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
                          setJurisdictionFilter('');
                          setStatusFilter('');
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
                  <p className="text-gray-500">Loading tax rules...</p>
                </div>
              </div>
            )}

            {/* Error State */}
            {isError && (
              <Alert variant="destructive">
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription>
                  {error?.message || 'Failed to load tax rules. Please try again.'}
                </AlertDescription>
              </Alert>
            )}

            {/* Tax Rules Table */}
            {!isLoading && !isError && (
              <Card>
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <div>
                      <CardTitle className="text-lg">Tax Rules</CardTitle>
                      <CardDescription>
                        {filteredRules.length} rules found
                      </CardDescription>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="rounded-md border">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Jurisdiction</TableHead>
                          <TableHead>Tax Type</TableHead>
                          <TableHead>Rate</TableHead>
                          <TableHead>Effective Date</TableHead>
                          <TableHead>Status</TableHead>
                          <TableHead>Description</TableHead>
                          <TableHead className="w-12"></TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {filteredRules.map((rule) => (
                          <TableRow key={rule.id}>
                            <TableCell className="font-medium">
                              {rule.jurisdiction}
                            </TableCell>
                            <TableCell>{rule.tax_type}</TableCell>
                            <TableCell className="font-mono">
                              {formatRate(rule.rate)}
                            </TableCell>
                            <TableCell>{formatDate(rule.effective_date)}</TableCell>
                            <TableCell>
                              <Badge variant={getStatusBadgeVariant(rule.is_active)}>
                                {getStatusDisplayName(rule.is_active)}
                              </Badge>
                            </TableCell>
                            <TableCell className="max-w-xs truncate">
                              {rule.description}
                            </TableCell>
                            <TableCell>
                              <DropdownMenu>
                                <DropdownMenuTrigger asChild>
                                  <Button variant="ghost" size="sm">
                                    <MoreHorizontal className="h-4 w-4" />
                                  </Button>
                                </DropdownMenuTrigger>
                                <DropdownMenuContent align="end">
                                  <DropdownMenuItem onClick={() => {
                                    setSelectedRule(rule);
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
                                    onClick={() => handleDeleteRule(rule.id)}
                                    disabled={isDeleting === rule.id}
                                  >
                                    {isDeleting === rule.id ? (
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
            {!isLoading && !isError && filteredRules.length === 0 && (
              <Card className="text-center py-12">
                <CardContent>
                  <AlertTriangle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <CardTitle className="text-xl mb-2">No tax rules found</CardTitle>
                  <CardDescription className="mb-6">
                    {taxRules.length === 0 
                      ? 'No tax rules available. Create your first tax rule to get started.'
                      : 'No tax rules match your current filters. Try adjusting your search criteria.'
                    }
                  </CardDescription>
                  <Button onClick={() => setIsAddModalOpen(true)}>
                    <Plus className="mr-2 h-4 w-4" />
                    Add First Rule
                  </Button>
                </CardContent>
              </Card>
            )}
          </div>
        </main>
      </div>

      {/* Add Rule Modal */}
      <Dialog open={isAddModalOpen} onOpenChange={setIsAddModalOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Add Tax Rule</DialogTitle>
            <DialogDescription>
              Create a new tax rule for a specific jurisdiction
            </DialogDescription>
          </DialogHeader>
          <TaxRuleForm
            onSubmit={handleAddRule}
            onCancel={() => setIsAddModalOpen(false)}
          />
        </DialogContent>
      </Dialog>

      {/* Edit Rule Modal */}
      <Dialog open={isEditModalOpen} onOpenChange={setIsEditModalOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Edit Tax Rule</DialogTitle>
            <DialogDescription>
              Update the tax rule details
            </DialogDescription>
          </DialogHeader>
          <TaxRuleForm
            initialData={selectedRule}
            onSubmit={handleEditRule}
            onCancel={() => {
              setIsEditModalOpen(false);
              setSelectedRule(null);
            }}
          />
        </DialogContent>
      </Dialog>
    </div>
  );
}
