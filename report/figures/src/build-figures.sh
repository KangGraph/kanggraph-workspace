#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$here"

for name in accuracy-vs-cost accuracy-vs-latency r5-metrics multihop-matched29; do
  latexmk -pdf -interaction=nonstopmode -halt-on-error "$name.tex" >/dev/null
  cp "$name.pdf" "../$name.pdf"
  rm -f "$name.pdf"
  latexmk -c "$name.tex" >/dev/null 2>&1 || true
done

python3 crop_demo_screenshots.py
