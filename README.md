# Luvio — Meet. Connect. Feel.

A complete, modular full-stack dating, friendship, and social connection web application built with **Vue 3 (Composition API + Vite + Bootstrap 5 + Pinia)**, **Python Flask (REST API + SQLAlchemy + Flask-Limiter)**, **Supabase PostgreSQL / Auth / Storage / Realtime**, and **WebRTC** audio/video calling.

> **Transparency Guarantee:** Luvio never fakes external services. When Supabase / SMTP / Google OAuth / TURN / Stripe credentials are absent, `/api/health` and the UI explicitly report **Local Dev Mode** (real SQLite database, Werkzeug scrypt password hashing, signed JWT auth, validated Pillow image uploads, and Server-Sent Events real-time transport). Paid checkout remains strictly in **test mode** until a real payment provider is configured.

---

## Features Implemented

- **Premium Responsive UI & Brand Identity:** Custom minimal SVG heart/connection logo, gradient design system (`#FF4D8D`, `#8057E5`, `#FFF7FB`, `#252033`), loading skeletons, empty states, toast notifications, desktop sidebar + mobile bottom navigation.
- **Public Landing Page:** Hero section with custom illustration preview, How It Works, Friendship & Dating showcase, Safety & Privacy, clearly labeled sample testimonials, FAQ accordion, legal pages (Guidelines, Terms, Privacy).
- **Authentication & Security:** Register with server-side 18+ DOB validation, login/logout, password reset endpoints, role escalation prevention, session persistence, account deletion, security headers, rate limiting, and protected routes.
- **5-Step Onboarding & Profiles:** Basic info, interests catalog, connection goals, bio/details, photo upload with Pillow integrity verification, primary photo selection, profile completion meter, visibility controls, verification request queue.
- **Discover People:** Swipeable card deck (mobile pointer drag) + Grid toggle, search & filter by age, city, interest, goal, sort by recommended/recently active/newest, respects both users' preferences and block lists.
- **Mutual Matching Engine:** Like/pass with tier-based daily limits, canonical ordered `(user_one_id < user_two_id)` uniqueness constraint preventing duplicate matches, interest compatibility score, match notifications, unmatch, and tier-gated "Who Liked You".
- **Real-Time Private Chat:** Match-authorized 1-to-1 messaging, emojis, image/video attachments, timestamps, replies, delete own message, typing indicators, read receipts, unread counts, conversation & message search, block & report.
- **WebRTC Audio & Video Calling:** Audio/video call overlay, accept/reject/end, mute/unmute, camera toggle, call duration, signaling relay, configurable STUN/TURN.
- **Notifications, Safety & Privacy:** In-app notification center, block/unblock, report users/messages/photos, hide profile, online/last-seen toggles, message permissions, account deletion.
- **Premium Membership UI:** Free, Luvio Plus, and Luvio Premium tiers with honest test-mode guardrails and profile boost preview.
- **Admin Moderation Console (`/admin`):** Server-side RBAC verified analytics dashboard, user search/suspend/ban/activate, reports review queue, photo moderation, verification approvals, subscription management, and platform activity audit log.

---

## Project Structure

```text
Luvio/
├── frontend/                  # Vue 3 + Vite + Bootstrap 5 + Pinia + Axios
│   ├── public/favicon.svg
│   ├── vercel.json
│   └── src/
│       ├── assets/luvio.css
│       ├── components/        # LuvioLogo, UserAvatar, ToastContainer, ReportModal, CallOverlay
│       ├── layouts/           # PublicLayout, AppLayout, AdminLayout
│       ├── router/
│       ├── services/          # api.js, supabase.js
│       ├── stores/            # auth, toast, realtime
│       ├── utils/format.js
│       └── views/             # Landing, Auth, Onboarding, Discover, Matches, Chat, Profile, Settings, Premium, Legal, admin/
├── backend/                   # Flask REST API + SQLAlchemy + Limiter
│   ├── app/
│   │   ├── config/settings.py
│   │   ├── middleware/        # auth.py, error_handlers.py
│   │   ├── models/            # 18 tables (user.py, social.py, safety.py)
│   │   ├── routes/            # health, auth, profiles, discover, chat, safety, admin
│   │   ├── services/          # matching, upload, realtime SSE, notification
│   │   └── utils/validators.py
│   ├── tests/test_api.py
│   ├── requirements.txt
│   ├── Procfile
│   ├── run.py
│   └── seed_dev.py
├── database/
│   ├── migrations/
│   │   ├── 001_initial_schema.sql
│   │   └── 002_rls_and_storage.sql
│   └── seed.sql
├── docs/DEPLOYMENT.md
├── .env.example
└── .gitignore
```

---

## Local Development Setup

### 1. Backend (Flask)

```powershell
# From repository root
python -m venv backend\.venv
backend\.venv\Scripts\pip.exe install -r backend\requirements.txt

# Optional: copy env example
copy backend\.env.example backend\.env

# Seed sample development profiles (DEV ONLY)
backend\.venv\Scripts\python.exe backend\seed_dev.py

# Start backend on http://localhost:5000
backend\.venv\Scripts\python.exe backend\run.py
```

### 2. Frontend (Vue 3 + Vite)

```powershell
npm --prefix frontend install
npm --prefix frontend run dev
```

Open **http://localhost:5173** (Vite proxies `/api` and `/uploads` to `http://127.0.0.1:5000`).

### Development Seed Accounts (Created by `backend/seed_dev.py` only)

- **Sample Member 1:** `maya@example.com` / `LuvioDemo123!` *(pre-matched with Arjun)*
- **Sample Member 2:** `arjun@example.com` / `LuvioDemo123!` *(pre-matched with Maya, liked by Elena)*
- **Other Sample Members:** `ananya@example.com`, `kabir@example.com`, `elena@example.com`, `sam@example.com` / `LuvioDemo123!`
- **Local Admin Account:** `admin@luvio.local` / `LuvioAdmin123!`

---

## Running Automated Tests & Production Build

```powershell
# Backend API test suite
$env:PYTHONPATH='backend'; backend\.venv\Scripts\python.exe -m pytest backend\tests\test_api.py -v

# Frontend production build check
npm --prefix frontend run build
```

---

## Cloud Deployment & Supabase Setup

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for:
- Running the 18-table SQL migrations, RLS policies, and Storage bucket policies in Supabase
- Configuring optional Google OAuth & SMTP email verification
- Configuring WebRTC TURN servers for cross-network calls
- Deploying the backend to **Render** and frontend to **Vercel**
