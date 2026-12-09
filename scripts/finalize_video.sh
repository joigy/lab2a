#!/usr/bin/env bash
# 校验成片并放入提交包
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FF="$(python3 -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')"
SRC="$ROOT/video/2A_demo.mp4"
[ -f "$SRC" ] || { echo "missing $SRC"; exit 1; }
"$FF" -hide_banner -i "$SRC" 2>&1 | grep -E "Duration|Stream" | head -4
cp "$SRC" "$ROOT/docs/play_2A.mp4"
bash "$ROOT/scripts/package.sh"
ls -lh "$ROOT/docs/play_2A.mp4" "$ROOT/submit/潘政跃_202628015059014_EX2A.zip"
