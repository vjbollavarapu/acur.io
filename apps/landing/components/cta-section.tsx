import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import Link from "next/link"

export function CTASection() {
  return (
    <section
      className="py-20 text-white relative overflow-hidden bg-purple-700"
      style={{
        minHeight: "400px",
      }}
    >
      <div className="absolute inset-0 opacity-20">
        <div className="absolute inset-0 bg-gradient-to-br from-transparent via-white/10 to-transparent"></div>
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,rgba(255,255,255,0.1),transparent_70%)]"></div>
      </div>

      <div className="container mx-auto px-4 text-center relative z-10">
        <Badge className="mb-4 text-sm px-4 py-2 font-medium bg-purple-800 text-white border border-purple-600">
          Limited Early Access Available
        </Badge>

        <h2 className="text-3xl md:text-5xl font-bold mb-6 text-balance text-white">
          Don't Miss the AI Compliance Revolution
        </h2>
        <p className="text-xl mb-8 max-w-2xl mx-auto text-pretty text-white">
          Be among the first to experience next-generation compliance automation. Join our exclusive waitlist today.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
          <Button
            size="lg"
            className="px-8 py-3 text-lg shadow-xl font-semibold bg-white text-purple-700 hover:bg-white/90"
            asChild
          >
            <a href="#waitlist">Secure Your Spot</a>
          </Button>
          <Button
            size="lg"
            className="px-8 py-3 text-lg font-semibold bg-transparent text-white border-2 border-white hover:bg-white/10"
            asChild
          >
            <Link href="/contact">Request Demo</Link>
          </Button>
        </div>
      </div>
    </section>
  )
}
