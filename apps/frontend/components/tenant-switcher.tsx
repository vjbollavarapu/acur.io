"use client"

import { useState } from "react"
import { useTenant } from "@/lib/tenant-context"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { 
  Building2, 
  ChevronDown, 
  Check, 
  RefreshCw,
  Plus,
  Settings
} from "lucide-react"
import Link from "next/link"

export function TenantSwitcher() {
  const { activeTenant, tenants, isLoading, switchTenant, refreshTenants } = useTenant()
  const [isRefreshing, setIsRefreshing] = useState(false)

  const handleSwitchTenant = (tenantId: string) => {
    switchTenant(tenantId)
  }

  const handleRefresh = async () => {
    setIsRefreshing(true)
    try {
      await refreshTenants()
    } finally {
      setIsRefreshing(false)
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center gap-2">
        <Skeleton className="h-8 w-8 rounded" />
        <Skeleton className="h-4 w-24" />
        <Skeleton className="h-4 w-4" />
      </div>
    )
  }

  // Hide switcher if user has only one or no memberships
  if (!activeTenant || tenants.length <= 1) {
    if (!activeTenant) {
      return (
        <Button variant="outline" size="sm" asChild>
          <Link href="/auth/register">
            <Plus className="h-4 w-4 mr-2" />
            Join Organization
          </Link>
        </Button>
      )
    }
    
    // Show just the tenant name without dropdown if only one membership
    return (
      <div className="flex items-center gap-2 px-3 py-2 rounded-md bg-muted/50">
        <div className="h-8 w-8 rounded bg-blue-100 flex items-center justify-center">
          <Building2 className="h-4 w-4 text-blue-600" />
        </div>
        <div className="min-w-0">
          <p className="text-sm font-medium truncate">
            {activeTenant.name}
          </p>
          <p className="text-xs text-muted-foreground truncate">
            {activeTenant.role} • {activeTenant.plan}
          </p>
        </div>
      </div>
    )
  }

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button 
          variant="outline" 
          className="gap-2 min-w-0 max-w-48"
        >
          <div className="flex items-center gap-2 min-w-0">
            <div className="h-6 w-6 rounded bg-blue-100 flex items-center justify-center flex-shrink-0">
              <Building2 className="h-3 w-3 text-blue-600" />
            </div>
            <div className="min-w-0 flex-1 text-left">
              <p className="text-sm font-medium truncate">
                {activeTenant.name}
              </p>
              <p className="text-xs text-muted-foreground truncate">
                {activeTenant.role}
              </p>
            </div>
            {activeTenant.is_primary && (
              <Badge variant="secondary" className="text-xs">
                Primary
              </Badge>
            )}
          </div>
          <ChevronDown className="h-4 w-4 flex-shrink-0" />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="start" className="w-64">
        <DropdownMenuLabel className="flex items-center justify-between">
          <span>Switch Organization</span>
          <Button
            variant="ghost"
            size="icon"
            className="h-6 w-6"
            onClick={handleRefresh}
            disabled={isRefreshing}
          >
            <RefreshCw className={`h-3 w-3 ${isRefreshing ? 'animate-spin' : ''}`} />
          </Button>
        </DropdownMenuLabel>
        <DropdownMenuSeparator />
        
        {tenants.map((tenant) => (
          <DropdownMenuItem
            key={tenant.id}
            onClick={() => handleSwitchTenant(tenant.id)}
            className="flex items-center justify-between p-3"
          >
            <div className="flex items-center gap-3 min-w-0 flex-1">
              <div className="h-8 w-8 rounded bg-blue-100 flex items-center justify-center flex-shrink-0">
                <Building2 className="h-4 w-4 text-blue-600" />
              </div>
              <div className="min-w-0 flex-1">
                <p className="text-sm font-medium truncate">
                  {tenant.name}
                </p>
                <p className="text-xs text-muted-foreground truncate">
                  {tenant.role} • {tenant.plan}
                </p>
              </div>
              {tenant.is_primary && (
                <Badge variant="outline" className="text-xs">
                  Primary
                </Badge>
              )}
            </div>
            {activeTenant.id === tenant.id && (
              <Check className="h-4 w-4 text-blue-600 flex-shrink-0" />
            )}
          </DropdownMenuItem>
        ))}
        
        <DropdownMenuSeparator />
        
        <DropdownMenuItem asChild>
          <Link href="/auth/register" className="flex items-center gap-2">
            <Plus className="h-4 w-4" />
            Join Another Organization
          </Link>
        </DropdownMenuItem>
        
        <DropdownMenuItem asChild>
          <Link href="/organization-settings" className="flex items-center gap-2">
            <Settings className="h-4 w-4" />
            Organization Settings
          </Link>
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
