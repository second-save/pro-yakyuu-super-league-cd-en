"""sprites.py VRAMDUMP [SAT] -- list the sprite table (default SAT 0xF400): index, x, y, size, tile, palette."""
import sys
v = open(sys.argv[1], 'rb').read(); sat = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0xF400
n = 0
for _ in range(80):
    e = v[sat + n * 8:sat + n * 8 + 8]
    y = (int.from_bytes(e[0:2], 'big') & 0x3ff) - 128; s = e[2]; link = e[3] & 0x7f
    a = int.from_bytes(e[4:6], 'big'); x = (int.from_bytes(e[6:8], 'big') & 0x1ff) - 128
    print(f'{n:2} x={x:4} y={y:4} {(s >> 2 & 3) + 1}x{(s & 3) + 1} tile={a & 0x7ff:03x} pal={a >> 13 & 3}{" hf" if a & 0x800 else ""}')
    if not link: break
    n = link
