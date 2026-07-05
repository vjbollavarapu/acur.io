"use client"

import { FinanceKpiCards } from "@/components/finance-kpi-cards"
import { MonthlyRevenueChart } from "@/components/monthly-revenue-chart"
import { PaymentStatusTable } from "@/components/payment-status-table"

export default function FinancePage() {
  return (
    <div className="space-y-6">
          {/* Page Header */}
          <div>
            <h1 className="text-2xl font-bold text-foreground">Finance Summary</h1>
            <p className="text-sm text-muted-foreground mt-1">Subscription metrics and revenue tracking</p>
          </div>

          {/* KPI Cards */}
          <FinanceKpiCards />

          {/* Revenue Chart */}
          <MonthlyRevenueChart />

          {/* Payment Status Table */}
          <PaymentStatusTable />
        </div>
  )
}
