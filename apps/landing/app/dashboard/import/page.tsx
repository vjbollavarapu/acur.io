import { AuthenticatedHeader } from "@/components/authenticated-header"
import { DashboardSidebar } from "@/components/dashboard-sidebar"

export default function ImportPage() {
  return (
    <div className="min-h-screen bg-background">
      <AuthenticatedHeader />
      <div className="flex">
        <DashboardSidebar />
        <main className="flex-1 p-6 w-full">
          <div className="w-full">
            <h1 className="text-3xl font-bold text-gray-900 mb-6">Import Portal</h1>
            <div className="bg-white rounded-lg shadow p-6">
              <p className="text-gray-600">Import portal features coming soon...</p>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
