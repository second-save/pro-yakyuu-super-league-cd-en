"""Romanized player names (names_en.tsv) in a narrow caps font, 4 px per letter, so 12 letters fit the 6-byte name
field (48 px). A field byte < 0x30 starts a 2-byte code (16 px full-width glyph = 4 letters, a 'quad'); a byte >= 0x30
is a half-width glyph (8 px = 2 letters, a 'pair'). The original half font holds 42 katakana and is followed by other
data, and the zero runs in the modules are buffers, so the half-font pointer is moved INTO the full font: half code c
is the 16 bytes at full font + 0x20 * 32 + (c - 0x30) * 16, i.e. kanji slot 0x20 + (c - 0x30) // 2. Only codes whose
slot is a kanji that just the Japanese names used are taken; quads use the free kanji slots left above them.
Applied to STEFC, BASEBALL and EDEFC (same font, same names table)."""
import collections, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from cachelists import lists, ROUTINE
from charmap import FULL

# module: (full font file offset, names table file offset, half-font pointer immediate offset)
MOD = {
    'STEFC':    (0x1dec4, 0x21a8c, 0x0bc),
    'BASEBALL': (0x2c178, 0x2ee98, 0x114),
    'EDEFC':    (0x3c852, 0x3f472, 0x084),
}
BASE = 0xA000          # module file offset 0 = sub-CPU PRG-RAM 0xA000
NAMES = 300
HALF_SLOT = 0x20       # half code 0x30 = left half of kanji slot 0x20


def half_slot(c): return HALF_SLOT + (c - 0x30) // 2

TINY = {
 'A': ['.#.', '#.#', '#.#', '###', '#.#', '#.#', '#.#'], 'B': ['##.', '#.#', '#.#', '##.', '#.#', '#.#', '##.'],
 'C': ['.##', '#..', '#..', '#..', '#..', '#..', '.##'], 'D': ['##.', '#.#', '#.#', '#.#', '#.#', '#.#', '##.'],
 'E': ['###', '#..', '#..', '##.', '#..', '#..', '###'], 'F': ['###', '#..', '#..', '##.', '#..', '#..', '#..'],
 'G': ['.##', '#..', '#..', '#.#', '#.#', '#.#', '.##'], 'H': ['#.#', '#.#', '#.#', '###', '#.#', '#.#', '#.#'],
 'I': ['###', '.#.', '.#.', '.#.', '.#.', '.#.', '###'], 'J': ['..#', '..#', '..#', '..#', '..#', '#.#', '.#.'],
 'K': ['#.#', '#.#', '##.', '#..', '##.', '#.#', '#.#'], 'L': ['#..', '#..', '#..', '#..', '#..', '#..', '###'],
 'M': ['#.#', '###', '###', '#.#', '#.#', '#.#', '#.#'], 'N': ['##.', '#.#', '#.#', '#.#', '#.#', '#.#', '#.#'],
 'O': ['.#.', '#.#', '#.#', '#.#', '#.#', '#.#', '.#.'], 'P': ['##.', '#.#', '#.#', '##.', '#..', '#..', '#..'],
 'Q': ['.#.', '#.#', '#.#', '#.#', '#.#', '##.', '.##'], 'R': ['##.', '#.#', '#.#', '##.', '##.', '#.#', '#.#'],
 'S': ['.##', '#..', '#..', '.#.', '..#', '..#', '##.'], 'T': ['###', '.#.', '.#.', '.#.', '.#.', '.#.', '.#.'],
 'U': ['#.#', '#.#', '#.#', '#.#', '#.#', '#.#', '###'], 'V': ['#.#', '#.#', '#.#', '#.#', '#.#', '.#.', '.#.'],
 'W': ['#.#', '#.#', '#.#', '#.#', '###', '###', '#.#'], 'X': ['#.#', '#.#', '.#.', '.#.', '.#.', '#.#', '#.#'],
 'Y': ['#.#', '#.#', '#.#', '.#.', '.#.', '.#.', '.#.'], 'Z': ['###', '..#', '..#', '.#.', '#..', '#..', '###'],
 "'": ['.#.', '.#.', '#..', '...', '...', '...', '...'], '.': ['...', '...', '...', '...', '...', '...', '.#.'],
 ' ': ['...'] * 7,
}
ROWS = [0, 1, 1, 2, 2, 3, 4, 4, 5, 5, 6]   # 7-row letters stretched to 11 rows (middle row kept thin)
TOP = 3                                     # first pixel row inside the 16-row glyph


def chunk_rows(text):
    """16 row bitmasks (MSB = left pixel) of len(text)*4 px."""
    w = 4 * len(text); rows = [0] * 16
    for n, ch in enumerate(text):
        for y, r in enumerate(ROWS):
            for x, c in enumerate(TINY[ch][r]):
                if c == '#': rows[TOP + y] |= 1 << (w - 1 - (4 * n + x))
    return rows


def load(path='names_en.tsv'):
    out = {}
    for line in open(path, encoding='utf-8'):
        if line.startswith('#') or not line.strip(): continue
        i, _, n = line.rstrip('\n').split('\t')
        out[int(i)] = n.upper()
    assert sorted(out) == list(range(NAMES)), 'names_en.tsv must list every index once'
    for n in out.values():
        assert len(n) <= 12 and all(c in TINY for c in n), n
    return out


