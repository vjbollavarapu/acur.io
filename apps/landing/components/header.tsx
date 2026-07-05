'use client';

import { useState } from 'react';
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Menu, X, ChevronDown } from "lucide-react"
import { cn } from "@/lib/utils"

export function Header() {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [isFeaturesOpen, setIsFeaturesOpen] = useState(false);
  const [isCompanyOpen, setIsCompanyOpen] = useState(false);

  const toggleMobileMenu = () => {
    setIsMobileMenuOpen(!isMobileMenuOpen);
  };

  const closeMobileMenu = () => {
    setIsMobileMenuOpen(false);
    setIsFeaturesOpen(false);
    setIsCompanyOpen(false);
  };

  return (
    <header className="bg-white/95 backdrop-blur-md border-b border-gray-200 shadow-sm sticky top-0 z-50">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          {/* Logo Section */}
          <div className="flex items-center space-x-3">
            <div className="w-12 h-12 flex items-center justify-center">
              <img 
                src="/acurio-logo-500x500.png" 
                alt="Acurio Logo" 
                className="w-full h-full object-contain"
              />
            </div>
            <div className="flex flex-col">
              <span className="text-2xl font-bold text-gray-900">Acurio</span>
            </div>
          </div>

          {/* Desktop Navigation */}
          <nav className="hidden lg:flex items-center space-x-8">
            <div className="flex items-center space-x-6">
              <a href="/" className="text-gray-700 hover:text-primary transition-colors font-medium text-sm">
                Home
              </a>
              
              {/* Features Dropdown */}
              <div className="relative group">
                <button 
                  className="flex items-center space-x-1 text-gray-700 hover:text-primary transition-colors font-medium text-sm"
                  onMouseEnter={() => setIsFeaturesOpen(true)}
                  onMouseLeave={() => setIsFeaturesOpen(false)}
                >
                  <span>Features</span>
                  <ChevronDown className="h-4 w-4" />
                </button>
                {isFeaturesOpen && (
                  <div 
                    className="absolute top-full left-0 mt-2 w-64 bg-white rounded-lg shadow-lg border border-gray-200 py-2 z-50"
                    onMouseEnter={() => setIsFeaturesOpen(true)}
                    onMouseLeave={() => setIsFeaturesOpen(false)}
                  >
                    <a href="/features/ai-reconciliation" className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50">
                      AI Reconciliation
                    </a>
                    <a href="/features/compliance" className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50">
                      Compliance Management
                    </a>
                    <a href="/features/reporting" className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50">
                      Advanced Reporting
                    </a>
                    <a href="/features/integrations" className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50">
                      Third-party Integrations
                    </a>
                  </div>
                )}
              </div>

              <a href="/pricing" className="text-gray-700 hover:text-primary transition-colors font-medium text-sm">
                Pricing
              </a>
            </div>

            <div className="w-px h-6 bg-gray-300"></div>
            
            <div className="flex items-center space-x-6">
              <a href="/health-check" className="text-gray-700 hover:text-primary transition-colors font-medium text-sm">
                Health Check
              </a>
              <a href="/partnerships" className="text-gray-700 hover:text-primary transition-colors font-medium text-sm">
                Partners
              </a>
            </div>

            <div className="w-px h-6 bg-gray-300"></div>
            
            {/* Company Dropdown */}
            <div className="relative group">
              <button 
                className="flex items-center space-x-1 text-gray-700 hover:text-primary transition-colors font-medium text-sm"
                onMouseEnter={() => setIsCompanyOpen(true)}
                onMouseLeave={() => setIsCompanyOpen(false)}
              >
                <span>Company</span>
                <ChevronDown className="h-4 w-4" />
              </button>
              {isCompanyOpen && (
                <div 
                  className="absolute top-full left-0 mt-2 w-48 bg-white rounded-lg shadow-lg border border-gray-200 py-2 z-50"
                  onMouseEnter={() => setIsCompanyOpen(true)}
                  onMouseLeave={() => setIsCompanyOpen(false)}
                >
                  <a href="/about" className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50">
                    About Us
                  </a>
                  <a href="/careers" className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50">
                    Careers
                  </a>
                  <a href="/blog" className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50">
                    Blog
                  </a>
                  <a href="/contact" className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50">
                    Contact
                  </a>
                </div>
              )}
            </div>
          </nav>

          {/* Desktop CTA Buttons */}
          <div className="hidden lg:flex items-center space-x-3">
            <Button variant="outline" className="font-semibold hover:bg-gray-50" asChild>
              <a href="/auth/login">Sign In</a>
            </Button>
            <Button className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white shadow-lg font-semibold transition-all duration-200 hover:shadow-xl" asChild>
              <a href="#waitlist">14 Days Free Trial</a>
            </Button>
          </div>

          {/* Mobile Menu Button */}
          <div className="lg:hidden">
            <Button
              variant="ghost"
              size="sm"
              onClick={toggleMobileMenu}
              className="p-2"
            >
              {isMobileMenuOpen ? (
                <X className="h-6 w-6" />
              ) : (
                <Menu className="h-6 w-6" />
              )}
            </Button>
          </div>
        </div>

        {/* Mobile Navigation Menu */}
        <div className={cn(
          "lg:hidden transition-all duration-300 ease-in-out",
          isMobileMenuOpen 
            ? "max-h-screen opacity-100" 
            : "max-h-0 opacity-0 overflow-hidden"
        )}>
          <nav className="pt-4 pb-6 border-t border-gray-200 mt-4">
            <div className="space-y-4">
              {/* Mobile Navigation Links */}
              <div className="space-y-2">
                <a 
                  href="/" 
                  className="block px-4 py-2 text-gray-700 hover:bg-gray-50 rounded-lg font-medium"
                  onClick={closeMobileMenu}
                >
                  Home
                </a>
                
                <div className="px-4">
                  <div className="text-sm font-semibold text-gray-900 mb-2">Features</div>
                  <div className="space-y-1 ml-4">
                    <a href="/features/ai-reconciliation" className="block py-2 text-sm text-gray-600 hover:text-primary" onClick={closeMobileMenu}>
                      AI Reconciliation
                    </a>
                    <a href="/features/compliance" className="block py-2 text-sm text-gray-600 hover:text-primary" onClick={closeMobileMenu}>
                      Compliance Management
                    </a>
                    <a href="/features/reporting" className="block py-2 text-sm text-gray-600 hover:text-primary" onClick={closeMobileMenu}>
                      Advanced Reporting
                    </a>
                    <a href="/features/integrations" className="block py-2 text-sm text-gray-600 hover:text-primary" onClick={closeMobileMenu}>
                      Third-party Integrations
                    </a>
                  </div>
                </div>

                <a 
                  href="/pricing" 
                  className="block px-4 py-2 text-gray-700 hover:bg-gray-50 rounded-lg font-medium"
                  onClick={closeMobileMenu}
                >
                  Pricing
                </a>

                <a 
                  href="/health-check" 
                  className="block px-4 py-2 text-gray-700 hover:bg-gray-50 rounded-lg font-medium"
                  onClick={closeMobileMenu}
                >
                  Health Check
                </a>

                <a 
                  href="/partnerships" 
                  className="block px-4 py-2 text-gray-700 hover:bg-gray-50 rounded-lg font-medium"
                  onClick={closeMobileMenu}
                >
                  Partners
                </a>

                <div className="px-4">
                  <div className="text-sm font-semibold text-gray-900 mb-2">Company</div>
                  <div className="space-y-1 ml-4">
                    <a href="/about" className="block py-2 text-sm text-gray-600 hover:text-primary" onClick={closeMobileMenu}>
                      About Us
                    </a>
                    <a href="/careers" className="block py-2 text-sm text-gray-600 hover:text-primary" onClick={closeMobileMenu}>
                      Careers
                    </a>
                    <a href="/blog" className="block py-2 text-sm text-gray-600 hover:text-primary" onClick={closeMobileMenu}>
                      Blog
                    </a>
                    <a href="/contact" className="block py-2 text-sm text-gray-600 hover:text-primary" onClick={closeMobileMenu}>
                      Contact
                    </a>
                  </div>
                </div>
              </div>

              {/* Mobile CTA Buttons */}
              <div className="pt-4 border-t border-gray-200 space-y-3">
                <Button 
                  variant="outline" 
                  className="w-full font-semibold" 
                  asChild
                  onClick={closeMobileMenu}
                >
                  <a href="/auth/login">Sign In</a>
                </Button>
                <Button 
                  className="w-full bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white shadow-lg font-semibold" 
                  asChild
                  onClick={closeMobileMenu}
                >
                  <a href="#waitlist">14 Days Free Trial</a>
                </Button>
              </div>
            </div>
          </nav>
        </div>
      </div>
    </header>
  )
}
