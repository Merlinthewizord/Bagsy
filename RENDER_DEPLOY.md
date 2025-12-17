# Deploy to Render.com - Complete Guide

**Quick 5-minute deployment for the Church of the Smoking Chicken Fish**

## Why Render?

- Free tier available (no credit card needed initially)
- Auto-deploy from GitHub
- Easy environment variables
- Built-in SSL/HTTPS
- Simple custom domain setup

## Step 1: Fix Requirements (IMPORTANT!)

**Before deploying**, make sure `requirements.txt` includes `openai`:

```txt
fastapi==0.115.5
uvicorn[standard]==0.32.1
pydantic==2.9.2
python-dotenv==1.0.1
openai>=1.0.0
torch>=2.2.0
transformers>=4.45.0
accelerate>=0.33.0
safetensors>=0.4.5
pytest==8.3.3
```

**This is already fixed in your current version!**

## Step 2: Push to GitHub

```bash
cd C:\Users\roota\Downloads\bloomed-terminal-main\bloomed-terminal-main

# Add the openai fix
git add requirements.txt

# Commit
git commit -m "Add openai to requirements for Render deployment"

# Push to GitHub
git push origin main
```

## Step 3: Create Render Account

1. Go to **https://render.com**
2. Click **"Get Started"** or **"Sign Up"**
3. Choose **"Sign up with GitHub"** (easiest option)
4. Authorize Render to access your GitHub repos

## Step 4: Create New Web Service

1. Click **"New +"** → **"Web Service"**
2. Connect your GitHub repository
3. Select your **church-of-smoking-chicken-fish** repo (or whatever you named it)
4. Click **"Connect"**

## Step 5: Configure Web Service

Fill in the settings:

### Basic Settings
- **Name**: `church-smoking-chicken-fish` (or any name you want)
- **Region**: Choose closest to you (US East, US West, Europe, etc.)
- **Branch**: `main`
- **Runtime**: `Python 3`

### Build & Deploy Settings
- **Build Command**:
  ```
  pip install -r requirements.txt
  ```

- **Start Command**:
  ```
  uvicorn app.server:app --host 0.0.0.0 --port $PORT
  ```

### Instance Type
- **Free** (or upgrade to paid for better performance)
  - Free tier: 512 MB RAM, shared CPU
  - Sleeps after 15 min of inactivity
  - Paid tier ($7/month): Always on, faster

## Step 6: Add Environment Variables

**CRITICAL STEP** - Click **"Advanced"** → **"Add Environment Variable"**

Add these variables:

