#!/usr/bin/env bash
# ==============================================================================
# clean_repo_setup.sh - Helper to connect and push the clean repo to GitHub
# ==============================================================================
# Usage:
#   chmod +x scripts/clean_repo_setup.sh
#   ./scripts/clean_repo_setup.sh <github-username> [repo-name]
#
# Example:
#   ./scripts/clean_repo_setup.sh anacolinaarismendi gas-to-heatpump-advisor
# ==============================================================================

set -euo pipefail

GITHUB_USER=${1:-""}
NEW_REPO_NAME=${2:-"gas-to-heatpump-advisor"}

if [ -z "$GITHUB_USER" ]; then
  echo "Usage: ./scripts/clean_repo_setup.sh <github-username> [repo-name]"
  exit 1
fi

echo "Verifying private files are excluded from Git tracking..."
if git ls-files | grep -E '\.(xlsx|pptx)$'; then
  echo "ERROR: Private .xlsx or .pptx files are still tracked by Git!"
  exit 1
fi

REMOTE_URL="https://github.com/${GITHUB_USER}/${NEW_REPO_NAME}.git"
echo "Linking remote origin -> ${REMOTE_URL}"

if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REMOTE_URL"
else
  git remote add origin "$REMOTE_URL"
fi

git branch -M main
echo "Ready! After creating the empty repository '${NEW_REPO_NAME}' on GitHub, run:"
echo "  git push -u origin main"
echo ""
echo "Then deploy on Streamlit Community Cloud (https://share.streamlit.io):"
echo "  Repository: ${GITHUB_USER}/${NEW_REPO_NAME}"
echo "  Branch:     main"
echo "  Main file:  app.py"
