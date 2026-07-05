'use client'

import React, { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { 
  Globe, 
  Check, 
  ChevronDown,
  Settings
} from 'lucide-react'

interface Language {
  code: string
  name: string
  nativeName: string
  isDefault: boolean
  isActive: boolean
}

interface LanguageSelectorProps {
  currentLanguage: string
  onLanguageChange: (languageCode: string) => void
  className?: string
}

export function LanguageSelector({ 
  currentLanguage, 
  onLanguageChange, 
  className = '' 
}: LanguageSelectorProps) {
  const [isOpen, setIsOpen] = useState(false)
  const [languages, setLanguages] = useState<Language[]>([])

  useEffect(() => {
    loadLanguages()
  }, [])

  const loadLanguages = async () => {
    try {
      // Simulate API call to get available languages
      const mockLanguages: Language[] = [
        {
          code: 'en',
          name: 'English',
          nativeName: 'English',
          isDefault: true,
          isActive: true
        },
        {
          code: 'es',
          name: 'Spanish',
          nativeName: 'Español',
          isDefault: false,
          isActive: true
        },
        {
          code: 'fr',
          name: 'French',
          nativeName: 'Français',
          isDefault: false,
          isActive: true
        },
        {
          code: 'de',
          name: 'German',
          nativeName: 'Deutsch',
          isDefault: false,
          isActive: true
        },
        {
          code: 'zh',
          name: 'Chinese',
          nativeName: '中文',
          isDefault: false,
          isActive: true
        },
        {
          code: 'ja',
          name: 'Japanese',
          nativeName: '日本語',
          isDefault: false,
          isActive: true
        },
        {
          code: 'ko',
          name: 'Korean',
          nativeName: '한국어',
          isDefault: false,
          isActive: true
        },
        {
          code: 'pt',
          name: 'Portuguese',
          nativeName: 'Português',
          isDefault: false,
          isActive: true
        }
      ]
      setLanguages(mockLanguages)
    } catch (error) {
      console.error('Failed to load languages:', error)
    }
  }

  const currentLang = languages.find(lang => lang.code === currentLanguage)
  const availableLanguages = languages.filter(lang => lang.isActive)

  const handleLanguageSelect = (languageCode: string) => {
    onLanguageChange(languageCode)
    setIsOpen(false)
  }

  return (
    <div className={`relative ${className}`}>
      <Button
        variant="outline"
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2"
      >
        <Globe className="h-4 w-4" />
        <span>{currentLang?.nativeName || currentLang?.name || 'Language'}</span>
        <ChevronDown className="h-4 w-4" />
      </Button>

      {isOpen && (
        <Card className="absolute top-full left-0 mt-2 w-80 z-50 shadow-lg">
          <CardHeader className="pb-3">
            <CardTitle className="text-base flex items-center gap-2">
              <Globe className="h-4 w-4" />
              Select Language
            </CardTitle>
            <CardDescription>
              Choose your preferred language for the interface
            </CardDescription>
          </CardHeader>
          <CardContent className="pt-0">
            <div className="space-y-2 max-h-60 overflow-y-auto">
              {availableLanguages.map((language) => (
                <Button
                  key={language.code}
                  variant={currentLanguage === language.code ? 'default' : 'ghost'}
                  className="w-full justify-start h-auto p-3"
                  onClick={() => handleLanguageSelect(language.code)}
                >
                  <div className="flex items-center justify-between w-full">
                    <div className="flex items-center gap-3">
                      <div className="text-left">
                        <div className="font-medium">{language.nativeName}</div>
                        <div className="text-sm text-gray-500">{language.name}</div>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      {language.isDefault && (
                        <Badge variant="secondary" className="text-xs">
                          Default
                        </Badge>
                      )}
                      {currentLanguage === language.code && (
                        <Check className="h-4 w-4 text-green-600" />
                      )}
                    </div>
                  </div>
                </Button>
              ))}
            </div>
            
            <div className="mt-4 pt-4 border-t">
              <Button
                variant="outline"
                size="sm"
                className="w-full"
                onClick={() => {
                  // Open language settings
                  console.log('Open language settings')
                }}
              >
                <Settings className="h-4 w-4 mr-2" />
                Language Settings
              </Button>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}

interface LanguageSettingsProps {
  currentLanguage: string
  onLanguageChange: (languageCode: string) => void
}

export function LanguageSettings({ currentLanguage, onLanguageChange }: LanguageSettingsProps) {
  const [languages, setLanguages] = useState<Language[]>([])
  const [isLoading, setIsLoading] = useState(false)

  useEffect(() => {
    loadLanguages()
  }, [])

  const loadLanguages = async () => {
    setIsLoading(true)
    try {
      // Simulate API call
      const mockLanguages: Language[] = [
        {
          code: 'en',
          name: 'English',
          nativeName: 'English',
          isDefault: true,
          isActive: true
        },
        {
          code: 'es',
          name: 'Spanish',
          nativeName: 'Español',
          isDefault: false,
          isActive: true
        },
        {
          code: 'fr',
          name: 'French',
          nativeName: 'Français',
          isDefault: false,
          isActive: true
        }
      ]
      setLanguages(mockLanguages)
    } catch (error) {
      console.error('Failed to load languages:', error)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-semibold mb-2">Language Preferences</h3>
        <p className="text-gray-600">
          Customize your language and regional settings
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Interface Language</CardTitle>
          <CardDescription>
            Choose the language for menus, buttons, and interface elements
          </CardDescription>
        </CardHeader>
        <CardContent>
          <LanguageSelector
            currentLanguage={currentLanguage}
            onLanguageChange={onLanguageChange}
          />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Regional Settings</CardTitle>
          <CardDescription>
            Configure date, time, and currency formats
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="text-sm font-medium">Date Format</label>
              <select className="w-full mt-1 p-2 border rounded-md">
                <option value="YYYY-MM-DD">2024-01-15</option>
                <option value="MM/DD/YYYY">01/15/2024</option>
                <option value="DD/MM/YYYY">15/01/2024</option>
              </select>
            </div>
            <div>
              <label className="text-sm font-medium">Time Format</label>
              <select className="w-full mt-1 p-2 border rounded-md">
                <option value="24h">14:30</option>
                <option value="12h">2:30 PM</option>
              </select>
            </div>
            <div>
              <label className="text-sm font-medium">Currency</label>
              <select className="w-full mt-1 p-2 border rounded-md">
                <option value="USD">USD ($)</option>
                <option value="EUR">EUR (€)</option>
                <option value="GBP">GBP (£)</option>
                <option value="JPY">JPY (¥)</option>
              </select>
            </div>
            <div>
              <label className="text-sm font-medium">Number Format</label>
              <select className="w-full mt-1 p-2 border rounded-md">
                <option value="1,234.56">1,234.56</option>
                <option value="1.234,56">1.234,56</option>
                <option value="1 234,56">1 234,56</option>
              </select>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
