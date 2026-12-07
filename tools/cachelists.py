"""cachelists.py -- the per-screen glyph-cache lists (u16 font codes) drawn by each module's cache routine
(loop over jsr $7d6e): callers do `lea list(pc),a0; movea #vram,a1; move.w #count,d0; ...; jsr routine`."""
import re, sys
sys.path.insert(0, 'tools')
ROUTINE = {'STEFC': 0x12368, 'BASEBALL': 0x1732c, 'EDEFC': 0x3c4c4}


def lists(m, p=None):
    p = p or bytes(0xA000) + open(f'work/fs/{m}.BIN', 'rb').read()
    r = ROUTINE[m]; out = []
    for i in range(0xA000, len(p) - 6, 2):
        hit = (p[i:i + 2] in (b'\x61\x00', b'\x4e\xba') and i + 2 + int.from_bytes(p[i + 2:i + 4], 'big', signed=True) == r) \
            or (p[i:i + 2] == b'\x4e\xb9' and int.from_bytes(p[i + 2:i + 6], 'big') == r)
        if not hit: continue
        w = p[i - 24:i]
        la = w.find(b'\x41\xfa'); ca = w.find(b'\x30\x3c')
        if la < 0 or ca < 0: print('?', m, hex(i), file=sys.stderr); continue
        a = i - 24 + la + 2 + int.from_bytes(w[la + 2:la + 4], 'big', signed=True)
        n = int.from_bytes(w[ca + 2:ca + 4], 'big')
        out.append((a, n, [int.from_bytes(p[a + 2 * k:a + 2 * k + 2], 'big') for k in range(n)]))
    return out


if __name__ == '__main__':
    from charmap import FULL
    for m in ROUTINE:
        for a, n, codes in lists(m):
            print(m, hex(a), n, ''.join(FULL[c] if c < len(FULL) else '?' for c in codes))
