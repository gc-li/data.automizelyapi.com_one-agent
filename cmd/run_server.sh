#!/bin/bash

# Parse --port argument (default: 9080)
while [[ "$#" -gt 0 ]]; do
  case $1 in
    --port) export SERVER_PORT="$2"; shift ;;
    *) ;;
  esac
  shift
done
export SERVER_PORT="${SERVER_PORT:-9080}"

# Enable .env
set -a
[ -f ./.env ] && . ./.env
set +a

if [ -z "${NEW_RELIC_LICENSE_KEY+x}" ]; then
  echo 'NEW_RELIC_LICENSE_KEY not found, run uvicorn without newrelic-admin'
else
  echo 'NEW_RELIC_LICENSE_KEY found, run uvicorn by using newrelic-admin'
fi

set -x

exec poetry run gunicorn apps.gateway.one_agent_gateway.main:app --config ./apps/gateway/one_agent_gateway/configs/gunicorn.py --log-config ./conf/logging.conf
