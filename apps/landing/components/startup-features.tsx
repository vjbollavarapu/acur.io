"use client"

import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { 
  Brain, 
  Zap, 
  Shield, 
  BarChart3, 
  Clock, 
  Users,
  TrendingUp,
  CheckCircle,
  Sparkles,
  ArrowRight
} from "lucide-react"

export function StartupFeatures() {
  const features = [
    {
      icon: Brain,
      title: "AI-Powered Intelligence",
      description: "Our advanced AI learns from your data patterns to provide increasingly accurate reconciliations.",
      highlight: "95% accuracy",
      color: "from-blue-500 to-cyan-500"
    },
    {
      icon: Zap,
      title: "Lightning Fast Processing",
      description: "Process thousands of transactions in seconds, not hours. Get results 100x faster than manual methods.",
      highlight: "100x faster",
      color: "from-yellow-500 to-orange-500"
    },
    {
      icon: Shield,
      title: "Bank-Level Security",
      description: "Enterprise-grade security with end-to-end encryption. Your data is always protected.",
      highlight: "SOC 2 compliant",
      color: "from-green-500 to-emerald-500"
    },
    {
      icon: BarChart3,
      title: "Real-Time Analytics",
      description: "Get instant insights into your financial health with beautiful, interactive dashboards.",
      highlight: "Live updates",
      color: "from-purple-500 to-pink-500"
    },
    {
      icon: Clock,
      title: "24/7 Automation",
      description: "Set it and forget it. Our system works around the clock to keep your books perfect.",
      highlight: "Always on",
      color: "from-indigo-500 to-blue-500"
    },
    {
      icon: Users,
      title: "Team Collaboration",
      description: "Work seamlessly with your team. Share insights, assign tasks, and track progress together.",
      highlight: "Unlimited users",
      color: "from-teal-500 to-cyan-500"
    }
  ]

  const stats = [
    { number: "500+", label: "Waitlist Members" },
    { number: "Q1 2024", label: "Launch Date" },
    { number: "Early", label: "Access Program" },
    { number: "24/7", label: "AI Monitoring" }
  ]

  return (
    <section className="py-20 bg-white">
      <div className="container mx-auto px-4">
        <div className="max-w-6xl mx-auto">
          {/* Section Header */}
          <div className="text-center mb-16">
            <Badge className="mb-4 px-4 py-2 text-sm font-medium bg-gradient-to-r from-blue-100 to-purple-100 text-blue-700">
              <Sparkles className="w-4 h-4 mr-2" />
              Why Choose Acurio
            </Badge>
            <h2 className="text-4xl md:text-5xl font-bold mb-6 bg-gradient-to-r from-gray-900 to-blue-900 bg-clip-text text-transparent">
              Coming Soon: Built for Modern Businesses
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Stop struggling with outdated tools. Our upcoming AI-powered platform is designed 
              for the way modern businesses work.
            </p>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 mb-20">
            {stats.map((stat, index) => (
              <div key={index} className="text-center">
                <div className="text-3xl md:text-4xl font-bold text-blue-600 mb-2">
                  {stat.number}
                </div>
                <div className="text-gray-600 font-medium">
                  {stat.label}
                </div>
              </div>
            ))}
          </div>

          {/* Features Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <Card key={index} className="group hover:shadow-xl transition-all duration-300 border-0 bg-gradient-to-br from-white to-gray-50 hover:scale-105">
                <CardContent className="p-8">
                  <div className={`w-12 h-12 rounded-xl bg-gradient-to-r ${feature.color} flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-300`}>
                    <feature.icon className="w-6 h-6 text-white" />
                  </div>
                  
                  <h3 className="text-xl font-bold mb-3 text-gray-900">
                    {feature.title}
                  </h3>
                  
                  <p className="text-gray-600 mb-4 leading-relaxed">
                    {feature.description}
                  </p>
                  
                  <Badge className="bg-gradient-to-r from-blue-100 to-purple-100 text-blue-700 border-0">
                    {feature.highlight}
                  </Badge>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Bottom CTA */}
          <div className="text-center mt-16">
            <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-2xl p-8">
              <h3 className="text-2xl font-bold mb-4 text-gray-900">
                Ready to Be Among the First?
              </h3>
              <p className="text-gray-600 mb-6 max-w-2xl mx-auto">
                Join our waitlist and be the first to experience the future of AI-powered finance.
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <button className="px-8 py-4 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-semibold rounded-xl hover:from-blue-700 hover:to-purple-700 transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-xl">
                  Join Waitlist
                  <ArrowRight className="inline-block ml-2 w-5 h-5" />
                </button>
                <button className="px-8 py-4 border-2 border-gray-300 text-gray-700 font-semibold rounded-xl hover:border-blue-500 hover:bg-blue-50 transition-all duration-300">
                  See Preview
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
