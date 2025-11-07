# Free Deployment Options for CompanyDekho

## 🆓 Best Free Hosting Platforms for FastAPI

### 1. **Railway.app** (⭐ RECOMMENDED)

**Features:**
- ✅ Free tier with 500 hours/month
- ✅ PostgreSQL database included
- ✅ Automatic deployments from GitHub
- ✅ Custom domain support (free subdomain)
- ✅ Environment variables management
- ✅ Logs and monitoring

**Deployment Steps:**
```bash
# 1. Create account at https://railway.app
# 2. Connect your GitHub repository
# 3. Create new project from GitHub repo
# 4. Add PostgreSQL service
# 5. Set environment variables
# 6. Deploy!
```

**Free Tier Limits:**
- 500 hours/month
- $5 credit/month
- 1GB RAM
- 1GB Storage

**Your URL:** `companydekho.railway.app` or custom domain

---

### 2. **Render.com** (⭐ EXCELLENT)

**Features:**
- ✅ Free web services
- ✅ PostgreSQL database (free tier)
- ✅ Auto-deploy from GitHub
- ✅ Free SSL certificates
- ✅ Custom domains
- ✅ Environment variables

**Deployment Steps:**
```bash
# 1. Create account at https://render.com
# 2. New Web Service → Connect GitHub repo
# 3. Build Command: pip install -r requirements.txt
# 4. Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT
# 5. Add PostgreSQL database (free tier)
# 6. Set environment variables
# 7. Deploy!
```

**Free Tier:**
- Free web service (spins down after inactivity)
- 750 hours/month
- Free PostgreSQL (90 days)
- Free SSL

**Your URL:** `companydekho.onrender.com` or custom domain

---

### 3. **Fly.io**

**Features:**
- ✅ Generous free tier
- ✅ Docker support
- ✅ PostgreSQL included
- ✅ Global CDN
- ✅ Free SSL

**Deployment Steps:**
```bash
# 1. Install flyctl
curl -L https://fly.io/install.sh | sh

# 2. Sign up and login
flyctl auth signup

# 3. Initialize your app
flyctl launch

# 4. Deploy
flyctl deploy
```

**Free Tier:**
- 3 shared-cpu-1x VMs
- 3GB persistent storage
- 160GB transfer/month

**Your URL:** `companydekho.fly.dev`

---

### 4. **Vercel** (Limited for FastAPI)

**Note:** Vercel is mainly for frontend, but can run Python APIs as serverless functions.

**Deployment:**
```bash
# 1. Create vercel.json
{
  "builds": [
    {
      "src": "main.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "main.py"
    }
  ]
}

# 2. Deploy
vercel --prod
```

**Limitations:**
- Serverless (10s timeout)
- No persistent storage
- Better for lightweight APIs

---

### 5. **Heroku** (Was free, now paid)

**Note:** Heroku discontinued free tier in November 2022. Cheapest plan is $7/month.

---

### 6. **GitHub Pages** (For Frontend Only)

**Use Case:** Deploy CompanyDekho HTML/CSS/JS as static site

**Steps:**
```bash
# 1. Create gh-pages branch
git checkout --orphan gh-pages

# 2. Copy static files
cp -r app/static/* .
cp -r app/templates/companydekho.html index.html

# 3. Push to GitHub
git add .
git commit -m "Deploy to GitHub Pages"
git push origin gh-pages

# 4. Enable GitHub Pages in repo settings
```

**Your URL:** `https://yourusername.github.io/stock/`

**Note:** This only works for static frontend. API needs separate hosting.

---

## 🎯 Recommended Architecture (Free)

### Option 1: Full Stack on Render
```
[Frontend + Backend] → Render Web Service (Free)
[Database] → Render PostgreSQL (Free)
[Domain] → yourapp.onrender.com (Free)
```

### Option 2: Separate Frontend & Backend
```
[Frontend] → GitHub Pages or Vercel (Free)
[Backend API] → Railway or Render (Free)
[Database] → Railway or Render PostgreSQL (Free)
```

---

## 📋 Deployment Checklist

### Before Deployment:

1. **Environment Variables**
   ```bash
   ENVIRONMENT=production
   SECRET_KEY=your-secure-secret-key
   DATABASE_URL=postgresql://...
   AZURE_OPENAI_API_KEY=your-key
   ALLOWED_HOSTS=your-domain.com
   ```

2. **Requirements.txt**
   - Ensure all dependencies are listed
   - Pin versions for stability

3. **Database**
   - Set up PostgreSQL database
   - Run migrations
   - Seed initial data if needed

4. **Static Files**
   - Ensure all static files are included
   - Configure static file serving

5. **Health Check**
   - Ensure `/api/v1/health` works
   - Test all critical endpoints

---

## 🚀 Step-by-Step: Deploy on Render (Recommended)

