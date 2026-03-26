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

# Enable .env and .env.adk
set -a
[ -f ./.env ] && . ./.env
[ -f ./.env.adk ] && . ./.env.adk
set +a

set -x

exec poetry run adk web apps/ --port "$ADK_PORT"
