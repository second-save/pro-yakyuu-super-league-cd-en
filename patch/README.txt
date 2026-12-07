Pro Yakyuu Super League CD (Mega CD) - English patch

You need the 23-track cue/bin set "Pro Yakyuu Super League CD (Japan)" (Redump naming,
"... (Track 01).bin" to "... (Track 23).bin"). Only track 01 (data) changes; the audio tracks and
the .cue are copied unchanged.
From a CHD:  chdman extractcd -i game.chd -o "Pro Yakyuu Super League CD (Japan).cue" -sb

macOS / Linux:  install xdelta3, then  ./apply.sh "/path/to/game folder"
Windows:        put xdelta3.exe next to apply.bat, then  apply.bat "C:\path\to\game folder"
                (or apply patches/Track 01.xdelta to Track 01 with Delta Patcher)

The patched game is written to "Pro Yakyuu Super League CD (English)". Open its .cue in your emulator.

Expected original (SHA-1):
  Track 01  b4b130de81d2598ef1211d1061548844ac0177fa

Translated: player names (1992 rosters, romanized), the boot license screen, all menus (new game,
team / park / mode select, schedule, lineup, substitutions, simulation orders, player directory and
cards, standings and leader boards), in-match labels and menus, post-game screens (results, ratings,
standings, newscast, title winners), save / load screens and messages, and the Japan Series screens.
Left as art: the title logo kanji, stadium signs and the newspaper photos. Credits were already English.
