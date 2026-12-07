#!/bin/sh
# states.sh -- rebuild the patched-disc save states from work/boot.sav (modules in RAM come from the current build).
cd "$(dirname "$0")/.." || exit 1
export DISC="build/disc/Pro Yakyuu Super League CD (English).cue"
tools/play.sh st1 'load work/boot.sav; wait 700; tap start 150; tap start 150; save work/p_menu.sav; tap c 200; tap c 200; tap c 250; tap c 250; tap c 250; tap c 300; tap c 300; tap start 400; save work/p_sched.sav; tap start 900; save work/p_lineup.sav'
tools/play.sh st2 'load work/p_menu.sav; wait 30; hold down 10; wait 30; tap c 300; tap c 300; hold down 10; wait 30; tap c 300; save work/p_roster.sav'
tools/play.sh st3 'load work/p_lineup.sav; wait 30; tap start 600; tap start 600; wait 600; tap c 600; save work/p_game.sav; tap start 200; save work/p_dmenu.sav'
# menu chain (team select, home park select, mode select) and the standings menu
tools/play.sh st9 'load work/p_menu.sav; tap c 200; tap c 250; wait 100; save work/p_team.sav; tap c 250; wait 100; tap c 250; wait 150; tap c 250; wait 150; save work/p_stad.sav; tap c 250; wait 200; save work/p_modesel.sav'
tools/play.sh st10 'load work/p_sched.sav; wait 30; hold right 20; wait 40; tap c 400; save work/p_stmenu.sav'
# offense menu: save a state every 300 frames into the match, keep the first where START opens 代打/代走 (0x17E1C)
mkdir -p work/tmpv; C='load work/p_game.sav'; for i in $(seq 1 90); do C="$C; tap c 100; tap c 100; tap c 100; save work/tmpv/g$i.sav"; done
tools/play.sh st4 "$C"
for i in $(seq 1 90); do
  if tools/play.sh st5 "load work/tmpv/g$i.sav; bp s x 17e34; wait 30; hold start 20; wait 150" 2>&1 | grep -q "a0=17e1c"; then
    tools/play.sh st5 "load work/tmpv/g$i.sav; wait 30; hold start 20; wait 150; save work/p_omenu.sav"; echo "p_omenu from g$i"; break
  fi
done
# fielding AUTO match; p_runner = offense menu open with a runner on base (SUB RUN loads list 0x1E58A / 0x1E9BA)
tools/play.sh st6 'load work/p_mode.sav; tap c 300; tap c 300; hold down 20; wait 40; hold down 20; wait 40; hold right 20; wait 40; tap c 100; tap start 400; tap start 900; tap start 600; tap start 600; wait 600; tap c 600; save work/p_gauto.sav'
C='load work/p_gauto.sav'; for i in $(seq 1 150); do C="$C; tap c 100; tap c 100; tap c 100; save work/tmpv/a$i.sav"; done
tools/play.sh st7 "$C"
for i in $(seq 1 150); do
  if tools/play.sh st8 "load work/tmpv/a$i.sav; wait 30; hold start 20; wait 150; bp s x 1732c; hold down 20; wait 40; tap c 300" 2>&1 | grep -q "a0=1e[59][8b]a"; then
    tools/play.sh st8 "load work/tmpv/a$i.sav; wait 30; hold start 20; wait 150; save work/p_runner.sav"; echo "p_runner from a$i"; break
  fi
done
