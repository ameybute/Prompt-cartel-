#!/bin/bash
# Oracle: applies the reference implementation to the repository.
set -e
cd /app
git apply "$(dirname "$0")/solution.patch"
