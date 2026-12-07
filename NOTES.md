# Pro Yakyuu Super League CD (Mega CD) — English translation notes

## Setup
    chdman extractcd -i "Pro Yakyuu Super League CD (Japan).chd" -o work/disc.cue -ob work/disc.bin
    headless/build.sh                       # -> headless/gpgx-headless (Genesis Plus GX, ext/gpgx, no SDL)
    tools/play.sh NAME 'load work/menu.sav; tap c 150; shot 1'   # -> work/shots/NAME_1.png
BIOS: bios_CD_J.bin in the project root (`-b .`). Save states in work/: boot.sav (after BIOS), title.sav,
menu.sav (CONTINUE/NEW GAME/選手名鑑, cursor on NEW GAME), ng1.sav (NEW GAME screen).

## gpgx-headless script commands
wait N · hold BTN N · tap BTN [N] · port 1|2 · shot f.png · save/load f · peek/dump/poke SPACE ADDR ...
(SPACE: m s ram vram cram vsram vreg prg wram wram0 wram1; bytes in 68k order) ·
bp m|s x|r|w|v LO [HI] (v = VRAM write; prints PC, regs, 24 stack bytes) · bplimit N · bpclear · regs · reset · quit.
Buttons: a b c x y z start mode up down left right.

## Disc
Track 1 data (ISO9660, files in work/fs/), tracks 2-23 CD audio. Sub-CPU boot program = SP in sector 0
(ISO 0x800, loaded at PRG 0x6000).
Files of 0x72000 bytes (BASEBALL, STEFC, EDEFC, EDDEMO, OPANM) are scene modules: loaded at PRG-RAM 0xA000;
module + 0x52000.. also ends up in Word RAM. STEFC = title / main menu / NEW GAME / team select.

## Compression (tools/lz.py)
LZSS at PRG 0x7018 (entry 0x710a: a0 = source, a1 = destination). u16 LE header; bit 15 = word mode.
Calls look like `lea $xxxxx,a0; movea #dst,a1; jsr $710a` (13 in STEFC).

