#!/usr/bin/env bash

set -euo pipefail

BACKEND_URL="${BACKEND_URL:-http://127.0.0.1:5000}"
FRONTEND_URL="${FRONTEND_URL:-http://127.0.0.1:4173}"

echo "[1/6] backend health"
curl -fsS "${BACKEND_URL}/api/health" >/dev/null

echo "[2/6] backend summary"
curl -fsS "${BACKEND_URL}/api/summary" >/dev/null

echo "[3/6] backend lr demo"
curl -fsS "${BACKEND_URL}/api/lr-gnn/demo" >/dev/null

echo "[4/6] backend vesicle catalog"
curl -fsS "${BACKEND_URL}/api/vesicle/datasets" >/dev/null

echo "[5/6] frontend proxy health"
curl -fsS "${FRONTEND_URL}/api/health" >/dev/null

echo "[6/6] frontend visualization mirror"
curl -fsS "${FRONTEND_URL}/visualization/vesicle/index.json" >/dev/null

echo "Smoke test passed."
