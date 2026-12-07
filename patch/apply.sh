#!/bin/sh
# Usage: ./apply.sh "/path/to/folder with the original .cue and .bin files"
# Needs xdelta3 (macOS: brew install xdelta, Debian/Ubuntu: apt install xdelta3).
set -e
SRC=${1:?usage: ./apply.sh /path/to/original/folder}
HERE=$(cd "$(dirname "$0")" && pwd)
OUT="$HERE/Pro Yakyuu Super League CD (English)"
NAME="Pro Yakyuu Super League CD (Japan)"
command -v xdelta3 >/dev/null || { echo "xdelta3 not found"; exit 1; }
[ -f "$SRC/$NAME (Track 01).bin" ] || { echo "not found: $SRC/$NAME (Track 01).bin"; exit 1; }
mkdir -p "$OUT"
cp "$SRC/$NAME.cue" "$SRC/$NAME (Track "*").bin" "$OUT/"
echo "Patching track 01"
xdelta3 -d -f -s "$SRC/$NAME (Track 01).bin" "$HERE/patches/Track 01.xdelta" "$OUT/$NAME (Track 01).bin"
echo "Done: $OUT"
