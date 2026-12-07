"""Model of the boot library's compact glyph mode (renderer flag d1 bit 8, PRG 0x7F0E / 0x7FAC): rows are merged
16 -> 14 (OR of a pair every 8 output rows) and, for 16 px glyphs, 4 columns are ORed into their left neighbour
(16 -> 12 px); the result is drawn 2 px right and 1 row down. design() inverts it for a wanted 16x16 picture."""


def squeeze_row(d0):
    d2 = d0 & 0xE000
    if d0 & 0x1000: d2 |= 0x2000
    d0 = (d0 << 1) & 0x1FFF; d2 = (d2 | d0) & 0xFC00
    if d0 & 0x200: d2 |= 0x400
    d0 = (d0 << 1) & 0x3FF; d2 = (d2 | d0) & 0xFF80
    if d0 & 0x40: d2 |= 0x80
    d0 = (d0 << 1) & 0x7F; d2 = (d2 | d0) & 0xFFF0
    if d0 & 0x8: d2 |= 0x10
    return d2


def render(rows, wide=True):
    """16 source rows (u16, MSB = left) -> 16 cell rows as the cache shows them (24 bit wide before clipping to 16)."""
    out = []; i = 0; k = 0
    for _ in range(14):
        r = rows[i]; i += 1
        if k & 7 == 0: r |= rows[i]; i += 1; k += 1
        out.append(squeeze_row(r) if wide else r); k += 1
    cell = [0] * 16
    for y, r in enumerate(out):
        if y + 1 < 16: cell[y + 1] = (r >> 2) & 0xFFFF
    return cell


def design(target, wide=True):
    """source rows whose render() is exactly target (16 rows u16); raises if a target pixel cannot be produced."""
    # map each (source row, source bit) to its cell (row, bit) by rendering single pixels
    src = [0] * 16
    hit = {}
    for sy in range(16):
        for sb in range(16):
            rows = [0] * 16; rows[sy] = 1 << sb
            cell = render(rows, wide)
            for cy, r in enumerate(cell):
                for cb in range(16):
                    if r >> cb & 1: hit.setdefault((cy, cb), (sy, sb))
    for cy, r in enumerate(target):
        for cb in range(16):
            if r >> cb & 1:
                assert (cy, cb) in hit, ('pixel not reachable', cy, 15 - cb)
                sy, sb = hit[(cy, cb)]; src[sy] |= 1 << sb
    assert render(src, wide) == list(target), 'design() produced side pixels'
    return src


if __name__ == '__main__':
    reach = [[0] * 16 for _ in range(16)]
    for sy in range(16):
        for sb in range(16):
            rows = [0] * 16; rows[sy] = 1 << sb
            for cy, r in enumerate(render(rows)):
                for cb in range(16):
                    if r >> cb & 1: reach[cy][15 - cb] = 1
    for r in reach: print(''.join('#' if v else '.' for v in r))
