"""blocks.py MODULE -- compressed graphics blocks a module loads: each `lea SRC,a0 ... movea.w #VRAM,a1 ... jsr $710a`
(LZSS to VRAM). SRC is a PRG address (module file offset + 0xA000) or a Word RAM address (0xC0000 = module + 0x52000).
Prints caller, file offset, VRAM destination, unpacked size, packed size."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lz import decompress


WRAM_BASE = {'STEFC': 0x52000, 'BASEBALL': 0x26000}   # module file offset copied to Word RAM sub 0xC0000


def src_offset(a, m):
    if 0xA000 <= a < 0x80000: return a - 0xA000
    if 0xC0000 <= a < 0xE0000 and m in WRAM_BASE: return a - 0xC0000 + WRAM_BASE[m]
    return None


def blocks(m):
    d = open(f'work/fs/{m}.BIN', 'rb').read()
    out = []
    for i in range(0, len(d) - 16, 2):
        src = None
        if d[i:i + 2] == b'\x41\xf9': src = int.from_bytes(d[i + 2:i + 6], 'big'); j = i + 6
        elif d[i:i + 2] == b'\x41\xfa': src = i + 0xA000 + 2 + int.from_bytes(d[i + 2:i + 4], 'big', signed=True); j = i + 4
        else: continue
        if d[j:j + 2] == b'\x4e\x71': j += 2                       # nop after a pc-relative lea
        if d[j:j + 2] == b'\x32\x7c': vram = int.from_bytes(d[j + 2:j + 4], 'big'); j += 4
        elif d[j:j + 2] == b'\x32\x79': vram = None; j += 6        # movea.w (abs).l,a1: destination from a variable
        else: continue
        if d[j:j + 4] != b'\x4e\xb8\x71\x0a': continue
        o = src_offset(src, m)
        if o is None or o >= len(d): continue
        try: raw, end = decompress(d, o)
        except IndexError: continue
        out.append((i + 0xA000, o, vram, len(raw), end - o))
    return out


if __name__ == '__main__':
    for c, o, v, n, p in blocks(sys.argv[1]):
        vs = f'{v:04x} (tile {v // 32:03x})' if v is not None else 'var        '
        print(f'call {c:05x}  file {o:05x}  vram {vs}  raw {n:5x}  packed {p:5x}')
