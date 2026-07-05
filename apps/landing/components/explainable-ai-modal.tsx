"use client"

import { useState } from "react"
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import {
  Brain,
  CheckCircle,
  AlertTriangle,
  TrendingUp,
  Database,
  FileText,
  Target,
  Lightbulb,
  ArrowRight,
  Info,
} from "lucide-react"

interface ExplainableAIModalProps {
  isOpen: boolean
  onClose: () => void
  decision: {
    id: string
    type: string
    description: string
    confidence: number
    outcome: string
    timestamp: string
  }
}

export function ExplainableAIModal({ isOpen, onClose, decision }: ExplainableAIModalProps) {
  const [activeStep, setActiveStep] = useState(0)

  const reasoningSteps = [
    {
      step: 1,
      title: "Data Collection",
      description: "Gathered transaction data from multiple sources",
      details: [
        "Bank statements: 1,247 transactions",
        "ERP system: 1,245 matching records",
        "Manual entries: 12 adjustments",
        "Previous reconciliations: Historical patterns analyzed",
      ],
      confidence: 98,
      icon: Database,
    },
    {
      step: 2,
      title: "Pattern Recognition",
      description: "Identified matching patterns and anomalies",
      details: [
        "Exact matches: 1,198 transactions (96.1%)",
        "Fuzzy matches: 47 transactions (3.8%)",
        "Unmatched items: 2 transactions (0.1%)",
        "Anomaly detection: 3 potential issues flagged",
      ],
      confidence: 94,
      icon: Target,
    },
    {
      step: 3,
      title: "Risk Assessment",
      description: "Evaluated compliance and risk factors",
      details: [
        "Regulatory compliance: All requirements met",
        "Historical accuracy: 99.2% success rate",
        "Variance threshold: Within acceptable limits",
        "Fraud indicators: No suspicious patterns detected",
      ],
      confidence: 96,
      icon: AlertTriangle,
    },
    {
      step: 4,
      title: "Decision Logic",
      description: "Applied business rules and AI algorithms",
      details: [
        "Matching algorithm: Advanced ML model v2.3",
        "Business rules: 47 compliance rules applied",
        "Exception handling: 2 items require manual review",
        "Confidence threshold: Exceeded minimum 85% requirement",
      ],
      confidence: 97,
      icon: Brain,
    },
  ]

  const influencingFactors = [
    { factor: "Transaction Amount Similarity", weight: 35, impact: "High" },
    { factor: "Date Proximity", weight: 25, impact: "Medium" },
    { factor: "Description Matching", weight: 20, impact: "Medium" },
    { factor: "Historical Patterns", weight: 15, impact: "Low" },
    { factor: "Account Type Consistency", weight: 5, impact: "Low" },
  ]

  const recommendations = [
    {
      type: "Action Required",
      title: "Review Unmatched Items",
      description: "2 transactions require manual verification",
      priority: "High",
      icon: AlertTriangle,
    },
    {
      type: "Optimization",
      title: "Update Matching Rules",
      description: "Consider adjusting fuzzy matching threshold",
      priority: "Medium",
      icon: TrendingUp,
    },
    {
      type: "Insight",
      title: "Process Improvement",
      description: "Vendor payment patterns show 15% efficiency gain opportunity",
      priority: "Low",
      icon: Lightbulb,
    },
  ]

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="max-w-4xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="flex items-center space-x-2">
            <Brain className="h-5 w-5 text-primary" />
            <span>AI Decision Explanation</span>
          </DialogTitle>
          <DialogDescription>Understanding how AI reached this decision: {decision.description}</DialogDescription>
        </DialogHeader>

        <div className="space-y-6">
          {/* Decision Summary */}
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Decision Summary</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid md:grid-cols-2 gap-4">
                <div>
                  <div className="flex items-center space-x-2 mb-2">
                    <CheckCircle className="h-4 w-4 text-green-600" />
                    <span className="font-medium">Outcome: {decision.outcome}</span>
                  </div>
                  <div className="flex items-center space-x-2 mb-2">
                    <Target className="h-4 w-4 text-blue-600" />
                    <span>Confidence: {decision.confidence}%</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Info className="h-4 w-4 text-gray-600" />
                    <span className="text-sm text-muted-foreground">Processed: {decision.timestamp}</span>
                  </div>
                </div>
                <div>
                  <div className="text-sm text-muted-foreground mb-2">Overall Confidence</div>
                  <Progress value={decision.confidence} className="h-3 mb-2" />
                  <Badge
                    variant="secondary"
                    className={
                      decision.confidence >= 95
                        ? "bg-green-100 text-green-800"
                        : decision.confidence >= 85
                          ? "bg-yellow-100 text-yellow-800"
                          : "bg-red-100 text-red-800"
                    }
                  >
                    {decision.confidence >= 95
                      ? "High Confidence"
                      : decision.confidence >= 85
                        ? "Medium Confidence"
                        : "Low Confidence"}
                  </Badge>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Detailed Analysis Tabs */}
          <Tabs defaultValue="reasoning" className="w-full">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="reasoning">Reasoning Steps</TabsTrigger>
              <TabsTrigger value="factors">Influencing Factors</TabsTrigger>
              <TabsTrigger value="recommendations">Recommendations</TabsTrigger>
            </TabsList>

            <TabsContent value="reasoning" className="space-y-4">
              <div className="space-y-4">
                {reasoningSteps.map((step, index) => (
                  <Card
                    key={index}
                    className={`cursor-pointer transition-all ${activeStep === index ? "ring-2 ring-primary" : ""}`}
                    onClick={() => setActiveStep(index)}
                  >
                    <CardHeader>
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-3">
                          <div className="flex items-center justify-center w-8 h-8 rounded-full bg-primary text-primary-foreground text-sm font-medium">
                            {step.step}
                          </div>
                          <div>
                            <CardTitle className="text-base">{step.title}</CardTitle>
                            <CardDescription>{step.description}</CardDescription>
                          </div>
                        </div>
                        <div className="flex items-center space-x-2">
                          <step.icon className="h-5 w-5 text-muted-foreground" />
                          <Badge variant="outline">{step.confidence}%</Badge>
                        </div>
                      </div>
                    </CardHeader>
                    {activeStep === index && (
                      <CardContent>
                        <div className="space-y-2">
                          {step.details.map((detail, detailIndex) => (
                            <div key={detailIndex} className="flex items-center space-x-2 text-sm">
                              <ArrowRight className="h-3 w-3 text-muted-foreground" />
                              <span>{detail}</span>
                            </div>
                          ))}
                        </div>
                        <div className="mt-3">
                          <div className="text-xs text-muted-foreground mb-1">Step Confidence</div>
                          <Progress value={step.confidence} className="h-2" />
                        </div>
                      </CardContent>
                    )}
                  </Card>
                ))}
              </div>
            </TabsContent>

            <TabsContent value="factors" className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle>Decision Factors</CardTitle>
                  <CardDescription>
                    Factors that influenced the AI decision and their relative importance
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {influencingFactors.map((factor, index) => (
                      <div key={index} className="space-y-2">
                        <div className="flex items-center justify-between">
                          <span className="text-sm font-medium">{factor.factor}</span>
                          <div className="flex items-center space-x-2">
                            <Badge
                              variant="outline"
                              className={
                                factor.impact === "High"
                                  ? "border-red-200 text-red-700"
                                  : factor.impact === "Medium"
                                    ? "border-yellow-200 text-yellow-700"
                                    : "border-blue-200 text-blue-700"
                              }
                            >
                              {factor.impact}
                            </Badge>
                            <span className="text-sm text-muted-foreground">{factor.weight}%</span>
                          </div>
                        </div>
                        <Progress value={factor.weight} className="h-2" />
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="recommendations" className="space-y-4">
              <div className="space-y-4">
                {recommendations.map((rec, index) => (
                  <Card key={index}>
                    <CardContent className="p-4">
                      <div className="flex items-start space-x-3">
                        <div className="flex-shrink-0">
                          <rec.icon
                            className={`h-5 w-5 ${
                              rec.priority === "High"
                                ? "text-red-600"
                                : rec.priority === "Medium"
                                  ? "text-yellow-600"
                                  : "text-blue-600"
                            }`}
                          />
                        </div>
                        <div className="flex-1">
                          <div className="flex items-center justify-between mb-2">
                            <h4 className="font-medium text-foreground">{rec.title}</h4>
                            <Badge
                              variant="secondary"
                              className={
                                rec.priority === "High"
                                  ? "bg-red-100 text-red-800"
                                  : rec.priority === "Medium"
                                    ? "bg-yellow-100 text-yellow-800"
                                    : "bg-blue-100 text-blue-800"
                              }
                            >
                              {rec.priority}
                            </Badge>
                          </div>
                          <p className="text-sm text-muted-foreground mb-2">{rec.description}</p>
                          <Badge variant="outline" className="text-xs">
                            {rec.type}
                          </Badge>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </TabsContent>
          </Tabs>

          {/* Action Buttons */}
          <div className="flex items-center justify-between pt-4 border-t">
            <Button variant="outline" onClick={onClose}>
              Close
            </Button>
            <div className="flex items-center space-x-2">
              <Button variant="outline">
                <FileText className="h-4 w-4 mr-2" />
                Export Report
              </Button>
              <Button>Accept Decision</Button>
            </div>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  )
}
