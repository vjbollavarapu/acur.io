"use client"

import { useState, useEffect } from "react"
import { useRouter } from "next/navigation"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import { useToast } from "@/components/ui/use-toast"
import { useUserProfile } from "@/lib/hooks"
import { apiClient } from "@/lib/api-client"
import { Check, Star, Zap, Building2, Loader2, ArrowRight } from "lucide-react"

const plans = [
  {
    id: "trial",
    name: "Trial",
    description: "Perfect for getting started",
    price: "Free",
    period: "14 days",
    features: [
      "Basic tax compliance monitoring",
      "Up to 5 users",
      "Standard support",
      "Basic reporting",
      "Email notifications"
    ],
    popular: false,
    icon: Star,
    color: "text-primary"
  },
  {
    id: "standard",
    name: "Standard",
    description: "For growing businesses",
    price: "$99",
    period: "per month",
    features: [
      "Advanced compliance monitoring",
      "Up to 25 users",
      "Priority support",
      "Advanced analytics",
      "API access",
      "Custom integrations",
      "SLA guarantee"
    ],
    popular: true,
    icon: Zap,
    color: "text-accent"
  },
  {
    id: "enterprise",
    name: "Enterprise",
    description: "For large organizations",
    price: "Custom",
    period: "contact sales",
    features: [
      "Full compliance suite",
      "Unlimited users",
      "24/7 dedicated support",
      "Custom analytics",
      "Full API access",
      "White-label options",
      "On-premise deployment",
      "Custom integrations",
      "Dedicated account manager"
    ],
    popular: false,
    icon: Building2,
    color: "text-purple-600"
  }
]

