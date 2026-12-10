#!/usr/bin/env bash
set -euo pipefail

# Build the existing Pygame project for the browser via pygbag, then expose
# only the generated web runtime and game archive to Vercel's static output.
PYGBAG_VENV="${TMPDIR:-/tmp}/eagle-pygbag-venv"
python3 -m venv "$PYGBAG_VENV"
"$PYGBAG_VENV/bin/python" -m pip install --disable-pip-version-check --quiet pygbag==0.9.3
"$PYGBAG_VENV/bin/python" -m pygbag --build --no_opt --ume_block 0 --title 'НЕБЕСНЫЙ ШТУРМ' .

rm -rf public
mkdir -p public
find build/web -maxdepth 1 -type f ! -name '*.tar.gz' -exec cp -t public {} +
if [[ ! -s public/index.html ]]; then
  echo 'pygbag did not generate build/web/index.html' >&2
  exit 1
fi
