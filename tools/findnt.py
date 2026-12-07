"""findnt.py MODULE VRAMDUMP PLANE Y X W -- compressed word blocks in the module whose output holds the W nametable words
at (X, Y) of PLANE (hex VRAM address); prints block offset, word index of the match (-> cell x, y), sizes."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lz import decompress
m, vf, plane, y, x, w = sys.argv[1], sys.argv[2], int(sys.argv[3], 16), *map(int, sys.argv[4:7])
d = open(f'work/fs/{m}.BIN', 'rb').read(); v = open(vf, 'rb').read()
row = v[plane + (y * 64 + x) * 2:plane + (y * 64 + x + w) * 2]
for o in range(0, len(d) - 4, 2):
    h = d[o] | d[o + 1] << 8
    if not 0x100 <= (h & 0x7fff) + 1 <= 0x2000: continue
    try: raw, end = decompress(d, o)
    except Exception: continue
    k = raw.find(row)
    if k >= 0 and k % 2 == 0: print(f'block {o:05x} word {k // 2:x} (x {k // 2 % 64}, y {k // 128}) raw {len(raw):x} packed {end - o:x}')
