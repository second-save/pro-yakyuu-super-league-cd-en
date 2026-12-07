"""gfxsrc.py MODULE VRAMDUMP TILE [TILE...] -- where a VRAM tile's pixels come from: a compressed block (tools/blocks.py:
file offset of the block, tile index inside its unpacked data) or raw bytes in the module."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from blocks import blocks
from lz import decompress

m, vf = sys.argv[1], sys.argv[2]
v = open(vf, 'rb').read(); d = open(f'work/fs/{m}.BIN', 'rb').read()
raws = {}
for c, o, vr, n, p in blocks(m):
    if o not in raws: raws[o] = (decompress(d, o)[0], vr)
for t in sys.argv[3:]:
    t = int(t, 16); px = v[t * 32:t * 32 + 32]
    hits = []
    for o, (raw, vr) in raws.items():
        k = raw.find(px)
        while k >= 0:
            if k % 32 == 0: hits.append(f'block {o:05x} tile {k // 32:03x}' + (' (= vram tile)' if vr is not None and vr // 32 + k // 32 == t else ''))
            k = raw.find(px, k + 1)
    if px == bytes(32): hits = ['(blank)']
    k = d.find(px)
    if k >= 0 and not hits: hits.append(f'raw file {k:05x}')
    print(f'{t:03x}', '; '.join(hits[:4]) or 'NOT FOUND')
