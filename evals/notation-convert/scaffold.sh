#!/usr/bin/env bash
# Copy this case's fixtures into the run's workspace.
set -euo pipefail
here="$(dirname "$0")"
cp -R "$here/fixtures/." .