def free_quads():
    """full-font codes only the Japanese names use (not in any glyph-cache list, below the UI block 0xE6)"""
    used = set()
    for m in ROUTINE:
        for _, _, cs in lists(m): used |= set(cs)
    p = bytes(BASE) + open('work/fs/BASEBALL.BIN', 'rb').read()
    for k in range(3):   # NEW GAME mode names, indexed table at BASEBALL 0x175DA
        used |= {int.from_bytes(p[0x175da + k * 14 + 2 * j:0x175da + k * 14 + 2 * j + 2], 'big') for j in range(7)}
    d = open('work/fs/STEFC.BIN', 'rb').read(); codes = set()
    for i in range(NAMES):
        b = d[MOD['STEFC'][1] + i * 6:][:6]; j = 0
        while j < 6:
            if b[j] < 0x30: codes.add(b[j] << 8 | b[j + 1]); j += 2
            else: j += 1
    return sorted(c for c in codes if c not in used and c < 0xE6 and FULL[c] != '　')


PAIR_CODES = {}   # pair text -> half code, set by build()
EXTRA_PAIRS = ['C ']   # pairs no name uses, for half-width UI strings (labels.HALF_STRINGS)


def segment(names, n_pair, n_quad):
    """{name: [chunks]}: pairs everywhere; names holding the rarest pairs switch to quads until the pairs fit."""
    def pairs_of(n): return [n[i:i + 2].ljust(2) for i in range(0, len(n), 2)]
    def quads_of(n): return [n[i:i + 4].ljust(4) for i in range(0, len(n), 4)]
    seg = {n: pairs_of(n) for n in names}
    while True:
        cnt = collections.Counter(p for s in seg.values() for p in s if len(p) == 2)
        quads = {q for s in seg.values() for q in s if len(q) == 4}
        if len(cnt) <= n_pair: return seg
        cand = [n for n, s in seg.items() if all(len(p) == 2 for p in s)]
        def gain(n):
            new = [q for q in quads_of(n) if q not in quads]
            freed = sum(1 for p in set(pairs_of(n)) if cnt[p] == pairs_of(n).count(p))
            return (freed - 0.01 * len(new), -len(new))
        n = max(cand, key=gain); seg[n] = quads_of(n)
        if len(quads | set(quads_of(n))) > n_quad:
            raise SystemExit('name glyphs do not fit: %d pairs, %d quads' % (len(cnt), len(quads)))


def build():
    """-> ({font byte offset: bytes}, {index: 6 field bytes}, stats)"""
    names = load(); free = free_quads()
    half_codes = [c for c in range(0x30, 0xFF) if half_slot(c) in free]
    blank, half_codes = half_codes[0], half_codes[1:]   # empty glyph that pads short names
    quad_slots = [c for c in free if c > half_slot(0xFE)]
    seg = segment(sorted(set(names.values())), len(half_codes), len(quad_slots))
    pairs = sorted({p for s in seg.values() for p in s if len(p) == 2} | set(EXTRA_PAIRS))
    assert len(pairs) <= len(half_codes), 'extra pairs do not fit'
    quads = sorted({q for s in seg.values() for q in s if len(q) == 4})
    font = {HALF_SLOT * 32 + (blank - 0x30) * 16: bytes(16)}; code = {}
    for p, c in zip(pairs, half_codes):
        font[HALF_SLOT * 32 + (c - 0x30) * 16] = bytes(chunk_rows(p)); code[p] = bytes([c])
    for q, c in zip(quads, quad_slots):
        font[c * 32] = b''.join(r.to_bytes(2, 'big') for r in chunk_rows(q)); code[q] = c.to_bytes(2, 'big')
    global PAIR_CODES; PAIR_CODES = {p: code[p][0] for p in pairs}; PAIR_CODES['  '] = blank
    fields = {}
    for i, n in names.items():
        f = b''.join(code[c] for c in seg[n]); assert len(f) <= 6, n
        fields[i] = f + bytes([blank]) * (6 - len(f))
    return font, fields, (len(pairs), len(half_codes), len(quads), len(quad_slots))


def apply(disc):
    glyphs, fields, stats = build()
    print('names: %d/%d pairs, %d/%d quads' % stats)
    for m, (font, table, ptr) in MOD.items():
        d = bytearray(disc.read(m + '.BIN'))
        assert d[ptr - 2:ptr] == b'\x23\xfc' and d[ptr + 4:ptr + 8] == b'\x00\x07\xcd\x8e', m
        d[ptr:ptr + 4] = (font + HALF_SLOT * 32 + BASE).to_bytes(4, 'big')
        for o, g in glyphs.items(): d[font + o:font + o + len(g)] = g
        for i, f in fields.items(): d[table + i * 6:table + i * 6 + 6] = f
        disc.write(m + '.BIN', bytes(d))


if __name__ == '__main__':
    print('%d/%d pairs, %d/%d quads' % build()[2])
