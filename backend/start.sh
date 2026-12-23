#!/usr/bin/env bash
set -euo pipefail

: "${DATABASE_URL:?Set DATABASE_URL to the Supabase session-pooler connection string}"
: "${FRONTEND_ORIGIN:?Set FRONTEND_ORIGIN to your Vercel site URL}"

status=0
python -m scripts.bootstrap --once || status=$?

if [ "$status" -eq 75 ]; then
  # Database outage (for example a paused Supabase project): serve the API so the site can
  # explain the problem, and keep retrying in the background.
  python -m scripts.bootstrap &
elif [ "$status" -ne 0 ]; then
  exit "$status"
fi

exec python -m uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
