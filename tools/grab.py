"""grab.py VRAMDUMP PLANE X Y W H -- tile grid of a nametable rectangle as a Python literal (for gfxlabels PAINT)."""
import sys
v = open(sys.argv[1], 'rb').read(); plane, x0, y0, w, h = int(sys.argv[2], 16), *map(int, sys.argv[3:7])
rows = []
for y in range(y0, y0 + h):
    r = [int.from_bytes(v[plane + (y * 64 + x) * 2:][:2], 'big') for x in range(x0, x0 + w)]
    assert not any(e & 0x1800 for e in r), 'flipped tiles'
    rows.append(' '.join('%03x' % (e & 0x7ff) for e in r))
print(repr(' / '.join(rows)))
