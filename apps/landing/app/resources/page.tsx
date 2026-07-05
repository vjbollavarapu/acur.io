import { Header } from "@/components/header"
import { Footer } from "@/components/footer"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { FileText, Video, BookOpen, Download, Search, Calendar, ArrowRight } from "lucide-react"

const resourceCategories = [
  {
    title: "Whitepapers & Research",
    description: "In-depth analysis and industry insights",
    icon: FileText,
    resources: [
      {
        title: "The Future of AI in Financial Compliance",
        description: "Comprehensive analysis of AI adoption trends in financial services",
        type: "Whitepaper",
        date: "March 2024",
        downloadUrl: "#",
      },
      {
        title: "Regulatory Technology Benchmark Report 2024",
        description: "Industry benchmarks and best practices for RegTech implementation",
        type: "Research Report",
        date: "February 2024",
        downloadUrl: "#",
      },
      {
        title: "ROI Analysis: Automated Reconciliation Systems",
        description: "Quantifying the business impact of automation in financial operations",
        type: "Case Study",
        date: "January 2024",
        downloadUrl: "#",
      },
    ],
  },
  {
    title: "Video Resources",
    description: "Visual guides and product demonstrations",
    icon: Video,
    resources: [
      {
        title: "Acurio Platform Overview Demo",
        description: "Complete walkthrough of Acurio's core features and capabilities",
        type: "Product Demo",
        date: "March 2024",
        downloadUrl: "#",
      },
      {
        title: "Implementing AI in Financial Workflows",
        description: "Best practices webinar with industry experts",
        type: "Webinar",
        date: "February 2024",
        downloadUrl: "#",
      },
      {
        title: "Customer Success Story: TechCorp Solutions",
        description: "How TechCorp achieved 80% efficiency gains with Acurio",
        type: "Case Study Video",
        date: "January 2024",
        downloadUrl: "#",
      },
    ],
  },
  {
    title: "Documentation & Guides",
    description: "Technical documentation and implementation guides",
    icon: BookOpen,
    resources: [
      {
        title: "API Integration Guide",
        description: "Complete guide to integrating with Acurio's REST API",
        type: "Technical Guide",
        date: "March 2024",
        downloadUrl: "#",
      },
      {
        title: "Compliance Configuration Manual",
        description: "Step-by-step guide to configuring compliance rules and workflows",
        type: "User Manual",
        date: "February 2024",
        downloadUrl: "#",
      },
      {
        title: "Security & Privacy Best Practices",
        description: "Guidelines for maintaining security and privacy compliance",
        type: "Best Practices",
        date: "January 2024",
        downloadUrl: "#",
      },
    ],
  },
]

const caseStudies = [
  {
    company: "TechCorp Solutions",
    industry: "Technology Services",
    size: "500+ employees",
    challenge: "Manual reconciliation taking 40+ hours monthly with 3% error rate",
    solution: "Implemented Acurio's AI-powered reconciliation across 15 subsidiaries",
    results: {
      timeSaved: "85%",
      errorReduction: "99.2%",
      costSavings: "$180,000 annually",
      roi: "340%",
    },
    quote: "Acurio transformed our month-end close from a 5-day nightmare to a 6-hour automated process.",
    author: "Sarah Johnson, CFO",
    image: "/professional-woman-ceo.png",
  },
  {
    company: "Global Manufacturing Inc",
    industry: "Manufacturing",
    size: "2,000+ employees",
    challenge: "Multi-currency reconciliation across 12 countries with compliance gaps",
    solution: "Deployed Acurio's multi-jurisdiction compliance platform",
    results: {
      timeSaved: "70%",
      errorReduction: "98.7%",
      costSavings: "$450,000 annually",
      roi: "280%",
    },
    quote: "The AI explanations help our team understand complex reconciliation decisions instantly.",
    author: "Michael Chen, Finance Director",
    image: "/professional-woman-ceo.png",
  },
  {
    company: "Regional Bank Corp",
    industry: "Financial Services",
    size: "1,200+ employees",
    challenge: "Regulatory compliance across multiple jurisdictions with manual oversight",
    solution: "Integrated Acurio's regulator portal and automated compliance monitoring",
    results: {
      timeSaved: "60%",
      errorReduction: "99.8%",
      costSavings: "$320,000 annually",
      roi: "420%",
    },
    quote: "Regulators love the transparency. We've had zero compliance issues since implementation.",
    author: "Lisa Rodriguez, Chief Compliance Officer",
    image: "/professional-woman-ceo.png",
  },
]

