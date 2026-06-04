#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_LOG_DIR="${BACKEND_LOG_DIR:-${ROOT_DIR}/logs/dev}"
BACKEND_LOG_FILE="${BACKEND_LOG_FILE:-${BACKEND_LOG_DIR}/backend.log}"
FRONTEND_LOG_FILE="${FRONTEND_LOG_FILE:-${BACKEND_LOG_DIR}/frontend.log}"

mkdir -p "${BACKEND_LOG_DIR}"

cleanup() {
  if [[ -n "${BACKEND_PID:-}" ]] && kill -0 "${BACKEND_PID}" 2>/dev/null; then
    kill "${BACKEND_PID}" 2>/dev/null || true
  fi
  if [[ -n "${FRONTEND_PID:-}" ]] && kill -0 "${FRONTEND_PID}" 2>/dev/null; then
    kill "${FRONTEND_PID}" 2>/dev/null || true
  fi
}

trap cleanup EXIT INT TERM

"${ROOT_DIR}/scripts/run_backend.sh" >"${BACKEND_LOG_FILE}" 2>&1 &
BACKEND_PID=$!

"${ROOT_DIR}/scripts/run_frontend.sh" >"${FRONTEND_LOG_FILE}" 2>&1 &
FRONTEND_PID=$!

echo "Backend PID: ${BACKEND_PID}"
echo "Frontend PID: ${FRONTEND_PID}"
echo "Backend log: ${BACKEND_LOG_FILE}"
echo "Frontend log: ${FRONTEND_LOG_FILE}"
echo "Waiting for services to boot..."

sleep 4

"${ROOT_DIR}/scripts/dev_smoke_test.sh"

echo "Demo stack is running."
echo "Frontend: http://127.0.0.1:4173"
echo "Backend:  http://127.0.0.1:5000"
echo "Press Ctrl+C to stop both services."

wait
