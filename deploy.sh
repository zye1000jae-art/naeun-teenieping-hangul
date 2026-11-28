#!/bin/sh
# Deploy the Teenieping Hangul game to GitHub Pages under @zye1000jae-art.
# Usage: sh deploy.sh [repo-name]   (default: naeun-teenieping-hangul)
set -e
REPO="${1:-naeun-teenieping-hangul}"
OWNER="zye1000jae-art"
cd "$(dirname "$0")"

echo "== 1. remote + push"
git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/$OWNER/$REPO.git"
git push -u origin main

echo "== 2. enable GitHub Pages (branch main, /)"
gh api -X POST "repos/$OWNER/$REPO/pages" \
  -H "Accept: application/vnd.github+json" \
  -f "source[branch]=main" -f "source[path]=/" 2>&1 || \
gh api -X PUT "repos/$OWNER/$REPO/pages" \
  -H "Accept: application/vnd.github+json" \
  -f "source[branch]=main" -f "source[path]=/" 2>&1 || true

gh api "repos/$OWNER/$REPO/pages" --jq '{url: .html_url, status: .status, branch: .source.branch, path: .source.path}' 2>&1 || true

echo "== 3. poll until live"
URL="https://$OWNER.github.io/$REPO/"
i=0
while [ $i -lt 60 ]; do
  code=$(curl -s -o /dev/null -w '%{http_code}' -L "$URL")
  echo "  [$i] $URL -> $code"
  [ "$code" = "200" ] && break
  i=$((i+1)); sleep 10
done
echo "$URL"
