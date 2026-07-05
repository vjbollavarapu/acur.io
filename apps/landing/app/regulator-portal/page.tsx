import { Header } from "@/components/header"
import { RegulatorSidebar } from "@/components/regulator-sidebar"
import { RegulatorOverview } from "@/components/regulator-overview"
import { ComplianceMonitoring } from "@/components/compliance-monitoring"
import { JurisdictionView } from "@/components/jurisdiction-view"
import { RegulatoryReports } from "@/components/regulatory-reports"
import { AlertsMonitoring } from "@/components/alerts-monitoring"

export default function RegulatorPortalPage() {
  return (
    <div className="min-h-screen bg-background">
      <Header />
      <div className="flex">
        <RegulatorSidebar />
        <main className="flex-1 p-6">
          <div className="max-w-7xl mx-auto space-y-6">
            <RegulatorOverview />
            <div className="grid lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <ComplianceMonitoring />
                <JurisdictionView />
              </div>
              <div className="space-y-6">
                <AlertsMonitoring />
                <RegulatoryReports />
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
