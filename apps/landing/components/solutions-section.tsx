import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Card, CardContent } from "@/components/ui/card"
import { 
  BarChart3, 
  Shield, 
  Zap, 
  CheckCircle, 
  ArrowRight,
  TrendingUp,
  FileText,
  Users
} from "lucide-react"

export function SolutionsSection() {
  return (
    <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
      <div className="container mx-auto px-4">
        <div className="text-center mb-16">
          <Badge variant="secondary" className="mb-4 text-sm px-4 py-2">
            🚀 See It In Action
          </Badge>
          <h2 className="text-3xl md:text-5xl font-bold mb-6 text-foreground text-balance">
            Your AI-Powered Financial Command Center
          </h2>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto text-pretty">
            Experience the future of financial reconciliation and compliance with our intelligent dashboard
          </p>
        </div>

        {/* Dashboard Preview */}
        <div className="max-w-6xl mx-auto mb-16">
          <Card className="border-border shadow-2xl overflow-hidden">
            <CardContent className="p-0">
              <div className="bg-gradient-to-r from-primary/5 to-accent/5 p-8 border-b border-border">
                <div className="flex items-center justify-between mb-6">
                  <div className="flex items-center space-x-3">
                    <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
                      <span className="text-primary-foreground font-bold text-sm">A</span>
                    </div>
                    <div>
                      <h3 className="font-semibold text-foreground">Acurio Dashboard</h3>
                      <p className="text-sm text-muted-foreground">Real-time Financial Intelligence</p>
                    </div>
                  </div>
                  <Badge className="bg-green-100 text-green-800 border-green-200">
                    <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
                    Live
                  </Badge>
                </div>
                
                {/* Mock Dashboard Content */}
                <div className="grid md:grid-cols-4 gap-4 mb-6">
                  <div className="bg-white rounded-lg p-4 border border-border shadow-sm">
                    <div className="flex items-center justify-between mb-2">
                      <TrendingUp className="w-5 h-5 text-green-600" />
                      <span className="text-xs text-green-600 font-medium">+12.5%</span>
                    </div>
                    <div className="text-2xl font-bold text-foreground">$2.4M</div>
                    <div className="text-sm text-muted-foreground">Reconciled Today</div>
                  </div>
                  
                  <div className="bg-white rounded-lg p-4 border border-border shadow-sm">
                    <div className="flex items-center justify-between mb-2">
                      <Shield className="w-5 h-5 text-blue-600" />
                      <span className="text-xs text-blue-600 font-medium">98.7%</span>
                    </div>
                    <div className="text-2xl font-bold text-foreground">Compliance</div>
                    <div className="text-sm text-muted-foreground">Health Score</div>
                  </div>
                  
                  <div className="bg-white rounded-lg p-4 border border-border shadow-sm">
                    <div className="flex items-center justify-between mb-2">
                      <Zap className="w-5 h-5 text-purple-600" />
                      <span className="text-xs text-purple-600 font-medium">AI</span>
                    </div>
                    <div className="text-2xl font-bold text-foreground">1,247</div>
                    <div className="text-sm text-muted-foreground">Auto-Matched</div>
                  </div>
                  
                  <div className="bg-white rounded-lg p-4 border border-border shadow-sm">
                    <div className="flex items-center justify-between mb-2">
                      <FileText className="w-5 h-5 text-orange-600" />
                      <span className="text-xs text-orange-600 font-medium">3</span>
                    </div>
                    <div className="text-2xl font-bold text-foreground">Reports</div>
                    <div className="text-sm text-muted-foreground">Ready Today</div>
                  </div>
                </div>
              </div>

              {/* Main Dashboard Image */}
              <div className="relative">
                <img
                  src="/acurio-head.png"
                  alt="Acurio AI-Powered Financial Dashboard"
                  className="w-full h-auto"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-black/20 to-transparent"></div>
                <div className="absolute bottom-4 left-4 right-4">
                  <div className="bg-white/95 backdrop-blur-sm rounded-lg p-4 border border-white/20">
                    <div className="flex items-center justify-between">
                      <div>
                        <h4 className="font-semibold text-foreground">AI Reconciliation Engine</h4>
                        <p className="text-sm text-muted-foreground">Processing 2,847 transactions in real-time</p>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                        <span className="text-sm font-medium text-green-600">Active</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Feature Highlights */}
        <div className="grid md:grid-cols-3 gap-8 max-w-4xl mx-auto">
          <div className="text-center">
            <div className="w-16 h-16 bg-primary/10 rounded-2xl flex items-center justify-center mx-auto mb-4">
              <BarChart3 className="w-8 h-8 text-primary" />
            </div>
            <h3 className="text-xl font-semibold mb-2 text-foreground">Smart Analytics</h3>
            <p className="text-muted-foreground">
              AI-powered insights that predict compliance issues before they become problems
            </p>
          </div>
          
          <div className="text-center">
            <div className="w-16 h-16 bg-accent/10 rounded-2xl flex items-center justify-center mx-auto mb-4">
              <Shield className="w-8 h-8 text-accent" />
            </div>
            <h3 className="text-xl font-semibold mb-2 text-foreground">Auto-Compliance</h3>
            <p className="text-muted-foreground">
              Intelligent rule engine that adapts to your jurisdiction's requirements automatically
            </p>
          </div>
          
          <div className="text-center">
            <div className="w-16 h-16 bg-green-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
              <CheckCircle className="w-8 h-8 text-green-600" />
            </div>
            <h3 className="text-xl font-semibold mb-2 text-foreground">Zero Errors</h3>
            <p className="text-muted-foreground">
              Machine learning algorithms that learn from your patterns to eliminate mistakes
            </p>
          </div>
        </div>

        {/* CTA */}
        <div className="text-center mt-12">
          <Button 
            size="lg" 
            className="px-8 py-3 text-lg font-semibold shadow-lg"
            asChild
          >
            <a href="#waitlist">
              Start Your Free Trial
              <ArrowRight className="w-5 h-5 ml-2" />
            </a>
          </Button>
          <p className="text-sm text-muted-foreground mt-4">
            No credit card required • 14-day free trial • Cancel anytime
          </p>
        </div>
      </div>
    </section>
  )
}
