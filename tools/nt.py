"""nt.py vram base [w h] -- print a 64-wide nametable (tile index & 0x7ff, '...' for 0)."""
import sys
d = open(sys.argv[1], 'rb').read(); base = int(sys.argv[2], 16)
w = int(sys.argv[3]) if len(sys.argv) > 3 else 40; h = int(sys.argv[4]) if len(sys.argv) > 4 else 28
for y in range(h):
    row = [int.from_bytes(d[base + (y * 64 + x) * 2:][:2], 'big') for x in range(w)]
    print('%2d ' % y + ' '.join('%03x' % (v & 0x7ff) if v & 0x7ff else '...' for v in row))
