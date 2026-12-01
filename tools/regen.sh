#!/usr/bin/env bash
# Regénère data.js à partir du PDF du guide TILT.
# Usage : tools/regen.sh chemin/vers/BrochureTILT.pdf
# Requiert : poppler-utils (pdftoppm), python3 avec pdfplumber et Pillow.
set -euo pipefail
PDF=$(realpath "$1"); ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORK=$(mktemp -d); trap 'rm -rf "$WORK"' EXIT
cp "$PDF" "$WORK/b.pdf"
(cd "$WORK" && pdftoppm -r 110 -png b.pdf pg && python3 "$ROOT/tools/build.py" "$ROOT/tools" raw.json > /dev/null)
python3 "$ROOT/tools/finalize.py" "$WORK/raw.json" "$ROOT/data.js"
