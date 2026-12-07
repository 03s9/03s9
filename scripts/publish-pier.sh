#!/usr/bin/env bash
# Rebuild the anime-girls-3d scene and copy it into site/public/pier.
# The source repo is private, so Pages cannot build it; the static export is committed instead.
# usage: scripts/publish-pier.sh [path-to-anime-girls-3d]
set -euo pipefail

SRC="${1:-$HOME/Documents/3dModels/anime-girls-3d}"
SLUG=pier
DEST="$(cd "$(dirname "$0")/.." && pwd)/site/public/$SLUG"

cd "$SRC"
npm ci
NEXT_PUBLIC_BASE_PATH="/03s9/$SLUG" npm run build

rm -rf "$DEST"
mkdir -p "$DEST"
cp -R out/. "$DEST/"
du -sh "$DEST"
echo "Next: cd site && npm run build, then commit site/public/$SLUG"
