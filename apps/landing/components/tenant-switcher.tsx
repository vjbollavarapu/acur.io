'use client';

import { useState } from 'react';
import { Button } from '@/components/ui/button';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { 
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { 
  Building2, 
  ChevronDown, 
  Plus, 
  Settings, 
  Users,
  Loader2,
  Check
} from 'lucide-react';
import { useTenant, useTenantOperations } from '@/context/TenantContext';
import { useRouter } from 'next/navigation';

interface TenantSwitcherProps {
  variant?: 'default' | 'compact' | 'dropdown';
  showCreateButton?: boolean;
  className?: string;
}

export function TenantSwitcher({ 
  variant = 'default', 
  showCreateButton = true,
  className = '' 
}: TenantSwitcherProps) {
  const { activeTenant, availableTenants, isLoading, switchTenant } = useTenant();
  const { createTenant } = useTenantOperations();
  const router = useRouter();
  const [isCreating, setIsCreating] = useState(false);

  const handleTenantSwitch = async (tenantId: string) => {
    if (tenantId === activeTenant?.id) return;
    await switchTenant(tenantId);
  };

  const handleCreateTenant = async () => {
    setIsCreating(true);
    try {
      const tenantName = prompt('Enter tenant name:');
      if (!tenantName) return;

      const newTenant = await createTenant({
        name: tenantName,
        slug: tenantName.toLowerCase().replace(/\s+/g, '-'),
      });

      // Switch to the new tenant
      await switchTenant(newTenant.id);
    } catch (error) {
      console.error('Failed to create tenant:', error);
    } finally {
      setIsCreating(false);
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

  if (isLoading) {
    return (
      <div className={`flex items-center space-x-2 ${className}`}>
        <Loader2 className="h-4 w-4 animate-spin" />
        <span className="text-sm text-gray-500">Loading tenants...</span>
      </div>
    );
  }

  if (availableTenants.length === 0) {
    return (
      <div className={`flex items-center space-x-2 ${className}`}>
        <Building2 className="h-4 w-4 text-gray-400" />
        <span className="text-sm text-gray-500">No tenants available</span>
        {showCreateButton && (
          <Button
            variant="outline"
            size="sm"
            onClick={handleCreateTenant}
            disabled={isCreating}
          >
            {isCreating ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Plus className="h-4 w-4" />
            )}
            Create
          </Button>
        )}
      </div>
    );
  }

  if (variant === 'compact') {
    return (
      <div className={`flex items-center space-x-2 ${className}`}>
        <Building2 className="h-4 w-4 text-gray-500" />
        <span className="text-sm font-medium text-gray-900">
          {activeTenant?.name || 'Select Tenant'}
        </span>
        <ChevronDown className="h-4 w-4 text-gray-400" />
      </div>
    );
  }

  if (variant === 'dropdown') {
    return (
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button variant="ghost" className="flex items-center space-x-2 px-3 py-2">
            <Avatar className="h-6 w-6">
              <AvatarFallback className="bg-primary text-primary-foreground text-xs">
                {activeTenant ? getTenantInitials(activeTenant.name) : 'T'}
              </AvatarFallback>
            </Avatar>
            <div className="flex flex-col items-start">
              <span className="text-sm font-medium">
                {activeTenant?.name || 'Select Tenant'}
              </span>
              <span className="text-xs text-gray-500">Switch tenant</span>
            </div>
            <ChevronDown className="h-4 w-4 text-gray-500" />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="start" className="w-64">
          <DropdownMenuLabel>Available Tenants</DropdownMenuLabel>
          <DropdownMenuSeparator />
          {availableTenants.map((tenant) => (
            <DropdownMenuItem
              key={tenant.id}
              onClick={() => handleTenantSwitch(tenant.id)}
              className="flex items-center justify-between"
            >
              <div className="flex items-center space-x-2">
                <Avatar className="h-6 w-6">
                  <AvatarFallback className="bg-primary text-primary-foreground text-xs">
                    {getTenantInitials(tenant.name)}
                  </AvatarFallback>
                </Avatar>
                <div className="flex flex-col">
                  <span className="text-sm font-medium">{tenant.name}</span>
                  <span className="text-xs text-gray-500">{tenant.slug}</span>
                </div>
              </div>
              {tenant.id === activeTenant?.id && (
                <Check className="h-4 w-4 text-primary" />
              )}
            </DropdownMenuItem>
          ))}
          {showCreateButton && (
            <>
              <DropdownMenuSeparator />
              <DropdownMenuItem onClick={handleCreateTenant} disabled={isCreating}>
                <Plus className="mr-2 h-4 w-4" />
                Create New Tenant
              </DropdownMenuItem>
            </>
          )}
        </DropdownMenuContent>
      </DropdownMenu>
    );
  }

  // Default variant
  return (
    <div className={`flex items-center space-x-2 ${className}`}>
      <Building2 className="h-4 w-4 text-gray-500" />
      <Select
        value={activeTenant?.id || ''}
        onValueChange={handleTenantSwitch}
        disabled={isLoading}
      >
        <SelectTrigger className="w-48">
          <SelectValue placeholder="Select tenant">
            {activeTenant && (
              <div className="flex items-center space-x-2">
                <Avatar className="h-5 w-5">
                  <AvatarFallback className="bg-primary text-primary-foreground text-xs">
                    {getTenantInitials(activeTenant.name)}
                  </AvatarFallback>
                </Avatar>
                <span className="text-sm font-medium">{activeTenant.name}</span>
              </div>
            )}
          </SelectValue>
        </SelectTrigger>
        <SelectContent>
          {availableTenants.map((tenant) => (
            <SelectItem key={tenant.id} value={tenant.id}>
              <div className="flex items-center space-x-2">
                <Avatar className="h-5 w-5">
                  <AvatarFallback className="bg-primary text-primary-foreground text-xs">
                    {getTenantInitials(tenant.name)}
                  </AvatarFallback>
                </Avatar>
                <div className="flex flex-col">
                  <span className="text-sm font-medium">{tenant.name}</span>
                  <span className="text-xs text-gray-500">{tenant.slug}</span>
                </div>
                {tenant.id === activeTenant?.id && (
                  <Check className="h-4 w-4 text-primary ml-auto" />
                )}
              </div>
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      
      {showCreateButton && (
        <Button
          variant="outline"
          size="sm"
          onClick={handleCreateTenant}
          disabled={isCreating}
        >
          {isCreating ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <Plus className="h-4 w-4" />
          )}
        </Button>
      )}
    </div>
  );
}

// Compact tenant display component
export function TenantDisplay({ className = '' }: { className?: string }) {
  const { activeTenant } = useTenant();

  if (!activeTenant) {
    return (
      <div className={`flex items-center space-x-2 text-gray-500 ${className}`}>
        <Building2 className="h-4 w-4" />
        <span className="text-sm">No tenant selected</span>
      </div>
    );
  }

  return (
    <div className={`flex items-center space-x-2 ${className}`}>
      <Avatar className="h-6 w-6">
        <AvatarFallback className="bg-primary text-primary-foreground text-xs">
          {activeTenant.name
            .split(' ')
            .map(word => word[0])
            .join('')
            .toUpperCase()
            .slice(0, 2)}
        </AvatarFallback>
      </Avatar>
      <div className="flex flex-col">
        <span className="text-sm font-medium">{activeTenant.name}</span>
        <span className="text-xs text-gray-500">{activeTenant.slug}</span>
      </div>
    </div>
  );
}