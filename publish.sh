#!/bin/bash
# publish.sh NAME : saves the episode on main, puts videos/NAME.mp4 on the throwaway "media" branch, prints its public link.
set -e
cd "$(dirname "$0")"; R=$(git remote get-url origin); V=$PWD/videos/$1.mp4; [ -s "$V" ]
U=(-c user.name=Claude -c user.email=noreply@anthropic.com)
git add -A; git diff --cached --quiet || git "${U[@]}" commit -qm "Episode $1"; git push -q origin HEAD:main
D=$(mktemp -d); cp "$V" $D/; cd $D; git init -q -b media; git add -A; git "${U[@]}" commit -qm "$1"
git push -q --force "$R" media
echo "https://cdn.jsdelivr.net/gh/zwooliedev-spec/youtube-shorts@$(git rev-parse HEAD)/$1.mp4"
