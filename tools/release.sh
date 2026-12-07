#!/bin/sh
# release.sh -- xdelta patch for track 01 (the only changed track) + apply scripts, after tools/build.py
set -e
D=$(cd "$(dirname "$0")/.." && pwd)
R="$D/build/release"; T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
mkdir -p "$R/patches"
cp "$D"/patch/apply.sh "$D"/patch/apply.bat "$D"/patch/README.txt "$R"/
S=$((21975 * 2352))   # track 01 = sectors 0-21974 of the single-bin image
head -c $S "$D/work/disc.bin" > "$T/orig.bin"
head -c $S "$D/build/disc/Pro Yakyuu Super League CD (English).bin" > "$T/new.bin"
xdelta3 -e -9 -f -s "$T/orig.bin" "$T/new.bin" "$R/patches/Track 01.xdelta"
cd "$R" && rm -f ../pro-yakyuu-super-league-cd-en.zip && zip -qr ../pro-yakyuu-super-league-cd-en.zip . && ls -la "$R/patches" ../pro-yakyuu-super-league-cd-en.zip
