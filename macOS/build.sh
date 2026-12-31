#!/bin/bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
if [[ "$(uname -s)" != Darwin ]]; then echo "Run this build on a Mac."; exit 1; fi
if ! xcrun --find swiftc >/dev/null 2>&1; then echo "Apple Command Line Tools are needed. Run xcode-select --install, then rerun this script."; exit 1; fi
APP="$ROOT/TigerTrail.app"
TMP="$(mktemp -d "$ROOT/.TigerTrail-build.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/TigerTrail.app/Contents/"{MacOS,Resources/Sprites}
cp "$HERE/Info.plist" "$TMP/TigerTrail.app/Contents/Info.plist"
cp "$ROOT/assets/"*.png "$TMP/TigerTrail.app/Contents/Resources/Sprites/"
for pet in kitten tiger_2d kitten_2d tiger_chibi kitten_chibi tater; do
  mkdir -p "$TMP/TigerTrail.app/Contents/Resources/Sprites/$pet"
  cp "$ROOT/assets/$pet/"*.png "$TMP/TigerTrail.app/Contents/Resources/Sprites/$pet/"
done
cp -R "$ROOT/assets/press" "$TMP/TigerTrail.app/Contents/Resources/Sprites/"
cp -R "$ROOT/assets/reactions" "$TMP/TigerTrail.app/Contents/Resources/Sprites/"
xcrun swiftc -O -target "$(uname -m)-apple-macos12.0" -framework Cocoa -framework QuartzCore "$HERE/TigerTrail.swift" "$HERE/PawTap.swift" "$HERE/Reactions.swift" -o "$TMP/TigerTrail.app/Contents/MacOS/TigerTrail"
codesign --force --sign - "$TMP/TigerTrail.app"
codesign --verify --deep --strict "$TMP/TigerTrail.app"
# Existing builds remain recoverable rather than silently overwriting them.
if [[ -e "$APP" ]]; then mv "$APP" "$ROOT/TigerTrail-previous-$(date +%Y%m%d-%H%M%S).app"; fi
mv "$TMP/TigerTrail.app" "$APP"
echo "Built: $APP"
if [[ "${1:-}" != --no-open ]]; then open "$APP"; fi
