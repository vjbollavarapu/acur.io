import { cn } from "@/lib/utils"
import {
  Home,
  CreditCard,
  FileText,
  Calendar,
  Upload,
  BarChart3,
  Settings,
  HelpCircle,
  CheckSquare,
} from "lucide-react"

const navigation = [
  { name: "Overview", href: "/client-portal", icon: Home, current: true },
  { name: "Transactions", href: "/client-portal/transactions", icon: CreditCard, current: false },
  { name: "Reconciliation", href: "/client-portal/reconciliation", icon: CheckSquare, current: false },
  { name: "Reports", href: "/client-portal/reports", icon: FileText, current: false },
  { name: "Tax Filing", href: "/client-portal/filing", icon: Calendar, current: false },
  { name: "Document Upload", href: "/client-portal/upload", icon: Upload, current: false },
  { name: "Analytics", href: "/client-portal/analytics", icon: BarChart3, current: false },
  { name: "Settings", href: "/client-portal/settings", icon: Settings, current: false },
  { name: "Support", href: "/client-portal/support", icon: HelpCircle, current: false },
]

export function ClientSidebar() {
  return (
    <div className="w-64 bg-card border-r border-border">
      <div className="p-6">
        <h2 className="text-lg font-semibold text-card-foreground">Client Portal</h2>
        <p className="text-sm text-muted-foreground">TechCorp Solutions</p>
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
