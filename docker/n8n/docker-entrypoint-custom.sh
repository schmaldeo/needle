#!/bin/sh
# docker-entrypoint-custom.sh
set -e

if [ -d /import/workflows ]; then
  n8n import:workflow --input=/import/workflows --separate
fi

if [ -d /import/credentials ]; then
  n8n import:credentials --input=/import/credentials --separate
fi

exec n8n start