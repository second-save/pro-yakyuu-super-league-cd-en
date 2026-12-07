"""findmaps.py module vram [vram ...] -- nametable runs of glyph-cache tiles (0x300..0x3F3) on plane A, decoded with
the module's cache lists, and where the same bytes (tile - 0x300) sit in the module (label tilemaps)."""
import re, sys
sys.path.insert(0, 'tools')
from cachelists import lists
from charmap import FULL
m = sys.argv[1]; d = open(f'work/fs/{m}.BIN', 'rb').read()
for f in sys.argv[2:]:
    v = open(f, 'rb').read()
    print('==', f)
    for y in range(28):
        row = [int.from_bytes(v[0xC000 + (y * 64 + x) * 2:][:2], 'big') & 0x7FF for x in range(40)]
        x = 0
        while x < 40:
            if 0x300 <= row[x] <= 0x3F3:
                s = x
                while x < 40 and 0x300 <= row[x] <= 0x3F3: x += 1
                seg = bytes(t - 0x300 for t in row[s:x])
                if len(seg) >= 2 and seg.count(0xF3) < len(seg):
                    hits = [hex(h.start()) for h in re.finditer(re.escape(seg), d)]; hits = hits if len(hits) <= 4 else '%d hits' % len(hits)
                    print(f'  y={y:2} x={s:2} {seg.hex()} {hits}')
            else:
                x += 1
