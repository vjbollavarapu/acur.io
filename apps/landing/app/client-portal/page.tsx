import { Header } from "@/components/header"
import { ClientSidebar } from "@/components/client-sidebar"
import { ClientOverview } from "@/components/client-overview"
import { TransactionSummary } from "@/components/transaction-summary"
import { ReconciliationStatus } from "@/components/reconciliation-status"
import { UpcomingDeadlines } from "@/components/upcoming-deadlines"
import { QuickActions } from "@/components/quick-actions"

export default function ClientPortalPage() {
  return (
    <div className="min-h-screen bg-background">
      <Header />
      <div className="flex">
        <ClientSidebar />
        <main className="flex-1 p-6">
          <div className="max-w-7xl mx-auto space-y-6">
            <ClientOverview />
            <div className="grid lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <TransactionSummary />
                <ReconciliationStatus />
              </div>
              <div className="space-y-6">
                <QuickActions />
                <UpcomingDeadlines />
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
