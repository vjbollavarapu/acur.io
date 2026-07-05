import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { CheckCircle, BarChart3, Shield, Zap, Brain, FileCheck } from "lucide-react"

const features = [
  {
    icon: Brain,
    title: "AI-Powered Reconciliation",
    description:
      "Advanced machine learning algorithms automatically match transactions and identify discrepancies with 99.9% accuracy.",
  },
  {
    icon: Shield,
    title: "Real-time Compliance Monitoring",
    description:
      "Stay ahead of regulatory changes with continuous monitoring and automated compliance reporting across all jurisdictions.",
  },
  {
    icon: BarChart3,
    title: "Intelligent Analytics",
    description:
      "Deep insights into your financial data with predictive analytics and customizable dashboards for informed decision-making.",
  },
  {
    icon: Zap,
    title: "Automated Workflows",
    description:
      "Streamline your processes with intelligent automation that reduces manual work by up to 80% while maintaining accuracy.",
  },
  {
    icon: FileCheck,
    title: "Audit Trail Management",
    description:
      "Complete audit trails with blockchain-verified records ensuring transparency and regulatory compliance at every step.",
  },
  {
    icon: CheckCircle,
    title: "Multi-Entity Support",
    description:
      "Manage multiple entities, currencies, and jurisdictions from a single platform with consolidated reporting capabilities.",
  },
]

export function FeaturesSection() {
  return (
    <section id="features" className="py-20 bg-card">
      <div className="container mx-auto px-4">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-5xl font-bold mb-4 text-card-foreground">
            Powerful Features for Modern Finance
          </h2>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto text-pretty">
            Everything you need to transform your compliance and reconciliation processes with cutting-edge AI
            technology.
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => (
            <Card key={index} className="border-border hover:shadow-lg transition-shadow duration-300">
              <CardHeader>
                <div className="w-12 h-12 bg-accent rounded-lg flex items-center justify-center mb-4">
                  <feature.icon className="w-6 h-6 text-accent-foreground" />
                </div>
                <CardTitle className="text-xl text-card-foreground">{feature.title}</CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription className="text-muted-foreground leading-relaxed">
                  {feature.description}
                </CardDescription>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  )
}
