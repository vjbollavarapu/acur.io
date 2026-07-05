import { Header } from "@/components/header"
import { AccountantSidebar } from "@/components/accountant-sidebar"
import { AccountantOverview } from "@/components/accountant-overview"
import { ClientManagement } from "@/components/client-management"
import { ExceptionHandling } from "@/components/exception-handling"
import { WorkflowStatus } from "@/components/workflow-status"
import { PerformanceMetrics } from "@/components/performance-metrics"

export default function AccountantPortalPage() {
  return (
    <div className="min-h-screen bg-background">
      <Header />
      <div className="flex">
        <AccountantSidebar />
        <main className="flex-1 p-6">
          <div className="max-w-7xl mx-auto space-y-6">
            <AccountantOverview />
            <div className="grid lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <ClientManagement />
                <ExceptionHandling />
              </div>
              <div className="space-y-6">
                <WorkflowStatus />
                <PerformanceMetrics />
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
