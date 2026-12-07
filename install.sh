#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/lifenglei/prompt-showcase-video.git"
DEST="${1:-$HOME/.workbuddy-ai/skills/prompt-showcase-video}"

if [ -e "$DEST" ]; then
  echo "Target already exists: $DEST" >&2
  echo "Remove it first or pass another destination as the first argument." >&2
  exit 1
fi

mkdir -p "$(dirname "$DEST")"
git clone --depth 1 "$REPO_URL" "$DEST"
echo "Installed prompt-showcase-video skill to: $DEST"
echo "You can now tell WorkBuddy: 帮我做一个提示词展示视频"
