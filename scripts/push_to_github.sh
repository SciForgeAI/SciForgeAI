#!/usr/bin/env bash
set -euo pipefail

# Safe helper script. Do NOT hardcode tokens in this file.
# Usage:
#   export GITHUB_USERNAME="yourname"
#   export GITHUB_TOKEN="ghp_...or fine-grained token..."
#   export GITHUB_REPO="SciForgeAI"  # repository name on GitHub
#   ./scripts/push_to_github.sh
#
# This script creates a git repo, commits, and pushes to GitHub using HTTPS.
# Prefer a fine-grained token with minimal permissions.

if [[ -z "${GITHUB_USERNAME:-}" || -z "${GITHUB_TOKEN:-}" || -z "${GITHUB_REPO:-}" ]]; then
  echo "Set GITHUB_USERNAME, GITHUB_TOKEN, and GITHUB_REPO environment variables."
  exit 1
fi

git init
git add -A
git commit -m "Initial commit: SciForgeAI scaffold" || true

REMOTE="https://${GITHUB_USERNAME}:${GITHUB_TOKEN}@github.com/${GITHUB_USERNAME}/${GITHUB_REPO}.git"

git branch -M main
git remote remove origin 2>/dev/null || true
git remote add origin "${REMOTE}"
git push -u origin main

echo "Pushed to ${GITHUB_USERNAME}/${GITHUB_REPO}"
