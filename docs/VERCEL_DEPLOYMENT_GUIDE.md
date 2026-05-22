# 🚀 Complete Vercel Deployment Guide for Acurio Frontend

## 📋 Quick Start

### Option 1: Vercel Dashboard (Recommended)
1. **Go to**: [vercel.com/dashboard](https://vercel.com/dashboard)
2. **Click**: "New Project"
3. **Import**: Your GitHub repository
4. **Set Root Directory**: `apps/frontend`
5. **Add Environment Variables** (see below)
6. **Deploy!**

### Option 2: Vercel CLI
```bash
cd apps/frontend
npm install -g vercel
vercel login
vercel --prod
```

## 🔧 Configuration

### Root Directory
- **Set to**: `apps/frontend`
- **Reason**: Your Next.js app is in the `apps/frontend/` directory

### Build Settings
- **Framework**: Next.js (auto-detected)
- **Build Command**: `npm run build`
- **Output Directory**: `.next`
- **Install Command**: `npm install`

## 🌐 Environment Variables

Add these in Vercel dashboard under "Environment Variables":

### Required Variables
```bash
# API Configuration - UPDATE THESE!
NEXT_PUBLIC_API_BASE_URL=https://your-backend-domain.com/api
NEXT_PUBLIC_API_PUBLIC_URL=https://your-backend-domain.com/api/public
NEXT_PUBLIC_API_TENANT_URL=https://your-backend-domain.com/api/tenant

# App Configuration
NEXT_PUBLIC_APP_NAME=Acurio
NEXT_PUBLIC_APP_VERSION=1.0.0

# Authentication
NEXT_PUBLIC_JWT_STORAGE_KEY=acurio_token
NEXT_PUBLIC_REFRESH_TOKEN_KEY=acurio_refresh_token

# Environment
NODE_ENV=production
```

**⚠️ Important**: Replace `https://your-backend-domain.com` with your actual backend URL!

## 📁 Project Structure

```
acurio/
├── apps/
│   ├── backend/          # Django backend
│   └── frontend/         # Next.js frontend (this is what we're deploying)
│       ├── package.json
│       ├── next.config.mjs
│       ├── vercel.json
│       └── ...
├── docs/
└── ...
```

## 🚀 Step-by-Step Deployment

### Step 1: Prepare Your Repository
1. **Push to GitHub**: Make sure your code is in a GitHub repository
2. **Check Structure**: Ensure `apps/frontend/` contains your Next.js app

### Step 2: Connect to Vercel
1. **Sign up**: Go to [vercel.com](https://vercel.com) and sign up
2. **Import Project**: Click "New Project" → "Import Git Repository"
3. **Select Repository**: Choose your Acurio repository

### Step 3: Configure Project
1. **Root Directory**: Set to `apps/frontend`
2. **Framework**: Next.js (auto-detected)
3. **Build Settings**: Use defaults

### Step 4: Environment Variables
1. **Go to**: Project Settings → Environment Variables
2. **Add Variables**: Copy the variables from above
3. **Update URLs**: Replace with your actual backend URLs

### Step 5: Deploy
1. **Click**: "Deploy"
2. **Wait**: For build to complete
3. **Get URL**: Your app will be available at `https://your-app.vercel.app`

## 🔄 Automatic Deployments

- **Main Branch**: Automatically deploys to production
- **Other Branches**: Creates preview deployments
- **Pull Requests**: Creates preview deployments for testing

## 🌐 Custom Domain (Optional)

1. **Go to**: Project Settings → Domains
2. **Add Domain**: Enter your custom domain
3. **Configure DNS**: Follow Vercel's instructions

## 🐛 Troubleshooting

### Common Issues

#### 1. Build Fails
- **Check**: Root directory is set to `apps/frontend`
- **Check**: All dependencies are in `package.json`
- **Check**: Build logs for specific errors

#### 2. API Connection Issues
- **Check**: Environment variables are set correctly
- **Check**: Backend URL is accessible
- **Check**: CORS settings on backend

#### 3. 404 Errors
- **Check**: Next.js routing configuration
- **Check**: `next.config.mjs` settings

### Debug Steps
1. **Check Build Logs**: Look at Vercel build output
2. **Test Locally**: Run `npm run build` locally
3. **Check Environment**: Verify all variables are set
4. **Check Network**: Test API connectivity

## 📊 Monitoring

- **Analytics**: Built-in Vercel analytics
- **Performance**: Core Web Vitals monitoring
- **Errors**: Function logs and error tracking

## 🔒 Security

- **Environment Variables**: Never commit sensitive data
- **API Keys**: Store in Vercel environment variables
- **CORS**: Configure backend to allow Vercel domain

## 🎉 Success!

Once deployed, your Acurio frontend will be live at:
- **Production**: `https://your-app.vercel.app`
- **Preview**: `https://your-app-git-branch.vercel.app`

## 📞 Support

If you need help:
1. Check Vercel documentation
2. Review build logs
3. Test locally first
4. Verify environment variables

## 🚀 Quick Commands

```bash
# Install Vercel CLI
npm install -g vercel

# Login to Vercel
vercel login

# Deploy to production
vercel --prod

# Deploy preview
vercel

# Check deployment status
vercel ls
```

## 📚 Additional Resources

- [Vercel Documentation](https://vercel.com/docs)
- [Next.js on Vercel](https://vercel.com/docs/frameworks/nextjs)
- [Environment Variables](https://vercel.com/docs/environment-variables)
- [Custom Domains](https://vercel.com/docs/custom-domains)
