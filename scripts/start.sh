#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

log() {
  echo "[start] $*"
}

warn() {
  echo "[start][warn] $*"
}

fail() {
  echo "[start][error] $*" >&2
  exit 1
}

require_cmd() {
  local cmd="$1"
  command -v "$cmd" >/dev/null 2>&1 || fail "Required command not found: $cmd"
}

find_compose_cmd() {
  if docker compose version >/dev/null 2>&1; then
    echo "docker compose"
    return
  fi

  if command -v docker-compose >/dev/null 2>&1; then
    echo "docker-compose"
    return
  fi

  fail "Docker Compose is required. Install Docker Compose plugin or docker-compose."
}

wait_for_health() {
  local url="$1"
  local max_attempts="${2:-60}"
  local sleep_seconds="${3:-2}"

  for ((attempt=1; attempt<=max_attempts; attempt++)); do
    if curl -fsS "$url" >/dev/null 2>&1; then
      return 0
    fi
    sleep "$sleep_seconds"
  done

  return 1
}

main() {
  log "Preparing directories..."
  mkdir -p data/faiss_index logs

  if [[ ! -f .env ]]; then
    if [[ -f .env.example ]]; then
      log "No .env found. Creating from .env.example"
      cp .env.example .env
    else
      fail "Missing .env and .env.example"
    fi
  fi

  if ! grep -q '^GEMINI_API_KEY=' .env 2>/dev/null; then
    warn "GEMINI_API_KEY is not set in .env (optional, Ollama-only mode will still work)."
  fi

  require_cmd docker
  require_cmd curl

  if ! docker info >/dev/null 2>&1; then
    fail "Docker daemon is not running. Start Docker and try again."
  fi

  local compose_cmd
  compose_cmd="$(find_compose_cmd)"

  log "Using compose command: $compose_cmd"
  log "Starting services (postgres, ollama, app)..."
  $compose_cmd up -d

  log "Waiting for API health endpoint..."
  if wait_for_health "http://localhost:8000/health" 120 2; then
    log "Backend is healthy."
    log "API: http://localhost:8000"
    log "Docs: http://localhost:8000/docs"
    return 0
  fi

  warn "API did not become healthy in time. Showing recent app logs:"
  $compose_cmd logs --tail=120 app || true
  fail "Startup incomplete. Check logs above."
}

main "$@"
