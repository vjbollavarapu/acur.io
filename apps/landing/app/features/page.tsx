import { Header } from "@/components/header"
import { Footer } from "@/components/footer"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import {
  Brain,
  Shield,
  BarChart3,
  Zap,
  FileCheck,
  CheckCircle,
  Globe,
  Users,
  Clock,
  Target,
  Database,
  Lock,
} from "lucide-react"

const featureCategories = [
  {
    title: "AI-Powered Automation",
    description: "Advanced machine learning for intelligent financial processing",
    features: [
      {
        icon: Brain,
        title: "Smart Reconciliation",
        description: "99.9% accuracy with advanced pattern recognition and fuzzy matching algorithms",
        benefits: ["Reduces manual work by 80%", "Processes 10,000+ transactions per hour", "Self-learning algorithms"],
      },
      {
        icon: Target,
        title: "Predictive Analytics",
        description: "Forecast compliance risks and identify potential issues before they occur",
        benefits: ["Early risk detection", "Trend analysis", "Proactive compliance management"],
      },
      {
        icon: Zap,
        title: "Automated Workflows",
        description: "Intelligent process automation that adapts to your business rules",
        benefits: ["Custom rule engine", "Exception handling", "Seamless integrations"],
      },
    ],
  },
  {
    title: "Compliance & Security",
    description: "Enterprise-grade security with comprehensive regulatory compliance",
    features: [
      {
        icon: Shield,
        title: "Multi-Jurisdiction Compliance",
        description: "Stay compliant across US, Canada, EU, and UK regulatory frameworks",
        benefits: ["Real-time regulation updates", "Automated filing", "Audit trail management"],
      },
      {
        icon: Lock,
        title: "Bank-Level Security",
        description: "SOC 2 Type II certified with end-to-end encryption",
        benefits: ["256-bit encryption", "Multi-factor authentication", "Role-based access control"],
      },
      {
        icon: FileCheck,
        title: "Audit Readiness",
        description: "Complete audit trails with blockchain-verified records",
        benefits: ["Immutable records", "Detailed logging", "Compliance reporting"],
      },
    ],
  },
  {
    title: "Analytics & Insights",
    description: "Powerful analytics and reporting for data-driven decisions",
    features: [
      {
        icon: BarChart3,
        title: "Real-Time Dashboards",
        description: "Customizable dashboards with live compliance and financial metrics",
        benefits: ["Interactive visualizations", "Custom KPIs", "Mobile responsive"],
      },
      {
        icon: Database,
        title: "Advanced Reporting",
        description: "Generate comprehensive reports for stakeholders and regulators",
        benefits: ["Automated report generation", "Custom templates", "Export capabilities"],
      },
      {
        icon: Clock,
        title: "Performance Monitoring",
        description: "Track efficiency gains and process improvements over time",
        benefits: ["Benchmark tracking", "ROI analysis", "Process optimization"],
      },
    ],
  },
  {
    title: "Enterprise Integration",
    description: "Seamless integration with your existing financial ecosystem",
    features: [
      {
        icon: Globe,
        title: "Multi-Entity Support",
        description: "Manage multiple entities, currencies, and jurisdictions from one platform",
        benefits: ["Consolidated reporting", "Cross-entity analytics", "Centralized management"],
      },
      {
        icon: Users,
        title: "Team Collaboration",
        description: "Built-in collaboration tools for distributed finance teams",
        benefits: ["Role-based permissions", "Comment system", "Task management"],
      },
      {
        icon: CheckCircle,
        title: "API Integration",
        description: "Connect with 500+ financial systems and ERPs",
        benefits: ["RESTful APIs", "Webhook support", "Real-time sync"],
      },
    ],
  },
]

export default function FeaturesPage() {
  return (
    <div className="min-h-screen bg-background">
      <Header />
      <main className="py-20">
        <div className="container mx-auto px-4">
          {/* Hero Section */}
          <div className="text-center mb-16">
            <h1 className="text-4xl md:text-6xl font-bold mb-6 text-foreground text-balance">
              Powerful Features for Modern Finance
            </h1>
            <p className="text-xl text-muted-foreground max-w-3xl mx-auto text-pretty">
              Discover how Acurio's comprehensive feature set transforms reconciliation, compliance, and financial
              operations with cutting-edge AI technology.
            </p>
          </div>

          {/* Feature Categories */}
          <div className="space-y-20">
            {featureCategories.map((category, categoryIndex) => (
              <div key={categoryIndex}>
                <div className="text-center mb-12">
                  <h2 className="text-3xl md:text-4xl font-bold mb-4 text-foreground">{category.title}</h2>
                  <p className="text-lg text-muted-foreground max-w-2xl mx-auto">{category.description}</p>
                </div>

                <div className="grid md:grid-cols-3 gap-8">
                  {category.features.map((feature, featureIndex) => (
                    <Card key={featureIndex} className="border-border hover:shadow-lg transition-shadow">
                      <CardHeader>
                        <div className="w-12 h-12 bg-primary rounded-lg flex items-center justify-center mb-4">
                          <feature.icon className="w-6 h-6 text-primary-foreground" />
                        </div>
                        <CardTitle className="text-xl">{feature.title}</CardTitle>
                        <CardDescription className="text-base leading-relaxed">{feature.description}</CardDescription>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-2">
                          {feature.benefits.map((benefit, benefitIndex) => (
                            <div key={benefitIndex} className="flex items-center space-x-2">
                              <CheckCircle className="w-4 h-4 text-green-600 flex-shrink-0" />
                              <span className="text-sm text-muted-foreground">{benefit}</span>
                            </div>
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </div>
            ))}
          </div>

          {/* CTA Section */}
          <div className="text-center mt-20 p-12 bg-primary rounded-2xl text-primary-foreground">
            <h2 className="text-3xl font-bold mb-4">Ready to Experience These Features?</h2>
            <p className="text-xl mb-8 text-primary-foreground/90">
              See how Acurio can transform your financial operations with a personalized demo.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button size="lg" className="bg-white text-primary hover:bg-white/90">
                Schedule Demo
              </Button>
              <Button
                size="lg"
                variant="outline"
                className="border-white text-white hover:bg-white hover:text-primary bg-transparent"
              >
                Start Free Trial
              </Button>
            </div>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  )
}
