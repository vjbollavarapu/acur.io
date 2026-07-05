"use client"

import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Star, Quote, TrendingUp, Users, Clock } from "lucide-react"

export function StartupTestimonials() {
  const testimonials = [
    {
      name: "Sarah Chen",
      role: "CFO",
      company: "TechFlow Inc.",
      avatar: "SC",
      content: "We're excited to be part of Acurio's early access program. The AI-powered reconciliation features look incredibly promising for our business needs.",
      rating: 5,
      metric: "Early Access Member"
    },
    {
      name: "Michael Rodriguez",
      role: "Founder",
      company: "StartupXYZ",
      avatar: "MR",
      content: "The preview of Acurio's AI technology is impressive. We're looking forward to the launch and how it will transform our financial operations.",
      rating: 5,
      metric: "Beta Tester"
    },
    {
      name: "Emily Johnson",
      role: "Accounting Manager",
      company: "GrowthCorp",
      avatar: "EJ",
      content: "The demo was eye-opening. Acurio's approach to automated reconciliation will be a game-changer for our accounting team.",
      rating: 5,
      metric: "Demo Participant"
    },
    {
      name: "David Park",
      role: "CEO",
      company: "InnovateLabs",
      avatar: "DP",
      content: "Acurio's vision for AI-powered finance aligns perfectly with our company's digital transformation goals. Can't wait for launch!",
      rating: 5,
      metric: "Waitlist Member"
    },
    {
      name: "Lisa Wang",
      role: "Finance Director",
      company: "ScaleUp Solutions",
      avatar: "LW",
      content: "The compliance automation features preview was outstanding. This will revolutionize how we handle tax preparation and reporting.",
      rating: 5,
      metric: "Early Adopter"
    },
    {
      name: "James Wilson",
      role: "COO",
      company: "NextGen Ventures",
      avatar: "JW",
      content: "Acurio's team collaboration features in the preview look fantastic. This will streamline our financial workflows significantly.",
      rating: 5,
      metric: "Pilot Program"
    }
  ]

  const stats = [
    { icon: Users, value: "500+", label: "Waitlist Members" },
    { icon: TrendingUp, value: "Q1 2024", label: "Launch Date" },
    { icon: Star, value: "Early", label: "Access Program" },
    { icon: Clock, value: "24/7", label: "AI Monitoring" }
  ]

  return (
    <section className="py-20 bg-gradient-to-br from-gray-50 to-blue-50">
      <div className="container mx-auto px-4">
        <div className="max-w-6xl mx-auto">
          {/* Section Header */}
          <div className="text-center mb-16">
            <Badge className="mb-4 px-4 py-2 text-sm font-medium bg-gradient-to-r from-blue-100 to-purple-100 text-blue-700">
              <Star className="w-4 h-4 mr-2" />
              Early Access Program
            </Badge>
            <h2 className="text-4xl md:text-5xl font-bold mb-6 bg-gradient-to-r from-gray-900 to-blue-900 bg-clip-text text-transparent">
              Early Access Feedback
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              See what early access members and beta testers are saying about Acurio's upcoming features.
            </p>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 mb-16">
            {stats.map((stat, index) => (
              <div key={index} className="text-center">
                <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-500 rounded-2xl flex items-center justify-center mx-auto mb-4">
                  <stat.icon className="w-8 h-8 text-white" />
                </div>
                <div className="text-3xl font-bold text-gray-900 mb-2">
                  {stat.value}
                </div>
                <div className="text-gray-600 font-medium">
                  {stat.label}
                </div>
              </div>
            ))}
          </div>

          {/* Testimonials Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {testimonials.map((testimonial, index) => (
              <Card key={index} className="group hover:shadow-xl transition-all duration-300 border-0 bg-white hover:scale-105">
                <CardContent className="p-8">
                  <div className="flex items-center mb-4">
                    <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-500 rounded-full flex items-center justify-center text-white font-bold mr-4">
                      {testimonial.avatar}
                    </div>
                    <div>
                      <h4 className="font-bold text-gray-900">{testimonial.name}</h4>
                      <p className="text-sm text-gray-600">{testimonial.role}, {testimonial.company}</p>
                    </div>
                  </div>
                  
                  <div className="flex mb-4">
                    {[...Array(testimonial.rating)].map((_, i) => (
                      <Star key={i} className="w-5 h-5 text-yellow-400 fill-current" />
                    ))}
                  </div>
                  
                  <Quote className="w-6 h-6 text-blue-500 mb-4" />
                  
                  <p className="text-gray-700 mb-4 leading-relaxed">
                    "{testimonial.content}"
                  </p>
                  
                  <Badge className="bg-gradient-to-r from-green-100 to-blue-100 text-green-700 border-0">
                    {testimonial.metric}
                  </Badge>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Bottom CTA */}
          <div className="text-center mt-16">
            <div className="bg-white rounded-2xl p-8 shadow-xl border border-gray-100">
              <h3 className="text-2xl font-bold mb-4 text-gray-900">
                Ready to Join Our Early Access Program?
              </h3>
              <p className="text-gray-600 mb-6 max-w-2xl mx-auto">
                Be among the first to experience Acurio's revolutionary AI-powered finance platform.
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <button className="px-8 py-4 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-semibold rounded-xl hover:from-blue-700 hover:to-purple-700 transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-xl">
                  Join Waitlist
                </button>
                <button className="px-8 py-4 border-2 border-gray-300 text-gray-700 font-semibold rounded-xl hover:border-blue-500 hover:bg-blue-50 transition-all duration-300">
                  Learn More
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
