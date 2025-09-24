# InvestorPulse — Personalized Stock Performance & Recommendation Platform (MVP)

InvestorPulse helps retail investors visualize stock performance and get simple, explainable, unbiased recommendations with a 5-level risk label.

## What’s included (MVP scaffold)
- apps/web: Next.js 14 (App Router) + TypeScript + Tailwind + Recharts
- apps/api: FastAPI backend with Yahoo Finance integration (offline-friendly stubs)
- ml/notebooks: Notebook for model pipeline and SHAP explanations (placeholder to be added)
- data/sample: Small sample datasets for dev
- .github/workflows: CI for backend tests and frontend build/lint
- docker-compose.yml: Local Postgres + Redis

## Getting started (Windows PowerShell)

1) Clone and set env vars
- Copy `.env.example` to `.env` (root) and fill values as needed.
- Copy `apps/web/.env.local.example` to `apps/web/.env.local`.
- Copy `apps/api/.env.example` to `apps/api/.env`.

2) Start infra (optional for MVP charts; needed for sessions/caching later)
```powershell
docker compose up -d
```

3) Backend: install & run
```powershell
cd apps/api
python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
- API docs: http://localhost:8000/docs

4) Frontend: install & run (will be added next)
```powershell
cd ..\web
npm install
npm run dev
```
- App: http://localhost:3000

5) Try it
- Go to Onboarding, complete preferences.
- Dashboard loads sample stocks (and calls backend). Toggle ranges 7d/1m/3m/1y.
- Click a stock to see detail.

## Project structure
```
apps/
  api/                # FastAPI backend
  web/                # Next.js 14 frontend
ml/
  notebooks/          # Risk model notebook (SHAP explanations)
data/
  sample/             # Example CSVs
.github/
  workflows/          # CI configs
```

## Notes & constraints
- Not financial advice. For education only.
- No live trading provided.
- Do not commit API keys.
- Charts use lightweight libs; server-side precomputation can be added later.

## Next steps
- Wire real Postgres + Redis usage (sessions, caching).
- Add fairness checks and SHAP plots in the notebook.
- Expand Admin/Data Ops and IPO content.

## Deployment (staging)

Frontend (Vercel):
- Import `apps/web` as a Vercel project (root = apps/web)
- Set env vars: NEXT_PUBLIC_API_URL, NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_ANON_KEY
- Build command: `npm run build` and Output: `.next`

Backend (Render or Railway):
- Create a new web service from this repo with root `apps/api` and start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Env vars: DATABASE_URL, REDIS_URL, ALLOWED_ORIGINS (comma-separated), MODEL_PATH (optional)
- Add a Postgres and Redis add-on or use your own URLs.

---

If you have a Figma link, share it and we’ll match key frames (Hero, Dashboard, Signup, Stock card, Profile) with pixel-consistent components.
