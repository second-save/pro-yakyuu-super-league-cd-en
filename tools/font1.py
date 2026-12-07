"""font1.py file out.png [offset] [count] [w] [h] -- render 1bpp glyphs (w px wide (8|16), h rows, row-major)."""
import sys
from PIL import Image
d = open(sys.argv[1], 'rb').read(); off = int(sys.argv[3], 0) if len(sys.argv) > 3 else 0
n = int(sys.argv[4], 0) if len(sys.argv) > 4 else 1024
gw = int(sys.argv[5]) if len(sys.argv) > 5 else 16; gh = int(sys.argv[6]) if len(sys.argv) > 6 else 16
bpr = gw // 8; size = bpr * gh; cols = 32
n = min(n, (len(d) - off) // size)
im = Image.new('L', (cols * (gw + 1), (n + cols - 1) // cols * (gh + 1)), 80)
for g in range(n):
    b = d[off + g * size: off + (g + 1) * size]
    for y in range(gh):
        for x in range(gw):
            if b[y * bpr + x // 8] >> (7 - x % 8) & 1:
                im.putpixel((g % cols * (gw + 1) + x, g // cols * (gh + 1) + y), 255)
im.save(sys.argv[2])