export default function SubscriptionPage() {
  const [selectedPlan, setSelectedPlan] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const { user, isLoading: userLoading, mutate } = useUserProfile()
  const { toast } = useToast()
  const router = useRouter()

  useEffect(() => {
    if (user?.subscription?.plan) {
      setSelectedPlan(user.subscription.plan)
    }
  }, [user])

  const handleSelectPlan = async (planId: string) => {
    if (planId === "enterprise") {
      toast({
        title: "Contact Sales",
        description: "Please contact our sales team for Enterprise pricing.",
      })
      return
    }

    setIsLoading(true)
    
    try {
      const response = await apiClient.post("/api/v1/accounts/tenants/", {
        plan_id: planId
      })

      // Update user profile to reflect new subscription
      await mutate()

      toast({
        title: "Subscription activated",
        description: `Your ${plans.find(p => p.id === planId)?.name} plan has been activated successfully.`,
      })

      // Redirect to dashboard
      router.push("/dashboard")
    } catch (error: any) {
      console.error("Subscription activation error:", error)
      
      let errorMessage = "Failed to activate subscription. Please try again."
      
      if (error.status === 400) {
        errorMessage = error.details?.message || "Invalid subscription data."
      } else if (error.status === 403) {
        errorMessage = "You don't have permission to activate this subscription."
      }

      toast({
        title: "Activation failed",
        description: errorMessage,
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  if (userLoading) {
    return (
      <div className="min-h-screen bg-background">
        <div className="px-4 py-6 lg:px-8">
          <div className="max-w-6xl mx-auto space-y-6">
            <div className="text-center">
              <Skeleton className="h-8 w-64 mx-auto mb-4" />
              <Skeleton className="h-4 w-96 mx-auto" />
            </div>
            <div className="grid gap-6 md:grid-cols-3">
              {Array.from({ length: 3 }).map((_, i) => (
                <Card key={i}>
                  <CardHeader>
                    <Skeleton className="h-6 w-32" />
                    <Skeleton className="h-4 w-48" />
                  </CardHeader>
                  <CardContent>
                    <Skeleton className="h-8 w-24 mb-4" />
                    <div className="space-y-2">
                      {Array.from({ length: 5 }).map((_, j) => (
                        <Skeleton key={j} className="h-4 w-full" />
                      ))}
                    </div>
                    <Skeleton className="h-10 w-full mt-6" />
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      <div className="px-4 py-6 lg:px-8">
        <div className="max-w-6xl mx-auto space-y-6">
          {/* Header */}
          <div className="text-center">
            <h1 className="text-4xl font-bold text-foreground mb-4">
              Choose Your Plan
            </h1>
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
              Select the perfect plan for your organization's tax compliance needs
            </p>
          </div>

          {/* Current Subscription Status */}
          {user?.subscription && (
            <div className="text-center">
              <Badge variant="outline" className="text-sm">
                Current Plan: {user.subscription.plan} • Status: {user.subscription.status}
              </Badge>
            </div>
          )}

          {/* Plans Grid */}
          <div className="grid gap-6 md:grid-cols-3">
            {plans.map((plan) => {
              const Icon = plan.icon
              const isSelected = selectedPlan === plan.id
              const isCurrentPlan = user?.subscription?.plan === plan.id
              
              return (
                <Card 
                  key={plan.id} 
                  className={`relative transition-all duration-200 ${
                    plan.popular 
                      ? 'ring-2 ring-green-500 shadow-lg scale-105' 
                      : isSelected 
                        ? 'ring-2 ring-blue-500 shadow-lg' 
                        : 'hover:shadow-md'
                  }`}
                >
                  {plan.popular && (
                    <div className="absolute -top-3 left-1/2 transform -translate-x-1/2">
                      <Badge className="bg-accent text-white">
                        Most Popular
                      </Badge>
                    </div>
                  )}
                  
                  <CardHeader className="text-center">
                    <div className={`mx-auto mb-4 p-3 rounded-full bg-${plan.color.split('-')[1]}-100`}>
                      <Icon className={`h-8 w-8 ${plan.color}`} />
                    </div>
                    <CardTitle className="text-2xl">{plan.name}</CardTitle>
                    <CardDescription className="text-base">
                      {plan.description}
                    </CardDescription>
                    <div className="mt-4">
                      <span className="text-4xl font-bold text-foreground">
                        {plan.price}
                      </span>
                      <span className="text-muted-foreground ml-2">
                        {plan.period}
                      </span>
                    </div>
                  </CardHeader>
                  
                  <CardContent className="space-y-4">
                    <ul className="space-y-3">
                      {plan.features.map((feature, index) => (
                        <li key={index} className="flex items-start gap-3">
                          <Check className="h-5 w-5 text-accent mt-0.5 flex-shrink-0" />
                          <span className="text-sm text-muted-foreground">
                            {feature}
                          </span>
                        </li>
                      ))}
                    </ul>
                    
                    <div className="pt-6">
                      {isCurrentPlan ? (
                        <Button 
                          className="w-full" 
                          variant="outline" 
                          disabled
                        >
                          Current Plan
                        </Button>
                      ) : (
                        <Button 
                          className="w-full" 
                          onClick={() => handleSelectPlan(plan.id)}
                          disabled={isLoading}
                        >
                          {isLoading ? (
                            <>
                              <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                              Processing...
                            </>
                          ) : plan.id === "enterprise" ? (
                            "Contact Sales"
                          ) : (
                            <>
                              {plan.id === "trial" ? "Start Free Trial" : "Select Plan"}
                              <ArrowRight className="h-4 w-4 ml-2" />
                            </>
                          )}
                        </Button>
                      )}
                    </div>
                  </CardContent>
                </Card>
              )
            })}
          </div>

          {/* Additional Information */}
          <div className="text-center space-y-4">
            <div className="grid gap-4 md:grid-cols-3">
              <div className="p-4 rounded-lg bg-muted/50">
                <h3 className="font-semibold mb-2">No Setup Fees</h3>
                <p className="text-sm text-muted-foreground">
                  Get started immediately with no hidden costs
                </p>
              </div>
              <div className="p-4 rounded-lg bg-muted/50">
                <h3 className="font-semibold mb-2">Cancel Anytime</h3>
                <p className="text-sm text-muted-foreground">
                  Flexible billing with no long-term commitments
                </p>
              </div>
              <div className="p-4 rounded-lg bg-muted/50">
                <h3 className="font-semibold mb-2">24/7 Support</h3>
                <p className="text-sm text-muted-foreground">
                  Expert help whenever you need it
                </p>
              </div>
            </div>
            
            <div className="pt-6">
              <p className="text-sm text-muted-foreground">
                Need help choosing?{" "}
                <a href="mailto:sales@ineat.com" className="text-primary hover:text-primary/80">
                  Contact our sales team
                </a>
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
