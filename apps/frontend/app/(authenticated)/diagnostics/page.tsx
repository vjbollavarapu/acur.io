"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Button } from "@/components/ui/button"
import { Play, Loader2 } from "lucide-react"

const defaultInputs = {
  reconcile: JSON.stringify(
    {
      transactions: [
        { id: "TXN001", amount: 1250.0, date: "2025-01-15", description: "Invoice Payment" },
        { id: "TXN002", amount: 850.5, date: "2025-01-16", description: "Vendor Payment" },
      ],
      statements: [
        { id: "STM001", amount: 1250.0, date: "2025-01-15", reference: "INV-2025-001" },
        { id: "STM002", amount: 850.5, date: "2025-01-16", reference: "VND-2025-042" },
      ],
    },
    null,
    2,
  ),
  classify: JSON.stringify(
    {
      transactions: [
        { description: "AWS Cloud Services - Monthly Subscription", amount: 450.0 },
        { description: "Office Supplies - Staples", amount: 125.5 },
        { description: "Client Lunch - Restaurant", amount: 85.0 },
      ],
    },
    null,
    2,
  ),
  forecast: JSON.stringify(
    {
      historical_data: [
        { month: "2024-07", liability: 45000 },
        { month: "2024-08", liability: 48000 },
        { month: "2024-09", liability: 52000 },
        { month: "2024-10", liability: 49000 },
        { month: "2024-11", liability: 51000 },
        { month: "2024-12", liability: 55000 },
      ],
      forecast_months: 6,
    },
    null,
    2,
  ),
  anomaly: JSON.stringify(
    {
      transactions: [
        { id: "TXN001", amount: 1250.0, category: "Software", date: "2025-01-15" },
        { id: "TXN002", amount: 850.5, category: "Office", date: "2025-01-16" },
        { id: "TXN003", amount: 15000.0, category: "Software", date: "2025-01-17" },
        { id: "TXN004", amount: 1100.0, category: "Software", date: "2025-01-18" },
      ],
    },
    null,
    2,
  ),
}

export default function DiagnosticsPage() {
  const [inputs, setInputs] = useState(defaultInputs)
  const [results, setResults] = useState<Record<string, string>>({})
  const [loading, setLoading] = useState<Record<string, boolean>>({})

  const handleRun = async (tab: keyof typeof defaultInputs) => {
    setLoading({ ...loading, [tab]: true })

    // Simulate API call
    await new Promise((resolve) => setTimeout(resolve, 1500))

    const mockResults = {
      reconcile: {
        matched: 2,
        unmatched: 0,
        matches: [
          {
            transaction: "TXN001",
            statement: "STM001",
            confidence: 0.98,
            reason: "Exact amount and date match",
          },
          {
            transaction: "TXN002",
            statement: "STM002",
            confidence: 0.95,
            reason: "Amount and date match within tolerance",
          },
        ],
      },
      classify: {
        classifications: [
          { transaction: 0, category: "Technology", subcategory: "Cloud Services", confidence: 0.96 },
          { transaction: 1, category: "Office Expenses", subcategory: "Supplies", confidence: 0.92 },
          { transaction: 2, category: "Meals & Entertainment", subcategory: "Client Entertainment", confidence: 0.89 },
        ],
      },
      forecast: {
        predictions: [
          { month: "2025-01", liability: 57000, confidence_interval: [54000, 60000] },
          { month: "2025-02", liability: 58500, confidence_interval: [55000, 62000] },
          { month: "2025-03", liability: 60000, confidence_interval: [56000, 64000] },
          { month: "2025-04", liability: 61500, confidence_interval: [57000, 66000] },
          { month: "2025-05", liability: 63000, confidence_interval: [58000, 68000] },
          { month: "2025-06", liability: 64500, confidence_interval: [59000, 70000] },
        ],
        model_accuracy: 0.94,
        trend: "increasing",
      },
      anomaly: {
        anomalies_detected: 1,
        anomalies: [
          {
            transaction: "TXN003",
            anomaly_score: 0.87,
            reason: "Amount significantly higher than category average",
            expected_range: [800, 1500],
            actual: 15000,
          },
        ],
        normal_transactions: ["TXN001", "TXN002", "TXN004"],
      },
    }

    setResults({ ...results, [tab]: JSON.stringify(mockResults[tab], null, 2) })
    setLoading({ ...loading, [tab]: false })
  }

  const renderTab = (tab: keyof typeof defaultInputs, title: string, description: string) => (
    <TabsContent value={tab} className="space-y-4">
      <div className="grid gap-4 lg:grid-cols-2">
        <Card className="bg-card">
          <CardHeader>
            <CardTitle className="text-base">Input JSON</CardTitle>
            <CardDescription>Edit the input data for {title.toLowerCase()}</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="relative">
              <textarea
                value={inputs[tab]}
                onChange={(e) => setInputs({ ...inputs, [tab]: e.target.value })}
                className="min-h-[400px] w-full rounded-lg border border-border bg-slate-950 p-4 font-mono text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-primary"
                spellCheck={false}
              />
            </div>
          </CardContent>
        </Card>

        <Card className="bg-card">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-4">
            <div>
              <CardTitle className="text-base">Result</CardTitle>
              <CardDescription>AI-generated output</CardDescription>
            </div>
            <Button onClick={() => handleRun(tab)} disabled={loading[tab]} size="sm" className="gap-2">
              {loading[tab] ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Running
                </>
              ) : (
                <>
                  <Play className="h-4 w-4" />
                  Run
                </>
              )}
            </Button>
          </CardHeader>
          <CardContent>
            <div className="relative">
              <pre className="min-h-[400px] w-full overflow-auto rounded-lg border border-border bg-slate-950 p-4 font-mono text-sm text-slate-100">
                {results[tab] || '// Click "Run" to see results'}
              </pre>
            </div>
          </CardContent>
        </Card>
      </div>
    </TabsContent>
  )

  return (
    <div className="min-h-screen bg-background">
      <main className="px-4 py-6 lg:px-8">
        <div className="mb-6">
          <h2 className="text-2xl font-bold text-foreground">AI Diagnostics</h2>
          <p className="text-muted-foreground">Test and debug AI capabilities with custom JSON inputs</p>
        </div>

        <Tabs defaultValue="reconcile" className="space-y-4">
          <TabsList>
            <TabsTrigger value="reconcile">Reconcile</TabsTrigger>
            <TabsTrigger value="classify">Classify</TabsTrigger>
            <TabsTrigger value="forecast">Forecast</TabsTrigger>
            <TabsTrigger value="anomaly">Anomaly</TabsTrigger>
          </TabsList>

          {renderTab("reconcile", "Reconciliation", "Match transactions with bank statements")}
          {renderTab("classify", "Classification", "Categorize transactions automatically")}
          {renderTab("forecast", "Forecasting", "Predict future tax liabilities")}
          {renderTab("anomaly", "Anomaly Detection", "Detect unusual transaction patterns")}
        </Tabs>
      </main>
    </div>
  )
}
