#!/usr/bin/env bash
# Point the Vercel rewrite at your Render (or any) backend URL.
# Usage: ./set-target.sh https://your-service.onrender.com
set -euo pipefail

if [ $# -ne 1 ]; then
  echo "usage: $0 https://your-service.onrender.com" >&2
  exit 1
fi

target="${1%/}"
cd "$(dirname "$0")"

python3 - "$target" <<'PY'
import json, sys
from pathlib import Path

target = sys.argv[1]
path = Path("vercel.json")
config = json.loads(path.read_text())
config["rewrites"][0]["destination"] = f"{target}/$1"
path.write_text(json.dumps(config, indent=2) + "\n")
print(f"rewrite -> {target}/$1")
PY
