# PCOS CARE+ AI

**100% Free, Privacy-First, Multilingual (Marathi, Hindi, English) PCOS Health Companion.**

## Quick Start (Local Development)

1. Navigate to `backend/`:
   ```powershell
   cd backend
   python -m uvicorn app.main:app --reload --port 8000
   ```
2. Open your browser at `http://localhost:8000`.

### Demo Accounts (Seeded Automatically)
- **User Account (Marathi-first):** `asha@pcoscare.in` / `AshaCare@2026`
- **Admin Account:** `admin@pcoscare.in` / `AdminCare@2026`

## Production Database (PostgreSQL)
Set `DATABASE_URL` in `backend/.env` (e.g. `postgresql+psycopg2://user:password@localhost:5432/pcos_care`). By default, it uses local SQLite (`backend/pcos_care.db`) for zero-config setup.

