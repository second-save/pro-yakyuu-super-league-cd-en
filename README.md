# Pro Yakyuu Super League CD — English patch (Mega CD)

English menus, screens and romanized player names for **プロ野球スーパーリーグCD** (*Pro Yakyuu Super League CD*,
Sega, 1992), the baseball game for the Mega CD.

![Match](docs/match.gif)

| Title | Main menu |
|---|---|
| ![Title](docs/title.png) | ![Main menu](docs/main_menu.png) |

| Lineup | In-game |
|---|---|
| ![Lineup](docs/lineup.png) | ![Batter card](docs/batter_card.png) |

## What's translated

- **Player names:** all 12 NPB rosters (1992, 300 players), romanized in a narrow font that fits the name field
  (surname, plus an initial when two team-mates share it).
- **All menus:** new game (pennant race / exhibition / games), team, home park and mode select, DH / extra innings /
  fielding options, schedules, lineup and substitutions, simulation-mode orders, player directory and player cards,
  standings and leader boards.
- **In-match:** batter card, scoreboard (TOP / BOT), runner and substitution menus, positions.
- **After the game:** results (W / L / S pitchers, home runs), ratings changes (GAINS), standings with magic number,
  the newscast board, season title winners, the save / continue box.
- **Save and load screens:** headers, device names, file list and every backup-RAM message.
- **Japan Series:** team select, schedule, loading dialog, travel day, game numbers.
- **Boot license screen.**

Umpire calls (STRIKE, BALL, OUT, SAFE, HOMERUN, GAME SET), the mode names (PLAY, SIMULATION, AUTOPLAY, JUMP) and the
ending credits were already in English. Left as art: the プロ野球 kanji in the title logo, stadium signs and the
newspaper photos after winning the pennant or the Japan Series.

Teams are shown by their one- or two-letter marks (G, S, T, C, W, D, …) as in the original. Titles needing
qualifiers (BEST AVG, BEST ERA, SAVES) are translated but were not seen in testing.

## Screenshots

| | |
|---|---|
| ![License screen](docs/license.png) | ![New game](docs/new_game.png) |
| ![Mode select](docs/mode_select.png) | ![Home park select](docs/home_park.png) |
| ![Schedule](docs/schedule.png) | ![Players](docs/players.png) |
| ![Player card](docs/player_card.png) | ![Leader boards](docs/leaders.png) |
| ![Game result](docs/result.png) | ![Gains](docs/gains.png) |
| ![Standings](docs/standings.png) | ![Newscast](docs/newscast.png) |
| ![Title winners](docs/title_winners.png) | ![Save screen](docs/save.png) |
| ![Japan Series schedule](docs/japan_series.png) | ![Loading](docs/loading.png) |

Captured in Genesis Plus GX (headless build, see below).

## Applying the patch

You need your own copy of the game as the Redump-style **cue/bin set** (23 tracks):

```
Pro Yakyuu Super League CD (Japan).cue
Pro Yakyuu Super League CD (Japan) (Track 01).bin
...
Pro Yakyuu Super League CD (Japan) (Track 23).bin
```

From a CHD, extract one file per track with MAME's chdman:

```
chdman extractcd -i game.chd -o "Pro Yakyuu Super League CD (Japan).cue" -sb
```

Download the patch zip from [Releases](../../releases). It contains one xdelta patch for track 01 (data);
the audio tracks and the .cue are copied unchanged.

- **macOS / Linux:** install xdelta3 (`brew install xdelta` or `apt install xdelta3`), then run
  `./apply.sh "/path/to/your/game folder"`.
- **Windows:** put `xdelta3.exe` next to `apply.bat`, then run `apply.bat "C:\path\to\your\game folder"`.
  Alternatively, apply `Track 01.xdelta` to the Track 01 .bin with Delta Patcher.

The patched game is written to `Pro Yakyuu Super League CD (English)/`. Open its `.cue` in your emulator.

SHA-1 of the original track the patch expects:

| Track | SHA-1 |
|---|---|
| Track 01 | `b4b130de81d2598ef1211d1061548844ac0177fa` |

## Building from source

Extract the original disc as a single bin, unpack its data track, then build:

```
chdman extractcd -i "Pro Yakyuu Super League CD (Japan).chd" -o work/disc.cue -ob work/disc.bin
python3 tools/extract.py   # work/t01.iso + work/fs/
python3 tools/build.py     # build/disc/Pro Yakyuu Super League CD (English).cue
tools/release.sh           # xdelta patch + zip (needs xdelta3)
```

The player names live in `names_en.tsv`. Labels, graphics and messages are in the patch modules
(`tools/names_patch.py`, `labels.py`, `gfxlabels.py`, `bkupchr.py`, `license.py`). Technical notes (modules,
LZSS compression, fonts, graphics locations, how to reach each screen): [NOTES.md](NOTES.md).

### Headless Genesis Plus GX

`headless/` is a small front end for Genesis Plus GX that runs the game with no window from a command script
(button presses, screenshots, save states, memory peeks / pokes / dumps, breakpoints on both 68000s).
`headless/build.sh` clones Genesis Plus GX into `ext/gpgx`, adds a sub-CPU execution hook and builds
`headless/gpgx-headless`. It needs a Mega CD BIOS (`bios_CD_J.bin`, not included) in the project folder.
`tools/play.sh NAME 'commands'` runs it; the commands are listed at the top of `headless/main.c`.

## License

The tools and patch scripts are MIT-licensed (see [LICENSE](LICENSE)). The game itself is © Sega; no game data is
included.