## Menu text = pre-rendered graphics
No font/encoding for menus: each screen has a compressed tileset with the Japanese labels drawn in it, plus
byte tilemaps in module code (w, h, then tile low bytes, +0x500 base), e.g. STEFC PRG 0xFBF0 ペナントレース,
0xFC10 エキシビジョン, 0xFC30 試合数. NEW GAME glyph tiles: STEFC.BIN 0x6F5A6 (byte mode, 0x2000 bytes,
decompressed by the sub-CPU into Word RAM bank +0x878C, then DMA'd to VRAM 0xA000+).

## Font text (tools/charmap.py)
Renderer in the boot library: sub PRG 0x7D54 (a0 = string, d0 = tile, d1 = palette/flags, d2 = width in tiles),
drawn with the ASIC font registers (0xFF804C..56). String bytes: < 0x30 = 2-byte code into the full font
(16x16 1bpp, 32 bytes/glyph, pointer at 0x7CD8A), 0x30..0xFE = half-width glyph (8x16, 16 bytes, pointer 0x7CD8E),
0xFF = end. Each module sets the pointers in its init (`move.l #font,$7cd8a` / `#half,$7cd8e`):
  STEFC 0x27EC4 / 0x2A844, BASEBALL 0x36178 / 0x38AF8, EDEFC 0x46852 / 0x491D2 (PRG addresses; file = PRG - 0xA000).
The full font (332 glyphs) is identical in the three modules; the half font holds only 42 katakana (0x30..0x59).
Player names: 300 x 6-byte fields (no terminator), STEFC file 0x21A8C, BASEBALL 0x2EE98, EDEFC 0x3F472 (identical copies) -> names_jp.tsv.
In-game (BASEBALL) the glyphs are pre-rendered one by one into VRAM (code list at PRG 0x16B08) and the labels
(今日の成績, 守備, 打率, 本塁打, 打点 ...) are tilemaps over that cache.

## Build
    python3 tools/build.py [patch_module ...]   # -> build/disc/Pro Yakyuu Super League CD (English).cue/.bin
    DISC="build/disc/Pro Yakyuu Super League CD (English).cue" tools/run.sh NAME 'load work/boot.sav; ...'
tools/lz.py compress() = optimal parse, round-trips every block and is ~2% smaller than the originals.
tools/disc.py: ISO file table + Disc.read/write (sizes must not change). tools/rebuild_bin.py: EDC/ECC.
    tools/release.sh   # -> build/pro-yakyuu-super-league-cd-en.zip: patches/Track 01.xdelta + apply.sh/.bat + README
Only track 01 changes (21975 sectors). The patch targets the Redump-style split set (chdman extractcd -sb gives the
same files); original Track 01 SHA-1 b4b130de81d2598ef1211d1061548844ac0177fa. Release files live in patch/.

## Screens seen so far
Graphics text (compressed tilesets, STEFC): main menu 選手名鑑, NEW GAME (ペナントレース, エキシビジョン, 試合数),
チームセレクト, ホーム球場セレクト, モードセレクト (DH制, 延長 10回まで, 守備), schedule (セ・リーグ日程表, 選手データ,
設定変更, 順位データ), lineup headers (先発オーダー, 交代, データ, 決定), loading box (只今 読み込み中です...).
Font text: player names (lineup, directory, scoreboard, batter card), positions (捕 内 外 投), player card labels
(左投左打, 試合 投回 責点 奪三, 防御率 勝 負 Ｓ 勝率, 球速 左変化 ... 守備力), in-game batter card.
Already English: CONTINUE / NEW GAME, PLAY / SIMULATION / AUTOPLAY / JUMP, MANUAL, HUD POS / AV / HR.
Save states: mode.sav (stadium select), play1.sav (lineup, PLAY mode), game1.sav (first pitch), pd.sav.

## Player names (tools/names_patch.py, names_en.tsv) — done 2026-12-07
`python3 tools/build.py` (default patch list = names_patch). names_en.tsv: index, Japanese, English (<= 12 of
A-Z . ' space). Team order of the 300 entries (25 each): Carp, Dragons, Swallows, Giants, Whales, Tigers, Lions,
Buffaloes, BlueWave, Fighters, Hawks, Marines. Same-team duplicates get an initial, as the Japanese did.
- Narrow caps font, 4 px per letter (3x7 letters stretched to 11 rows): a half-width code = 2 letters, a full code = 4.
- The zero runs after code in the modules are BUFFERS (glyph-cache render buffers, lea'd pc-relative), even when they
  stay zero in a short play test: never put data there without checking references.
- So the half-font pointer (`move.l #x,$7cd8e` at file 0xBA / 0x112 / 0x82) now points at full-font slot 0x20: half
  code c = kanji slot 0x20 + (c - 0x30) // 2. Codes are used only where the slot is a kanji that just names used
  (not in any glyph-cache list, tools/cachelists.py). 159/194 pair codes used, 0 quads (87 free kanji slots left).
- EDEFC (loaded by BASEBALL, probably season end: point distribution screen) gets the same patch but was not seen
  in the emulator yet.
Patched-disc save states: work/p_menu.sav, p_sched.sav, p_lineup.sav.

## Labels (tools/labels.py, in the default build)
- Font labels are glyph-cache lists drawn in *compact mode* (renderer d1 bit 8; model in tools/compact.py: 16 rows ->
  14, 16 px -> 12, drawn 2 px right / 1 down; reachable cell area x 2..13, y 1..14). Label glyphs are designed through
  compact.design(), else letters lose columns. Each cached glyph = 2 letters ("pairs"), drawn into kanji slots only
  the Japanese names used (top of names_patch.free_quads()).
- Position kanji 捕内外投 are redrawn in place in all three modules as C / IF / OF / P (every position display).
- Map kinds handled: byte maps [w][h] (STEFC cards/menus), word tilemaps (BASEBALL batter card 0x16B5C 18x11,
  12x1 maps at 0x16F94..), table maps [attr][w-1]+2 rows and leader maps [attr]+2 rows (STEFC 0x16028, 0x16A86),
  glyph-word tables (at-bat results 0x16F22, 10 x 3), fixed-length font strings (in-match menus 0x17E1C.., 0x182C8..,
  relief header 0x1D334), code patches (pinch-hit header -> string renderer 0x17E34, as the relief header does).
- Done: player card (STEFC + BASEBALL copy), roster/players header (+ データ variant), lineup positions, in-match menus
  (offense + defense), SIMULATION order menus (HIT R/HIT L/POWER/TAKE/BUNT/STEAL, PITCHOUT/CAREFUL/HOLD RNR/
  FASTBALL/CONSERVE, OK), relief / sub def (+ FIELD/ARM/SPEED panel) / position / stats headers, batter card + TODAY +
  at-bat results, pinch-hit header, pinch-run screen ("RUN", "1B RUNNR"), standings / W-L table / 8 leader boards,
  優勝 mark (TITLE), EDEFC post-game gains (MEET..RECOV).
- UNVERIFIED on screen: runner-select popup BASEBALL 0x1E58A (not reached in SIMULATION; another flow), EDEFC sprite
  message 0x3B206 (YOU STILL HAVE  POINTS / TO SPEND; sprite list 0x3C34E), 優勝 mark.
- '*' list entries are letter carriers filled by fill_letters() from pairs other strings need anyway (81/87 slots).
- Font-free leftovers are graphics: 交代 データ 決定 終了 先発オーダー 規定打席 四死球 出塁率 防御率 ゲーム差 本塁打 今日の成果
  必要 あと, scoreboard 回/オモテ/ウラ etc.
- states.sh rebuilds every patched-disc state (menu, schedule, lineup, roster, match, defense menu, offense menu found
  by search; module RAM bytes change the RNG, so fixed input counts don't reach the same moment across builds).

## Menu graphics (tools/gfxlabels.py, in the default build after labels)
- Tile blocks are LZSS (tools/lz.py); tools/blocks.py lists `lea src,a0 / movea #vram,a1 / jsr $710a` loads. Word RAM
  addresses map to the module file: STEFC +0x52000, BASEBALL +0x26000 (sub 0xC0000). Save states hold PRG/Word RAM, so
  after a build run tools/states.sh (and re-make any hand-made state) before checking a screen.
- Finding a label: dump VRAM on the screen, tools/nt.py for the tile numbers, tools/gfxsrc.py (block of a tile) or
  tools/findblock.py (brute force, also blocks not loaded by a jsr), tools/findnt.py (compressed nametable blocks,
  byte or word mode), tools/sprites.py, tools/sheetimg.py (a block as an image). Text drawn by the renderer (4 tiles a
  glyph, e.g. the VS banner, ゲーム差) is a font string -> labels.py STRINGS / HALF_STRINGS, not graphics.
- Three ways to replace a label, all recompressing in place (room = the original packed size):
  BLOCKS (byte maps re-pointed into a pool of the maps' own tiles), PAINT (in place: English drawn into the tiles the
  label shows, conflicts between shared tiles asserted; '+box' keeps a button's 1 px frame), REMAP (map cells, in a
  compressed nametable, raw word maps or byte maps, re-pointed to new tiles from a pool of blank/freed tiles).
- Styles (tools/gfxfont.py): big (outlined, like the game's NEW GAME), bold, thin (5x7), tiny (3x7, name font), small
  (8 px line with shadow).
- Done: NEW GAME (PENNANT RACE / EXHIBITION / GAMES), main menu PLAYERS, TEAM SELECT, HOME PARK SELECT, MODE SELECT
  (DH, EXTRA n INN, FIELD), schedule (SE/PA SCHEDULE, PLAYER DATA / RANKING DATA / SETTINGS, 試合目 blank -> NEXT n),
  lineup (STARTING LINEUP, SUBS / DATA / OK buttons, both states, also the in-match copies), stat labels HR / OBP / ERA
  / MIN PA / BB (cards, leader boards), EXIT buttons (STEFC 4378a, EDEFC), post-game GAINS / COST / LEFT, scoreboard
  n TOP / BOT, VS banner mode names (SEASON / EXHIBITION / JAPAN SERIES), GB, MAGIC.
- Post-game (EDEFC): standings (REMAP of map 30882 on glyph sheet 2f146: 1 GAMES / STANDINGS, W L T PCT GB; the
  league glyphs セ/パ painted SE/PA in 2dbd8, also in EDDEMO 4c90c), newscast board word maps (GAMES TODAY /
  TOMORROW / IN TWO DAYS, JAPAN SERIES). REMAP 'blank' gives a screen's empty cell word when tile 0 is not blank.
- Game result / season end (EDEFC word maps on sheet 2f146, one REMAP with 'blank_tile' 4ff): n GAME, W L T, W L S,
  n HR, MAGIC, CHAMPS (standings GB column), TITLE WINNERS / BATTING / PITCHING, BEST AVG, HOME RUNS, RBI, STEALS,
  BEST ERA, WINS, STRIKEOUTS, SAVES, ETC; boxed W / L / HR marks painted. Labels use the 'cell' style (thin letters one
  per 8 px cell) so letters share tiles: 40/52 tiles instead of 149.
- Japan Series: team select header (STEFC 1d528, 3 tile rows), schedule header (byte map STEFC 98fe in the schedule
  REMAP; the pennant SCHEDULE remap had freed its tiles and garbled it), loading dialog with Sonic (STEFC map 1cbf4,
  NOW LOADING / PLEASE WAIT...; shown before Japan Series games), TRAVEL DAY... (移動日 sprites, STEFC block 0af90
  tiles 400-4bf: 3 fade-in frames of 4 column-major 32 x 32 sprites). The ending (EDDEMO) credits are already English.
- Reaching the Japan Series: after the pennant poke, GAINS exit poke, CONTINUE. Switch to JUMP (schedule: up, C =
  SETTINGS; down to JUMP, C; START leaves) to play a game in seconds. The series winner comes from the per-game
  results, not the 0x7D478 pair table, so play it out (a different wait before starting changes the result).
  Newscast and travel screens are STEFC, so a state there holds the old STEFC: replay from a match state.
- Reaching the season end: sub 0x7E8E0/1 = games played per league (poke 1e1e on the schedule screen), head-to-head
  table at sub 0x7D478 (15 team pairs x W/L/T; pair index table EDEFC 0x3D682, bit 7 = swapped), standings 0x7D4B4
  are re-summed from it by EDEFC. Poke C's pairs 0-4 wins before the post-game standings to win the pennant.
- Unverified on screen: PA SCHEDULE, COST / LEFT (PLAY-mode points screen), BEST AVG / BEST ERA / SAVES (rate titles
  need qualifiers), EDDEMO SE/PA.
- Left as art: title logo プロ野球, stadium signage katakana (BASEBALL sheet 46000 rows c-e), the 広島 優勝 newspaper
  photo after winning the pennant, the 日本一 newspaper photo after the Japan Series.
- Font pair slots are full (87/87): new font-string text must reuse existing pairs (labels.PAIRS).

## Save / load screens (tools/bkupchr.py) and boot license (tools/license.py)
- Graphics are BKUPCHR.BIN (raw tiles 0x000-0x5ff to VRAM 0). STEFC (load, CONTINUE) reads the disc file; EDEFC (save)
  unpacks its OWN LZSS copy at EDEFC 0x36526 (same tiles except 0x400-0x4ff) - both are patched.
- Messages: 19 records, 32 x 4 cells (two 16 px lines), at EDEFC 0x3A464 / STEFC 0x1A678 + n * 0x100 (drawn by EDEFC
  0x3EBB6 via a 0x2004 header), plus STEFC map 0x1A320 (初期化されていません). Rewritten with an 8 x 16 font (5x7 doubled)
  in the kana/kanji tiles only messages used. Images painted: SAVE / LOAD, FORMAT (3 states), device title bars (3
  states), file list 試合目 -> GAME. The box after GAINS (EDEFC compressed map 3A01C): SAVE / CONTINUE.
- Reaching them: the GAINS EXIT is refused in AUTOPLAY (check at EDEFC 0x3B94A); in RAM `poke s 3b956 4e71; poke s
  3abd1 0e; tap c` gets to the save box. Backup RAM is NOT in save states (only in the running process), so save,
  `reset; wait 600; tap start 100; tap start 2400; tap start 300 x3`, CONTINUE in one headless run.
- Boot license screen: tiles and map are LZSS blocks in the system area (ISO 0x49DC, 0x5306; not a file), patched in
  disc.iso directly. headless: CDLOG=1 prints every data sector read (patched into ext/gpgx cdd.c).
- Font pair slots are full (87/87): new font-string text must reuse existing pairs (labels.PAIRS).
