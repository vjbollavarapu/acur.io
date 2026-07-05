import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Header } from "@/components/header"
import { Footer } from "@/components/footer"
import { Brain, Globe, Zap, Shield, TrendingUp, Users, CheckCircle } from "lucide-react"

export default function AddOnsPage() {
  const addOns = [
    {
      name: "AI Audit Trail & Explainability",
      price: "$300",
      period: "per month",
      description: "Complete transparency into AI decision-making processes with detailed audit trails",
      icon: Brain,
      category: "AI & Analytics",
      features: [
        "Real-time AI decision explanations",
        "Comprehensive audit trail logging",
        "Regulatory compliance documentation",
        "Custom explanation templates",
        "Historical decision analysis",
        "Confidence scoring and rationale",
      ],
      benefits: [
        "Meet regulatory transparency requirements",
        "Build trust with stakeholders",
        "Reduce audit preparation time by 70%",
        "Improve AI model understanding",
      ],
      popular: true,
    },
    {
      name: "Multi-Country Compliance Pack",
      price: "$500",
      period: "per month",
      description: "Extended compliance support for international operations across multiple jurisdictions",
      icon: Globe,
      category: "Compliance",
      features: [
        "Support for 25+ countries",
        "Local regulatory rule sets",
        "Multi-currency reconciliation",
        "Regional reporting formats",
        "Local language support",
        "Jurisdiction-specific workflows",
      ],
      benefits: [
        "Expand globally with confidence",
        "Reduce compliance complexity",
        "Centralized multi-country management",
        "Local expertise built-in",
      ],
      popular: false,
    },
    {
      name: "Advanced Analytics Suite",
      price: "$400",
      period: "per month",
      description: "Predictive insights and advanced analytics for strategic financial planning",
      icon: TrendingUp,
      category: "Analytics",
      features: [
        "Predictive cash flow modeling",
        "Risk trend analysis",
        "Custom dashboard builder",
        "Advanced reporting engine",
        "Data visualization tools",
        "Benchmark comparisons",
      ],
      benefits: [
        "Make data-driven decisions",
        "Identify risks before they occur",
        "Improve financial forecasting",
        "Gain competitive insights",
      ],
      popular: false,
    },
    {
      name: "Enterprise Security Plus",
      price: "$600",
      period: "per month",
      description: "Enhanced security features for enterprise-grade data protection and compliance",
      icon: Shield,
      category: "Security",
      features: [
        "Advanced encryption (AES-256)",
        "Single Sign-On (SSO) integration",
        "Multi-factor authentication",
        "Role-based access controls",
        "Data loss prevention",
        "Security monitoring & alerts",
      ],
      benefits: [
        "Meet enterprise security standards",
        "Protect sensitive financial data",
        "Streamline user management",
        "Ensure regulatory compliance",
      ],
      popular: false,
    },
    {
      name: "API Integration Hub",
      price: "$250",
      period: "per month",
      description: "Advanced API capabilities and custom integrations with third-party systems",
      icon: Zap,
      category: "Integration",
      features: [
        "Unlimited API calls",
        "Custom webhook support",
        "Real-time data synchronization",
        "Integration marketplace access",
        "Developer tools & SDKs",
        "Priority integration support",
      ],
      benefits: [
        "Connect any system seamlessly",
        "Automate data workflows",
        "Reduce manual data entry",
        "Build custom solutions",
      ],
      popular: false,
    },
    {
      name: "Dedicated Success Manager",
      price: "$800",
      period: "per month",
      description: "Personal success manager for strategic guidance and optimization support",
      icon: Users,
      category: "Support",
      features: [
        "Dedicated success manager",
        "Monthly strategy sessions",
        "Custom training programs",
        "Performance optimization",
        "Priority technical support",
        "Quarterly business reviews",
      ],
      benefits: [
        "Maximize platform ROI",
        "Get strategic guidance",
        "Accelerate team adoption",
        "Continuous optimization",
      ],
      popular: false,
    },
  ]

  const payPerUse = [
    {
      name: "Pay-Per-Transaction",
      price: "$0.25 - $0.50",
      description: "Flexible pricing for transactions exceeding your plan limits",
      details: "Perfect for seasonal businesses or unexpected volume spikes",
    },
    {
      name: "Pay-Per-Filing",
      price: "$15 - $25",
      description: "Additional filing services as needed",
      details: "On-demand regulatory filings and compliance submissions",
    },
    {
      name: "Custom Consultation",
      price: "$200/hour",
      description: "Expert consultation for complex compliance scenarios",
      details: "Access to our compliance experts for specialized guidance",
    },
  ]

  const categories = ["All", "AI & Analytics", "Compliance", "Security", "Integration", "Support"]

  return (
    <div className="min-h-screen bg-background">
      <Header />

      <main className="py-16">
        <div className="container mx-auto px-4">
          <div className="max-w-6xl mx-auto">
            {/* Hero Section */}
            <div className="text-center mb-16">
              <h1 className="text-4xl md:text-5xl font-bold text-foreground mb-6 text-balance">
                Enhance Your <span className="text-primary">Acurio</span> Experience
              </h1>
              <p className="text-xl text-muted-foreground max-w-3xl mx-auto text-pretty">
                Extend your platform capabilities with specialized add-ons designed for advanced compliance, security,
                and analytics needs.
              </p>
            </div>

            {/* Category Filter */}
            <div className="flex flex-wrap justify-center gap-2 mb-12">
              {categories.map((category, index) => (
                <Badge
                  key={index}
                  variant={index === 0 ? "default" : "secondary"}
                  className="cursor-pointer hover:bg-primary hover:text-primary-foreground transition-colors"
                >
                  {category}
                </Badge>
              ))}
            </div>

            {/* Add-On Cards */}
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8 mb-16">
              {addOns.map((addOn, index) => (
                <Card
                  key={index}
                  className={`border-border hover:shadow-lg transition-shadow relative ${
                    addOn.popular ? "border-primary shadow-md" : ""
                  }`}
                >
                  {addOn.popular && (
                    <Badge className="absolute -top-3 left-1/2 transform -translate-x-1/2 bg-primary text-primary-foreground">
                      Most Popular
                    </Badge>
                  )}

                  <CardHeader>
                    <div className="flex items-center space-x-3 mb-4">
                      <div className="w-10 h-10 bg-primary/10 rounded-lg flex items-center justify-center">
                        <addOn.icon className="w-5 h-5 text-primary" />
                      </div>
                      <Badge variant="outline" className="text-xs">
                        {addOn.category}
                      </Badge>
                    </div>
                    <CardTitle className="text-xl mb-2">{addOn.name}</CardTitle>
                    <div className="mb-3">
                      <span className="text-2xl font-bold text-primary">{addOn.price}</span>
                      <span className="text-muted-foreground ml-1">/{addOn.period}</span>
                    </div>
                    <CardDescription className="text-sm">{addOn.description}</CardDescription>
                  </CardHeader>

                  <CardContent>
                    <div className="mb-6">
                      <h4 className="font-semibold text-foreground mb-3">Features</h4>
                      <ul className="space-y-2">
                        {addOn.features.slice(0, 4).map((feature, featureIndex) => (
                          <li key={featureIndex} className="flex items-start space-x-2">
                            <CheckCircle className="w-4 h-4 text-primary mt-0.5 flex-shrink-0" />
                            <span className="text-sm text-muted-foreground">{feature}</span>
                          </li>
                        ))}
                        {addOn.features.length > 4 && (
                          <li className="text-sm text-muted-foreground">+ {addOn.features.length - 4} more features</li>
                        )}
                      </ul>
                    </div>

                    <div className="mb-6">
                      <h4 className="font-semibold text-foreground mb-3">Key Benefits</h4>
                      <ul className="space-y-1">
                        {addOn.benefits.slice(0, 2).map((benefit, benefitIndex) => (
                          <li key={benefitIndex} className="text-sm text-muted-foreground">
                            • {benefit}
                          </li>
                        ))}
                      </ul>
                    </div>

                    <Button
                      className={`w-full ${
                        addOn.popular ? "bg-primary hover:bg-primary/90" : "bg-secondary hover:bg-secondary/80"
                      }`}
                      variant={addOn.popular ? "default" : "secondary"}
                    >
                      Add to Plan
                    </Button>
                  </CardContent>
                </Card>
              ))}
            </div>

            {/* Pay-Per-Use Services */}
            <div className="bg-muted/30 rounded-2xl p-8 mb-16">
              <div className="text-center mb-8">
                <h2 className="text-3xl font-bold text-foreground mb-4">Pay-Per-Use Services</h2>
                <p className="text-muted-foreground">Flexible options for occasional needs and usage spikes</p>
              </div>

              <div className="grid md:grid-cols-3 gap-6">
                {payPerUse.map((service, index) => (
                  <Card key={index} className="border-border">
                    <CardContent className="p-6 text-center">
                      <h3 className="font-semibold text-foreground mb-2">{service.name}</h3>
                      <div className="text-2xl font-bold text-primary mb-3">{service.price}</div>
                      <p className="text-sm text-muted-foreground mb-3">{service.description}</p>
                      <p className="text-xs text-muted-foreground">{service.details}</p>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>

            {/* CTA Section */}
            <div className="text-center bg-gradient-to-r from-primary/10 to-purple-500/10 rounded-2xl p-12">
              <h2 className="text-3xl font-bold text-foreground mb-4">Need a Custom Solution?</h2>
              <p className="text-muted-foreground mb-8 max-w-2xl mx-auto">
                Our team can create custom add-ons and integrations tailored to your specific compliance and business
                requirements.
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button size="lg" className="bg-primary hover:bg-primary/90">
                  Contact Sales
                </Button>
                <Button size="lg" variant="outline">
                  Schedule Consultation
                </Button>
              </div>
            </div>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  )
}
