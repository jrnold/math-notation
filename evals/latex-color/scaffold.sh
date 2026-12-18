#!/usr/bin/env bash
# Copy this case's fixtures into the run's workspace, and warm uv's cache with colorterms.py's
# dependencies: the agent's sandbox has no network, so `uv run --script` can't fetch pyyaml there.
set -euo pipefail
here="$(dirname "$0")"
cp -R "$here/fixtures/." .
uv run --script "$here/../../tools/colorterms/colorterms.py" --help >/dev/null
