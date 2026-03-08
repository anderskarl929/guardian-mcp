#!/bin/bash
# Starta Guardian MCP-server
DIR="$(cd "$(dirname "$0")" && pwd)"
source "$DIR/venv/bin/activate"
export GUARDIAN_API_KEY="${GUARDIAN_API_KEY:-}"

# Läs API-nyckel från .env om den finns
if [ -f "$DIR/.env" ]; then
    export $(grep -v '^#' "$DIR/.env" | xargs)
fi

exec python "$DIR/server.py"
