import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Checkbox } from "@/components/ui/checkbox"
import { Header } from "@/components/header"
import { Footer } from "@/components/footer"
import { CheckCircle, Clock, Shield, TrendingUp, Users, Zap } from "lucide-react"

export default function FreeTrialPage() {
  const benefits = [
    {
      icon: Clock,
      title: "30 Days Free",
      description: "Full access to all features with no credit card required",
    },
    {
      icon: Shield,
      title: "Enterprise Security",
      description: "Bank-grade encryption and compliance from day one",
    },
    {
      icon: TrendingUp,
      title: "Instant ROI",
      description: "See measurable improvements in your first week",
    },
    {
      icon: Users,
      title: "Dedicated Support",
      description: "Personal onboarding specialist and 24/7 chat support",
    },
    {
      icon: Zap,
      title: "Quick Setup",
      description: "Connect your systems and start reconciling in under 15 minutes",
    },
  ]

  return (
    <div className="min-h-screen bg-background">
      <Header />

      <main className="py-16">
        <div className="container mx-auto px-4">
          <div className="max-w-6xl mx-auto">
            {/* Hero Section */}
            <div className="text-center mb-16">
              <h1 className="text-4xl md:text-5xl font-bold text-foreground mb-6 text-balance">
                Start Your <span className="text-primary">Free 30-Day Trial</span>
              </h1>
              <p className="text-xl text-muted-foreground max-w-3xl mx-auto text-pretty">
                Experience the power of AI-driven compliance automation. No credit card required, full access to all
                features, and dedicated support to get you started.
              </p>
            </div>

            <div className="grid lg:grid-cols-2 gap-12 items-start">
              {/* Benefits Section */}
              <div>
                <h2 className="text-2xl font-bold text-foreground mb-8">What's Included in Your Trial</h2>
                <div className="space-y-6 mb-8">
                  {benefits.map((benefit, index) => (
                    <div key={index} className="flex items-start space-x-4">
                      <div className="w-10 h-10 bg-primary/10 rounded-lg flex items-center justify-center flex-shrink-0">
                        <benefit.icon className="w-5 h-5 text-primary" />
                      </div>
                      <div>
                        <h3 className="font-semibold text-foreground mb-1">{benefit.title}</h3>
                        <p className="text-muted-foreground text-sm">{benefit.description}</p>
                      </div>
                    </div>
                  ))}
                </div>

                {/* Trial Features */}
                <Card className="border-primary/20 bg-primary/5">
                  <CardHeader>
                    <CardTitle className="text-primary">Trial Includes</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ul className="space-y-2">
                      {[
                        "Process up to 1,000 transactions",
                        "AI-powered reconciliation",
                        "Multi-entity support",
                        "Compliance monitoring",
                        "Real-time analytics",
                        "API integrations",
                        "Explainable AI insights",
                      ].map((feature, index) => (
                        <li key={index} className="flex items-center space-x-2">
                          <CheckCircle className="w-4 h-4 text-primary" />
                          <span className="text-sm">{feature}</span>
                        </li>
                      ))}
                    </ul>
                  </CardContent>
                </Card>
              </div>

              {/* Signup Form */}
              <Card className="border-border shadow-lg">
                <CardHeader>
                  <CardTitle className="text-2xl">Start Your Free Trial</CardTitle>
                  <CardDescription>Get started in less than 2 minutes. No credit card required.</CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="grid md:grid-cols-2 gap-4">
                    <div>
                      <Label htmlFor="firstName">First Name</Label>
                      <Input id="firstName" placeholder="John" />
                    </div>
                    <div>
                      <Label htmlFor="lastName">Last Name</Label>
                      <Input id="lastName" placeholder="Doe" />
                    </div>
                  </div>

                  <div>
                    <Label htmlFor="email">Work Email</Label>
                    <Input id="email" type="email" placeholder="john@company.com" />
                  </div>

                  <div>
                    <Label htmlFor="company">Company Name</Label>
                    <Input id="company" placeholder="Your Company Inc." />
                  </div>

                  <div className="grid md:grid-cols-2 gap-4">
                    <div>
                      <Label htmlFor="companySize">Company Size</Label>
                      <Select>
                        <SelectTrigger>
                          <SelectValue placeholder="Select size" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="1-10">1-10 employees</SelectItem>
                          <SelectItem value="11-50">11-50 employees</SelectItem>
                          <SelectItem value="51-200">51-200 employees</SelectItem>
                          <SelectItem value="200+">200+ employees</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                    <div>
                      <Label htmlFor="role">Your Role</Label>
                      <Select>
                        <SelectTrigger>
                          <SelectValue placeholder="Select role" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="cfo">CFO</SelectItem>
                          <SelectItem value="controller">Controller</SelectItem>
                          <SelectItem value="accountant">Accountant</SelectItem>
                          <SelectItem value="finance-manager">Finance Manager</SelectItem>
                          <SelectItem value="other">Other</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                  </div>

                  <div>
                    <Label htmlFor="phone">Phone Number (Optional)</Label>
                    <Input id="phone" type="tel" placeholder="+1 (555) 123-4567" />
                  </div>

                  <div className="flex items-center space-x-2">
                    <Checkbox id="terms" />
                    <Label htmlFor="terms" className="text-sm">
                      I agree to the{" "}
                      <a href="#" className="text-primary hover:underline">
                        Terms of Service
                      </a>{" "}
                      and{" "}
                      <a href="#" className="text-primary hover:underline">
                        Privacy Policy
                      </a>
                    </Label>
                  </div>

                  <div className="flex items-center space-x-2">
                    <Checkbox id="marketing" />
                    <Label htmlFor="marketing" className="text-sm">
                      Send me product updates and compliance insights (optional)
                    </Label>
                  </div>

                  <Button className="w-full bg-primary hover:bg-primary/90 text-primary-foreground" size="lg">
                    Start My Free Trial
                  </Button>

                  <p className="text-xs text-muted-foreground text-center">
                    Your trial starts immediately. No credit card required. Cancel anytime.
                  </p>
                </CardContent>
              </Card>
            </div>

            {/* Social Proof */}
            <div className="mt-16 text-center">
              <p className="text-muted-foreground mb-8">Trusted by leading organizations worldwide</p>
              <div className="flex justify-center items-center space-x-8 opacity-60">
                <div className="text-2xl font-bold">TechCorp</div>
                <div className="text-2xl font-bold">GlobalMfg</div>
                <div className="text-2xl font-bold">RegionalBank</div>
                <div className="text-2xl font-bold">FinanceFirst</div>
              </div>
            </div>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  )
}
