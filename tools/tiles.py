"""tiles.py file out.png [offset] [count] [width_tiles] -- render Mega Drive 4bpp 8x8 tiles as grey."""
import sys
from PIL import Image
f, out = sys.argv[1], sys.argv[2]
off = int(sys.argv[3], 0) if len(sys.argv) > 3 else 0
d = open(f, 'rb').read()[off:]
n = min(int(sys.argv[4], 0) if len(sys.argv) > 4 else 1 << 30, len(d) // 32)
w = int(sys.argv[5]) if len(sys.argv) > 5 else 32
im = Image.new('L', (w * 8, (n + w - 1) // w * 8))
px = im.load()
for t in range(n):
    b = d[t * 32:t * 32 + 32]
    for y in range(8):
        for x in range(8):
            v = b[y * 4 + x // 2]
            v = v >> 4 if x % 2 == 0 else v & 15
            px[t % w * 8 + x, t // w * 8 + y] = v * 17
im.save(out)
