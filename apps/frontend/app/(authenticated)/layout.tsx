"use client"

import { useState } from "react"
import { TenantProtectedRoute } from "@/components/auth/tenant-protected-route"
import { TenantProvider } from "@/lib/tenant-context"
import { Topbar } from "./components/Topbar"
import { SidebarNav } from "./components/SidebarNav"
import { DrawerMenu } from "./components/DrawerMenu"

export default function AuthenticatedLayout({
  children,
}: {
  children: React.ReactNode
}) {
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <TenantProtectedRoute>
      <TenantProvider>
        <div className="min-h-screen bg-background">
          <Topbar onMenuClick={() => setSidebarOpen(!sidebarOpen)} />
          <div className="flex">
            {/* Desktop Sidebar */}
            <aside className="hidden lg:block w-64 border-r border-border bg-card/50">
              <SidebarNav />
            </aside>
            
            {/* Mobile Drawer */}
            <DrawerMenu 
              isOpen={sidebarOpen} 
              onClose={() => setSidebarOpen(false)} 
            />
            
            {/* Main Content */}
            <main className="flex-1 p-6 overflow-y-auto">
              {children}
            </main>
          </div>
        </div>
      </TenantProvider>
    </TenantProtectedRoute>
  )
}
