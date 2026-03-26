#!/bin/bash

# Parse --port argument (default: 8000)
while [[ "$#" -gt 0 ]]; do
  case $1 in
    --port) ADK_PORT="$2"; shift ;;
    *) ;;
  esac
  shift
done
ADK_PORT="${ADK_PORT:-8000}"

# Enable .env and .env.adk (set -a auto-exports all sourced variables)
set -a
. ./.env
if [ -f ".env.adk" ]; then
  . ./.env.adk
fi
set +a

set -x

exec poetry run adk web app/ --port "$ADK_PORT"
