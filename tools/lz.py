"""LZSS used by the sub-CPU (PRG 0x7018 in the boot SP).
Header: u16 little-endian n. Bit 15 clear -> byte mode, n+1 output bytes: flag byte read LSB first, 1 = literal byte,
0 = pair (b0, b1): len = (b0 & 15) + 3, dist = (b0 | b1 << 8) >> 4, copy from out[pos - dist] (before start -> zeros).
Bit 15 set -> word mode, (n & 0x7fff) + 1 words: flag word (big-endian) read MSB first, 1 = literal word,
0 = word w: len = (w & 15) + 3 words, dist = w >> 4 words."""
import sys


def decompress(d, i=0):
    """returns (output bytes, end offset in d)"""
    n = d[i] | d[i + 1] << 8; i += 2
    out = bytearray()
    if not n & 0x8000:
        n += 1
        while len(out) < n:
            f = d[i]; i += 1
            for _ in range(8):
                if f & 1:
                    out.append(d[i]); i += 1
                else:
                    w = d[i] | d[i + 1] << 8; i += 2
                    ln, dist = (w & 15) + 3, w >> 4
                    for _ in range(ln):
                        s = len(out) - dist
                        out.append(out[s] if s >= 0 else 0)
                f >>= 1
                if len(out) >= n: break
        return bytes(out), i
    n = (n & 0x7fff) + 1; words = []
    while len(words) < n:
        f = d[i] << 8 | d[i + 1]; i += 2
        for _ in range(16):
            if f & 0x8000:
                words.append(d[i] << 8 | d[i + 1]); i += 2
            else:
                w = d[i] << 8 | d[i + 1]; i += 2
                ln, dist = (w & 15) + 3, w >> 4
                for _ in range(ln):
                    s = len(words) - dist
                    words.append(words[s] if s >= 0 else 0)
            f = f << 1 & 0xffff
            if len(words) >= n: break
    return b''.join(x.to_bytes(2, 'big') for x in words), i


def _parse(units, maxd=4095):
    """optimal parse (min output size) over units (bytes or words): literal costs 1 unit + 1 flag bit,
    match (3..18 units, distance 1..maxd, or reaching before the start = zero fill) 2 bytes + 1 flag bit."""
    n = len(units); unit_bytes = 2 if isinstance(units[0], int) and max(units) > 255 else None
    INF = float('inf')
    # cost in bits; literal = 9 (byte mode) or 17 (word mode); match = 17 both modes
    lit = 9 if unit_bytes is None else 17
    best = [INF] * (n + 1); best[n] = 0; choice = [None] * (n + 1)
    # candidate matches: for each position, longest match per distance via a dictionary of 3-grams
    from collections import defaultdict
    heads = defaultdict(list)
    matches = [[] for _ in range(n)]
    for i in range(n):
        # zero fill from before the start: any dist > i works if units[i:i+k] are zeros
        if units[i] == 0:
            k = 0
            # zero fill only while pos - dist < 0: with dist = maxd, positions i..maxd-1
            while k < 18 and i + k < n and i + k < maxd and units[i + k] == 0: k += 1
            if k >= 3: matches[i].append((k, maxd))
        key = tuple(units[i:i + 3])
        if len(key) == 3:
            cand = heads[key]
            bestlen = {}
            for j in reversed(cand):
                d = i - j
                if d > maxd: break
                k = 3
                while k < 18 and i + k < n and units[j + k] == units[i + k]: k += 1
                if k > max(bestlen.keys(), default=0): bestlen[k] = d
                if k == 18: break
            for k, d in bestlen.items(): matches[i].append((k, d))
            cand.append(i)
    for i in range(n - 1, -1, -1):
        best[i] = lit + best[i + 1]; choice[i] = (1, 0)
        for k, d in matches[i]:
            if d is None: continue
            for kk in range(3, k + 1):
                c = 17 + best[i + kk]
                if c < best[i]: best[i] = c; choice[i] = (kk, d)
    out = []; i = 0
    while i < n:
        k, d = choice[i]
        out.append(('L', units[i]) if d == 0 else ('M', k, d)); i += k
    return out


def compress(data, word=False):
    if word:
        assert len(data) % 2 == 0
        units = [data[i] << 8 | data[i + 1] for i in range(0, len(data), 2)]
        toks = _parse(units)
        out = bytearray(((len(units) - 1) | 0x8000).to_bytes(2, 'little'))
        for g in range(0, len(toks), 16):
            grp = toks[g:g + 16]; f = 0; body = bytearray()
            for b, t in enumerate(grp):
                if t[0] == 'L': f |= 0x8000 >> b; body += t[1].to_bytes(2, 'big')
                else: body += ((t[2] << 4) | (t[1] - 3)).to_bytes(2, 'big')
            out += f.to_bytes(2, 'big') + body
        return bytes(out)
    toks = _parse(list(data))
    out = bytearray((len(data) - 1).to_bytes(2, 'little'))
    for g in range(0, len(toks), 8):
        grp = toks[g:g + 8]; f = 0; body = bytearray()
        for b, t in enumerate(grp):
            if t[0] == 'L': f |= 1 << b; body.append(t[1])
            else: body += ((t[2] << 4) | (t[1] - 3)).to_bytes(2, 'little')
        out.append(f); out += body
    return bytes(out)


if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    out, end = decompress(d, int(sys.argv[2], 0))
    print(f'{len(out):#x} bytes, ends at {end:#x}', file=sys.stderr)
    if len(sys.argv) > 3: open(sys.argv[3], 'wb').write(out)
