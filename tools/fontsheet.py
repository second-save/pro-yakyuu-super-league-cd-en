"""fontsheet.py file offset count out.png [first_code] -- 16x16 1bpp glyphs, 16 per row, 2x, row labels in hex."""
import sys
from PIL import Image, ImageDraw
d = open(sys.argv[1], 'rb').read(); off = int(sys.argv[2], 0); n = int(sys.argv[3], 0); first = int(sys.argv[5], 0) if len(sys.argv) > 5 else 0
S = 2; cw = 18 * S; rows = (n + 15) // 16
im = Image.new('L', (40 + 16 * cw, rows * cw), 60); dr = ImageDraw.Draw(im)
for g in range(n):
    b = d[off + g * 32: off + g * 32 + 32]; x0 = 40 + g % 16 * cw; y0 = g // 16 * cw
    if g % 16 == 0: dr.text((2, y0 + 10), '%03x' % (first + g), fill=255)
    for y in range(16):
        for x in range(16):
            if b[y * 2 + x // 8] >> (7 - x % 8) & 1: dr.rectangle([x0 + x * S, y0 + y * S, x0 + x * S + S - 1, y0 + y * S + S - 1], fill=255)
im.save(sys.argv[4])
