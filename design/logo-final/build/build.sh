#!/usr/bin/env bash
# Regenerates the whole kit from the approved drawing (logo-v2/concepts-r2/p2-eleftheri/build.py).
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")"
python3 make_svgs.py      # svg/ + favicon/favicon.svg + raster compositions (scratch)
node render.js            # png/, favicon PNGs, app icons, social images
python3 make_icons.py     # favicon.ico, site.webmanifest, opaque icons flattened to RGB
python3 brand_sheet.py    # brand-sheet/brand-sheet.html
node render_sheet.js      # brand-sheet/brand-sheet.pdf + .png
python3 verify.py         # checks everything
node contact.js           # QA contact sheet (scratch dir, not a deliverable)
