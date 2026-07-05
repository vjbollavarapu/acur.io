# 🚀 Vercel Deployment Guide for Acurio Frontend

This guide will help you deploy the Acurio frontend to Vercel.

## 📋 Prerequisites

1. **Vercel Account**: Sign up at [vercel.com](https://vercel.com)
2. **GitHub Account**: Your code should be in a GitHub repository
3. **Backend API**: Your backend should be deployed and accessible

## 🚀 Deployment Steps

### Step 1: Prepare Your Repository

1. **Push to GitHub**: Make sure your code is pushed to a GitHub repository
2. **Check Frontend Structure**: Ensure your frontend is in the `apps/frontend/` directory

### Step 2: Connect to Vercel

1. **Go to Vercel Dashboard**: Visit [vercel.com/dashboard](https://vercel.com/dashboard)
2. **Click "New Project"**
3. **Import Git Repository**: Connect your GitHub repository
4. **Select Repository**: Choose your Acurio repository

### Step 3: Configure Project Settings

#### **Root Directory**
- Set **Root Directory** to: `apps/frontend`
- This tells Vercel where your Next.js app is located

#### **Build Settings**
- **Framework Preset**: Next.js (auto-detected)
- **Build Command**: `npm run build` (default)
- **Output Directory**: `.next` (default)
- **Install Command**: `npm install` (default)

### Step 4: Environment Variables

Add these environment variables in Vercel dashboard:

```bash
# API Configuration - UPDATE THESE WITH YOUR BACKEND URL
NEXT_PUBLIC_API_BASE_URL=https://your-backend-domain.com/api
NEXT_PUBLIC_API_PUBLIC_URL=https://your-backend-domain.com/api/public
NEXT_PUBLIC_API_TENANT_URL=https://your-backend-domain.com/api/tenant

# Frontend Configuration
NEXT_PUBLIC_APP_NAME=Acurio
NEXT_PUBLIC_APP_VERSION=1.0.0

# Authentication
NEXT_PUBLIC_JWT_STORAGE_KEY=acurio_token
NEXT_PUBLIC_REFRESH_TOKEN_KEY=acurio_refresh_token

# Production
NODE_ENV=production
```

**Important**: Replace `https://your-backend-domain.com` with your actual backend URL!

### Step 5: Deploy

1. **Click "Deploy"**
2. **Wait for Build**: Vercel will build your Next.js app
3. **Get Your URL**: Once deployed, you'll get a URL like `https://your-app.vercel.app`

## 🔧 Configuration Files

### vercel.json
```json
{
  "version": 2,
  "builds": [
    {
      "src": "package.json",
      "use": "@vercel/next"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "/$1"
    }
  ],
  "env": {
    "NODE_ENV": "production"
  },
  "functions": {
    "app/**/*.tsx": {
      "runtime": "nodejs18.x"
    }
  },
  "regions": ["iad1"],
  "framework": "nextjs"
}
```

## 🌐 Custom Domain (Optional)

1. **Go to Project Settings** in Vercel dashboard
2. **Click "Domains"**
3. **Add Custom Domain**: Enter your domain name
4. **Configure DNS**: Follow Vercel's DNS instructions

## 🔄 Automatic Deployments

- **Push to Main Branch**: Automatically deploys to production
- **Push to Other Branches**: Creates preview deployments
- **Pull Requests**: Creates preview deployments for testing

## 🐛 Troubleshooting

### Build Errors
- **Check Root Directory**: Make sure it's set to `apps/frontend`
- **Check Environment Variables**: Ensure all required variables are set
- **Check Build Logs**: Look at the build output in Vercel dashboard

### API Connection Issues
- **CORS Settings**: Make sure your backend allows requests from your Vercel domain
- **Environment Variables**: Double-check your API URLs are correct
- **Backend Status**: Ensure your backend is running and accessible

### Common Issues
1. **Wrong Root Directory**: Set to `apps/frontend`
2. **Missing Environment Variables**: Add all required variables
3. **Build Failures**: Check the build logs for specific errors
4. **API Connection**: Verify backend URL and CORS settings

## 📊 Monitoring

- **Analytics**: Vercel provides built-in analytics
- **Performance**: Monitor Core Web Vitals
- **Errors**: Check function logs for runtime errors

## 🔒 Security

- **Environment Variables**: Never commit sensitive data
- **API Keys**: Store in Vercel environment variables
- **CORS**: Configure your backend to allow your Vercel domain

## 🎉 Success!

Once deployed, your Acurio frontend will be available at your Vercel URL!

**Example URLs:**
- Production: `https://acurio-frontend.vercel.app`
- Preview: `https://acurio-frontend-git-branch.vercel.app`

## 📞 Support

If you encounter issues:
1. Check Vercel build logs
2. Verify environment variables
3. Test API connectivity
4. Check browser console for errors
