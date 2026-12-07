"""findgfx.py MODULE BASE VRAM... -- nametable runs (plane A 0xC000, plane B 0xE000) of tiles BASE..BASE+0xFF and the byte
maps ([w][h] header + tile - BASE) in the module that start with that run."""
import re, sys
m, base = sys.argv[1], int(sys.argv[2], 16); d = open(f'work/fs/{m}.BIN', 'rb').read()
seen = set()
for f in sys.argv[3:]:
    v = open(f, 'rb').read(); print('==', f)
    for plane in (0xC000, 0xE000):
        for y in range(28):
            row = [int.from_bytes(v[plane + (y * 64 + x) * 2:][:2], 'big') & 0x7FF for x in range(40)]
            x = 0
            while x < 40:
                if base <= row[x] < base + 0x100:
                    s = x
                    while x < 40 and base <= row[x] < base + 0x100: x += 1
                    seg = bytes(t - base for t in row[s:x])
                    if len(seg) >= 2:
                        hits = [hex(h.start() - 2) for h in re.finditer(re.escape(seg), d) if d[h.start() - 2] == len(seg)]
                        key = (seg, tuple(hits))
                        if key not in seen: seen.add(key); print(f'  {plane:04x} y={y:2} x={s:2} w={len(seg):2} {seg.hex()} maps {hits[:4]}')
                else: x += 1
