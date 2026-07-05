import { cn } from "@/lib/utils"
import {
  Home,
  Shield,
  Globe,
  FileText,
  BarChart3,
  AlertTriangle,
  Building,
  Search,
  Calendar,
  Settings,
} from "lucide-react"

const navigation = [
  { name: "Overview", href: "/regulator-portal", icon: Home, current: true },
  { name: "Compliance Monitor", href: "/regulator-portal/compliance", icon: Shield, current: false },
  { name: "Jurisdiction View", href: "/regulator-portal/jurisdictions", icon: Globe, current: false },
  { name: "Entity Registry", href: "/regulator-portal/entities", icon: Building, current: false },
  { name: "Regulatory Reports", href: "/regulator-portal/reports", icon: FileText, current: false },
  { name: "Analytics Dashboard", href: "/regulator-portal/analytics", icon: BarChart3, current: false },
  { name: "Alerts & Violations", href: "/regulator-portal/alerts", icon: AlertTriangle, current: false },
  { name: "Audit Trail", href: "/regulator-portal/audit", icon: Search, current: false },
  { name: "Filing Calendar", href: "/regulator-portal/calendar", icon: Calendar, current: false },
  { name: "System Settings", href: "/regulator-portal/settings", icon: Settings, current: false },
]

export function RegulatorSidebar() {
  return (
    <div className="w-64 bg-card border-r border-border">
      <div className="p-6">
        <h2 className="text-lg font-semibold text-card-foreground">Regulator Portal</h2>
        <p className="text-sm text-muted-foreground">Financial Regulatory Authority</p>
        <div className="mt-2 px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-md inline-block">READ-ONLY ACCESS</div>
      </div>
      <nav className="px-3 pb-6">
        <ul className="space-y-1">
          {navigation.map((item) => (
            <li key={item.name}>
              <a
                href={item.href}
                className={cn(
                  "flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors",
                  item.current
                    ? "bg-primary text-primary-foreground"
                    : "text-muted-foreground hover:text-card-foreground hover:bg-muted",
                )}
              >
                <item.icon className="mr-3 h-5 w-5" />
                {item.name}
              </a>
            </li>
          ))}
        </ul>
      </nav>
    </div>
  )
}
