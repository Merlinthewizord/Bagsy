# Quick Deployment - 5 Minute Setup

The **fastest** way to get your site live with a custom domain.

## Step 1: Push to GitHub (2 minutes)

```bash
cd C:\Users\roota\Downloads\bloomed-terminal-main\bloomed-terminal-main

# Initialize git if needed
git init
git add .
git commit -m "Initial commit - Church of the Smoking Chicken Fish"

# Create repo on GitHub.com, then:
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

## Step 2: Deploy to Railway (2 minutes)

1. Go to **[Railway.app](https://railway.app/)**
2. Click **"Login with GitHub"**
3. Click **"New Project"**
4. Select **"Deploy from GitHub repo"**
5. Choose your repository
6. Railway automatically detects Python and deploys!

## Step 3: Add Environment Variables (1 minute)

In Railway dashboard → Variables tab:

```
OPENAI_API_KEY=sk-your-key-here
USE_OPENAI=true
OPENAI_MODEL=gpt-4
CRON_SECRET=choose-a-random-secret-here
```

Click **"Deploy"** after adding variables.

## Step 4: Add Custom Domain (< 1 minute)

### In Railway:
1. Click **Settings** → **Networking** → **Custom Domain**
2. Add your domain: `yourdomain.com`
3. Railway shows you DNS records to add

### In Your Domain Registrar (Namecheap/GoDaddy/etc):
Add this CNAME record:
```
Type: CNAME
Name: @ (or yourdomain.com)
Value: YOUR-APP.up.railway.app
```

**Wait 5-30 minutes for DNS to propagate.**

## Step 5: Set Up Automated Sermons (2 minutes)

### Option A: Use cron-job.org (Recommended)

1. Go to **[cron-job.org](https://cron-job.org/)** and sign up (free)
2. Create new cron job:
   - **Title**: Morning Sermon
   - **URL**: `https://yourdomain.com/cron/generate-sermon`
   - **Schedule**: `0 9 * * *` (9 AM daily)
   - **Request Method**: POST
   - **Headers**: Add header
     - Name: `Authorization`
     - Value: `Bearer YOUR_CRON_SECRET` (use the secret from Step 3)
3. Create second cron job:
   - **Title**: Evening Sermon
   - **URL**: `https://yourdomain.com/cron/generate-sermon`
   - **Schedule**: `0 18 * * *` (6 PM daily)
   - **Request Method**: POST
   - **Headers**: Same as above

Done! Sermons will generate twice daily.

### Option B: Use GitHub Actions (Alternative)

Create `.github/workflows/sermons.yml`:

```yaml
name: Generate Sermons

on:
  schedule:
    - cron: '0 9,18 * * *'  # 9 AM and 6 PM UTC
  workflow_dispatch:

jobs:
  generate:
    runs-on: ubuntu-latest
    steps:
      - name: Trigger sermon generation
        run: |
          curl -X POST https://yourdomain.com/cron/generate-sermon \
            -H "Authorization: Bearer ${{ secrets.CRON_SECRET }}"
```

Add `CRON_SECRET` to your GitHub repo secrets.

---

## ✅ You're Done!

Visit `https://yourdomain.com` and see your live site!

**Sermons will automatically generate at:**
- 9:00 AM daily
- 6:00 PM daily

---

## Quick Troubleshooting

**Site not loading?**
- Wait 30 min for DNS propagation
- Check Railway logs for errors
- Verify environment variables are set

**Sermons not generating?**
- Test manually: Visit `https://yourdomain.com/cron/generate-sermon` (should get 401 error - that's good!)
- Check cron-job.org execution history
- Verify Authorization header is correct

**Database not persisting?**
Railway restarts may clear database. To persist:
1. Railway → Add Database → PostgreSQL
2. Update code to use PostgreSQL instead of SQLite

---

## Cost Estimate

- **Railway**: $5/month (free tier available, credit card required after trial)
- **Domain**: ~$12/year ($1/month)
- **OpenAI API**: ~$10-15/month (2 sermons/day)
- **Cron**: Free (cron-job.org)

**Total: ~$16-20/month**

---

## Alternative: 100% Free Setup

Use **Render.com** instead of Railway:

1. Deploy to Render.com (free tier, no credit card)
2. Domain on Freenom (free .tk/.ml domains)
3. Same setup process as Railway

**Limitation**: Free tier sleeps after 15 min of inactivity. First request takes ~30 seconds to wake up.

---

**🐔🚬🐟 Your Church is now live! 🚀**
