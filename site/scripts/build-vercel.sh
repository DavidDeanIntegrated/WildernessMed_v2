#!/bin/sh
set -eu
export WMED_TARGET=vercel
# Run the same offline release checks on a clean checkout before rendering.
# A separate build cannot rely on the Python service environment or its URL.
if command -v uv >/dev/null 2>&1; then
  uv run --no-project --python 3.12 --with ../pipeline python ../scripts/check_editions.py
else
  python_bin="${PYTHON:-python3.12}"
  "$python_bin" -m venv .venv
  .venv/bin/python -m pip install --disable-pip-version-check ../pipeline
  .venv/bin/python ../scripts/check_editions.py
fi
astro build
pagefind --site dist
node scripts/write-sw.mjs
