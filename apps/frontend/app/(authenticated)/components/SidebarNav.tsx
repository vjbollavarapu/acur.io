"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { 
  LayoutDashboard, 
  FileText, 
  Shield, 
  Brain, 
  Settings, 
  Bell,
  Stethoscope,
  BarChart3,
  AlertTriangle
} from "lucide-react"

interface SidebarNavProps {
  className?: string
}

const navigationItems = [
  {
    href: "/dashboard",
    label: "Dashboard",
    icon: LayoutDashboard,
  },
  {
    href: "/reconciliation",
    label: "Reconciliation",
    icon: FileText,
  },
  {
    href: "/compliance",
    label: "Compliance",
    icon: Shield,
  },
  {
    href: "/advisory",
    label: "Advisory",
    icon: Brain,
  },
  {
    href: "/analytics",
    label: "Analytics",
    icon: BarChart3,
  },
  {
    href: "/diagnostics",
    label: "Diagnostics",
    icon: Stethoscope,
  },
  {
    href: "/notifications",
    label: "Notifications",
    icon: Bell,
  },
  {
    href: "/settings",
    label: "Settings",
    icon: Settings,
  },
]

export function SidebarNav({ className }: SidebarNavProps) {
  const pathname = usePathname()

  return (
    <nav className={cn("flex flex-col space-y-1 p-4", className)}>
      {navigationItems.map((item) => {
        const isActive = pathname === item.href
        const Icon = item.icon

        return (
          <Link key={item.href} href={item.href}>
            <Button
              variant={isActive ? "secondary" : "ghost"}
              className={cn(
                "w-full justify-start gap-3 h-10",
                isActive && "bg-accent text-accent-foreground"
              )}
            >
              <Icon className="h-4 w-4" />
              <span className="font-medium">{item.label}</span>
            </Button>
          </Link>
        )
      })}
    </nav>
  )
}