| Key | Value |
|-----|-------|
| `OPENAI_API_KEY` | `sk-your-actual-openai-key-here` |
| `USE_OPENAI` | `true` |
| `OPENAI_MODEL` | `gpt-4` |
| `CRON_SECRET` | `your-random-secret-here` (generate at https://randomkeygen.com/) |

**Important**: Don't use quotes around values in Render's environment variable interface.

## Step 7: Deploy!

1. Click **"Create Web Service"**
2. Render will automatically:
   - Pull your code from GitHub
   - Install dependencies
   - Start the server
3. Wait 5-10 minutes for first deploy

**Watch the logs** to see deployment progress.

## Step 8: Test Your Deployment

Once deploy completes, you'll get a URL like:
```
https://church-smoking-chicken-fish.onrender.com
```

Visit it in your browser - you should see the Church of the Smoking Chicken Fish!

### Test the API
```bash
# Test health endpoint
curl https://your-app.onrender.com/api/health

# Test chat
curl -X POST https://your-app.onrender.com/api/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test", "message": "Hello Lord Fishnu"}'
```

## Step 9: Add Custom Domain (Optional)

### In Render Dashboard:
1. Go to your web service
2. Click **"Settings"** tab
3. Scroll to **"Custom Domain"**
4. Click **"Add Custom Domain"**
5. Enter your domain: `yourdomain.com`
6. Render shows you DNS settings

### In Your Domain Registrar (Namecheap/GoDaddy/etc):

Add a **CNAME record**:
```
Type: CNAME
Name: @ (or your subdomain like "www")
Value: your-app.onrender.com
TTL: Automatic (or 3600)
```

**Or** add an **A record** (if CNAME doesn't work for root domain):
```
Type: A
Name: @
Value: [IP shown in Render dashboard]
TTL: Automatic
```

**Wait 15 minutes to 1 hour** for DNS propagation.

## Step 10: Set Up Automated Lore Sessions

Use **cron-job.org** (free) to trigger lore generation:

1. Go to **https://cron-job.org** and sign up
2. Create new cron job:
   - **Title**: Morning Lore Session
   - **URL**: `https://your-app.onrender.com/cron/generate-sermon`
   - **Schedule**: `0 9 * * *` (9 AM daily)
   - **Request Method**: POST
   - **Headers**:
     - Name: `Authorization`
     - Value: `Bearer YOUR_CRON_SECRET` (from Step 6)
3. Create second cron job:
   - **Title**: Evening Lore Session
   - **URL**: Same as above
   - **Schedule**: `0 18 * * *` (6 PM daily)
   - **Headers**: Same as above

**Done!** Lore sessions will generate twice daily automatically.

## Common Issues & Fixes

### Issue: "ModuleNotFoundError: No module named 'openai'"
**Fix**: Make sure `openai>=1.0.0` is in `requirements.txt`, commit, and push to GitHub. Render will auto-redeploy.

### Issue: Service keeps sleeping (Free tier)
**Cause**: Free tier sleeps after 15 min inactivity.
**Fix**:
- Upgrade to paid tier ($7/month) for always-on
- Or use a "keep-alive" service like https://uptimerobot.com to ping your site every 5 min

### Issue: Deployment failed
**Check**:
1. View logs in Render dashboard
2. Make sure all environment variables are set
3. Verify `requirements.txt` has all dependencies
4. Check that start command matches: `uvicorn app.server:app --host 0.0.0.0 --port $PORT`

### Issue: Port binding error
**Fix**: Make sure start command uses `--port $PORT` (Render auto-assigns the port)

### Issue: Database not persisting
**Cause**: Render free tier filesystem is ephemeral (resets on restart)
**Fix**:
- Use Render PostgreSQL (free tier available)
- Or accept that database resets (fine for testing)
- For production, upgrade to persistent disk ($7/month)

### Issue: Can't access at custom domain
**Check**:
1. Wait 30-60 min for DNS propagation
2. Verify CNAME record is correct
3. Try `dig yourdomain.com` to check DNS
4. Make sure SSL certificate generated (automatic, takes ~5 min)

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | ✅ Yes | - | Your OpenAI API key (sk-...) |
| `USE_OPENAI` | ✅ Yes | `true` | Use OpenAI API instead of local model |
| `OPENAI_MODEL` | No | `gpt-4` | OpenAI model to use |
| `CRON_SECRET` | ✅ Yes | - | Secret for securing cron endpoint |
| `PORT` | No | Auto | Auto-set by Render, don't override |
| `DATABASE_PATH` | No | `conversations.db` | SQLite database path |

## Cost Breakdown

### Free Setup
- **Render**: Free tier (with sleep)
- **Domain**: Use .onrender.com subdomain (free)
- **OpenAI API**: ~$10-15/month (2 lore sessions/day)
- **Cron**: Free (cron-job.org)

**Total: ~$10-15/month**

### Production Setup
- **Render**: $7/month (always on + persistent disk)
- **Domain**: ~$12/year = $1/month
- **OpenAI API**: ~$10-15/month
- **Cron**: Free

**Total: ~$18-23/month**

## Auto-Deploy from GitHub

Render automatically redeploys when you push to GitHub:

```bash
# Make changes to your code
git add .
git commit -m "Update lore topics"
git push origin main

# Render auto-detects and redeploys!
```

Watch the deploy in real-time in Render dashboard.

## Viewing Logs

**Real-time logs**:
- Render Dashboard → Your Service → **Logs** tab

**Useful for debugging**:
- See startup errors
- Monitor lore generation
- Check API requests

## Scaling Up

### If you get popular:

1. **Upgrade Instance Type**:
   - Starter: $7/month (512 MB RAM)
   - Standard: $25/month (2 GB RAM)
   - Pro: $85/month (4 GB RAM)

2. **Add PostgreSQL Database**:
   - Render PostgreSQL free tier available
   - Update code to use PostgreSQL instead of SQLite

3. **Add Redis Caching**:
   - Speed up responses
   - Reduce OpenAI API calls

4. **Load Balancing**:
   - Horizontal scaling
   - Multiple instances

## Alternative: Render Free Tier Limitations

**Pros**:
- Actually free (no credit card)
- Easy to use
- Auto SSL
- GitHub integration

**Cons**:
- Sleeps after 15 min inactivity
- First request after sleep takes ~30 seconds to wake up
- Database doesn't persist across restarts

**For serious production**, use paid tier.

## Next Steps After Deployment

1. ✅ Visit your site and test chat
2. ✅ Set up automated lore sessions with cron-job.org
3. ✅ Add custom domain (optional)
4. ✅ Share your site with the congregation!
5. ✅ Monitor logs and API usage

---

## Quick Command Reference

```bash
# Push updates to trigger redeploy
git add .
git commit -m "Your changes"
git push origin main

# Check if site is live
curl https://your-app.onrender.com/api/health

# Test lore generation (manual trigger)
curl -X POST https://your-app.onrender.com/cron/generate-sermon \
  -H "Authorization: Bearer YOUR_CRON_SECRET"

# View recent conversations
curl https://your-app.onrender.com/api/conversations?user_id=lord_fishnu_lore
```

---

**🐔🚬🐟 Your divine site is now live on Render! 🚀**

**Support**: https://render.com/docs or check their Discord for help.
