"""Save / load screens (EDEFC saves after a game, STEFC loads on CONTINUE). Their graphics are BKUPCHR.BIN, raw
tiles loaded to VRAM tile 0, so labels are repainted in place:
- headers SAVE / LOAD, the FORMAT buttons (3 colour states), the two device title bars (3 states each), and the
  file list's 試合目.
  STEFC (load) reads the disc file; EDEFC (save) unpacks its own LZSS copy (EDEFC_COPY, tiles 0x000-0x5ff, the same
  as the file except 0x400-0x4ff), so the edited tiles 0x000-0x3ff are copied into it and it is recompressed.
- messages: 19 records of 32 x 4 cells (two 16 px lines) at MSG_BASE + n * 0x100 in both modules (drawn by e.g. EDEFC
  0x3EBB6), plus one header map in STEFC. They are rewritten with an 8 x 16 font (5x7 caps doubled in height) whose
  tiles take the kana / kanji tiles only these messages used."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from gfxlabels import paint_image, tile_bytes, recompress
from lz import decompress
from labels import F5

EDEFC_COPY = 0x36526
MSG_BASE = {'EDEFC': 0x3a464, 'STEFC': 0x1a678}
MESSAGES = [   # (line 1, line 2), max 32 chars each
    ('SAVE THE GAME?', ''),
    ('SAVE TO WHICH FILE?', ''),
    ('A NEW FILE WILL BE CREATED.', 'OK? (99 BLOCKS NEEDED)'),
    ('THE OLD DATA WILL BE ERASED.', 'OK?'),
    ('NOT ENOUGH FREE SPACE.', ''),
    ('THE RAM WILL BE FORMATTED.', 'OK?'),
    ('FORMAT COMPLETE.', ''),
    ('THE BACKUP RAM CARTRIDGE', 'CANNOT BE USED.'),
    ('THE INTERNAL BACKUP RAM', 'CANNOT BE USED.'),
    ('SAVE COMPLETE.', ''),
    ('COULD NOT SAVE TO THE', 'BACKUP RAM CARTRIDGE.'),
    ('COULD NOT SAVE TO THE', 'INTERNAL BACKUP RAM.'),
    ('LOAD WHICH FILE?', ''),
    ('THE DATA IS CORRUPTED.', ''),
    ('YOU CANNOT SAVE NOW.', 'CONTINUE THE GAME?'),
    ('FORMAT WHICH ONE?', ''),
    ('THE RAM WILL BE FORMATTED.', 'OK?'),
    ('FORMAT COMPLETE.', 'CONTINUE THE GAME?'),
    ('CONTINUE THE GAME?', ''),
]
BOX_NT = 0x3a01c   # EDEFC compressed plane-B map of the box after GAINS: セーブ / 次の試合
BOX_TEXT = [(8, 11, 16, 'SAVE'), (12, 17, 8, 'CONTINUE')]   # (col, row, width, text) on blank 0x0501 cells; the cursor frame spans cols 11-20
HEADER_MAPS = [('STEFC', 0x1a320, 'NOT FORMATTED.')]   # [w][h=2] + words, 初期化されていません。

def run(a, n): return list(range(a, a + n))
IMAGES = [   # (top-row tiles; bottom row = +0x10, text, style, (bg, fill, edge))
    ([0xc0 + i for i in range(6)], 'SAVE', 'bold', (0, 0xF, 0)),             # セーブ
    ([0xaa + i for i in range(6)], 'LOAD', 'bold', (0, 0xF, 0)),             # ロード
    (run(0x20, 10), 'FORMAT', 'bold', (0xD, 7, 0)),                          # 初期化, 3 states
    (run(0x60, 10), 'FORMAT', 'bold', (2, 7, 0)),
    (run(0xa0, 10), 'FORMAT', 'bold', (0xA, 7, 0)),
    (run(0x2aa, 6) + run(0x2c0, 16), 'INTERNAL BACKUP RAM', 'bold', (3, 0xF, 0xE)),   # 内蔵バックアップRAM
    (run(0x38a, 6) + run(0x3a0, 16), 'INTERNAL BACKUP RAM', 'bold', (2, 0xF, 0xE)),
    (run(0x32a, 6) + run(0x340, 16), 'INTERNAL BACKUP RAM', 'bold', (0xA, 0xF, 0xE)),
    (run(0x280, 16) + run(0x2a0, 10), 'BACKUP RAM CARTRIDGE', 'bold', (3, 0xF, 0xE)),  # バックアップRAMカートリッジ
    (run(0x360, 16) + run(0x380, 10), 'BACKUP RAM CARTRIDGE', 'bold', (2, 0xF, 0xE)),
    (run(0x300, 16) + run(0x320, 10), 'BACKUP RAM CARTRIDGE', 'bold', (0xA, 0xF, 0xE)),
    (run(0x260, 6), ' GAME', 'bold', (0, 0xF, 0)),                             # 試合目 in "2試合目/ 30"
]
EXTRA = {'?': ['.###.', '#...#', '....#', '..##.', '..#..', '.....', '..#..'],
         '(': ['...#.', '..#..', '.#...', '.#...', '.#...', '..#..', '...#.'],
         ')': ['.#...', '..#..', '...#.', '...#.', '...#.', '..#..', '.#...'],
         '9': ['.###.', '#...#', '#...#', '.####', '....#', '...#.', '.##..'],
         '.': ['.....', '.....', '.....', '.....', '.....', '.##..', '.##..']}
FONT = {**F5, **EXTRA}
KEEP = set(range(0x1e0, 0x200))   # UNFORMAT and R A M letters, used by other maps


def glyph(ch):
    """8 x 16 image, 5x7 caps doubled in height at x 1, y 1, colour F on 0"""
    img = [[0] * 8 for _ in range(16)]
    for y, r in enumerate(FONT[ch]):
        for x, c in enumerate(r):
            if c == '#': img[1 + 2 * y][1 + x] = img[2 + 2 * y][1 + x] = 0xF
    return img


def map_tiles(d, o, w, h):
    return [int.from_bytes(d[o + 2 * k:o + 2 * k + 2], 'big') & 0x7ff for k in range(w * h)]


def free_tiles(mods):
    """kana / kanji tiles (0x100-0x25f) used only by the messages"""
    import bkmaps
    msg, other = set(), set()
    for m, d in mods.items():
        if m in MSG_BASE:
            for n in range(len(MESSAGES)): msg |= set(map_tiles(d, MSG_BASE[m] + n * 0x100, 32, 4))
        for hm, o, _ in HEADER_MAPS:
            if hm == m: msg |= set(map_tiles(d, o + 2, d[o], d[o + 1]))
    for m in mods:
        for i, w, top, _ in bkmaps.scan(m):
            if (m, i) not in {(hm, o) for hm, o, _ in HEADER_MAPS}: other |= set(top) | {t + 0x10 for t in top if t}
    return sorted(t for t in msg if 0x100 <= t < 0x260 and t not in other and t not in KEEP)


def apply(disc):
    b = bytearray(disc.read('BKUPCHR.BIN'))
    mods = {m: bytearray(disc.read(m + '.BIN')) for m in ('EDEFC', 'STEFC')}
    for tiles, text, style, colours in IMAGES:
        img = paint_image(text, style, 'c', colours, 8 * len(tiles))
        for i, t in enumerate(tiles):
            b[t * 32:t * 32 + 32] = tile_bytes(img, i, 0); b[(t + 0x10) * 32:(t + 0x10) * 32 + 32] = tile_bytes(img, i, 1)
    pool = free_tiles(mods)
    chars = sorted({c for l in MESSAGES for t in l for c in t} | {c for *_, t in HEADER_MAPS for c in t} | {c for *_, t in BOX_TEXT for c in t})
    got = {bytes(32): 0}; cells = {}
    for ch in chars:
        img = glyph(ch); cell = []
        for half in (0, 1):
            t = tile_bytes(img, 0, half)
            if t not in got:
                got[t] = pool.pop(0); b[got[t] * 32:got[t] * 32 + 32] = t
            cell.append(got[t])
        cells[ch] = cell
    def line_words(text, w):
        assert len(text) <= w, text
        x0 = (w - len(text)) // 2; top = [0] * w; bot = [0] * w
        for i, ch in enumerate(text): top[x0 + i], bot[x0 + i] = cells[ch]
        return top + bot
    for m, d in mods.items():
        for n, lines in enumerate(MESSAGES):
            words = line_words(lines[0], 32) + line_words(lines[1], 32)
            o = MSG_BASE[m] + n * 0x100
            d[o:o + 256] = b''.join(x.to_bytes(2, 'big') for x in words)
        for hm, o, text in HEADER_MAPS:
            if hm == m:
                words = line_words(text, d[o]); d[o + 2:o + 2 + 2 * len(words)] = b''.join(x.to_bytes(2, 'big') for x in words)
        if m == 'EDEFC':
            nt = bytearray(decompress(d, BOX_NT)[0])
            for x0, y0, w, text in BOX_TEXT:
                words = line_words(text, w)
                for y in range(2):
                    for x in range(w):
                        o = ((y0 + y) * 64 + x0 + x) * 2; nt[o:o + 2] = (words[y * w + x] or 0x0501).to_bytes(2, 'big')
            print('bkupchr: save box map %d/%d bytes' % recompress(d, BOX_NT, nt, 'save box', 'EDEFC'))
            raw = bytearray(decompress(d, EDEFC_COPY)[0]); raw[:0x8000] = b[:0x8000]
            print('bkupchr: EDEFC copy %d/%d bytes' % recompress(d, EDEFC_COPY, raw, 'BKUPCHR copy', 'EDEFC'))
        disc.write(m + '.BIN', bytes(d))
    disc.write('BKUPCHR.BIN', bytes(b))
    print('bkupchr: %d glyph tiles, %d pool tiles left' % (len(got) - 1, len(pool)))
