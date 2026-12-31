#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
xcrun swiftc macOS/PawTap.swift macOS/tests/PawTapTests.swift -o "$tmp/press"
"$tmp/press"
xcrun swiftc macOS/Reactions.swift macOS/tests/ReactionTests.swift -o "$tmp/reactions"
"$tmp/reactions"
