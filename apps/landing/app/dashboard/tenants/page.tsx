'use client';

import { useState } from 'react';
import { AuthenticatedHeader } from '@/components/authenticated-header';
import { DashboardSidebar } from '@/components/dashboard-sidebar';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { 
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';
import { 
  Building2, 
  Plus, 
  Settings, 
  Users, 
  MoreHorizontal,
  Edit,
  Trash2,
  Check,
  X
} from 'lucide-react';
// import { useTenant, useTenantOperations } from '@/context/TenantContext';
import { api } from '@/lib/api';
import { toast } from 'sonner';

export default function TenantsPage() {
  // const { activeTenant, availableTenants, memberships, isLoading } = useTenant();
  // const { createTenant, updateTenant, inviteMember } = useTenantOperations();
  
  // Mock data for static generation
  const activeTenant = null;
  const availableTenants = [];
  const memberships = [];
  const isLoading = false;
  
  const createTenant = async (data: any) => {
    console.log('Create tenant:', data);
    toast.success('Tenant creation not available in static mode');
  };
  
  const updateTenant = async (id: string, data: any) => {
    console.log('Update tenant:', id, data);
    toast.success('Tenant update not available in static mode');
  };
  
  const inviteMember = async (data: any) => {
    console.log('Invite member:', data);
    toast.success('Member invitation not available in static mode');
  };
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [isInviteDialogOpen, setIsInviteDialogOpen] = useState(false);
  const [selectedTenant, setSelectedTenant] = useState<string | null>(null);
  const [formData, setFormData] = useState({
    name: '',
    slug: '',
    description: '',
  });
  const [inviteData, setInviteData] = useState({
    email: '',
    role: 'member',
  });

  const handleCreateTenant = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await createTenant(formData);
      setIsCreateDialogOpen(false);
      setFormData({ name: '', slug: '', description: '' });
    } catch (error) {
      console.error('Failed to create tenant:', error);
    }
  };

  const handleInviteMember = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedTenant) return;
    
    try {
      await inviteMember(selectedTenant, inviteData.email, inviteData.role);
      setIsInviteDialogOpen(false);
      setInviteData({ email: '', role: 'member' });
      setSelectedTenant(null);
    } catch (error) {
      console.error('Failed to invite member:', error);
    }
  };

  const getTenantInitials = (name: string) => {
    return name
      .split(' ')
      .map(word => word[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  const getRoleBadgeVariant = (role: string) => {
    switch (role) {
      case 'owner': return 'default';
      case 'admin': return 'secondary';
      case 'member': return 'outline';
      case 'viewer': return 'outline';
      default: return 'outline';
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-background">
        <AuthenticatedHeader />
        <div className="flex">
          <DashboardSidebar />
          <main className="flex-1 p-6 w-full">
            <div className="flex items-center justify-center h-64">
              <div className="text-center">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary mx-auto mb-4"></div>
                <p className="text-gray-500">Loading tenants...</p>
              </div>
            </div>
          </main>
        </div>
      </div>
    );
  }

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
                <h1 className="text-3xl font-bold text-gray-900">Tenant Management</h1>
                <p className="text-gray-600 mt-1">Manage your organizations and teams</p>
              </div>
              <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
                <DialogTrigger asChild>
                  <Button>
                    <Plus className="mr-2 h-4 w-4" />
                    Create Tenant
                  </Button>
                </DialogTrigger>
                <DialogContent>
                  <DialogHeader>
                    <DialogTitle>Create New Tenant</DialogTitle>
                    <DialogDescription>
                      Create a new organization or team workspace.
                    </DialogDescription>
                  </DialogHeader>
                  <form onSubmit={handleCreateTenant} className="space-y-4">
                    <div className="space-y-2">
                      <Label htmlFor="name">Tenant Name</Label>
                      <Input
                        id="name"
                        value={formData.name}
                        onChange={(e) => setFormData(prev => ({ ...prev, name: e.target.value }))}
                        placeholder="Enter tenant name"
                        required
                      />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="slug">Slug</Label>
                      <Input
                        id="slug"
                        value={formData.slug}
                        onChange={(e) => setFormData(prev => ({ ...prev, slug: e.target.value }))}
                        placeholder="tenant-slug"
                        required
                      />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="description">Description (Optional)</Label>
                      <Input
                        id="description"
                        value={formData.description}
                        onChange={(e) => setFormData(prev => ({ ...prev, description: e.target.value }))}
                        placeholder="Brief description of this tenant"
                      />
                    </div>
                    <div className="flex justify-end space-x-2">
                      <Button type="button" variant="outline" onClick={() => setIsCreateDialogOpen(false)}>
                        Cancel
                      </Button>
                      <Button type="submit">Create Tenant</Button>
                    </div>
                  </form>
                </DialogContent>
              </Dialog>
            </div>

            {/* Tenants Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {availableTenants.map((tenant) => {
                const membership = memberships.find(m => m.tenant.id === tenant.id);
                const isActive = tenant.id === activeTenant?.id;
                
                return (
                  <Card key={tenant.id} className={`relative ${isActive ? 'ring-2 ring-primary' : ''}`}>
                    {isActive && (
                      <div className="absolute top-2 right-2">
                        <Badge variant="default" className="text-xs">
                          <Check className="mr-1 h-3 w-3" />
                          Active
                        </Badge>
                      </div>
                    )}
                    
                    <CardHeader className="pb-3">
                      <div className="flex items-center space-x-3">
                        <Avatar className="h-10 w-10">
                          <AvatarFallback className="bg-primary text-primary-foreground">
                            {getTenantInitials(tenant.name)}
                          </AvatarFallback>
                        </Avatar>
                        <div className="flex-1 min-w-0">
                          <CardTitle className="text-lg truncate">{tenant.name}</CardTitle>
                          <CardDescription className="truncate">{tenant.slug}</CardDescription>
                        </div>
                      </div>
                    </CardHeader>
                    
                    <CardContent className="space-y-4">
                      {/* Membership Info */}
                      {membership && (
                        <div className="flex items-center justify-between">
                          <span className="text-sm text-gray-500">Your Role</span>
                          <Badge variant={getRoleBadgeVariant(membership.role)}>
                            {membership.role}
                          </Badge>
                        </div>
                      )}
                      
                      {/* Status */}
                      <div className="flex items-center justify-between">
                        <span className="text-sm text-gray-500">Status</span>
                        <Badge variant={tenant.is_active ? 'default' : 'secondary'}>
                          {tenant.is_active ? 'Active' : 'Inactive'}
                        </Badge>
                      </div>
                      
                      {/* Actions */}
                      <div className="flex space-x-2">
                        {!isActive && (
                          <Button
                            variant="outline"
                            size="sm"
                            className="flex-1"
                            onClick={() => api.post('/accounts/active-tenant/', { tenant_id: tenant.id })}
                          >
                            Switch to
                          </Button>
                        )}
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => {
                            setSelectedTenant(tenant.id);
                            setIsInviteDialogOpen(true);
                          }}
                        >
                          <Users className="h-4 w-4" />
                        </Button>
                        <Button variant="outline" size="sm">
                          <Settings className="h-4 w-4" />
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                );
              })}
            </div>

            {/* Empty State */}
            {availableTenants.length === 0 && (
              <Card className="text-center py-12">
                <CardContent>
                  <Building2 className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <CardTitle className="text-xl mb-2">No Tenants Found</CardTitle>
                  <CardDescription className="mb-6">
                    You don't have access to any tenants yet. Create one to get started.
                  </CardDescription>
                  <Button onClick={() => setIsCreateDialogOpen(true)}>
                    <Plus className="mr-2 h-4 w-4" />
                    Create Your First Tenant
                  </Button>
                </CardContent>
              </Card>
            )}
          </div>
        </main>
      </div>

      {/* Invite Member Dialog */}
      <Dialog open={isInviteDialogOpen} onOpenChange={setIsInviteDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Invite Member</DialogTitle>
            <DialogDescription>
              Invite a new member to join this tenant.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleInviteMember} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="email">Email Address</Label>
              <Input
                id="email"
                type="email"
                value={inviteData.email}
                onChange={(e) => setInviteData(prev => ({ ...prev, email: e.target.value }))}
                placeholder="member@example.com"
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="role">Role</Label>
              <select
                id="role"
                value={inviteData.role}
                onChange={(e) => setInviteData(prev => ({ ...prev, role: e.target.value }))}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              >
                <option value="viewer">Viewer</option>
                <option value="member">Member</option>
                <option value="admin">Admin</option>
              </select>
            </div>
            <div className="flex justify-end space-x-2">
              <Button type="button" variant="outline" onClick={() => setIsInviteDialogOpen(false)}>
                Cancel
              </Button>
              <Button type="submit">Send Invitation</Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
}
