"""mapscan.py MODULE START [END] -- walk consecutive byte tilemaps ([w][h][w*h tile bytes], tile = base + byte) and
show each with the cache glyphs it uses: per column the glyph char and its half (L/R); '.' = blank (0xF3), '?' other."""
import sys
sys.path.insert(0, 'tools')
from charmap import FULL
from cachelists import lists
m = sys.argv[1]; a = int(sys.argv[2], 16); end = int(sys.argv[3], 16) if len(sys.argv) > 3 else a + 0x100
d = open(f'work/fs/{m}.BIN', 'rb').read()
LISTS = {int(x, 16): int(y, 16) for x, y in (s.split(':') for s in sys.argv[4:])}   # list PRG addr : first tile byte
glyph = {}
for la, n, cs in lists(m):
    if la in LISTS:
        for k, c in enumerate(cs): glyph[LISTS[la] + 4 * k] = FULL[c]
def col(b, top):
    for base, ch in glyph.items():
        if base <= b < base + 4: return ch + 'LR'[(b - base) & 1]
    return ' .' if b == 0xF3 else '?%02x' % b
while a < end:
    w, h = d[a], d[a + 1]
    if not (0 < w <= 40 and 0 < h <= 12): print(hex(a), 'stop', d[a:a + 8].hex()); break
    rows = [d[a + 2 + r * w:a + 2 + (r + 1) * w] for r in range(h)]
    print(hex(a), f'{w}x{h}', ' '.join(col(b, True) for b in rows[0]))
    a += 2 + w * h
