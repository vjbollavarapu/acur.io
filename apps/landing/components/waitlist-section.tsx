"use client"

import type React from "react"

import { useState, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { CheckCircle, Users, Zap, Shield, Loader2 } from "lucide-react"
import { publicApi } from "@/lib/api"

export function WaitlistSection() {
  const [email, setEmail] = useState("")
  const [company, setCompany] = useState("")
  const [isSubmitted, setIsSubmitted] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState("")
  const [waitlistCount, setWaitlistCount] = useState(0)
  const [position, setPosition] = useState(0)

  // Fetch waitlist stats on component mount
  useEffect(() => {
    const fetchWaitlistStats = async () => {
      try {
        const response = await publicApi.get('/waitlist/stats/')
        setWaitlistCount(response.data.total_count)
      } catch (err) {
        console.error('Failed to fetch waitlist stats:', err)
        // Keep default count if API fails
      }
    }
    
    fetchWaitlistStats()
  }, [])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!email || !company) return
    
    setIsLoading(true)
    setError("")
    
    try {
      const response = await publicApi.post('/waitlist/join/', {
        email,
        company,
        source: 'website'
      })
      
      setIsSubmitted(true)
      setPosition(response.data.position)
      setWaitlistCount(response.data.total_count)
    } catch (err: any) {
      console.error('Failed to join waitlist:', err)
      setError(err.response?.data?.email?.[0] || 'Failed to join waitlist. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <section id="waitlist" className="py-20 bg-gradient-to-br from-primary/5 via-background to-accent/5">
      <div className="container mx-auto px-4">
        <div className="text-center mb-12">
          <Badge variant="secondary" className="mb-4 text-sm px-4 py-2">
            🚀 Launching Soon
          </Badge>
          <h2 className="text-3xl md:text-5xl font-bold mb-4 text-foreground text-balance">
            Start Your 14-Day Free Trial
          </h2>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto text-pretty">
            {waitlistCount > 0 
              ? `Join ${waitlistCount.toLocaleString()}+ finance professionals already using Acurio. No credit card required.`
              : "Be among the first to experience AI-powered reconciliation and compliance. No credit card required."
            }
          </p>
        </div>

        <div className="max-w-2xl mx-auto">
          {!isSubmitted ? (
            <Card className="border-border shadow-xl">
              <CardHeader className="text-center">
                <CardTitle className="text-2xl text-foreground">Start Your Free Trial</CardTitle>
                <p className="text-muted-foreground">Get instant access to all features for 14 days</p>
              </CardHeader>
              <CardContent>
                <form onSubmit={handleSubmit} className="space-y-4">
                  <div className="grid md:grid-cols-2 gap-4">
                    <Input
                      type="email"
                      placeholder="Work email address"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      required
                      className="h-12"
                    />
                    <Input
                      type="text"
                      placeholder="Company name"
                      value={company}
                      onChange={(e) => setCompany(e.target.value)}
                      required
                      className="h-12"
                    />
                  </div>
                  {error && (
                    <div className="text-red-600 text-sm text-center bg-red-50 p-3 rounded-md">
                      {error}
                    </div>
                  )}
                  <Button
                    type="submit"
                    disabled={isLoading}
                    className="w-full h-12 bg-gradient-to-r from-primary to-accent hover:from-primary/90 hover:to-accent/90 text-primary-foreground text-lg font-semibold shadow-lg"
                  >
                    {isLoading ? (
                      <>
                        <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                        Starting Trial...
                      </>
                    ) : (
                      <>
                        <Users className="w-5 h-5 mr-2" />
                        {waitlistCount > 0 ? `Start 14-Day Free Trial` : "Be the First to Try"}
                      </>
                    )}
                  </Button>
                </form>

                <div className="grid md:grid-cols-3 gap-4 mt-8 pt-6 border-t border-border">
                  <div className="flex items-center space-x-2 text-sm text-muted-foreground">
                    <Zap className="w-4 h-4 text-accent" />
                    <span>Full Access</span>
                  </div>
                  <div className="flex items-center space-x-2 text-sm text-muted-foreground">
                    <Shield className="w-4 h-4 text-accent" />
                    <span>No Credit Card</span>
                  </div>
                  <div className="flex items-center space-x-2 text-sm text-muted-foreground">
                    <CheckCircle className="w-4 h-4 text-accent" />
                    <span>Cancel Anytime</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          ) : (
            <Card className="border-border shadow-xl bg-gradient-to-br from-primary/10 to-accent/10">
              <CardContent className="text-center py-12">
                <CheckCircle className="w-16 h-16 text-accent mx-auto mb-4" />
                <h3 className="text-2xl font-bold text-foreground mb-2">Welcome to Acurio!</h3>
                <p className="text-muted-foreground mb-4">
                  Your 14-day free trial has started. You're #{position.toLocaleString()} in our community.
                </p>
                <div className="space-y-2">
                  <Badge variant="secondary" className="text-sm px-4 py-2">
                    Confirmation sent to {email}
                  </Badge>
                  <div className="text-sm text-muted-foreground">
                    Check your email for login instructions
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </section>
  )
}
