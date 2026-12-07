#!/usr/bin/env bash
# usage: bash push_videos.sh <site folder>   — adds any video in <site>/videos that this branch doesn't have yet, then pushes
set -eu; SITE="$1"; cd "$(dirname "$0")"; N=0
while IFS= read -r f; do r="${f#$SITE/}"; [ -s "$r" ] && cmp -s "$f" "$r" && continue; mkdir -p "$(dirname "$r")"; cp "$f" "$r"; N=$((N+1)); done < <(find "$SITE/videos" -name '*.mp4')
[ "$N" -gt 0 ] && git add -A videos && git -c user.name="Borbur bot" -c user.email="borja@borbur.net" commit -qm "borbur-videos: +$N" && git push -q origin borbur-videos; echo "pushed $N"
