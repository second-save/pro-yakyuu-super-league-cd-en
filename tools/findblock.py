"""findblock.py MODULE VRAMDUMP TILE [N] -- brute force: every offset in the module that LZSS-unpacks to data holding
the N (default 2) consecutive VRAM tiles from TILE on (tile aligned). Prints offset, tile index in the block, sizes."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lz import decompress
m, vf, t = sys.argv[1], sys.argv[2], int(sys.argv[3], 16); n = int(sys.argv[4]) if len(sys.argv) > 4 else 2
d = open(f'work/fs/{m}.BIN', 'rb').read(); v = open(vf, 'rb').read(); px = v[t * 32:(t + n) * 32]
for o in range(0, len(d) - 4, 2):
    h = d[o] | d[o + 1] << 8
    size = (h & 0x7fff) + 1 if h & 0x8000 else h + 1
    size = size * 2 if h & 0x8000 else size
    if size % 0x400 or not 0x400 <= size <= 0x10000: continue
    try: raw, end = decompress(d, o)
    except Exception: continue
    k = raw.find(px)
    if k >= 0 and k % 32 == 0: print(f'block {o:05x} tile {k // 32:03x} raw {len(raw):x} packed {end - o:x}')
