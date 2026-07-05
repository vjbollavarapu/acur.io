"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { 
  LayoutDashboard, 
  Users, 
  DollarSign, 
  Brain, 
  Settings, 
  Shield,
  BarChart3,
  Bell
} from "lucide-react"

interface PlatformSidebarNavProps {
  className?: string
}

const platformNavigationItems = [
  {
    href: "/platform",
    label: "Dashboard",
    icon: LayoutDashboard,
  },
  {
    href: "/platform/tenants",
    label: "Tenants",
    icon: Users,
  },
  {
    href: "/platform/finance",
    label: "Finance",
    icon: DollarSign,
  },
  {
    href: "/platform/ai-ops",
    label: "AI Operations",
    icon: Brain,
  },
  {
    href: "/platform/monitoring",
    label: "Monitoring",
    icon: BarChart3,
  },
  {
    href: "/platform/notifications",
    label: "Notifications",
    icon: Bell,
  },
  {
    href: "/platform/settings",
    label: "Settings",
    icon: Settings,
  },
]

export function PlatformSidebarNav({ className }: PlatformSidebarNavProps) {
  const pathname = usePathname()

  return (
    <nav className={cn("flex flex-col space-y-1 p-4", className)}>
      {platformNavigationItems.map((item) => {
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
