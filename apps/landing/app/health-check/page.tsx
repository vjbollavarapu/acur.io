"use client"

import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Checkbox } from "@/components/ui/checkbox"
import { Progress } from "@/components/ui/progress"
import { CheckCircle, AlertTriangle, XCircle, TrendingUp, Shield, Clock } from "lucide-react"
import { useState } from "react"

export default function HealthCheckPage() {
  const [currentStep, setCurrentStep] = useState(1)
  const [formData, setFormData] = useState({
    companySize: "",
    industry: "",
    currentTools: [],
    complianceRegions: [],
    monthlyTransactions: "",
    reconciliationTime: "",
    errorRate: "",
  })
  const [results, setResults] = useState(null)

  const handleSubmit = () => {
    // Calculate compliance score based on responses
    const score = calculateComplianceScore(formData)
    setResults(score)
    setCurrentStep(4)
  }

  const calculateComplianceScore = (data) => {
    let score = 85 // Base score
    const risks = []
    const recommendations = []

    // Analyze responses and adjust score
    if (data.reconciliationTime === "manual" || data.reconciliationTime === "weekly") {
      score -= 15
      risks.push("Manual reconciliation processes increase error risk")
      recommendations.push("Implement automated daily reconciliation")
    }

    if (data.errorRate === "high" || data.errorRate === "unknown") {
      score -= 20
      risks.push("High or unknown error rates indicate process gaps")
      recommendations.push("Deploy AI-powered error detection and prevention")
    }

    if (data.complianceRegions.length > 2) {
      score -= 10
      risks.push("Multi-jurisdiction compliance complexity")
      recommendations.push("Centralize compliance management across regions")
    }

    return {
      overallScore: Math.max(score, 0),
      riskLevel: score >= 80 ? "Low" : score >= 60 ? "Medium" : "High",
      risks,
      recommendations,
      potentialSavings: "$45,000 - $120,000 annually",
      timeReduction: "75% faster reconciliation",
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-cyan-50">
      <div className="container mx-auto px-4 py-12">
        <div className="max-w-4xl mx-auto">
          {/* Header */}
          <div className="text-center mb-12">
            <h1 className="text-4xl font-bold text-slate-900 mb-4 text-balance">Free AI Compliance Health Check</h1>
            <p className="text-xl text-slate-600 text-balance">
              Get a personalized assessment of your compliance processes in under 3 minutes
            </p>
            <div className="mt-6">
              <Progress value={(currentStep / 4) * 100} className="w-full max-w-md mx-auto" />
              <p className="text-sm text-slate-500 mt-2">Step {currentStep} of 4</p>
            </div>
          </div>

          {/* Step 1: Company Info */}
          {currentStep === 1 && (
            <Card className="mb-8">
              <CardHeader>
                <CardTitle>Company Information</CardTitle>
                <CardDescription>Tell us about your organization</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid md:grid-cols-2 gap-6">
                  <div>
                    <Label htmlFor="company-size">Company Size</Label>
                    <Select
                      value={formData.companySize}
                      onValueChange={(value) => setFormData({ ...formData, companySize: value })}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="Select company size" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="startup">Startup (1-10 employees)</SelectItem>
                        <SelectItem value="small">Small (11-50 employees)</SelectItem>
                        <SelectItem value="medium">Medium (51-200 employees)</SelectItem>
                        <SelectItem value="large">Large (200+ employees)</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div>
                    <Label htmlFor="industry">Industry</Label>
                    <Select
                      value={formData.industry}
                      onValueChange={(value) => setFormData({ ...formData, industry: value })}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="Select industry" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="accounting">Accounting Services</SelectItem>
                        <SelectItem value="financial">Financial Services</SelectItem>
                        <SelectItem value="consulting">Consulting</SelectItem>
                        <SelectItem value="manufacturing">Manufacturing</SelectItem>
                        <SelectItem value="retail">Retail</SelectItem>
                        <SelectItem value="other">Other</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <Button
                  onClick={() => setCurrentStep(2)}
                  className="w-full"
                  disabled={!formData.companySize || !formData.industry}
                >
                  Continue
                </Button>
              </CardContent>
            </Card>
          )}

          {/* Step 2: Current Processes */}
          {currentStep === 2 && (
            <Card className="mb-8">
              <CardHeader>
                <CardTitle>Current Compliance Processes</CardTitle>
                <CardDescription>Help us understand your current setup</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div>
                  <Label>Monthly Transaction Volume</Label>
                  <Select
                    value={formData.monthlyTransactions}
                    onValueChange={(value) => setFormData({ ...formData, monthlyTransactions: value })}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Select transaction volume" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="low">Under 1,000</SelectItem>
                      <SelectItem value="medium">1,000 - 10,000</SelectItem>
                      <SelectItem value="high">10,000 - 100,000</SelectItem>
                      <SelectItem value="enterprise">100,000+</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label>Reconciliation Frequency</Label>
                  <Select
                    value={formData.reconciliationTime}
                    onValueChange={(value) => setFormData({ ...formData, reconciliationTime: value })}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="How often do you reconcile?" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="daily">Daily (Automated)</SelectItem>
                      <SelectItem value="daily-manual">Daily (Manual)</SelectItem>
                      <SelectItem value="weekly">Weekly</SelectItem>
                      <SelectItem value="monthly">Monthly</SelectItem>
                      <SelectItem value="manual">As needed / Manual</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label>Current Error Rate</Label>
                  <Select
                    value={formData.errorRate}
                    onValueChange={(value) => setFormData({ ...formData, errorRate: value })}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Estimated error rate" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="low">Less than 1%</SelectItem>
                      <SelectItem value="medium">1-5%</SelectItem>
                      <SelectItem value="high">More than 5%</SelectItem>
                      <SelectItem value="unknown">Unknown</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="flex gap-4">
                  <Button variant="outline" onClick={() => setCurrentStep(1)}>
                    Back
                  </Button>
                  <Button
                    onClick={() => setCurrentStep(3)}
                    className="flex-1"
                    disabled={!formData.monthlyTransactions || !formData.reconciliationTime || !formData.errorRate}
                  >
                    Continue
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Step 3: Compliance Regions */}
          {currentStep === 3 && (
            <Card className="mb-8">
              <CardHeader>
                <CardTitle>Compliance Requirements</CardTitle>
                <CardDescription>Which regions do you need to comply with?</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid md:grid-cols-2 gap-4">
                  {["United States", "Canada", "European Union", "United Kingdom", "Australia", "Other"].map(
                    (region) => (
                      <div key={region} className="flex items-center space-x-2">
                        <Checkbox
                          id={region}
                          checked={formData.complianceRegions.includes(region)}
                          onCheckedChange={(checked) => {
                            if (checked) {
                              setFormData({
                                ...formData,
                                complianceRegions: [...formData.complianceRegions, region],
                              })
                            } else {
                              setFormData({
                                ...formData,
                                complianceRegions: formData.complianceRegions.filter((r) => r !== region),
                              })
                            }
                          }}
                        />
                        <Label htmlFor={region}>{region}</Label>
                      </div>
                    ),
                  )}
                </div>
                <div className="flex gap-4">
                  <Button variant="outline" onClick={() => setCurrentStep(2)}>
                    Back
                  </Button>
                  <Button onClick={handleSubmit} className="flex-1" disabled={formData.complianceRegions.length === 0}>
                    Get My Results
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Step 4: Results */}
          {currentStep === 4 && results && (
            <div className="space-y-8">
              {/* Overall Score */}
              <Card className="border-2 border-cyan-200">
                <CardHeader className="text-center">
                  <CardTitle className="text-3xl">Your Compliance Health Score</CardTitle>
                  <div className="text-6xl font-bold text-cyan-600 my-4">{results.overallScore}%</div>
                  <div
                    className={`inline-flex items-center px-4 py-2 rounded-full text-sm font-medium ${
                      results.riskLevel === "Low"
                        ? "bg-green-100 text-green-800"
                        : results.riskLevel === "Medium"
                          ? "bg-yellow-100 text-yellow-800"
                          : "bg-red-100 text-red-800"
                    }`}
                  >
                    {results.riskLevel === "Low" && <CheckCircle className="w-4 h-4 mr-2" />}
                    {results.riskLevel === "Medium" && <AlertTriangle className="w-4 h-4 mr-2" />}
                    {results.riskLevel === "High" && <XCircle className="w-4 h-4 mr-2" />}
                    {results.riskLevel} Risk Level
                  </div>
                </CardHeader>
              </Card>

              {/* Key Insights */}
              <div className="grid md:grid-cols-3 gap-6">
                <Card>
                  <CardHeader className="text-center">
                    <TrendingUp className="w-8 h-8 text-green-600 mx-auto mb-2" />
                    <CardTitle className="text-lg">Potential Savings</CardTitle>
                  </CardHeader>
                  <CardContent className="text-center">
                    <p className="text-2xl font-bold text-green-600">{results.potentialSavings}</p>
                    <p className="text-sm text-slate-600">With AI automation</p>
                  </CardContent>
                </Card>
                <Card>
                  <CardHeader className="text-center">
                    <Clock className="w-8 h-8 text-blue-600 mx-auto mb-2" />
                    <CardTitle className="text-lg">Time Reduction</CardTitle>
                  </CardHeader>
                  <CardContent className="text-center">
                    <p className="text-2xl font-bold text-blue-600">{results.timeReduction}</p>
                    <p className="text-sm text-slate-600">Process efficiency</p>
                  </CardContent>
                </Card>
                <Card>
                  <CardHeader className="text-center">
                    <Shield className="w-8 h-8 text-purple-600 mx-auto mb-2" />
                    <CardTitle className="text-lg">Risk Reduction</CardTitle>
                  </CardHeader>
                  <CardContent className="text-center">
                    <p className="text-2xl font-bold text-purple-600">99.8%</p>
                    <p className="text-sm text-slate-600">Accuracy rate</p>
                  </CardContent>
                </Card>
              </div>

              {/* Risks & Recommendations */}
              <div className="grid md:grid-cols-2 gap-6">
                <Card>
                  <CardHeader>
                    <CardTitle className="text-red-600">Identified Risks</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ul className="space-y-2">
                      {results.risks.map((risk, index) => (
                        <li key={index} className="flex items-start gap-2">
                          <AlertTriangle className="w-4 h-4 text-red-500 mt-0.5 flex-shrink-0" />
                          <span className="text-sm">{risk}</span>
                        </li>
                      ))}
                    </ul>
                  </CardContent>
                </Card>
                <Card>
                  <CardHeader>
                    <CardTitle className="text-green-600">Recommendations</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ul className="space-y-2">
                      {results.recommendations.map((rec, index) => (
                        <li key={index} className="flex items-start gap-2">
                          <CheckCircle className="w-4 h-4 text-green-500 mt-0.5 flex-shrink-0" />
                          <span className="text-sm">{rec}</span>
                        </li>
                      ))}
                    </ul>
                  </CardContent>
                </Card>
              </div>

              {/* CTA */}
              <Card className="bg-gradient-to-r from-cyan-600 to-purple-600 text-white">
                <CardContent className="text-center py-8">
                  <h3 className="text-2xl font-bold mb-4">Ready to Improve Your Compliance Score?</h3>
                  <p className="text-cyan-100 mb-6">
                    Start your free 30-day trial and see how Acurio can transform your compliance processes
                  </p>
                  <div className="flex flex-col sm:flex-row gap-4 justify-center">
                    <Button size="lg" variant="secondary" className="bg-white text-cyan-600 hover:bg-slate-100">
                      Start Free Trial
                    </Button>
                    <Button
                      size="lg"
                      variant="outline"
                      className="border-white text-white hover:bg-white hover:text-cyan-600 bg-transparent"
                    >
                      Schedule Demo
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
