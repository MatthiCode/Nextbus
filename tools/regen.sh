#!/usr/bin/env bash
# Regénère data.js à partir du PDF du guide TILT.
# Usage : tools/regen.sh chemin/vers/BrochureTILT.pdf [dossier_gtfs_dézippé]
# Le GTFS (positions des arrêts) : https://transport.data.gouv.fr/datasets/tilt-lannion-tregor-communaute
# Requiert : poppler-utils (pdftoppm), python3 avec pdfplumber et Pillow.
set -euo pipefail
PDF=$(realpath "$1"); ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORK=$(mktemp -d); trap 'rm -rf "$WORK"' EXIT
cp "$PDF" "$WORK/b.pdf"
(cd "$WORK" && pdftoppm -r 110 -png b.pdf pg && python3 "$ROOT/tools/build.py" "$ROOT/tools" raw.json > /dev/null)
python3 "$ROOT/tools/finalize.py" "$WORK/raw.json" "$ROOT/data.js"
if [ -n "${2:-}" ]; then
  python3 "$ROOT/tools/geo_gtfs.py" "$(realpath "$2")" "$ROOT/data.js"
  python3 "$ROOT/tools/gtfs_lines.py" "$(realpath "$2")" "$ROOT/data.js"   # lignes du marché (M)
fi
