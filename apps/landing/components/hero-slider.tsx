"use client"

import { useState, useEffect } from "react"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { ChevronLeft, ChevronRight } from "lucide-react"

interface SlideData {
  id: number
  image: string
  title: string
  subtitle: string
  badge: string
}

export function HeroSlider() {
  const [currentSlide, setCurrentSlide] = useState(0)
  
  // Single slide data - can be expanded later
  const slides: SlideData[] = [
    {
      id: 1,
      image: "/acurio-hero-image.png",
      title: "Revolutionize Your Compliance with AI-Powered Precision",
      subtitle: "Save 80% of your time and reduce errors by 95% with our AI-powered reconciliation and compliance platform. Let intelligent automation handle the complexity while you focus on what matters most.",
      badge: "🤖 AI-Powered Financial Solutions"
    }
  ]

  // Auto-advance slider (even with single slide, creates smooth effect)
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentSlide((prev) => (prev + 1) % slides.length)
    }, 5000) // 5 seconds per slide

    return () => clearInterval(timer)
  }, [slides.length])

  const goToSlide = (index: number) => {
    setCurrentSlide(index)
  }

  const goToPrevious = () => {
    setCurrentSlide((prev) => (prev - 1 + slides.length) % slides.length)
  }

  const goToNext = () => {
    setCurrentSlide((prev) => (prev + 1) % slides.length)
  }

  return (
    <div className="relative w-full h-screen overflow-hidden">
      {/* Slide Container */}
      <div 
        className="flex transition-transform duration-500 ease-in-out h-full"
        style={{ transform: `translateX(-${currentSlide * 100}%)` }}
      >
        {slides.map((slide) => (
          <div key={slide.id} className="w-full h-full flex-shrink-0 relative">
            {/* Full Screen Background Image */}
            <div className="relative w-full h-full">
              <img
                src={slide.image}
                alt={slide.title}
                className="w-full h-full object-cover"
              />
              
              {/* Dark Overlay for better text readability */}
              <div className="absolute inset-0 bg-black/40"></div>
              
              {/* Content Overlay - Slightly above center */}
              <div className="absolute inset-0 flex items-center justify-center pt-16">
                <div className="text-center px-4 max-w-4xl mx-auto">
                  {/* Badge */}
                  <Badge 
                    className="mb-4 text-xs px-4 py-2 font-medium bg-white/20 text-white border border-white/30 backdrop-blur-sm"
                  >
                    {slide.badge}
                  </Badge>
                  
                  {/* Title */}
                  <h2 className="text-3xl md:text-4xl lg:text-5xl font-bold mb-6 text-white leading-tight">
                    {slide.title}
                  </h2>
                  
                  {/* Subtitle */}
                  <p className="text-lg md:text-xl lg:text-2xl text-white/90 max-w-3xl mx-auto leading-relaxed mb-8">
                    {slide.subtitle}
                  </p>

                  {/* Call-to-Action Buttons */}
                  <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
                    <Button
                      size="lg"
                      className="px-8 py-3 text-lg shadow-xl font-semibold"
                      style={{
                        backgroundColor: "#ffffff",
                        color: "#1e40af",
                        border: "none",
                      }}
                      asChild
                    >
                      <a href="#waitlist">Start 14 Days Free Trial</a>
                    </Button>
                    <Button
                      size="lg"
                      className="px-8 py-3 text-lg font-semibold"
                      style={{
                        backgroundColor: "transparent",
                        color: "#ffffff",
                        border: "2px solid #ffffff",
                      }}
                      asChild
                    >
                      <a href="/auth/login">Sign In</a>
                    </Button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Navigation Arrows */}
      {slides.length > 1 && (
        <>
          <button
            onClick={goToPrevious}
            className="absolute left-6 top-1/2 transform -translate-y-1/2 bg-white/20 hover:bg-white/30 text-white p-3 rounded-full transition-all duration-200 backdrop-blur-sm z-10"
            aria-label="Previous slide"
          >
            <ChevronLeft className="w-6 h-6" />
          </button>
          
          <button
            onClick={goToNext}
            className="absolute right-6 top-1/2 transform -translate-y-1/2 bg-white/20 hover:bg-white/30 text-white p-3 rounded-full transition-all duration-200 backdrop-blur-sm z-10"
            aria-label="Next slide"
          >
            <ChevronRight className="w-6 h-6" />
          </button>
        </>
      )}

      {/* Dots Indicator */}
      {slides.length > 1 && (
        <div className="absolute bottom-8 left-1/2 transform -translate-x-1/2 flex space-x-3 z-10">
          {slides.map((_, index) => (
            <button
              key={index}
              onClick={() => goToSlide(index)}
              className={`w-3 h-3 rounded-full transition-all duration-200 ${
                index === currentSlide 
                  ? 'bg-white' 
                  : 'bg-white/50 hover:bg-white/70'
              }`}
              aria-label={`Go to slide ${index + 1}`}
            />
          ))}
        </div>
      )}

      {/* Single slide indicator (subtle) */}
      {slides.length === 1 && (
        <div className="absolute bottom-8 left-1/2 transform -translate-x-1/2 z-10">
          <div className="w-2 h-2 rounded-full bg-white/60"></div>
        </div>
      )}

      {/* Scroll indicator */}
      <div className="absolute bottom-4 left-1/2 transform -translate-x-1/2 z-10">
        <div className="flex flex-col items-center text-white/70">
          <span className="text-sm mb-2">Scroll Down</span>
          <div className="w-6 h-10 border-2 border-white/30 rounded-full flex justify-center">
            <div className="w-1 h-3 bg-white/50 rounded-full mt-2 animate-bounce"></div>
          </div>
        </div>
      </div>
    </div>
  )
}
