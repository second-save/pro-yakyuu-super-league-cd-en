"""Boot license screen (このゲームはプロ野球12球団から… / 公式野球記録使用). Its tiles and plane-B map are LZSS blocks
in the system area (ISO sectors 0-15, loaded by the BIOS, not a file): TILES at ISO 0x49DC (VRAM tile 0), MAP at
0x5306 (64 x 32 words). The Japanese lines are cleared and English is written with the 5x7 font, one 8 px tile row
per line, into the tiles only that text used. The SEGA logo and IBM BIS cells are kept."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lz import decompress, compress
from labels import F5

TILES, MAP = 0x49dc, 0x5306
BLANK = 0x0010
JP_CELLS = [(7, 6, 30), (8, 6, 30), (11, 4, 32), (12, 4, 32), (15, 4, 12), (16, 4, 12), (21, 15, 16), (22, 15, 16)]  # (row, col, n)
LINES = [   # (row, first col, width in cells, text[, y offset]): centred in the given cells; an offset spans two rows
    (7, 2, 36, 'THIS GAME USES TEAM AND PLAYER NAMES'),
    (9, 2, 36, 'UNDER LICENSE FROM THE 12 TEAMS OF'),
    (11, 2, 36, 'JAPANESE PROFESSIONAL BASEBALL.'),
    (21, 15, 17, 'OFFICIAL RECORDS USED', 4),   # after the IBM BIS graphic, centred on its 16 px
]
BG, FG = 1, 0xF


def line_tiles(text, w, y0=0):
    """tiles (32 bytes each) of one line, 6 px per letter, centred: w per tile row, 1 row (2 if y0 > 1)"""
    H = 16 if y0 > 1 else 8; W = 8 * w; img = [[BG] * W for _ in range(H)]
    x0 = (W - (6 * len(text) - 1)) // 2; assert x0 >= 0, text
    for n, ch in enumerate(text):
        for y, r in enumerate(F5[ch]):
            for x, c in enumerate(r):
                if c == '#': img[y0 + y][x0 + 6 * n + x] = FG
    return [bytes((img[8 * ty + y][8 * t + x] << 4) | img[8 * ty + y][8 * t + x + 1] for y in range(8) for x in range(0, 8, 2))
            for ty in range(H // 8) for t in range(w)]


def apply(disc):
    iso = disc.iso
    raw = bytearray(decompress(iso, TILES)[0]); nt = bytearray(decompress(iso, MAP)[0])
    word = lambda r, c: int.from_bytes(nt[(r * 64 + c) * 2:][:2], 'big')
    def put(r, c, w): nt[(r * 64 + c) * 2:(r * 64 + c) * 2 + 2] = w.to_bytes(2, 'big')
    jp = {(r, c0 + i) for r, c0, n in JP_CELLS for i in range(n)}
    kept = {word(r, c) & 0x7ff for r in range(32) for c in range(64) if (r, c) not in jp}
    pool = sorted({word(r, c) & 0x7ff for r, c in jp} - kept)
    for r, c in jp: put(r, c, BLANK)
    got = {bytes([BG * 17]) * 32: BLANK}
    for r, c0, w, text, *y0 in LINES:
        for i, t in enumerate(line_tiles(text, w, *y0)):
            if t not in got:
                got[t] = pool.pop(0); raw[got[t] * 32:got[t] * 32 + 32] = t
            put(r + i // w, c0 + i % w, got[t])
    for o, data, what in ((TILES, raw, 'tiles'), (MAP, nt, 'map')):
        old = decompress(iso, o)[1] - o
        new = compress(bytes(data), word=bool(iso[o + 1] & 0x80))
        assert len(new) <= old, 'license %s grows: %d > %d' % (what, len(new), old)
        iso[o:o + len(new)] = new
        print('license %s: %d/%d bytes' % (what, len(new), old))
    print('license: %d pool tiles left' % len(pool))
