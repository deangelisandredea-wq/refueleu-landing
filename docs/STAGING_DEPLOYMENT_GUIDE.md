# Staging Deployment Guide

This guide provides the exact steps to deploy the RefuelEU SAF OS to a production-ready staging environment using **Fly.io** for the backend and **Vercel** for the frontend.

## 1. Backend Deployment (Fly.io)

### Prerequisites
- Install Fly CLI: `curl -L https://fly.io/install.sh | sh`
- Log in: `fly auth login`

### Step-by-Step
1. **Initialize App**: 
   ```bash
   cd refueleu_saf_os/backend
   fly launch --no-deploy
   ```
   *(Accept defaults, but ensure a persistent volume is created in the next step)*

2. **Create Volume**:
   ```bash
   fly volumes create refueleu_data --size 1 --region ams
   ```

3. **Set Secrets**:
   ```bash
   fly secrets set API_KEY=your_secure_random_token_here
   fly secrets set SECRET_KEY=another_random_string
   fly secrets set MOCK_AI=1
   ```

4. **Deploy**:
   ```bash
   fly deploy
   ```

5. **Verify**:
   `curl https://refueleu-saf-backend.fly.dev/health`

---

## 2. Frontend Deployment (Vercel)

### Prerequisites
- Install Vercel CLI: `npm i -g vercel`
- Log in: `vercel login`

### Step-by-Step
1. **Initialize & Link**:
   ```bash
   cd refueleu_saf_os/frontend
   vercel link
   ```

2. **Configure Environment Variables**:
   In the Vercel Dashboard (or via CLI), set:
   - `NEXT_PUBLIC_API_BASE_URL`: `https://refueleu-saf-backend.fly.dev`
   - `API_KEY`: `your_secure_random_token_here` (If you want to pass it from frontend headers)

3. **Deploy**:
   ```bash
   vercel --prod
   ```

---

## 3. Security Check
- **Backend**: All routes except `/health` now require the `X-API-Key` header matching your `API_KEY` secret.
- **Vercel**: Recommended to enable "Deployment Protection" (Vercel Authentication) to keep the staging site private.

## 4. Troubleshooting
- **Database Persistence**: Ensure SQLite is stored in `/app/data/refueleu.db`.
- **CORS**: If you get CORS errors, update `CORS_ORIGINS` in Fly.io to include your Vercel URL.
   ```bash
   fly env set CORS_ORIGINS=https://refueleu-saf.vercel.app
   ```
