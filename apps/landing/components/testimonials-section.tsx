import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { MessageSquare, Users, Clock } from "lucide-react"

export function TestimonialsSection() {
  return (
    <section className="py-20 bg-background">
      <div className="container mx-auto px-4">
        <div className="text-center mb-16">
          <Badge variant="secondary" className="mb-4 text-sm px-4 py-2">
            Coming Soon
          </Badge>
          <h2 className="text-3xl md:text-5xl font-bold mb-4 text-foreground text-balance">
            Trusted by Finance Professionals
          </h2>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto text-pretty">
            Join our waitlist to be among the first to share your Acurio experience.
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-8">
          <Card className="border-border border-dashed">
            <CardContent className="p-8 text-center">
              <MessageSquare className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
              <h3 className="font-semibold text-foreground mb-2">No Testimonials Yet</h3>
              <p className="text-muted-foreground text-sm">
                Be the first to experience Acurio and share your success story.
              </p>
            </CardContent>
          </Card>

          <Card className="border-border border-dashed">
            <CardContent className="p-8 text-center">
              <Users className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
              <h3 className="font-semibold text-foreground mb-2">Early Adopters Wanted</h3>
              <p className="text-muted-foreground text-sm">
                Join our beta program and help shape the future of AI compliance.
              </p>
            </CardContent>
          </Card>

          <Card className="border-border border-dashed">
            <CardContent className="p-8 text-center">
              <Clock className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
              <h3 className="font-semibold text-foreground mb-2">Launching Soon</h3>
              <p className="text-muted-foreground text-sm">
                Get notified when Acurio is ready to transform your compliance process.
              </p>
            </CardContent>
          </Card>
        </div>
      </div>
    </section>
  )
}