const upcomingWebinars = [
  {
    title: "AI-Powered Risk Management in 2024",
    date: "April 15, 2024",
    time: "2:00 PM EST",
    speaker: "Dr. Sarah Chen, CEO",
    description: "Explore the latest developments in AI-driven risk management and compliance monitoring.",
    attendees: "450+ registered",
    level: "Intermediate",
    duration: "60 minutes",
  },
  {
    title: "Regulatory Changes: What Finance Teams Need to Know",
    date: "April 22, 2024",
    time: "1:00 PM EST",
    speaker: "Emily Watson, Chief Compliance Officer",
    description: "Stay ahead of upcoming regulatory changes and their impact on your operations.",
    attendees: "320+ registered",
    level: "All Levels",
    duration: "45 minutes",
  },
  {
    title: "Maximizing ROI with Automated Reconciliation",
    date: "April 29, 2024",
    time: "3:00 PM EST",
    speaker: "Michael Rodriguez, CTO",
    description: "Learn strategies to maximize return on investment from automation initiatives.",
    attendees: "280+ registered",
    level: "Advanced",
    duration: "75 minutes",
  },
]

export default function ResourcesPage() {
  return (
    <div className="min-h-screen bg-background">
      <Header />
      <main className="py-20">
        <div className="container mx-auto px-4">
          {/* Hero Section */}
          <div className="text-center mb-16">
            <h1 className="text-4xl md:text-6xl font-bold mb-6 text-foreground text-balance">Resources & Insights</h1>
            <p className="text-xl text-muted-foreground max-w-3xl mx-auto text-pretty">
              Access our comprehensive library of whitepapers, guides, videos, and industry insights to stay ahead in
              financial compliance and AI technology.
            </p>
          </div>

          {/* Search Bar */}
          <div className="max-w-2xl mx-auto mb-16">
            <div className="relative">
              <Search className="absolute left-3 top-3 h-5 w-5 text-muted-foreground" />
              <Input
                placeholder="Search resources, topics, or keywords..."
                className="pl-10 py-3 text-lg border-border"
              />
            </div>
          </div>

          {/* Resource Categories */}
          <div className="space-y-16 mb-20">
            {resourceCategories.map((category, categoryIndex) => (
              <div key={categoryIndex}>
                <div className="flex items-center space-x-3 mb-8">
                  <div className="w-10 h-10 bg-primary rounded-lg flex items-center justify-center">
                    <category.icon className="w-5 h-5 text-primary-foreground" />
                  </div>
                  <div>
                    <h2 className="text-2xl md:text-3xl font-bold text-foreground">{category.title}</h2>
                    <p className="text-muted-foreground">{category.description}</p>
                  </div>
                </div>

                <div className="grid md:grid-cols-3 gap-6">
                  {category.resources.map((resource, resourceIndex) => (
                    <Card key={resourceIndex} className="border-border hover:shadow-lg transition-shadow">
                      <CardHeader>
                        <div className="flex items-center justify-between mb-2">
                          <Badge variant="secondary">{resource.type}</Badge>
                          <span className="text-sm text-muted-foreground">{resource.date}</span>
                        </div>
                        <CardTitle className="text-lg leading-tight">{resource.title}</CardTitle>
                        <CardDescription className="leading-relaxed">{resource.description}</CardDescription>
                      </CardHeader>
                      <CardContent>
                        <Button className="w-full bg-transparent" variant="outline">
                          <Download className="w-4 h-4 mr-2" />
                          Download
                        </Button>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </div>
            ))}
          </div>

          {/* Customer Success Stories */}
          <div className="mb-20">
            <div className="text-center mb-12">
              <h2 className="text-3xl md:text-4xl font-bold mb-4 text-foreground">Customer Success Stories</h2>
              <p className="text-xl text-muted-foreground max-w-3xl mx-auto text-pretty">
                See how leading organizations are transforming their compliance processes with Acurio
              </p>
            </div>

            <div className="space-y-12">
              {caseStudies.map((study, index) => (
                <Card key={index} className="border-border overflow-hidden">
                  <div className="grid md:grid-cols-2 gap-0">
                    <div className="p-8">
                      <div className="flex items-center space-x-4 mb-6">
                        <div className="w-12 h-12 bg-primary rounded-lg flex items-center justify-center">
                          <span className="text-primary-foreground font-bold text-lg">{study.company.charAt(0)}</span>
                        </div>
                        <div>
                          <h3 className="text-xl font-bold text-foreground">{study.company}</h3>
                          <p className="text-muted-foreground">
                            {study.industry} • {study.size}
                          </p>
                        </div>
                      </div>

                      <div className="space-y-4 mb-6">
                        <div>
                          <h4 className="font-semibold text-foreground mb-2">Challenge</h4>
                          <p className="text-muted-foreground text-sm">{study.challenge}</p>
                        </div>
                        <div>
                          <h4 className="font-semibold text-foreground mb-2">Solution</h4>
                          <p className="text-muted-foreground text-sm">{study.solution}</p>
                        </div>
                      </div>

                      <blockquote className="border-l-4 border-primary pl-4 italic text-foreground mb-4">
                        "{study.quote}"
                      </blockquote>
                      <p className="text-sm text-muted-foreground">— {study.author}</p>
                    </div>

                    <div className="bg-slate-50 p-8 flex flex-col justify-center">
                      <h4 className="font-semibold text-foreground mb-6 text-center">Key Results</h4>
                      <div className="grid grid-cols-2 gap-6">
                        <div className="text-center">
                          <div className="text-2xl font-bold text-green-600">{study.results.timeSaved}</div>
                          <div className="text-sm text-muted-foreground">Time Saved</div>
                        </div>
                        <div className="text-center">
                          <div className="text-2xl font-bold text-blue-600">{study.results.errorReduction}</div>
                          <div className="text-sm text-muted-foreground">Accuracy Rate</div>
                        </div>
                        <div className="text-center">
                          <div className="text-2xl font-bold text-purple-600">{study.results.costSavings}</div>
                          <div className="text-sm text-muted-foreground">Annual Savings</div>
                        </div>
                        <div className="text-center">
                          <div className="text-2xl font-bold text-cyan-600">{study.results.roi}</div>
                          <div className="text-sm text-muted-foreground">ROI</div>
                        </div>
                      </div>
                    </div>
                  </div>
                </Card>
              ))}
            </div>
          </div>

          {/* Upcoming Webinars */}
          <div className="bg-card rounded-2xl p-8 mb-16">
            <div className="flex items-center space-x-3 mb-8">
              <Calendar className="w-6 h-6 text-primary" />
              <h2 className="text-2xl md:text-3xl font-bold text-card-foreground">Upcoming Webinars</h2>
            </div>
            <div className="grid md:grid-cols-3 gap-6">
              {upcomingWebinars.map((webinar, index) => (
                <Card key={index} className="border-border">
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between mb-3">
                      <Badge variant="secondary">{webinar.level}</Badge>
                      <span className="text-xs text-muted-foreground">{webinar.duration}</span>
                    </div>
                    <div className="text-sm text-muted-foreground mb-2">
                      {webinar.date} • {webinar.time}
                    </div>
                    <h3 className="text-lg font-semibold mb-3 text-foreground">{webinar.title}</h3>
                    <p className="text-sm text-muted-foreground mb-4 leading-relaxed">{webinar.description}</p>
                    <div className="text-xs text-green-600 mb-4">{webinar.attendees}</div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-medium text-primary">{webinar.speaker}</span>
                      <Button size="sm">
                        Register
                        <ArrowRight className="w-3 h-3 ml-1" />
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          {/* Newsletter Signup */}
          <div className="text-center bg-primary rounded-2xl p-12 text-primary-foreground">
            <h2 className="text-3xl font-bold mb-4">Stay Updated</h2>
            <p className="text-xl mb-8 text-primary-foreground/90">
              Get the latest insights, resources, and product updates delivered to your inbox.
            </p>
            <div className="max-w-md mx-auto flex gap-4">
              <Input placeholder="Enter your email" className="bg-white text-foreground border-white" />
              <Button className="bg-white text-primary hover:bg-white/90">Subscribe</Button>
            </div>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  )
}
