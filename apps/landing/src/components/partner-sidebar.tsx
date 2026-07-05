import { cn } from "@/lib/utils"
import { 
  BarChart3, 
  FileText, 
  Building2, 
  DollarSign, 
  TrendingUp, 
  Settings, 
  Home,
  CreditCard,
  Download,
  Users
} from "lucide-react"

const navigation = [
  { name: "Dashboard", href: "/modules/partners/dashboard", icon: Home, current: true },
  { name: "Firm Management", href: "/modules/partners/firms", icon: Building2, current: false },
  { name: "Commission Reports", href: "/modules/partners/reports", icon: FileText, current: false },
  { name: "Payout History", href: "/modules/partners/payouts", icon: CreditCard, current: false },
  { name: "Performance Analytics", href: "/modules/partners/analytics", icon: BarChart3, current: false },
  { name: "Settings", href: "/modules/partners/settings", icon: Settings, current: false },
]

export function PartnerSidebar() {
  return (
    <div className="w-64 bg-card border-r border-border">
      <div className="p-6">
        <h2 className="text-lg font-semibold text-card-foreground">Partner Portal</h2>
        <p className="text-sm text-muted-foreground mt-1">Commission & Performance</p>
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
      
      {/* Quick Stats */}
      <div className="px-3 pb-6">
        <div className="bg-muted/50 rounded-lg p-4 space-y-3">
          <h3 className="text-sm font-semibold text-card-foreground">Quick Stats</h3>
          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">This Month</span>
              <span className="font-medium">$2,500</span>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Active Firms</span>
              <span className="font-medium">15</span>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Commission Rate</span>
              <span className="font-medium">15%</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
