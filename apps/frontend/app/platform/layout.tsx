"use client"

import { useState } from "react"
import { PlatformAuthProvider } from "@/lib/platform-auth-context"
import { PlatformProtectedRoute } from "@/components/auth/platform-protected-route"
import { PlatformTopbar } from "./components/PlatformTopbar"
import { PlatformSidebarNav } from "./components/PlatformSidebarNav"
import { PlatformDrawerMenu } from "./components/PlatformDrawerMenu"

export default function PlatformLayout({
  children,
}: {
  children: React.ReactNode
}) {
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <PlatformAuthProvider>
      <PlatformProtectedRoute>
        <div className="min-h-screen bg-background">
          <PlatformTopbar onMenuClick={() => setSidebarOpen(!sidebarOpen)} />
          <div className="flex">
            {/* Desktop Sidebar */}
            <aside className="hidden lg:block w-64 border-r border-border bg-card/50">
              <PlatformSidebarNav />
            </aside>
            
            {/* Mobile Drawer */}
            <PlatformDrawerMenu 
              isOpen={sidebarOpen} 
              onClose={() => setSidebarOpen(false)} 
            />
            
            {/* Main Content */}
            <main className="flex-1 p-6 overflow-y-auto">
              {children}
            </main>
          </div>
        </div>
      </PlatformProtectedRoute>
    </PlatformAuthProvider>
  )
}
