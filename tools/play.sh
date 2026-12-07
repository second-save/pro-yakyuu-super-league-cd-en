#!/bin/sh
# play.sh NAME 'cmd; cmd; ...'  -- run commands (';'-separated) in the headless emulator from the project root,
# DISC=cue overrides the disc; shots go to work/shots/NAME_*.png when written as 'shot N'; prints peeks/hits.
cd "$(dirname "$0")/.." || exit 1
n=$1; shift
echo "$*" | tr ';' '\n' | sed -e "s#^ *shot \([^ /]*\)\$#shot work/shots/${n}_\1.png#" > "work/$n.txt"
headless/gpgx-headless -b . "${DISC:-work/disc.cue}" "work/$n.txt"
