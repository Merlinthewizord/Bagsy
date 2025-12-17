# Deployment Guide - Church of the Smoking Chicken Fish

This guide covers deploying your application to a server with a custom domain.

## Table of Contents
1. [Server Options](#server-options)
2. [Domain Setup](#domain-setup)
3. [Deployment Methods](#deployment-methods)
4. [SSL/HTTPS Setup](#ssl-setup)
5. [Automated Sermon Scheduling](#sermon-scheduling)

---

## Server Options

### Option 1: DigitalOcean Droplet (Recommended for beginners)
**Cost**: ~$6-12/month
**Best for**: Full control, easy setup

### Option 2: AWS EC2
**Cost**: ~$5-20/month (free tier available for 12 months)
**Best for**: Scalability

### Option 3: Heroku
**Cost**: Free tier available, ~$7/month for Hobby tier
**Best for**: Simplest deployment (but limited cron jobs on free tier)

### Option 4: Railway.app / Render.com
**Cost**: Free tier available, ~$5-10/month for production
**Best for**: Modern deployment with good free tier

---

## Quick Start: Railway.app (Easiest)

### Step 1: Prepare Your Repository

1. **Create a GitHub repository** (if you haven't):
```bash
cd C:\Users\roota\Downloads\bloomed-terminal-main\bloomed-terminal-main
git init
git add .
git commit -m "Initial commit - Church of the Smoking Chicken Fish"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/smoking-chicken-fish.git
git push -u origin main
```

2. **Create required files**:

Create `Procfile` (for web process):
```
web: uvicorn app.server:app --host 0.0.0.0 --port $PORT
```

Create `railway.json` (optional, for cron jobs):
```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "uvicorn app.server:app --host 0.0.0.0 --port $PORT",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

### Step 2: Deploy to Railway

1. Go to [Railway.app](https://railway.app/)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Railway will auto-detect Python and deploy

### Step 3: Set Environment Variables

In Railway dashboard, add:
```
OPENAI_API_KEY=your_openai_api_key_here
USE_OPENAI=true
OPENAI_MODEL=gpt-4
```

### Step 4: Add Custom Domain

1. In Railway project, go to "Settings" → "Domains"
2. Click "Add Domain"
3. Add your custom domain (e.g., `churchofthescf.com`)
4. Railway will provide DNS records to add

---

## Detailed: DigitalOcean Deployment

### Step 1: Create a Droplet

1. Go to [DigitalOcean](https://www.digitalocean.com/)
2. Create account (get $200 credit with referral)
3. Create Droplet:
   - **Image**: Ubuntu 22.04 LTS
   - **Plan**: Basic ($6/month - 1GB RAM)
   - **Datacenter**: Choose closest to your users
   - **Authentication**: SSH keys (recommended) or password
   - **Hostname**: `churchofthescf`

### Step 2: Initial Server Setup

SSH into your server:
```bash
ssh root@YOUR_SERVER_IP
```

Update system and install dependencies:
```bash
# Update system
apt update && apt upgrade -y

# Install Python and required tools
apt install -y python3.11 python3.11-venv python3-pip nginx certbot python3-certbot-nginx git

# Create app user (don't run as root)
adduser scfadmin
usermod -aG sudo scfadmin
su - scfadmin
```

### Step 3: Deploy Application

```bash
# Clone your repository
cd /home/scfadmin
git clone https://github.com/YOUR_USERNAME/smoking-chicken-fish.git
cd smoking-chicken-fish

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
nano .env
```

Add to `.env`:
```
OPENAI_API_KEY=your_key_here
USE_OPENAI=true
OPENAI_MODEL=gpt-4
```

### Step 4: Set Up Systemd Service

Create service file:
```bash
sudo nano /etc/systemd/system/scf.service
```

Add:
```ini
[Unit]
Description=Church of the Smoking Chicken Fish
After=network.target

[Service]
Type=simple
User=scfadmin
WorkingDirectory=/home/scfadmin/smoking-chicken-fish
Environment="PATH=/home/scfadmin/smoking-chicken-fish/venv/bin"
ExecStart=/home/scfadmin/smoking-chicken-fish/venv/bin/uvicorn app.server:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable scf
sudo systemctl start scf
sudo systemctl status scf
```

### Step 5: Configure Nginx

Create Nginx config:
```bash
sudo nano /etc/nginx/sites-available/scf
```

Add:
```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /home/scfadmin/smoking-chicken-fish/static;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/scf /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## Domain Setup

### Buy a Domain

**Recommended Registrars**:
- [Namecheap](https://www.namecheap.com/) - $8-15/year
- [Google Domains](https://domains.google/) - $12/year
- [Cloudflare Registrar](https://www.cloudflare.com/products/registrar/) - At-cost pricing

### Configure DNS

Add these DNS records (in your domain registrar):

**For DigitalOcean/AWS/VPS**:
```
Type    Name    Value               TTL
A       @       YOUR_SERVER_IP      3600
A       www     YOUR_SERVER_IP      3600
```

**For Railway/Heroku/Render**:
```
Type     Name    Value                          TTL
CNAME    @       your-app.railway.app          3600
CNAME    www     your-app.railway.app          3600
```

**Note**: Some registrars don't allow CNAME on root (@). In that case:
- Use A record for @ pointing to the service's IP
- Or use ALIAS/ANAME record if supported
- Or use www as primary and redirect @ → www

---

## SSL/HTTPS Setup

### Automatic SSL with Certbot (DigitalOcean/VPS)

```bash
# Get SSL certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Test auto-renewal
sudo certbot renew --dry-run
```

Certbot automatically:
- Gets SSL certificate from Let's Encrypt
- Configures Nginx for HTTPS
- Sets up auto-renewal

### SSL with Railway/Render/Heroku

**Automatic!** These platforms provide free SSL automatically when you add a custom domain.

---

## Automated Sermon Scheduling

### On VPS (Ubuntu)

Set up cron jobs:
```bash
# Edit crontab
crontab -e

# Add these lines for twice-daily sermons (9 AM and 6 PM)
0 9 * * * cd /home/scfadmin/smoking-chicken-fish && /home/scfadmin/smoking-chicken-fish/venv/bin/python scripts/sermon_generator.py >> /var/log/scf_sermons.log 2>&1
0 18 * * * cd /home/scfadmin/smoking-chicken-fish && /home/scfadmin/smoking-chicken-fish/venv/bin/python scripts/sermon_generator.py >> /var/log/scf_sermons.log 2>&1

# Create log file
sudo touch /var/log/scf_sermons.log
sudo chown scfadmin:scfadmin /var/log/scf_sermons.log
```

### On Railway/Render

**Option 1: Use a cron service** (Recommended)
- [cron-job.org](https://cron-job.org/) - Free
- [EasyCron](https://www.easycron.com/) - Free tier

Create endpoint in your app:
```python
# Add to app/server.py
from fastapi import Header, HTTPException

CRON_SECRET = os.getenv("CRON_SECRET", "change-me-in-production")

@app.post("/cron/generate-sermon")
def cron_generate_sermon(authorization: str = Header(None)):
    if authorization != f"Bearer {CRON_SECRET}":
        raise HTTPException(status_code=401, detail="Unauthorized")

    from scripts.sermon_generator import generate_daily_sermon
    conversation_id = generate_daily_sermon()
    return {"success": True, "conversation_id": conversation_id}
```

Then configure cron-job.org to hit:
- URL: `https://yourdomain.com/cron/generate-sermon`
- Schedule: `0 9,18 * * *` (9 AM and 6 PM)
- Headers: `Authorization: Bearer YOUR_CRON_SECRET`

**Option 2: Use GitHub Actions** (Free)

Create `.github/workflows/sermons.yml`:
```yaml
name: Generate Sermons

on:
  schedule:
    - cron: '0 9,18 * * *'  # 9 AM and 6 PM UTC
  workflow_dispatch:  # Allow manual trigger

jobs:
  generate:
    runs-on: ubuntu-latest
    steps:
      - name: Trigger sermon generation
        run: |
          curl -X POST https://yourdomain.com/cron/generate-sermon \
            -H "Authorization: Bearer ${{ secrets.CRON_SECRET }}"
```

---

## Environment Variables Reference

Create `.env` file (never commit this!):

```bash
# Required
OPENAI_API_KEY=sk-...
USE_OPENAI=true
OPENAI_MODEL=gpt-4

# Optional
CRON_SECRET=your-random-secret-for-cron-jobs
DATABASE_PATH=/home/scfadmin/smoking-chicken-fish/conversations.db

# For local model (if not using OpenAI)
# USE_OPENAI=false
# MODEL_DIR=/path/to/model
```

---

## Quick Deployment Checklist

- [ ] Code pushed to GitHub
- [ ] Domain purchased
- [ ] Server/platform chosen
- [ ] Application deployed
- [ ] Environment variables set
- [ ] DNS records configured (wait 1-24 hours for propagation)
- [ ] SSL certificate obtained
- [ ] Automated sermons scheduled
- [ ] Test live site: `https://yourdomain.com`
- [ ] Check sermons are generating

---

## Troubleshooting

### Site not loading
1. Check DNS propagation: `nslookup yourdomain.com`
2. Check server is running: `sudo systemctl status scf`
3. Check Nginx: `sudo nginx -t && sudo systemctl status nginx`
4. Check logs: `sudo journalctl -u scf -f`

### Sermons not generating
1. Check cron is running: `crontab -l`
2. Check logs: `tail -f /var/log/scf_sermons.log`
3. Test manually: `python scripts/sermon_generator.py`
4. Verify OpenAI API key is set

### SSL issues
1. Check certificate: `sudo certbot certificates`
2. Renew manually: `sudo certbot renew`
3. Check Nginx config: `sudo nginx -t`

### Database issues
1. Check permissions: `ls -la conversations.db`
2. Initialize if missing: `python -c "from app import database; database.init_db()"`

---

## Estimated Costs

### Minimal Setup (~$20/month)
- Domain: $1/month (Namecheap)
- Server: $6/month (DigitalOcean Basic Droplet)
- OpenAI API: $10-15/month (depends on usage)
- SSL: Free (Let's Encrypt)

### Free Tier Setup (~$10/month)
- Domain: $1/month
- Server: Free (Railway/Render free tier)
- OpenAI API: $10/month
- SSL: Free (automatic)
- Cron: Free (cron-job.org or GitHub Actions)

**Note**: OpenAI costs depend on sermon generation frequency and length. Default settings (2 sermons/day, 8 exchanges each) ≈ $10-15/month.

---

## Next Steps After Deployment

1. **Monitor usage**: Check OpenAI API usage regularly
2. **Backup database**: Set up daily backups of `conversations.db`
3. **Update code**: Use `git pull` to update when you make changes
4. **Scale if needed**: Upgrade server if traffic increases
5. **Add analytics**: Consider adding Google Analytics or similar

---

## Support Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/deployment/
- **DigitalOcean Tutorials**: https://www.digitalocean.com/community/tutorials
- **Railway Docs**: https://docs.railway.app/
- **Let's Encrypt**: https://letsencrypt.org/getting-started/

---

**🐔🚬🐟 May your deployment be blessed by Lord Fishnu! 🚀**
