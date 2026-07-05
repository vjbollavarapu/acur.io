import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Check, Star } from "lucide-react"
import { Header } from "@/components/header"
import { Footer } from "@/components/footer"

export default function PricingPage() {
  const plans = [
    {
      name: "Starter",
      price: "$99 - $199",
      period: "per month",
      description: "Perfect for freelancers and small businesses",
      bestFor: "Freelancers / SMEs",
      features: ["Up to 500 transactions", "1 company, 1 user", "AI Reconciliation", "Basic Filing", "Email Support"],
      popular: false,
    },
    {
      name: "Growth",
      price: "$499 - $799",
      period: "per month",
      description: "Ideal for growing firms with multiple entities",
      bestFor: "Growing Firms",
      features: [
        "Up to 5,000 transactions",
        "Multi-entity support",
        "AI Tax Classification",
        "Filing Automation",
        "Priority Support",
        "Advanced Analytics",
      ],
      popular: true,
    },
    {
      name: "Enterprise",
      price: "$1,500 - $3,000",
      period: "per month",
      description: "Comprehensive solution for large organizations",
      bestFor: "Large Firms / Global Ops",
      features: [
        "Unlimited transactions",
        "Multi-jurisdiction support",
        "AI Advisory Insights",
        "Predictive Forecasting",
        "Priority Onboarding & Support",
        "Custom Integrations",
        "Dedicated Account Manager",
      ],
      popular: false,
    },
    {
      name: "Regulator Portal",
      price: "Custom Pricing",
      period: "contact us",
      description: "Specialized portal for government oversight",
      bestFor: "Government & Regulators",
      features: [
        "Read-only dashboards",
        "Risk-based compliance",
        "AI Audit Trail",
        "Multi-firm oversight",
        "Regulatory Reporting",
        "Custom Compliance Rules",
      ],
      popular: false,
    },
  ]

  const addOns = [
    {
      name: "AI Audit Trail & Explainability",
      price: "$300/month",
      description: "Complete transparency into AI decision-making processes",
    },
    {
      name: "Multi-Country Compliance Pack",
      price: "$500/month",
      description: "Extended compliance support for international operations",
    },
    {
      name: "Pay-Per-Transaction Beyond Tier",
      price: "$0.25 - $0.50",
      description: "Flexible pricing for transactions exceeding plan limits",
    },
    {
      name: "Pay-Per-Filing",
      price: "$15 - $25 per submission",
      description: "Additional filing services as needed",
    },
  ]

  return (
    <div className="min-h-screen bg-background">
      <Header />

      <main className="container mx-auto px-4 py-16">
        {/* Hero Section */}
        <div className="text-center mb-16">
          <h1 className="text-4xl md:text-5xl font-bold text-foreground mb-6 text-balance">
            Choose Your <span className="text-primary">Acurio</span> Plan
          </h1>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto text-pretty">
            Transparent pricing for AI-powered reconciliation and tax compliance. Scale with confidence as your business
            grows.
          </p>
        </div>

        {/* Pricing Cards */}
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8 mb-16">
          {plans.map((plan, index) => (
            <Card
              key={index}
              className={`relative ${plan.popular ? "border-primary shadow-lg scale-105" : "border-border"}`}
            >
              {plan.popular && (
                <Badge className="absolute -top-3 left-1/2 transform -translate-x-1/2 bg-primary text-primary-foreground">
                  <Star className="w-3 h-3 mr-1" />
                  Most Popular
                </Badge>
              )}

              <CardHeader className="text-center pb-4">
                <CardTitle className="text-2xl font-bold text-foreground">{plan.name}</CardTitle>
                <CardDescription className="text-muted-foreground mb-4">{plan.description}</CardDescription>
                <div className="mb-2">
                  <span className="text-3xl font-bold text-foreground">{plan.price}</span>
                  <span className="text-muted-foreground ml-2">/{plan.period}</span>
                </div>
                <Badge variant="secondary" className="mx-auto">
                  {plan.bestFor}
                </Badge>
              </CardHeader>

              <CardContent>
                <ul className="space-y-3 mb-6">
                  {plan.features.map((feature, featureIndex) => (
                    <li key={featureIndex} className="flex items-start">
                      <Check className="w-5 h-5 text-primary mr-3 mt-0.5 flex-shrink-0" />
                      <span className="text-foreground">{feature}</span>
                    </li>
                  ))}
                </ul>

                <Button
                  className={`w-full ${plan.popular ? "bg-primary hover:bg-primary/90" : "bg-secondary hover:bg-secondary/80"}`}
                  variant={plan.popular ? "default" : "secondary"}
                >
                  {plan.name === "Regulator Portal" ? "Contact Sales" : "Get Started"}
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Add-ons Section */}
        <div className="bg-muted/30 rounded-2xl p-8 mb-16">
          <div className="text-center mb-8">
            <h2 className="text-3xl font-bold text-foreground mb-4">Add-On Services</h2>
            <p className="text-muted-foreground">
              Enhance your Acurio experience with specialized features and services
            </p>
          </div>

          <div className="grid md:grid-cols-2 gap-6">
            {addOns.map((addOn, index) => (
              <Card key={index} className="border-border">
                <CardContent className="p-6">
                  <div className="flex justify-between items-start mb-3">
                    <h3 className="font-semibold text-foreground">{addOn.name}</h3>
                    <Badge variant="outline" className="text-primary border-primary">
                      {addOn.price}
                    </Badge>
                  </div>
                  <p className="text-muted-foreground text-sm">{addOn.description}</p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>

        {/* CTA Section */}
        <div className="text-center bg-gradient-to-r from-primary/10 to-purple-500/10 rounded-2xl p-12">
          <h2 className="text-3xl font-bold text-foreground mb-4">Ready to Transform Your Compliance Process?</h2>
          <p className="text-muted-foreground mb-8 max-w-2xl mx-auto">
            Join thousands of firms already using Acurio to automate reconciliation, ensure compliance, and gain
            AI-powered insights.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button size="lg" className="bg-primary hover:bg-primary/90" asChild>
              <a href="/free-trial">Start Free Trial</a>
            </Button>
            <Button size="lg" variant="outline">
              Schedule Demo
            </Button>
          </div>
          <div className="mt-6">
            <p className="text-sm text-muted-foreground">
              Know someone who could benefit?{" "}
              <a href="/referral" className="text-primary hover:underline font-medium">
                Refer them and earn rewards
              </a>
            </p>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  )
}
