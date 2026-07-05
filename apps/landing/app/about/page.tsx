import { Header } from "@/components/header"
import { Footer } from "@/components/footer"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Award, Users, Globe, TrendingUp, Target, Heart, Lightbulb, Shield } from "lucide-react"

const stats = [
  { label: "Clients Worldwide", value: "2,500+", icon: Users },
  { label: "Transactions Processed", value: "$50B+", icon: TrendingUp },
  { label: "Countries Supported", value: "25+", icon: Globe },
  { label: "Accuracy Rate", value: "99.9%", icon: Target },
]

const team = [
  {
    name: "Sarah Chen",
    role: "CEO & Co-Founder",
    bio: "Former Goldman Sachs VP with 15 years in financial technology and regulatory compliance.",
    image: "/professional-woman-ceo.png",
  },
  {
    name: "Michael Rodriguez",
    role: "CTO & Co-Founder",
    bio: "Ex-Google AI researcher specializing in machine learning applications for financial services.",
    image: "/professional-man-cto.png",
  },
  {
    name: "Emily Watson",
    role: "Chief Compliance Officer",
    bio: "20+ years regulatory experience across SEC, CFTC, and international financial authorities.",
    image: "/professional-woman-compliance-officer.jpg",
  },
  {
    name: "David Kim",
    role: "VP of Engineering",
    bio: "Former Microsoft architect with expertise in scalable financial infrastructure and security.",
    image: "/professional-engineer.png",
  },
]

const values = [
  {
    icon: Shield,
    title: "Trust & Transparency",
    description:
      "We believe in complete transparency in AI decision-making and maintain the highest security standards.",
  },
  {
    icon: Lightbulb,
    title: "Innovation",
    description: "Continuously pushing the boundaries of what's possible in financial technology and AI.",
  },
  {
    icon: Heart,
    title: "Customer Success",
    description: "Our success is measured by our clients' success and their trust in our platform.",
  },
  {
    icon: Award,
    title: "Excellence",
    description: "Committed to delivering exceptional quality in every aspect of our platform and service.",
  },
]

export default function AboutPage() {
  return (
    <div className="min-h-screen bg-background">
      <Header />
      <main className="py-20">
        <div className="container mx-auto px-4">
          {/* Hero Section */}
          <div className="text-center mb-20">
            <h1 className="text-4xl md:text-6xl font-bold mb-6 text-foreground text-balance">
              Transforming Finance with AI
            </h1>
            <p className="text-xl text-muted-foreground max-w-3xl mx-auto text-pretty">
              Founded in 2019, Acurio emerged from the vision to make financial compliance intelligent, automated, and
              accessible to organizations of all sizes.
            </p>
          </div>

          {/* Stats Section */}
          <div className="grid md:grid-cols-4 gap-8 mb-20">
            {stats.map((stat, index) => (
              <Card key={index} className="text-center border-border">
                <CardContent className="p-6">
                  <div className="w-12 h-12 bg-primary rounded-lg flex items-center justify-center mx-auto mb-4">
                    <stat.icon className="w-6 h-6 text-primary-foreground" />
                  </div>
                  <div className="text-3xl font-bold text-foreground mb-2">{stat.value}</div>
                  <div className="text-muted-foreground">{stat.label}</div>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Mission Section */}
          <div className="grid lg:grid-cols-2 gap-12 items-center mb-20">
            <div>
              <h2 className="text-3xl md:text-4xl font-bold mb-6 text-foreground">Our Mission</h2>
              <p className="text-lg text-muted-foreground mb-6 leading-relaxed">
                To democratize advanced financial compliance technology, making it accessible to organizations worldwide
                while maintaining the highest standards of accuracy, security, and transparency.
              </p>
              <p className="text-lg text-muted-foreground leading-relaxed">
                We believe that every organization, regardless of size, should have access to enterprise-grade
                AI-powered financial tools that were previously available only to the largest institutions.
              </p>
            </div>
            <div className="relative">
              <img src="/modern-office-collaboration.png" alt="Acurio team collaboration" className="rounded-lg shadow-lg" />
            </div>
          </div>

          {/* Values Section */}
          <div className="mb-20">
            <div className="text-center mb-12">
              <h2 className="text-3xl md:text-4xl font-bold mb-4 text-foreground">Our Values</h2>
              <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
                The principles that guide everything we do at Acurio
              </p>
            </div>
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              {values.map((value, index) => (
                <Card key={index} className="text-center border-border">
                  <CardContent className="p-6">
                    <div className="w-12 h-12 bg-accent rounded-lg flex items-center justify-center mx-auto mb-4">
                      <value.icon className="w-6 h-6 text-accent-foreground" />
                    </div>
                    <h3 className="text-xl font-semibold mb-3 text-foreground">{value.title}</h3>
                    <p className="text-muted-foreground leading-relaxed">{value.description}</p>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          {/* Team Section */}
          <div className="mb-20">
            <div className="text-center mb-12">
              <h2 className="text-3xl md:text-4xl font-bold mb-4 text-foreground">Leadership Team</h2>
              <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
                Meet the experienced professionals driving Acurio's vision forward
              </p>
            </div>
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
              {team.map((member, index) => (
                <Card key={index} className="border-border">
                  <CardContent className="p-6 text-center">
                    <img
                      src={member.image || "/placeholder.svg"}
                      alt={member.name}
                      className="w-24 h-24 rounded-full mx-auto mb-4 object-cover"
                    />
                    <h3 className="text-xl font-semibold mb-1 text-foreground">{member.name}</h3>
                    <Badge variant="secondary" className="mb-3">
                      {member.role}
                    </Badge>
                    <p className="text-sm text-muted-foreground leading-relaxed">{member.bio}</p>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          {/* Story Section */}
          <div className="bg-card rounded-2xl p-12">
            <div className="max-w-4xl mx-auto">
              <h2 className="text-3xl md:text-4xl font-bold mb-8 text-center text-card-foreground">Our Story</h2>
              <div className="space-y-6 text-lg text-muted-foreground leading-relaxed">
                <p>
                  Acurio was born from a simple observation: financial compliance was becoming increasingly complex
                  while the tools to manage it remained outdated and inefficient. Our founders, having experienced these
                  challenges firsthand at major financial institutions, saw an opportunity to revolutionize the
                  industry.
                </p>
                <p>
                  Starting with a small team of AI researchers and financial experts, we set out to build a platform
                  that would not just automate existing processes, but fundamentally reimagine how financial compliance
                  could work in the digital age.
                </p>
                <p>
                  Today, Acurio serves over 2,500 organizations worldwide, from emerging startups to Fortune 500
                  companies, processing over $50 billion in transactions annually. Our commitment to transparency,
                  accuracy, and innovation continues to drive everything we do.
                </p>
              </div>
            </div>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  )
}
