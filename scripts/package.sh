#!/usr/bin/env bash
# 生成课程提交包（ZIP，不加密）。录屏文件请放到 docs/play_2A.mp4 后再运行本脚本。
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NAME="潘政跃"
ID="292628015059014"
OUT="$ROOT/submit"
mkdir -p "$OUT"

pack() {
  tag="EX2A"
  src="2A"
  low="ex${src}"          # ex2A
  dir="$OUT/${NAME}_${ID}_${tag}"
  srcdir="$dir/${NAME}_${ID}_${low}_src"
  rm -rf "$dir"
  mkdir -p "$srcdir"
  cp -R "$ROOT/$src/." "$srcdir/"
  find "$srcdir" -name '.DS_Store' -delete
  find "$srcdir" -name '__pycache__' -type d -prune -exec rm -rf {} +
  find "$srcdir" -name '*.pyc' -delete
  cp "$ROOT/docs/report_${src}.pdf" "$dir/${NAME}_${ID}_${low}_report.pdf"
  if [ -f "$ROOT/docs/play_${src}.mp4" ]; then
    cp "$ROOT/docs/play_${src}.mp4" "$dir/${NAME}_${ID}_${low}_play.mp4"
  fi
  rm -f "$OUT/${NAME}_${ID}_${tag}.zip"
  python3 "$ROOT/scripts/zip_utf8.py" "$dir" "$OUT/${NAME}_${ID}_${tag}.zip"
  echo "packed $OUT/${NAME}_${ID}_${tag}.zip"
}

pack EX2A 2A
