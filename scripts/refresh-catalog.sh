#!/usr/bin/env bash
# refresh-catalog.sh — regenerate catalog.json + CATALOG.md from the khulnasoft org.
# Usage: GH_TOKEN=... bash scripts/refresh-catalog.sh
set -euo pipefail
cd "$(dirname "$0")/.."

gh api "orgs/khulnasoft/repos?per_page=100&type=all" --paginate \
  --jq '.[] | {name,description,language,stargazers_count,forks_count,archived,fork,default_branch,homepage,topics,pushed_at,size,visibility}' \
  > /tmp/khulnasoft-repos.json

python3 scripts/build-catalog.py

git add catalog.json CATALOG.md
git -c user.name="khulnasoft-org" -c user.email="info@khulnasoft.com" \
  commit -m "chore(catalog): refresh ecosystem registry" || echo "no changes"
