# 🚀 Deploy CompanyDekho NOW - Step by Step

## ⚡ FASTEST: Deploy on Render.com (5 Minutes)

### Step 1: Push to GitHub (if not already done)
```bash
# Already done! Your code is pushed to:
# https://github.com/anilmcmt/stock
```

### Step 2: Deploy on Render
1. **Go to Render.com**: https://render.com
2. **Sign Up** using your GitHub account (anilmcmt)
3. Click **"New +"** → **"Web Service"**
4. Click **"Connect GitHub"** and select repository: `anilmcmt/stock`
5. Configure:
   - **Name:** `companydekho`
   - **Region:** Singapore (closest to India)
   - **Branch:** `claude/production-level-improvements-011CUtatg1BhxFiWqwcuESo6` or `main`
   - **Root Directory:** leave empty
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Plan:** Free

6. **Add Environment Variables** (click "Advanced" → "Add Environment Variable"):
   ```
   ENVIRONMENT=production
   SECRET_KEY=your-random-32-character-secret-key-here
   DATABASE_URL=postgresql://... (will auto-fill from database)
   ALLOWED_HOSTS=companydekho.onrender.com
   LOG_LEVEL=INFO
   ```

7. **Add PostgreSQL Database**:
   - Go back to Dashboard
   - Click "New +" → "PostgreSQL"
   - Name: `companydekho-db`
   - Plan: Free
   - Create Database
   - Copy the "Internal Database URL"
   - Go back to your web service → Environment → Add:
     - Key: `DATABASE_URL`
     - Value: (paste the database URL)

8. **Deploy!**
   - Click "Create Web Service"
   - Wait 5-10 minutes for deployment
   - Your site will be live at: `https://companydekho.onrender.com`

### Step 3: Test Your Deployment
```bash
# Check health
curl https://companydekho.onrender.com/api/v1/health

# Visit CompanyDekho
https://companydekho.onrender.com/companydekho
```

---

## 🚄 ALTERNATIVE: Deploy on Railway.app

### Step 1: Install Railway CLI (Optional)
```bash
# Using npm
npm i -g @railway/cli

# Or use the web dashboard
```

### Step 2: Deploy via Web Dashboard
1. **Go to Railway**: https://railway.app
2. **Sign Up** with GitHub
3. Click **"New Project"** → **"Deploy from GitHub repo"**
4. Select `anilmcmt/stock`
5. **Add PostgreSQL**:
   - Click "New" → "Database" → "PostgreSQL"
   - Railway automatically connects it
6. **Configure Service**:
   - Click on your service
   - Settings → Environment Variables:
     ```
     ENVIRONMENT=production
     SECRET_KEY=random-secret-key-32-chars
     ALLOWED_HOSTS=${{RAILWAY_PUBLIC_DOMAIN}}
     ```
7. **Deploy!**
   - Railway auto-deploys
   - Get your URL from "Settings" → "Domains"
   - Visit: `https://yourapp.railway.app/companydekho`

---

## 🛩️ Deploy on Fly.io

### Step 1: Install Fly CLI
```bash
# Linux/Mac
curl -L https://fly.io/install.sh | sh

# Windows (PowerShell)
iwr https://fly.io/install.ps1 -useb | iex
```

### Step 2: Login and Deploy
```bash
# Login
fly auth login

# Launch (from project directory)
cd /home/user/stock
fly launch

# Follow the prompts:
# - App name: companydekho
# - Region: Singapore (sin)
# - PostgreSQL: Yes
# - Redis: No (optional)

# Deploy
fly deploy

# Your app is live at: https://companydekho.fly.dev
```

---

## 📋 Environment Variables You Need

**REQUIRED:**
```
ENVIRONMENT=production
SECRET_KEY=your-super-secret-key-at-least-32-characters-long-random
DATABASE_URL=postgresql://user:pass@host:5432/dbname
ALLOWED_HOSTS=yourdomain.com,yourapp.onrender.com
```

**OPTIONAL (for AI features):**
```
AZURE_OPENAI_API_KEY=your-azure-openai-key
ENDPOINT_URL=https://your-resource.openai.azure.com/
DEPLOYMENT_NAME=gpt-4.1
API_VERSION=2025-01-01-preview
```

**For Production:**
```
LOG_LEVEL=INFO
WORKERS=1
PORT=8000
```

---

## ✅ Quick Deployment Checklist

- [x] Code pushed to GitHub ✓
- [x] All deployment configs created ✓
- [ ] Choose platform (Render/Railway/Fly)
- [ ] Create account on platform
- [ ] Connect GitHub repository
- [ ] Add PostgreSQL database
- [ ] Set environment variables
- [ ] Deploy!
- [ ] Test `/api/v1/health` endpoint
- [ ] Visit `/companydekho` page
- [ ] Share your live URL!

---

## 🎯 Recommended: Render.com

**Why Render?**
- ✅ Easiest to use
- ✅ Free PostgreSQL included
- ✅ Auto-deploys from GitHub
- ✅ Free SSL certificate
- ✅ Good free tier (750 hours/month)
- ✅ Great documentation

**Your Steps:**
1. Go to https://render.com
2. Sign up with GitHub
3. Deploy from `anilmcmt/stock` repo
4. Add PostgreSQL database
5. Done! 🎉

---

## 📞 Need Help?

### If deployment fails:
1. Check build logs in your platform dashboard
2. Verify all environment variables are set
3. Check that `requirements.txt` is valid
4. Ensure Python version is 3.11

### Common Issues:

**"Module not found" error:**
```bash
# Make sure requirements.txt has all dependencies
pip freeze > requirements.txt
git add requirements.txt
git commit -m "Update requirements"
git push
```

**"Database connection failed":**
- Verify DATABASE_URL is set correctly
- Check database is in same region as app
- Wait a few minutes for database to initialize

**"Port binding error":**
- Make sure start command uses `$PORT` variable
- Render/Railway automatically set PORT variable

---

## 🌐 After Deployment

### Get a Custom Domain (Free Options):

1. **Freenom** (Free .tk, .ml, .ga domains)
   - Go to https://www.freenom.com
   - Search for domain
   - Register for free
   - Point to your Render/Railway URL

2. **Use Platform Subdomain**
   - Render: `companydekho.onrender.com`
   - Railway: `companydekho.railway.app`
   - Fly: `companydekho.fly.dev`

### Test Your Deployment:
```bash
# Health check
curl https://yourapp.onrender.com/api/v1/health

# CompanyDekho page
https://yourapp.onrender.com/companydekho

# API docs
https://yourapp.onrender.com/docs
```

---

## 🎉 Success!

Once deployed, share your live URL:
- CompanyDekho: `https://yourapp.onrender.com/companydekho`
- API: `https://yourapp.onrender.com/api/v1`
- Health: `https://yourapp.onrender.com/api/v1/health`

**Remember:**
- Your app has all the disclaimers in place ✓
- It's educational only ✓
- NOT SEBI registered ✓
- No trading functionality ✓

---

## 💡 Pro Tips

1. **Auto-deploy**: Push to GitHub = automatic deployment
2. **Monitor**: Check logs in platform dashboard
3. **Scale**: Upgrade to paid plan when needed
4. **Backup**: Your database is automatically backed up
5. **SSL**: Free SSL certificate included

---

**Ready to deploy? Start with Render.com - it's the easiest! 🚀**
