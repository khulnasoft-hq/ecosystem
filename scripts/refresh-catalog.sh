#!/usr/bin/env bash
# refresh-catalog.sh — regenerate catalog.json + CATALOG.md for all KhulnaSoft orgs.
# Usage: GH_TOKEN=... bash scripts/refresh-catalog.sh
set -euo pipefail
cd "$(dirname "$0")/.."

declare -A ORGS=( [khulnasoft]=/tmp/khulnasoft-repos.json [cvedb]=/tmp/repos-cvedb.json [netbpf]=/tmp/repos-netbpf.json [nrelab]=/tmp/repos-nrelab.json [gpt-computer]=/tmp/repos-gpt-computer.json [CtxOS]=/tmp/repos-ctxos.json [rust-sdk]=/tmp/repos-rust-sdk.json [octotask]=/tmp/repos-octotask.json [iscexpo]=/tmp/repos-iscexpo.json )
for org in "${!ORGS[@]}"; do
  gh api "orgs/${org}/repos?per_page=100&type=all" --paginate \
    --jq '.[] | {name,description,language,stargazers_count,forks_count,archived,fork,default_branch,homepage,topics,pushed_at,size,visibility}' \
    > "${ORGS[$org]}"
  echo "fetched ${org}: $(wc -l < "${ORGS[$org]}") repos"
done

python3 scripts/build-catalog.py

git add catalog.json CATALOG.md
git -c user.name="khulnasoft-org" -c user.email="info@khulnasoft.com" \
  commit -m "chore(catalog): refresh ecosystem registry" || echo "no changes"
