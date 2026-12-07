#!/bin/sh
# run.sh NAME 'cmds'  -- play.sh, then a contact sheet of NAME's shots at work/shots/NAME.png
d=$(dirname "$0"); n=$1
rm -f "$d"/../work/shots/"$n"_*.png
"$d"/play.sh "$@"
python3 "$d"/sheet.py "$d"/../work/shots/"$n".png $(ls "$d"/../work/shots/"$n"_*.png | sort -V)
