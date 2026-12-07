"""bkmaps.py [MODULE..] -- word maps [w][h=2] whose 2nd row is the 1st + 0x10 per cell (BKUPCHR images, tiles < 0x600):
the save / load screen labels. Prints module, file offset, width, first-row tiles (& 0x7ff), attribute."""
import sys
MODS = sys.argv[1:] or ['STEFC', 'EDEFC', 'BASEBALL']


def scan(m):
    d = open(f'work/fs/{m}.BIN', 'rb').read(); out = []
    for i in range(0, len(d) - 8, 2):
        w, h = d[i], d[i + 1]
        if not (2 <= w <= 40 and h == 2): continue
        ws = [int.from_bytes(d[i + 2 + 2 * k:i + 4 + 2 * k], 'big') for k in range(2 * w)]
        top, bot = ws[:w], ws[w:]
        if any((t & 0x7ff) >= 0x600 for t in ws): continue
        pairs = [(a, b) for a, b in zip(top, bot) if a or b]
        if len(pairs) < 2 or not all((b & 0x7ff) == (a & 0x7ff) + 0x10 for a, b in pairs): continue
        out.append((i, w, [t & 0x7ff for t in top], top[0] & 0xf800 if top[0] else pairs[0][0] & 0xf800))
    return out


if __name__ == '__main__':
    for m in MODS:
        for i, w, top, attr in scan(m): print(m, hex(i), w, ' '.join('%03x' % t for t in top), hex(attr))
