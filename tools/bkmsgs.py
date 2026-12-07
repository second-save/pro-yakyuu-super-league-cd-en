"""bkmsgs.py -- save/load screen messages: raw 32-cell x 2-row word maps (no header) whose bottom row is the top row
+ 0x10 per cell, tiles in the BKUPCHR kana area (0x100-0x2ff). Prints module, file offset, top-row tiles."""
import sys

def scan(m):
    d = open(f'work/fs/{m}.BIN', 'rb').read(); out = []; i = 0
    while i + 128 <= len(d):
        top = [int.from_bytes(d[i + 2 * k:i + 2 * k + 2], 'big') for k in range(32)]
        bot = [int.from_bytes(d[i + 64 + 2 * k:i + 66 + 2 * k], 'big') for k in range(32)]
        nz = [(a, b) for a, b in zip(top, bot) if a or b]
        if len(nz) >= 4 and all(0x100 <= (a & 0x7ff) < 0x300 and b == a + 0x10 for a, b in nz):
            out.append((i, top)); i += 128; continue
        i += 2
    return out

if __name__ == '__main__':
    for m in sys.argv[1:] or ['EDEFC', 'STEFC']:
        for i, top in scan(m): print(m, hex(i), ' '.join('%03x' % (t & 0x7ff) if t else '...' for t in top))
