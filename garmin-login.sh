#!/bin/bash
# Refreshes Garmin Connect tokens in ~/.garminconnect so sync_garmin.py can log in.
# Run this when the sync says "Garmin login failed".
set -e
echo "LIFE OS PRIME: refreshing Garmin Connect login"
echo ""
UV="$(command -v uv || echo "$HOME/.local/bin/uv")"
if [ ! -x "$UV" ]; then
  echo "uv is not installed. Install it with: curl -LsSf https://astral.sh/uv/install.sh | sh"
  exit 1
fi
"$UV" run --python 3.12 --with git+https://github.com/Taxuspt/garmin_mcp python -m garmin_mcp.auth_cli --force-reauth
echo ""
echo "Done. Now run: python3 sync_garmin.py --push"
