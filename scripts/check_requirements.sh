#!/usr/bin/env bash
set -euo pipefail

missing=0

for cmd in python docker; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Missing required command: $cmd"
    missing=1
  fi
done

if [[ $missing -ne 0 ]]; then
  exit 1
fi

echo "Required commands found: python, docker"
