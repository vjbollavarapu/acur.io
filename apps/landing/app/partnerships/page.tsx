import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Textarea } from "@/components/ui/textarea"
import { Badge } from "@/components/ui/badge"
import { Header } from "@/components/header"
import { Footer } from "@/components/footer"
import { Handshake, TrendingUp, Users, Globe, Shield, Zap, CheckCircle, ArrowRight } from "lucide-react"

export default function PartnershipsPage() {
  const partnershipTypes = [
    {
      title: "Technology Partners",
      description: "ERP, accounting software, and fintech integrations",
      icon: Zap,
      benefits: [
        "Joint go-to-market opportunities",
        "Technical integration support",
        "Co-marketing programs",
        "Revenue sharing models",
      ],
      examples: ["SAP", "Oracle", "QuickBooks", "Xero", "NetSuite"],
    },
    {
      title: "Consulting Partners",
      description: "Implementation and advisory service providers",
      icon: Users,
      benefits: [
        "Certified training programs",
        "Implementation methodology",
        "Partner portal access",
        "Lead sharing programs",
      ],
      examples: ["Big 4 Firms", "Regional Consultancies", "Boutique Advisors"],
    },
    {
      title: "Regulatory Partners",
      description: "Government agencies and compliance bodies",
      icon: Shield,
      benefits: [
        "Regulatory compliance validation",
        "Industry credibility",
        "Policy influence opportunities",
        "Thought leadership platform",
      ],
      examples: ["Financial Regulators", "Tax Authorities", "Audit Bodies"],
    },
    {
      title: "Global Resellers",
      description: "Regional and international distribution partners",
      icon: Globe,
      benefits: [
        "Exclusive territory rights",
        "Localization support",
        "Marketing development funds",
        "Training and certification",
      ],
      examples: ["Regional VARs", "System Integrators", "Local Partners"],
    },
  ]

  const partnerBenefits = [
    {
      title: "Revenue Growth",
      description: "Average 40% revenue increase for certified partners",
      icon: TrendingUp,
    },
    {
      title: "Market Leadership",
      description: "Position as AI compliance innovation leader",
      icon: Shield,
    },
    {
      title: "Customer Success",
      description: "97% customer satisfaction with partner implementations",
      icon: CheckCircle,
    },
    {
      title: "Competitive Edge",
      description: "Exclusive access to cutting-edge AI technology",
      icon: Zap,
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
              <div className="w-16 h-16 bg-gradient-to-r from-primary to-purple-600 rounded-full flex items-center justify-center mx-auto mb-6">
                <Handshake className="w-8 h-8 text-white" />
              </div>
              <h1 className="text-4xl md:text-5xl font-bold text-foreground mb-6 text-balance">
                Partner with <span className="text-primary">Acurio</span>
              </h1>
              <p className="text-xl text-muted-foreground max-w-3xl mx-auto text-pretty">
                Join our global ecosystem of technology partners, consultants, and resellers. Together, we're
                transforming financial compliance with AI-powered solutions.
              </p>
            </div>

            {/* Partnership Benefits */}
            <div className="grid md:grid-cols-4 gap-6 mb-16">
              {partnerBenefits.map((benefit, index) => (
                <Card key={index} className="border-border text-center">
                  <CardContent className="p-6">
                    <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center mx-auto mb-4">
                      <benefit.icon className="w-6 h-6 text-primary" />
                    </div>
                    <h3 className="font-semibold text-foreground mb-2">{benefit.title}</h3>
                    <p className="text-sm text-muted-foreground">{benefit.description}</p>
                  </CardContent>
                </Card>
              ))}
            </div>

            {/* Partnership Types */}
            <div className="mb-16">
              <h2 className="text-3xl font-bold text-center text-foreground mb-12">Partnership Opportunities</h2>
              <div className="grid md:grid-cols-2 gap-8">
                {partnershipTypes.map((type, index) => (
                  <Card key={index} className="border-border hover:shadow-lg transition-shadow">
                    <CardHeader>
                      <div className="flex items-center space-x-3 mb-4">
                        <div className="w-10 h-10 bg-primary/10 rounded-lg flex items-center justify-center">
                          <type.icon className="w-5 h-5 text-primary" />
                        </div>
                        <div>
                          <CardTitle className="text-xl">{type.title}</CardTitle>
                          <CardDescription>{type.description}</CardDescription>
                        </div>
                      </div>
                    </CardHeader>
                    <CardContent>
                      <div className="mb-4">
                        <h4 className="font-semibold text-foreground mb-3">Partner Benefits</h4>
                        <ul className="space-y-2">
                          {type.benefits.map((benefit, benefitIndex) => (
                            <li key={benefitIndex} className="flex items-center space-x-2">
                              <CheckCircle className="w-4 h-4 text-primary flex-shrink-0" />
                              <span className="text-sm text-muted-foreground">{benefit}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                      <div className="mb-4">
                        <h4 className="font-semibold text-foreground mb-3">Examples</h4>
                        <div className="flex flex-wrap gap-2">
                          {type.examples.map((example, exampleIndex) => (
                            <Badge key={exampleIndex} variant="secondary" className="text-xs">
                              {example}
                            </Badge>
                          ))}
                        </div>
                      </div>
                      <Button className="w-full bg-transparent" variant="outline">
                        Learn More
                        <ArrowRight className="w-4 h-4 ml-2" />
                      </Button>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>

            {/* Partner Application Form */}
            <div className="grid lg:grid-cols-2 gap-12 items-start">
              {/* Success Stories */}
              <div>
                <h2 className="text-2xl font-bold text-foreground mb-6">Partner Success Stories</h2>
                <div className="space-y-6">
                  <Card className="border-primary/20 bg-primary/5">
                    <CardContent className="p-6">
                      <div className="flex items-center space-x-3 mb-3">
                        <div className="w-10 h-10 bg-primary rounded-lg flex items-center justify-center">
                          <span className="text-white font-bold">T</span>
                        </div>
                        <div>
                          <h3 className="font-semibold text-foreground">TechConsult Partners</h3>
                          <p className="text-sm text-muted-foreground">Implementation Partner</p>
                        </div>
                      </div>
                      <blockquote className="text-sm text-muted-foreground italic mb-3">
                        "Partnering with Acurio has transformed our practice. We've increased our compliance consulting
                        revenue by 60% and our clients love the AI-powered insights."
                      </blockquote>
                      <p className="text-xs text-muted-foreground">— Sarah Johnson, Managing Partner</p>
                    </CardContent>
                  </Card>

                  <Card className="border-border">
                    <CardContent className="p-6">
                      <div className="flex items-center space-x-3 mb-3">
                        <div className="w-10 h-10 bg-purple-600 rounded-lg flex items-center justify-center">
                          <span className="text-white font-bold">G</span>
                        </div>
                        <div>
                          <h3 className="font-semibold text-foreground">GlobalERP Solutions</h3>
                          <p className="text-sm text-muted-foreground">Technology Partner</p>
                        </div>
                      </div>
                      <blockquote className="text-sm text-muted-foreground italic mb-3">
                        "The Acurio integration has become our most requested feature. Joint customers see 85% faster
                        implementations and higher satisfaction scores."
                      </blockquote>
                      <p className="text-xs text-muted-foreground">— Michael Chen, VP of Partnerships</p>
                    </CardContent>
                  </Card>
                </div>

                <div className="mt-8 p-6 bg-slate-50 rounded-lg">
                  <h3 className="font-semibold text-foreground mb-3">Ready to Partner?</h3>
                  <p className="text-sm text-muted-foreground mb-4">
                    Join our partner ecosystem and start growing your business with AI-powered compliance solutions.
                  </p>
                  <div className="flex space-x-4">
                    <Button size="sm" variant="outline">
                      Partner Portal
                    </Button>
                    <Button size="sm" variant="outline">
                      Download Partner Kit
                    </Button>
                  </div>
                </div>
              </div>

              {/* Application Form */}
              <Card className="border-border shadow-lg">
                <CardHeader>
                  <CardTitle className="text-2xl">Apply for Partnership</CardTitle>
                  <CardDescription>Tell us about your organization and partnership interests</CardDescription>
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
                    <Label htmlFor="email">Business Email</Label>
                    <Input id="email" type="email" placeholder="john@company.com" />
                  </div>

                  <div className="grid md:grid-cols-2 gap-4">
                    <div>
                      <Label htmlFor="company">Company Name</Label>
                      <Input id="company" placeholder="Your Company Inc." />
                    </div>
                    <div>
                      <Label htmlFor="title">Job Title</Label>
                      <Input id="title" placeholder="VP of Partnerships" />
                    </div>
                  </div>

                  <div>
                    <Label htmlFor="partnershipType">Partnership Type</Label>
                    <Select>
                      <SelectTrigger>
                        <SelectValue placeholder="Select partnership type" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="technology">Technology Partner</SelectItem>
                        <SelectItem value="consulting">Consulting Partner</SelectItem>
                        <SelectItem value="regulatory">Regulatory Partner</SelectItem>
                        <SelectItem value="reseller">Global Reseller</SelectItem>
                        <SelectItem value="other">Other</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="grid md:grid-cols-2 gap-4">
                    <div>
                      <Label htmlFor="companySize">Company Size</Label>
                      <Select>
                        <SelectTrigger>
                          <SelectValue placeholder="Select size" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="startup">Startup (1-50)</SelectItem>
                          <SelectItem value="mid">Mid-size (51-500)</SelectItem>
                          <SelectItem value="enterprise">Enterprise (500+)</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                    <div>
                      <Label htmlFor="region">Primary Region</Label>
                      <Select>
                        <SelectTrigger>
                          <SelectValue placeholder="Select region" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="north-america">North America</SelectItem>
                          <SelectItem value="europe">Europe</SelectItem>
                          <SelectItem value="asia-pacific">Asia Pacific</SelectItem>
                          <SelectItem value="latin-america">Latin America</SelectItem>
                          <SelectItem value="other">Other</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                  </div>

                  <div>
                    <Label htmlFor="description">Partnership Proposal</Label>
                    <Textarea
                      id="description"
                      placeholder="Describe your partnership proposal, target market, and how you plan to work with Acurio..."
                      rows={4}
                    />
                  </div>

                  <Button className="w-full bg-primary hover:bg-primary/90 text-primary-foreground" size="lg">
                    Submit Partnership Application
                    <ArrowRight className="w-4 h-4 ml-2" />
                  </Button>

                  <p className="text-xs text-muted-foreground text-center">
                    Our partnership team will review your application and respond within 3-5 business days.
                  </p>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  )
}
