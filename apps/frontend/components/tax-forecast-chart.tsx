"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { ChartContainer, ChartTooltip, ChartTooltipContent } from "@/components/ui/chart"
import { Area, AreaChart, CartesianGrid, XAxis, YAxis, ResponsiveContainer } from "recharts"

const forecastData = [
  { month: "Jan", actual: 42000, forecast: 41000 },
  { month: "Feb", actual: 45000, forecast: 44000 },
  { month: "Mar", actual: 48000, forecast: 47000 },
  { month: "Apr", actual: 51000, forecast: 50000 },
  { month: "May", actual: 54000, forecast: 53000 },
  { month: "Jun", actual: 0, forecast: 56000 },
  { month: "Jul", actual: 0, forecast: 59000 },
  { month: "Aug", actual: 0, forecast: 62000 },
  { month: "Sep", actual: 0, forecast: 65000 },
  { month: "Oct", actual: 0, forecast: 68000 },
  { month: "Nov", actual: 0, forecast: 71000 },
  { month: "Dec", actual: 0, forecast: 74000 },
]

export function TaxForecastChart() {
  return (
    <Card className="border-border">
      <CardHeader>
        <CardTitle className="text-foreground">Tax Liability Forecast</CardTitle>
        <CardDescription className="text-muted-foreground">
          Projected tax liabilities for the fiscal year
        </CardDescription>
      </CardHeader>
      <CardContent>
        <ChartContainer
          config={{
            actual: {
              label: "Actual",
              color: "hsl(var(--primary))",
            },
            forecast: {
              label: "Forecast",
              color: "hsl(var(--accent))",
            },
          }}
          className="h-[300px]"
        >
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={forecastData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
              <defs>
                <linearGradient id="colorActual" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="colorForecast" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="hsl(var(--accent))" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="hsl(var(--accent))" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis dataKey="month" stroke="hsl(var(--muted-foreground))" fontSize={12} />
              <YAxis
                stroke="hsl(var(--muted-foreground))"
                fontSize={12}
                tickFormatter={(value) => `$${value / 1000}k`}
              />
              <ChartTooltip content={<ChartTooltipContent />} />
              <Area
                type="monotone"
                dataKey="actual"
                stroke="hsl(var(--primary))"
                strokeWidth={2}
                fillOpacity={1}
                fill="url(#colorActual)"
              />
              <Area
                type="monotone"
                dataKey="forecast"
                stroke="hsl(var(--accent))"
                strokeWidth={2}
                strokeDasharray="5 5"
                fillOpacity={1}
                fill="url(#colorForecast)"
              />
            </AreaChart>
          </ResponsiveContainer>
        </ChartContainer>
      </CardContent>
    </Card>
  )
}
