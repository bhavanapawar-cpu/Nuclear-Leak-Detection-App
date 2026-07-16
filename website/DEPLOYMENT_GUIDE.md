# Deploy Nuclear Leak Detection Website to Render Cloud

## Step 1: Prepare Your Project Locally ✅

Your `website/` folder should have:
```
website/
├── app.py
├── requirements.txt       (created)
├── Procfile              (created)
├── runtime.txt           (created)
├── templates/
│   ├── index.html
│   ├── login.html
│   └── dashboard.html
└── static/
    ├── css/style.css
    └── js/script.js
```

## Step 2: Push to GitHub 📤

### 2A. Create a GitHub Account (if you don't have one)
- Go to https://github.com
- Sign up with your email

### 2B. Create a New Repository
1. Click **+** → **New repository**
2. Name it: `nuclear-leak-detection` (or any name)
3. Choose **Public** (so Render can access it)
4. Click **Create repository**

### 2C. Push Your Project
Open PowerShell in your project folder and run:

```powershell
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"

# Initialize git
git init

# Add all files
git add .

# Commit
git commit -m "Initial Nuclear Leak Detection Website"

# Add remote (replace YOUR_USERNAME and repo-name)
git remote add origin https://github.com/YOUR_USERNAME/nuclear-leak-detection.git

# Push to GitHub
git branch -M main
git push -u origin main
```

**Note:** Git will ask for your GitHub token. Use a Personal Access Token (PAT):
1. Go to GitHub → Settings → Developer settings → Personal access tokens
2. Click **Generate new token (classic)**
3. Select **repo** scope
4. Copy and paste in terminal when prompted

---

## Step 3: Deploy to Render 🚀

### 3A. Create Render Account
1. Go to https://render.com
2. Click **Sign up** (use GitHub to make it easier)
3. Authorize Render to access your GitHub

### 3B. Create New Web Service
1. Click **New +** → **Web Service**
2. Connect your GitHub repository:
   - Click **Connect** next to your `nuclear-leak-detection` repo
   - Authorize if needed

### 3C. Configure Deployment
Fill in the form:
- **Name**: `nuclear-leak-detection` (or any name)
- **Region**: `Oregon (US West)` (or closest to you)
- **Branch**: `main`
- **Runtime**: `Python 3`
- **Build Command**: `pip install -r website/requirements.txt`
- **Start Command**: `cd website && gunicorn app:app`
- **Plan**: `Free`

Click **Create Web Service** ✅

### 3D. Wait for Deployment
Render will:
1. Build your app (~2-3 minutes)
2. Start your web service
3. Give you a public URL like: `https://nuclear-leak-detection.onrender.com`

---

## Step 4: Test Your Live Website 🌐

Once deployed, open these links:

| Page | URL |
|------|-----|
| **Homepage** | https://nuclear-leak-detection.onrender.com |
| **Login** | https://nuclear-leak-detection.onrender.com/login |
| **Dashboard** | https://nuclear-leak-detection.onrender.com/dashboard |

**Login with:**
- Email: `admin@nuclear.com`
- Password: `secure123`

Or use any email!

---

## Step 5: Update Your Website After Changes 🔄

### To deploy updates:
1. Make changes to your code locally
2. Run in PowerShell:
```powershell
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"

git add .
git commit -m "Fixed prediction graph"
git push origin main
```

3. Render will **automatically redeploy** in 2-3 minutes!
   - Watch the deployment status on Render dashboard
   - Once "deployed" appears, refresh your live URL

---

## Final Shareable Link 🎉

**Share this link with anyone:**
```
https://nuclear-leak-detection.onrender.com
```

**They can:**
- ✅ View the homepage
- ✅ Login with any email
- ✅ Use the leak prediction tool
- ✅ See interactive graphs
- ✅ Logout

---

## Troubleshooting 🔧

### "Build command failed"
- Ensure `website/requirements.txt` exists
- Check file paths in `Procfile`

### "Application failed to start"
- Check `Procfile` spelling (no capital P, lowercase app:app)
- Ensure `app.py` is in `website/` folder

### "502 Bad Gateway"
- Wait 5 minutes for full deployment
- Check app logs on Render dashboard

### See detailed logs:
- Go to Render dashboard
- Click your service
- Scroll to **Logs** section

---

## Free Tier Limits ⚠️

Render free tier includes:
- ✅ 750 free dyno hours/month (always-on)
- ✅ Auto-sleep after 15 mins inactivity (free tier)
- ✅ 100GB outbound bandwidth/month
- ✅ Auto-redeploy on git push

---

## Example Live URLs by Render

Your app will be at:
```
https://nuclear-leak-detection.onrender.com
https://your-app-name.onrender.com
https://my-nuclear-app.onrender.com
```

(Exact URL shown after deployment completes)

---

## Next: Add More Features 💡

Once live, you can:
1. Add database (PostgreSQL on Render)
2. Add real ML model predictions
3. Add email notifications
4. Add user registration (SQLAlchemy)
5. Add automatic alerts

---

**Ready to deploy? Start with Step 2! 🚀**
