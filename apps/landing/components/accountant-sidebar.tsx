import { cn } from "@/lib/utils"
import {
  Home,
  Users,
  AlertTriangle,
  FileText,
  BarChart3,
  Calendar,
  Settings,
  MessageSquare,
  CheckSquare,
  TrendingUp,
} from "lucide-react"

const navigation = [
  { name: "Overview", href: "/accountant-portal", icon: Home, current: true },
  { name: "Client Management", href: "/accountant-portal/clients", icon: Users, current: false },
  { name: "Exception Handling", href: "/accountant-portal/exceptions", icon: AlertTriangle, current: false },
  { name: "Workflow Monitor", href: "/accountant-portal/workflows", icon: CheckSquare, current: false },
  { name: "Reports & Analytics", href: "/accountant-portal/reports", icon: BarChart3, current: false },
  { name: "Performance Metrics", href: "/accountant-portal/performance", icon: TrendingUp, current: false },
  { name: "Document Center", href: "/accountant-portal/documents", icon: FileText, current: false },
  { name: "Calendar & Tasks", href: "/accountant-portal/calendar", icon: Calendar, current: false },
  { name: "Client Communication", href: "/accountant-portal/communication", icon: MessageSquare, current: false },
  { name: "Settings", href: "/accountant-portal/settings", icon: Settings, current: false },
]

export function AccountantSidebar() {
  return (
    <div className="w-64 bg-card border-r border-border">
      <div className="p-6">
        <h2 className="text-lg font-semibold text-card-foreground">Accountant Portal</h2>
        <p className="text-sm text-muted-foreground">Rodriguez & Associates CPA</p>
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
