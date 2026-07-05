"use client"

import { MonitoringKpiCards } from "@/components/monitoring-kpi-cards"
import { ConfidenceTrendChart } from "@/components/confidence-trend-chart"
import { FeedbackLogsTable } from "@/components/feedback-logs-table"

export default function MonitoringPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">AI Monitoring</h1>
          <p className="text-sm text-slate-400 mt-1">Real-time performance metrics and feedback analysis</p>
        </div>
      </div>
      <MonitoringKpiCards />
      <ConfidenceTrendChart />
      <FeedbackLogsTable />
    </div>
  )
}
