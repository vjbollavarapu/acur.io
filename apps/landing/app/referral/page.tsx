import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Badge } from "@/components/ui/badge"
import { Header } from "@/components/header"
import { Footer } from "@/components/footer"
import { Gift, Users, DollarSign, Trophy, Share2, CheckCircle, ArrowRight } from "lucide-react"

export default function ReferralPage() {
  const rewards = [
    {
      referrals: "1 Referral",
      reward: "1 Month Free",
      value: "$199 - $799",
      description: "Get your first month free when your referral signs up",
    },
    {
      referrals: "3 Referrals",
      reward: "3 Months Free + Bonus",
      value: "$597 - $2,397",
      description: "Plus exclusive access to our AI Advisory features",
    },
    {
      referrals: "5 Referrals",
      reward: "6 Months Free + Premium",
      value: "$1,194 - $4,794",
      description: "Plus dedicated account manager and priority support",
    },
    {
      referrals: "10+ Referrals",
      reward: "Partner Status",
      value: "Unlimited",
      description: "Become an Acurio Partner with ongoing commission",
    },
  ]

  const steps = [
    {
      step: 1,
      title: "Share Your Link",
      description: "Get your unique referral link and share it with colleagues",
      icon: Share2,
    },
    {
      step: 2,
      title: "They Sign Up",
      description: "Your referral starts their free trial using your link",
      icon: Users,
    },
    {
      step: 3,
      title: "You Both Win",
      description: "You get rewards, they get an extra month free on top of trial",
      icon: Gift,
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
                <Gift className="w-8 h-8 text-white" />
              </div>
              <h1 className="text-4xl md:text-5xl font-bold text-foreground mb-6 text-balance">
                Refer & Earn with <span className="text-primary">Acurio</span>
              </h1>
              <p className="text-xl text-muted-foreground max-w-3xl mx-auto text-pretty">
                Share Acurio with your network and earn free months, exclusive features, and even partner status. The
                more you refer, the more you earn!
              </p>
            </div>

            {/* How It Works */}
            <div className="mb-16">
              <h2 className="text-3xl font-bold text-center text-foreground mb-12">How It Works</h2>
              <div className="grid md:grid-cols-3 gap-8">
                {steps.map((step, index) => (
                  <div key={index} className="text-center">
                    <div className="w-16 h-16 bg-primary/10 rounded-full flex items-center justify-center mx-auto mb-4">
                      <step.icon className="w-8 h-8 text-primary" />
                    </div>
                    <div className="w-8 h-8 bg-primary rounded-full flex items-center justify-center mx-auto mb-4 text-white font-bold">
                      {step.step}
                    </div>
                    <h3 className="text-xl font-semibold text-foreground mb-2">{step.title}</h3>
                    <p className="text-muted-foreground">{step.description}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Rewards Tiers */}
            <div className="mb-16">
              <h2 className="text-3xl font-bold text-center text-foreground mb-12">Referral Rewards</h2>
              <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
                {rewards.map((reward, index) => (
                  <Card
                    key={index}
                    className={`border-border hover:shadow-lg transition-shadow ${
                      index === 3 ? "border-primary bg-primary/5" : ""
                    }`}
                  >
                    <CardHeader className="text-center">
                      {index === 3 && (
                        <Badge className="mx-auto mb-2 bg-primary text-primary-foreground">
                          <Trophy className="w-3 h-3 mr-1" />
                          Premium
                        </Badge>
                      )}
                      <CardTitle className="text-lg">{reward.referrals}</CardTitle>
                      <CardDescription className="text-2xl font-bold text-primary">{reward.reward}</CardDescription>
                    </CardHeader>
                    <CardContent className="text-center">
                      <div className="text-sm text-muted-foreground mb-2">Value: {reward.value}</div>
                      <p className="text-sm text-muted-foreground">{reward.description}</p>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>

            {/* Get Started Section */}
            <div className="grid lg:grid-cols-2 gap-12 items-start">
              {/* Benefits */}
              <div>
                <h2 className="text-2xl font-bold text-foreground mb-6">Why Refer Acurio?</h2>
                <div className="space-y-4 mb-8">
                  {[
                    "Help colleagues save 75% of their reconciliation time",
                    "Share a solution that delivers 300%+ ROI",
                    "Earn valuable rewards for successful referrals",
                    "Build your reputation as a technology leader",
                    "Access exclusive partner benefits and features",
                  ].map((benefit, index) => (
                    <div key={index} className="flex items-start space-x-3">
                      <CheckCircle className="w-5 h-5 text-primary mt-0.5 flex-shrink-0" />
                      <span className="text-muted-foreground">{benefit}</span>
                    </div>
                  ))}
                </div>

                <Card className="border-primary/20 bg-primary/5">
                  <CardContent className="p-6">
                    <div className="flex items-center space-x-3 mb-3">
                      <DollarSign className="w-6 h-6 text-primary" />
                      <h3 className="font-semibold text-foreground">Bonus for Your Referrals</h3>
                    </div>
                    <p className="text-sm text-muted-foreground">
                      Your referrals get an <strong>extra month free</strong> on top of their 30-day trial when they
                      sign up through your link!
                    </p>
                  </CardContent>
                </Card>
              </div>

              {/* Referral Form */}
              <Card className="border-border shadow-lg">
                <CardHeader>
                  <CardTitle className="text-2xl">Get Your Referral Link</CardTitle>
                  <CardDescription>Start earning rewards by sharing Acurio with your network</CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div>
                    <Label htmlFor="name">Your Name</Label>
                    <Input id="name" placeholder="John Doe" />
                  </div>

                  <div>
                    <Label htmlFor="email">Email Address</Label>
                    <Input id="email" type="email" placeholder="john@company.com" />
                  </div>

                  <div>
                    <Label htmlFor="company">Company</Label>
                    <Input id="company" placeholder="Your Company Inc." />
                  </div>

                  <div>
                    <Label htmlFor="title">Job Title</Label>
                    <Input id="title" placeholder="CFO, Controller, etc." />
                  </div>

                  <Button className="w-full bg-primary hover:bg-primary/90 text-primary-foreground" size="lg">
                    Generate My Referral Link
                    <ArrowRight className="w-4 h-4 ml-2" />
                  </Button>

                  <p className="text-xs text-muted-foreground text-center">
                    Already have an account?{" "}
                    <a href="#" className="text-primary hover:underline">
                      Sign in to get your link
                    </a>
                  </p>
                </CardContent>
              </Card>
            </div>

            {/* CTA Section */}
            <div className="mt-16 text-center bg-gradient-to-r from-primary/10 to-purple-500/10 rounded-2xl p-12">
              <h2 className="text-3xl font-bold text-foreground mb-4">Ready to Start Earning?</h2>
              <p className="text-muted-foreground mb-8 max-w-2xl mx-auto">
                Join hundreds of professionals already earning rewards by sharing Acurio. The more you refer, the more
                you earn!
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button size="lg" className="bg-primary hover:bg-primary/90">
                  Get My Referral Link
                </Button>
                <Button size="lg" variant="outline">
                  Learn More About Partnership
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
