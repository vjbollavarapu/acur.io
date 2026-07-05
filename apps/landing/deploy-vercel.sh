#!/bin/bash

# 🚀 Acurio Frontend Vercel Deployment Script
# This script helps you deploy the Acurio frontend to Vercel

echo "🚀 Acurio Frontend Vercel Deployment"
echo "===================================="

# Check if Vercel CLI is installed
if ! command -v vercel &> /dev/null; then
    echo "❌ Vercel CLI not found. Installing..."
    npm install -g vercel
fi

# Check if we're in the right directory
if [ ! -f "package.json" ]; then
    echo "❌ Please run this script from the frontend directory (apps/frontend/)"
    exit 1
fi

echo "✅ Frontend directory found"

# Check if .env.local exists
if [ ! -f ".env.local" ]; then
    echo "⚠️  .env.local not found. Creating from template..."
    cp vercel-env-template.txt .env.local
    echo "📝 Please update .env.local with your production API URLs"
fi

echo "🔧 Environment variables setup:"
echo "   - NEXT_PUBLIC_API_BASE_URL: Your backend API URL"
echo "   - NEXT_PUBLIC_API_PUBLIC_URL: Your public API URL"
echo "   - NEXT_PUBLIC_API_TENANT_URL: Your tenant API URL"

echo ""
echo "🚀 Ready to deploy to Vercel!"
echo ""
echo "Next steps:"
echo "1. Update .env.local with your production API URLs"
echo "2. Run: vercel login"
echo "3. Run: vercel --prod"
echo ""
echo "Or use the Vercel dashboard:"
echo "1. Go to https://vercel.com/dashboard"
echo "2. Click 'New Project'"
echo "3. Import your GitHub repository"
echo "4. Set Root Directory to: apps/frontend"
echo "5. Add environment variables"
echo "6. Deploy!"

echo ""
echo "📚 For detailed instructions, see: README-VERCEL-DEPLOYMENT.md"