### 1. Prepare Your Code
```bash
# Create render.yaml
cat > render.yaml << 'EOF'
services:
  - type: web
    name: companydekho
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: ENVIRONMENT
        value: production
      - key: DATABASE_URL
        fromDatabase:
          name: companydekho-db
          property: connectionString
      - key: SECRET_KEY
        generateValue: true
      - key: PYTHON_VERSION
        value: 3.11.0

databases:
  - name: companydekho-db
    databaseName: companydekho
    user: companydekho
EOF
```

### 2. Push to GitHub
```bash
git add .
git commit -m "Production-ready deployment"
git push origin main
```

### 3. Deploy on Render
1. Go to https://render.com
2. Sign up with GitHub
3. Click "New +" → "Web Service"
4. Connect your repository
5. Use these settings:
   - **Name:** companydekho
   - **Environment:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Plan:** Free
6. Add environment variables
7. Create Web Service
8. Wait for deployment (5-10 minutes)

### 4. Add Database
1. In Render dashboard, click "New +" → "PostgreSQL"
2. Name: companydekho-db
3. Plan: Free
4. Create Database
5. Copy connection string
6. Add to your web service environment variables

### 5. Set Custom Domain (Optional)
1. In web service settings → Custom Domains
2. Add your domain
3. Update DNS records as instructed

---

## 🌍 Free Domain Options

### 1. **Freenom** (Free .tk, .ml, .ga domains)
- Website: https://www.freenom.com
- Free for 12 months, renewable

### 2. **GitHub Student Developer Pack**
- Free .me domain for 1 year
- Requires student email
- Website: https://education.github.com/pack

### 3. **Platform Subdomains** (FREE)
- Railway: `yourapp.railway.app`
- Render: `yourapp.onrender.com`
- Fly.io: `yourapp.fly.dev`

---

## ⚡ Quick Deploy Commands

### Railway
```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login

# Initialize
railway init

# Deploy
railway up
```

### Render (Using Git)
```bash
# Just push to GitHub
git push origin main

# Render auto-deploys
```

### Fly.io
```bash
# Install
curl -L https://fly.io/install.sh | sh

# Deploy
flyctl launch
flyctl deploy
```

---

## 📊 Comparison Table

| Platform | Free Tier | Database | Auto-Deploy | Custom Domain | SSL | Recommended |
|----------|-----------|----------|-------------|---------------|-----|-------------|
| Railway | 500h/month | ✅ PostgreSQL | ✅ GitHub | ✅ | ✅ | ⭐⭐⭐⭐⭐ |
| Render | 750h/month | ✅ PostgreSQL | ✅ GitHub | ✅ | ✅ | ⭐⭐⭐⭐⭐ |
| Fly.io | Generous | ✅ PostgreSQL | ✅ | ✅ | ✅ | ⭐⭐⭐⭐ |
| Vercel | Unlimited | ❌ | ✅ GitHub | ✅ | ✅ | ⭐⭐⭐ (API limits) |
| GitHub Pages | Unlimited | ❌ | ✅ GitHub | ✅ | ✅ | ⭐⭐ (Static only) |

---

## 🎓 Tutorial Videos & Resources

### Railway
- Official Docs: https://docs.railway.app
- Video: "Deploy FastAPI on Railway" (YouTube)

### Render
- Official Docs: https://render.com/docs
- FastAPI Guide: https://render.com/docs/deploy-fastapi

### Fly.io
- Official Docs: https://fly.io/docs
- Python Apps Guide: https://fly.io/docs/languages-and-frameworks/python/

---

## 💡 Pro Tips

1. **Start with Render or Railway** - Easiest for beginners
2. **Use Environment Variables** - Never commit secrets
3. **Enable Auto-Deploy** - Push to GitHub = automatic deployment
4. **Monitor Logs** - Check logs regularly for errors
5. **Set Up Alerts** - Get notified of downtime
6. **Use Free Tier Wisely** - Apps sleep after inactivity
7. **Database Backups** - Always backup your data

---

## ⚠️ Free Tier Limitations

1. **Apps may sleep** after inactivity (15-30 min)
2. **First request slow** after sleep (cold start)
3. **Limited resources** (RAM, CPU)
4. **Request timeouts** (30s typically)
5. **Storage limits** (usually 1GB)
6. **Database limits** (usually free for 90 days)

---

## 🔄 Migration to Paid Later

When you need more resources:
1. **Railway:** $5/month + usage
2. **Render:** $7/month for always-on
3. **Fly.io:** Pay as you go
4. **VPS:** DigitalOcean $4/month, Linode $5/month

---

## 📞 Need Help?

- Railway Discord: https://discord.gg/railway
- Render Community: https://community.render.com
- Fly.io Forum: https://community.fly.io

---

**Recommendation:** Start with **Render.com** or **Railway.app** for the best free experience!
