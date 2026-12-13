#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STAGE="/tmp/cse638-report-$$"
mkdir -p "$STAGE"
cp "$ROOT/submission/report.html" "$STAGE/"
cp -R "$ROOT/submission/assets" "$STAGE/assets"
cp -R "$ROOT/submission/screenshots" "$STAGE/screenshots"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT_GROUP="$ROOT/submission/262-25-022_262-25-018_report.pdf"
"$CHROME" --user-data-dir="/tmp/chrome-print-$$" --headless --disable-gpu \
  --no-pdf-header-footer --virtual-time-budget=10000 \
  --print-to-pdf="$OUT_GROUP" "file://${STAGE}/report.html"
cp "$OUT_GROUP" "$ROOT/submission/262-25-022_report.pdf"
cp "$OUT_GROUP" "$ROOT/submission/262-25-018_report.pdf"
cp "$ROOT/submission/262-25-022_skills.zip" "$ROOT/submission/262-25-022_262-25-018_skills.zip" 2>/dev/null || true
cp "$ROOT/submission/262-25-022_skills.zip" "$ROOT/submission/262-25-018_skills.zip"
echo "Wrote $OUT_GROUP and per-ID copies"