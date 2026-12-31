#!/bin/bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
if [[ "${XDG_SESSION_TYPE:-}" == wayland ]]; then echo "Requires the X11/Xorg desktop session."; exit 1; fi
python3 -m venv "$HERE/.venv"
"$HERE/.venv/bin/python" -m pip install -r "$HERE/requirements.txt"
exec "$HERE/.venv/bin/python" "$HERE/tigertrail.py"
