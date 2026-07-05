"use client"

import { useEffect } from "react"
import { KpiCards } from "@/components/kpi-cards"
import { TaxForecastChart } from "@/components/tax-forecast-chart"
import { RecentActivityTable } from "@/components/recent-activity-table"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import { useToast } from "@/components/ui/use-toast"
import { useAdvisoryInsights } from "@/lib/hooks"
import { TrendingUp, AlertTriangle, CheckCircle, Clock, RefreshCw } from "lucide-react"
import Link from "next/link"

export default function DashboardPage() {
  const { insights, error, isLoading, mutate } = useAdvisoryInsights()
  const { toast } = useToast()

  useEffect(() => {
    if (error) {
      toast({
        title: "Error loading insights",
        description: "Failed to load advisory insights. Please try again.",
        variant: "destructive",
      })
    }
  }, [error, toast])

  const handleRefresh = () => {
    mutate()
    toast({
      title: "Refreshing data",
      description: "Loading latest insights...",
    })
  }

  return (
    <div className="space-y-6">
          {/* Welcome Section */}
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-foreground">Welcome back</h1>
              <p className="text-muted-foreground mt-1">
                Here's what's happening with your tax compliance today
              </p>
            </div>
            <div className="flex gap-2">
              <Button variant="outline" onClick={handleRefresh} disabled={isLoading}>
                <RefreshCw className={`h-4 w-4 mr-2 ${isLoading ? 'animate-spin' : ''}`} />
                Refresh
              </Button>
              <Link href="/compliance">
                <Button variant="outline">View Compliance</Button>
              </Link>
              <Link href="/reconciliation">
                <Button>Run Reconciliation</Button>
              </Link>
            </div>
          </div>

          {/* Quick Stats */}
          <div className="grid gap-4 md:grid-cols-4">
            {isLoading ? (
              Array.from({ length: 4 }).map((_, i) => (
                <Card key={i}>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <Skeleton className="h-4 w-24" />
                    <Skeleton className="h-4 w-4" />
                  </CardHeader>
                  <CardContent>
                    <Skeleton className="h-8 w-16" />
                    <Skeleton className="h-4 w-3/4 mt-2" />
                  </CardContent>
                </Card>
              ))
            ) : (
              <KpiCards data={insights} />
            )}
          </div>

          {/* Main Content */}
          {isLoading ? (
            <div className="space-y-6">
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                {Array.from({ length: 4 }).map((_, i) => (
                  <Card key={i}>
                    <CardHeader>
                      <Skeleton className="h-4 w-24" />
                    </CardHeader>
                    <CardContent>
                      <Skeleton className="h-8 w-16 mb-2" />
                      <Skeleton className="h-3 w-20" />
                    </CardContent>
                  </Card>
                ))}
              </div>
              <div className="grid gap-6 lg:grid-cols-2">
                <Card>
                  <CardHeader>
                    <Skeleton className="h-6 w-32" />
                  </CardHeader>
                  <CardContent>
                    <Skeleton className="h-64 w-full" />
                  </CardContent>
                </Card>
                <Card>
                  <CardHeader>
                    <Skeleton className="h-6 w-32" />
                  </CardHeader>
                  <CardContent>
                    <Skeleton className="h-64 w-full" />
                  </CardContent>
                </Card>
              </div>
            </div>
          ) : (
            <>
              <KpiCards />
              <div className="grid gap-6 lg:grid-cols-2">
                <TaxForecastChart />
                <RecentActivityTable />
              </div>
            </>
          )}
        </div>
  )
}
