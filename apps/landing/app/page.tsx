import { Header } from "@/components/header"
import { StartupHero } from "@/components/startup-hero"
import { StartupFeatures } from "@/components/startup-features"
import { StartupTestimonials } from "@/components/startup-testimonials"
import { StartupPricing } from "@/components/startup-pricing"
import { StartupCTA } from "@/components/startup-cta"
import { Footer } from "@/components/footer"

export default function HomePage() {
  return (
    <main className="min-h-screen">
      <Header />
      <StartupHero />
      <StartupFeatures />
      <StartupTestimonials />
      <StartupPricing />
      <StartupCTA />
      <Footer />
    </main>
  )
}
