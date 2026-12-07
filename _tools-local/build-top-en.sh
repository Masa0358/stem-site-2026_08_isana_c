#!/usr/bin/env bash
# Rebuild the top page in both languages:  bash _tools-local/build-top-en.sh
#
#   site/index.html      <- build-top.py --out (delivered LP + Stem hooks + data-en)
#   site/en/index.html   <- build-en.mjs + fix-en.mjs + fix-en-top.py
#
# build-en.mjs has no single-page mode: it regenerates en/column, en/faq and en/privacy too and
# would wipe the hand-kept parts of those pages (see gen-privacy.py). So the English build runs
# on a throwaway copy of the repo and ONLY en/index.html is copied back.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CORE="${MAKING_ROOT:-$ROOT/../stem-making-core}"
[ -f "$CORE/_tools/build-en.mjs" ] || { echo "⛔ build-en.mjs not found under $CORE (set MAKING_ROOT)"; exit 1; }

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cp -R "$ROOT/site" "$TMP/site"
cp -R "$ROOT/_tools-local" "$TMP/_tools-local"
# Both pages are built in the copy and copied back together at the end: a failure half-way
# leaves site/ exactly as it was (never a new index.html next to a stale en/index.html).
python3 "$ROOT/_tools-local/build-top.py" --out "$TMP/site/index.html"
( cd "$TMP" && node "$CORE/_tools/build-en.mjs" site >"$TMP/build-en.log" 2>&1 ) \
  || { cat "$TMP/build-en.log"; echo "⛔ build-en.mjs failed"; exit 1; }
if grep -q '生成中止' "$TMP/build-en.log"; then cat "$TMP/build-en.log"; echo "⛔ build-en.mjs aborted"; exit 1; fi
( cd "$TMP" && node _tools-local/fix-en.mjs >"$TMP/fix-en.log" 2>&1 ) \
  || { cat "$TMP/fix-en.log"; echo "⛔ fix-en.mjs failed"; exit 1; }
python3 "$ROOT/_tools-local/fix-en-top.py" "$TMP/site/en/index.html"

cp "$TMP/site/index.html" "$ROOT/site/index.html"
cp "$TMP/site/en/index.html" "$ROOT/site/en/index.html"
echo "✓ wrote site/index.html and site/en/index.html (the other pages were not touched)"
