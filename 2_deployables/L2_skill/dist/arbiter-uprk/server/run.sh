#!/usr/bin/env bash
# Portable launcher for the ARBITER-UPRK MCP server (stdio transport).
# 优先用 uv(自动带 mcp 依赖);否则回退 python3(需先 pip install mcp)。
set -euo pipefail
DIR="$(cd "$(dirname "$0")" \&\& pwd)"
if command -v uv >/dev/null 2>&1; then
  exec uv run --with mcp python "$DIR/server.py"
else
  exec python3 "$DIR/server.py"
fi
