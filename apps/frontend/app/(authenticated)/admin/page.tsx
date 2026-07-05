"use client"

import { AdminKpiCards } from "@/components/admin-kpi-cards"
import { TenantsTable } from "@/components/tenants-table"
import { Button } from "@/components/ui/button"
import { Plus, Settings } from "lucide-react"

export default function AdminPage() {
  const handleManagePlans = () => {
    console.log("[v0] Opening plan management")
  }

  const handleAddTenant = () => {
    console.log("[v0] Opening add tenant dialog")
  }

  return (
    <div className="space-y-6">
          {/* Page Header */}
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-foreground">Platform Administration</h1>
              <p className="text-sm text-muted-foreground mt-1">Manage tenants and platform settings</p>
            </div>
            <div className="flex items-center gap-3">
              <Button variant="outline" onClick={handleManagePlans} className="gap-2 bg-transparent">
                <Settings className="h-4 w-4" />
                Manage Plans
              </Button>
              <Button onClick={handleAddTenant} className="gap-2">
                <Plus className="h-4 w-4" />
                Add Tenant
              </Button>
            </div>
          </div>

          {/* KPI Cards */}
          <AdminKpiCards />

          {/* Tenants Table */}
          <TenantsTable />
        </div>
  )
}
