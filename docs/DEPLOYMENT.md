# Luvio — Deployment & External Services Guide

This guide covers connecting **Supabase** (PostgreSQL + Auth + Storage + Realtime), configuring **WebRTC TURN**, and deploying **Luvio** to **Vercel** (frontend) and **Render** (backend) using free-tier-compatible services.

---

## 1. Supabase Setup (PostgreSQL, RLS, Storage, Realtime)

1. Create a new free project at [supabase.com](https://supabase.com).
2. Open **SQL Editor** and run these migrations in order:
   - [`database/migrations/001_initial_schema.sql`](../database/migrations/001_initial_schema.sql) — creates all 18 tables, UUID keys, constraints, indexes, triggers, and the transactional `record_like_and_match()` function.
   - [`database/migrations/002_rls_and_storage.sql`](../database/migrations/002_rls_and_storage.sql) — enables Row Level Security (RLS) on every table, creates `profile-photos` and `chat-media` storage buckets/policies, and enables Supabase Realtime for `messages`, `notifications`, and `call_sessions`.
   - *(Development only)* [`database/seed.sql`](../database/seed.sql) — seeds the interests catalog.
3. Gather credentials from **Project Settings → API & Database**:
   - **Backend (`backend/.env`):** `DATABASE_URL` (PostgreSQL pooler URI), `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_JWT_SECRET`, and `SUPABASE_SERVICE_ROLE_KEY` (keep strictly server-side!).
   - **Frontend (`frontend/.env`):** ONLY `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY`. **Never expose `SUPABASE_SERVICE_ROLE_KEY` in frontend builds.**

### Optional Google OAuth
- Enable Google under **Supabase → Authentication → Providers → Google**.
- Set `ENABLE_GOOGLE_OAUTH=true` on the backend and `VITE_ENABLE_GOOGLE_OAUTH=true` on the frontend.

---

## 2. WebRTC Audio & Video Calling (TURN Configuration)

Luvio ships with STUN servers (`stun:stun.l.google.com:19302`) for basic peer discovery. For reliable calling between **separate devices and networks behind NAT/firewalls**, configure a TURN server (for example, Metered.ca OpenRelay, Twilio Network Traversal, or self-hosted `coturn`):

```env
# Backend & Frontend
TURN_URL=turns:your-turn-host:443
TURN_USERNAME=your-turn-username
TURN_CREDENTIAL=your-turn-credential

VITE_TURN_URL=turns:your-turn-host:443
VITE_TURN_USERNAME=your-turn-username
VITE_TURN_CREDENTIAL=your-turn-credential
```

> **Verification Note:** Cross-network calling should not be considered production-ready until verified between two separate physical devices on different networks (e.g., Wi-Fi vs cellular).

---

## 3. Deploying Backend to Render

1. Push this repository to GitHub (confirm `.env`, `instance/`, `uploads/`, and `luvio.db` are ignored by `.gitignore`).
2. In Render, create a **New Web Service**:
   - **Root Directory:** `backend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn run:app --bind 0.0.0.0:$PORT --workers 2 --threads 4`
3. Add environment variables from `backend/.env.example`:
   - `FLASK_ENV=production`
   - `FLASK_DEBUG=false`
   - `SECRET_KEY` (long random string)
   - `JWT_SECRET_KEY` (long random string)
   - `DATABASE_URL` (Supabase PostgreSQL connection string)
   - `CORS_ORIGINS=https://your-luvio-app.vercel.app`
   - `SUPABASE_URL`, `SUPABASE_JWT_SECRET`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`
   - `PAYMENT_MODE=test` (until Stripe or another provider is configured)

---

## 4. Deploying Frontend to Vercel

1. In Vercel, import the repository:
   - **Root Directory:** `frontend`
   - **Framework Preset:** Vite
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
2. Add environment variables:
   - `VITE_API_BASE_URL=https://your-render-backend.onrender.com/api`
   - `VITE_SUPABASE_URL`
   - `VITE_SUPABASE_ANON_KEY`
   - `VITE_PAYMENT_MODE=test`
   - `VITE_STUN_URLS` and optional `VITE_TURN_*`
3. [`frontend/vercel.json`](../frontend/vercel.json) handles SPA client-side routing rewrites automatically.

---

## 5. Payments (Test Mode)

Paid membership checkout (`Luvio Plus` / `Luvio Premium`) is intentionally locked in **test mode** (`501 Not Implemented` on `/api/subscriptions/checkout` for paid tiers) and never simulates real charges until you integrate live Stripe keys (`PAYMENT_MODE=live`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`). Admins can assign test preview plans from `/admin/users`.
