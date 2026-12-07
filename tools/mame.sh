#!/bin/sh
# mame.sh [cue] -- play a disc (default: the patched build) in MAME, windowed. BIOS: bios_CD_J.bin = MAME megacdj v100p.
D=$(cd "$(dirname "$0")/.." && pwd); M="$D/work/mame"
mkdir -p "$M/roms/megacdj" && cp -n "$D/bios_CD_J.bin" "$M/roms/megacdj/epr-14088e.bin" 2>/dev/null
exec mame megacdj -bios v100p -rompath "$M/roms" -cdrom "${1:-$D/build/disc/Pro Yakyuu Super League CD (English).cue}" \
  -window -nomaximize -prescale 3 -skip_gameinfo -cfg_directory "$M/cfg" -nvram_directory "$M/nvram" \
  -snapshot_directory "$M/snap" -state_directory "$M/sta"
