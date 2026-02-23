# MoodLens 🧠

> Turn your mood into a moment of growth — not just a quote.

A full-stack micro-product: FastAPI backend + static frontend, deployed on AWS EC2 with Docker Compose + GitHub Actions CI/CD.

---

## Project Structure

```
moodlens/
├── backend/                  # FastAPI Python app
│   ├── main.py               # API routes & logic
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/                 # Pure HTML/CSS/JS (no build step)
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   ├── nginx.conf            # Nginx config inside frontend container
│   └── Dockerfile
│
├── nginx/
│   └── moodlens.conf         # Reverse proxy config (routes /api → backend)
│
├── .github/
│   └── workflows/
│       └── deploy.yml        # CI/CD pipeline
│
├── docker-compose.yml
└── .gitignore
```

---

## Local Development

### 1. Clone and configure

```bash
git clone https://github.com/yourname/moodlens.git
cd moodlens
cp backend/.env.example backend/.env
```

### 2. Run everything with Docker Compose

```bash
docker compose up --build
```

| Service   | URL                          |
|-----------|------------------------------|
| Frontend  | http://localhost:3000        |
| Backend   | http://localhost:8000        |
| API Docs  | http://localhost:8000/docs   |
| Full app  | http://localhost (via Nginx) |

### 3. Run backend only (for development)

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

---

## AWS EC2 Deployment (Step by Step)

### Step 1 — Launch an EC2 Instance

1. Go to AWS Console → EC2 → Launch Instance
2. Choose: **Ubuntu 24.04 LTS** (free tier eligible: t2.micro)
3. Create or select a key pair (`.pem` file) — save this securely
4. Security Group — open these ports:
   - Port **22** (SSH) — your IP only
   - Port **80** (HTTP) — 0.0.0.0/0
   - Port **443** (HTTPS) — 0.0.0.0/0
5. Launch instance and note the **Public IP**

### Step 2 — SSH into EC2 and install dependencies

```bash
ssh -i your-key.pem ubuntu@YOUR_EC2_IP

# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker ubuntu
newgrp docker  # apply group change immediately

# Install Docker Compose plugin
sudo apt install -y docker-compose-plugin

# Install Git & Nginx (for SSL later)
sudo apt install -y git nginx certbot python3-certbot-nginx

# Verify
docker --version
docker compose version
```

### Step 3 — Clone your repo on EC2

```bash
cd ~
git clone https://github.com/yourname/moodlens.git
cd moodlens
cp backend/.env.example backend/.env
nano backend/.env  # Set ALLOWED_ORIGINS to your domain
```

### Step 4 — Run the app

```bash
docker compose up -d --build
```

Visit `http://YOUR_EC2_IP` — your app is live! 🎉

### Step 5 — Point a domain + set up HTTPS (optional but recommended)

```bash
# Point your domain's A record to YOUR_EC2_IP first, then:
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

Then uncomment the HTTPS block in `nginx/moodlens.conf` and restart:

```bash
docker compose restart nginx
```

---

## GitHub Actions CI/CD Setup

Every push to `main` → runs tests → builds Docker images → SSHes into EC2 → pulls and restarts containers.

### Add these secrets in GitHub → Settings → Secrets → Actions:

| Secret Name     | Value                                      |
|-----------------|-------------------------------------------|
| `EC2_HOST`      | Your EC2 public IP or domain              |
| `EC2_USER`      | `ubuntu`                                  |
| `EC2_SSH_KEY`   | Contents of your `.pem` private key file  |

`GITHUB_TOKEN` is provided automatically by GitHub Actions — no setup needed.

### Pipeline stages:

```
push to main
    │
    ▼
[test]          Run pytest on backend
    │
    ▼
[build]         Build + push Docker images to GitHub Container Registry (ghcr.io)
    │
    ▼
[deploy]        SSH into EC2 → git pull → docker compose pull → docker compose up -d
```

---

## API Reference

| Method | Endpoint         | Description                        |
|--------|------------------|------------------------------------|
| GET    | `/`              | Health check                       |
| GET    | `/health`        | Health check (for Docker)          |
| GET    | `/moods`         | List all built-in moods            |
| GET    | `/quote/{mood}`  | Get quote + growth insight for mood|

Example:
```bash
curl http://localhost:8000/quote/anxious
```

```json
{
  "mood": "anxious",
  "emoji": "😰",
  "quote": "Courage is not the absence of fear...",
  "author": "Nelson Mandela",
  "micro_action": "Take 4 slow breaths: inhale 4s, hold 4s, exhale 6s.",
  "reframe": "Anxiety is your brain preparing you...",
  "journal": "What is the smallest thing I can control right now?",
  "quote_source": "zenquotes"
}
```

---

## What's Next

- [ ] Add `pytest` tests in `backend/tests/`
- [ ] Swap ZenQuotes for your own curated quote database (Postgres)
- [ ] Add mood history with localStorage or a lightweight DB
- [ ] Integrate Claude API for dynamic, personalised reframes
- [ ] Add a "share card" image generator
- [ ] Move to AWS ECS/Fargate for auto-scaling