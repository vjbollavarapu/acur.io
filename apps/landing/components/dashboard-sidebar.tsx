'use client';

import { cn } from "@/lib/utils"
import { BarChart3, FileText, Users, Shield, Settings, Home, TrendingUp, AlertTriangle, Upload, Building2, Target, Brain, Code } from "lucide-react"
import Link from "next/link"
import { usePathname } from "next/navigation"

const navigation = [
  { name: "Dashboard", href: "/app/dashboard", icon: Home },
  { name: "Reconciliation", href: "/app/reconciliation", icon: Target },
  { name: "Compliance", href: "/app/compliance", icon: Shield },
  { name: "Advisory", href: "/app/advisory", icon: Brain },
  { name: "AI Tools", href: "/app/ai-tools", icon: Code },
  { name: "Settings", href: "/app/settings", icon: Settings },
]

export function DashboardSidebar() {
  const pathname = usePathname();

  return (
    <div className="w-64 bg-white dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700 transition-colors">
      <div className="p-6">
        <h2 className="text-lg font-semibold text-gray-900 dark:text-white">Navigation</h2>
      </div>
      <nav className="px-3 pb-6">
        <ul className="space-y-1">
          {navigation.map((item) => {
            const isActive = pathname.startsWith(item.href);
            return (
              <li key={item.name}>
                <Link
                  href={item.href}
                  className={cn(
                    "flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors",
                    isActive
                      ? "bg-blue-600 text-white shadow-sm"
                      : "text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white hover:bg-gray-100 dark:hover:bg-gray-700",
                  )}
                >
                  <item.icon className="mr-3 h-5 w-5" />
                  {item.name}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
    </div>
  )
}
