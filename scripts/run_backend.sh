#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-/home/sakura0329/miniconda3/envs/dgl_c/bin/python}"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-5000}"

cd "${ROOT_DIR}"

exec "${PYTHON_BIN}" -m flask --app backend.app:create_app run \
  --host "${HOST}" \
  --port "${PORT}" \
  --no-debugger \
  --no-reload
