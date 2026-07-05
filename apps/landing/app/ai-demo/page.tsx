import { Header } from "@/components/header"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { AIExplanationTrigger } from "@/components/ai-explanation-trigger"
import { CheckCircle, AlertTriangle, Clock, DollarSign } from "lucide-react"

const sampleDecisions = [
  {
    id: "AI-DEC-001",
    type: "Reconciliation Match",
    description: "Automated matching of 1,247 transactions with 97% confidence",
    confidence: 97,
    outcome: "Approved - 2 items flagged for review",
    timestamp: "2024-03-15 14:32:15",
    status: "Completed",
    amount: "$2,847,392",
  },
  {
    id: "AI-DEC-002",
    type: "Compliance Check",
    description: "Regulatory compliance validation for Q1 2024 filing",
    confidence: 94,
    outcome: "Compliant - Minor documentation gap identified",
    timestamp: "2024-03-15 13:45:22",
    status: "Action Required",
    amount: "N/A",
  },
  {
    id: "AI-DEC-003",
    type: "Fraud Detection",
    description: "Anomaly detection scan across all transactions",
    confidence: 99,
    outcome: "No suspicious activity detected",
    timestamp: "2024-03-15 12:15:08",
    status: "Completed",
    amount: "$2,847,392",
  },
  {
    id: "AI-DEC-004",
    type: "Risk Assessment",
    description: "Entity risk evaluation for Healthcare Partners LLC",
    confidence: 91,
    outcome: "Low Risk - Continue standard monitoring",
    timestamp: "2024-03-15 11:28:44",
    status: "Completed",
    amount: "$582,550",
  },
]

export default function AIDemoPage() {
  return (
    <div className="min-h-screen bg-background">
      <Header />
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-6xl mx-auto space-y-6">
          <div className="text-center space-y-4">
            <h1 className="text-4xl font-bold text-foreground">Explainable AI Demo</h1>
            <p className="text-xl text-muted-foreground max-w-3xl mx-auto">
              Explore how Acurio's AI makes decisions in reconciliation, compliance, and risk assessment. Click "Explain
              AI" on any decision to see the transparent reasoning process.
            </p>
          </div>

          <div className="grid gap-6">
            {sampleDecisions.map((decision) => (
              <Card key={decision.id} className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <div>
                      <CardTitle className="flex items-center space-x-2">
                        <span>{decision.type}</span>
                        <Badge
                          variant="secondary"
                          className={
                            decision.status === "Completed"
                              ? "bg-green-100 text-green-800"
                              : decision.status === "Action Required"
                                ? "bg-yellow-100 text-yellow-800"
                                : "bg-blue-100 text-blue-800"
                          }
                        >
                          {decision.status}
                        </Badge>
                      </CardTitle>
                      <CardDescription>{decision.description}</CardDescription>
                    </div>
                    <div className="flex items-center space-x-2">
                      {decision.status === "Completed" && <CheckCircle className="h-5 w-5 text-green-600" />}
                      {decision.status === "Action Required" && <AlertTriangle className="h-5 w-5 text-yellow-600" />}
                      {decision.status === "In Progress" && <Clock className="h-5 w-5 text-blue-600" />}
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="grid md:grid-cols-4 gap-4 mb-4">
                    <div>
                      <div className="text-sm text-muted-foreground">Decision ID</div>
                      <div className="font-medium">{decision.id}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Confidence</div>
                      <div
                        className={`font-medium ${
                          decision.confidence >= 95
                            ? "text-green-600"
                            : decision.confidence >= 85
                              ? "text-yellow-600"
                              : "text-red-600"
                        }`}
                      >
                        {decision.confidence}%
                      </div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Amount</div>
                      <div className="font-medium flex items-center space-x-1">
                        {decision.amount !== "N/A" && <DollarSign className="h-4 w-4" />}
                        <span>{decision.amount}</span>
                      </div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Timestamp</div>
                      <div className="font-medium text-sm">{decision.timestamp}</div>
                    </div>
                  </div>

                  <div className="flex items-center justify-between">
                    <div>
                      <div className="text-sm text-muted-foreground mb-1">Outcome</div>
                      <div className="text-sm">{decision.outcome}</div>
                    </div>
                    <AIExplanationTrigger decision={decision} />
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>

          <Card className="bg-muted/50">
            <CardHeader>
              <CardTitle>About Explainable AI</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-muted-foreground leading-relaxed">
                Acurio's Explainable AI provides complete transparency into how artificial intelligence makes decisions
                in your financial processes. Every AI decision includes detailed reasoning steps, confidence scores,
                influencing factors, and actionable recommendations. This transparency ensures you can trust, verify,
                and learn from AI decisions while maintaining full compliance and audit readiness.
              </p>
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  )
}
