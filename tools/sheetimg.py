"""sheetimg.py MODULE BLOCK OUT.png [VRAMDUMP] -- unpacked tile block as a 16-wide grid image (3x), tile numbers in hex
along the edges; colours from the dump's CRAM palette 0 if given, else grey levels."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lz import decompress
from PIL import Image, ImageDraw
m, o, out = sys.argv[1], int(sys.argv[2], 16), sys.argv[3]
raw = decompress(open(f'work/fs/{m}.BIN', 'rb').read(), o)[0]; n = len(raw) // 32
rows = (n + 15) // 16; S = 3
im = Image.new('RGB', ((16 * 9 + 12) * S, (rows * 9 + 4) * S), (40, 0, 40)); dr = ImageDraw.Draw(im)
for t in range(n):
    ox, oy = 12 + (t % 16) * 9, 4 + (t // 16) * 9
    for y in range(8):
        for x in range(8):
            b = raw[t * 32 + y * 4 + x // 2]; c = b >> 4 if x % 2 == 0 else b & 15
            g = c * 17; dr.rectangle([(ox + x) * S, (oy + y) * S, (ox + x) * S + S - 1, (oy + y) * S + S - 1], fill=(g, g, g))
for r in range(rows): dr.text((0, (4 + r * 9) * S), '%x' % r, fill=(255, 255, 0))
im.save(out)
