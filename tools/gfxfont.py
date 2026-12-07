"""Big menu font in the style of the game's own English graphics (NEW GAME, PLAY...): 2 px white strokes (colour F) with a
1 px dark outline (colour E). Letters are drawn on a grid: each '#' cell is 2 px wide, rows are 2/3/2/3/2 px tall
(12 px of fill, 14 with the outline). render(text) -> rows of colour indices."""
G = {
 'A': ['###', '#.#', '###', '#.#', '#.#'], 'B': ['##.', '#.#', '###', '#.#', '##.'], 'C': ['###', '#..', '#..', '#..', '###'],
 'D': ['##.', '#.#', '#.#', '#.#', '##.'], 'E': ['###', '#..', '##.', '#..', '###'], 'F': ['###', '#..', '##.', '#..', '#..'],
 'G': ['###', '#..', '#.#', '#.#', '###'], 'H': ['#.#', '#.#', '###', '#.#', '#.#'], 'I': ['#', '#', '#', '#', '#'],
 'J': ['..#', '..#', '..#', '#.#', '###'], 'K': ['#.#', '#.#', '##.', '#.#', '#.#'], 'L': ['#..', '#..', '#..', '#..', '###'],
 'M': ['#...#', '##.##', '#.#.#', '#...#', '#...#'], 'N': ['#..#', '##.#', '#.##', '#..#', '#..#'],
 'O': ['###', '#.#', '#.#', '#.#', '###'], 'P': ['###', '#.#', '###', '#..', '#..'], 'Q': ['###', '#.#', '#.#', '##.', '.##'],
 'R': ['###', '#.#', '##.', '#.#', '#.#'], 'S': ['###', '#..', '###', '..#', '###'], 'T': ['###', '.#.', '.#.', '.#.', '.#.'],
 'U': ['#.#', '#.#', '#.#', '#.#', '###'], 'V': ['#.#', '#.#', '#.#', '#.#', '.#.'], 'W': ['#...#', '#...#', '#.#.#', '##.##', '#...#'],
 'X': ['#.#', '#.#', '.#.', '#.#', '#.#'], 'Y': ['#.#', '#.#', '.#.', '.#.', '.#.'], 'Z': ['###', '..#', '.#.', '#..', '###'],
 '0': ['###', '#.#', '#.#', '#.#', '###'], '1': ['.#', '##', '.#', '.#', '.#'], '2': ['###', '..#', '###', '#..', '###'],
 '3': ['###', '..#', '.##', '..#', '###'], '4': ['#.#', '#.#', '###', '..#', '..#'], '5': ['###', '#..', '###', '..#', '###'],
 '6': ['###', '#..', '###', '#.#', '###'], '7': ['###', '..#', '..#', '..#', '..#'], '8': ['###', '#.#', '###', '#.#', '###'],
 '9': ['###', '#.#', '###', '..#', '###'], '-': ['...', '...', '###', '...', '...'], '.': ['.', '.', '.', '.', '#'],
 '/': ['..#', '..#', '.#.', '#..', '#..'], "'": ['#', '#', '.', '.', '.'], '!': ['#', '#', '#', '.', '#'],
}
ROWH = [2, 3, 2, 3, 2]
SPACE = 4          # px advance of ' '
FILL, EDGE = 0xF, 0xE


def text_width(text):
    return sum(SPACE if c == ' ' else 2 * len(G[c][0]) + 3 for c in text) - 1   # no gap after the last letter


def render(text, colours=(FILL, EDGE)):
    """-> list of 16 rows (lists of colour indices, 0 = transparent), width text_width(text)"""
    fill_c, edge_c = colours
    w = text_width(text); fill = [[0] * w for _ in range(16)]
    x = 1
    for c in text:
        if c == ' ': x += SPACE; continue
        g = G[c]; y = 2
        for r, h in zip(g, ROWH):
            for cx, ch in enumerate(r):
                if ch == '#':
                    for yy in range(y, y + h):
                        fill[yy][x + 2 * cx] = fill[yy][x + 2 * cx + 1] = 1
            y += h
        x += 2 * len(g[0]) + 3   # 2 px outline + 1 px gap, as the game's own letters
    out = [[0] * w for _ in range(16)]
    for y in range(16):
        for x in range(w):
            if fill[y][x]: out[y][x] = fill_c
            elif any(0 <= y + dy < 16 and 0 <= x + dx < w and fill[y + dy][x + dx]
                     for dy in (-1, 0, 1) for dx in (-1, 0, 1)): out[y][x] = edge_c
    return out


if __name__ == '__main__':
    import sys
    for r in render(' '.join(sys.argv[1:]) or 'PENNANT RACE'): print(''.join('.' if c == 0 else '%x' % c for c in r))


def render_style(text, style, fill, edge=0):
    """-> 16 rows of colour indices (0 = background). style: 'big' (outlined, 2 px strokes), 'bold' (2 px strokes, no
    outline), 'thin' (5x7 caps, 1 px strokes, 6 px advance), 'cell' (thin, 8 px advance), 'tiny' (3x7 caps, 4 px advance)."""
    if style in ('big', 'bold'):
        r = render(text, (2, 1))
        out = [[fill if c == 2 else (edge if c == 1 and style == 'big' else 0) for c in row] for row in r]
        if style == 'bold' and out[0]: out = [row[1:-1] for row in out]   # outline margin columns are empty
        return out
    sys_path = __file__.rsplit('/', 1)[0]
    import sys; sys.path.insert(0, sys_path)
    import names_patch
    if style == 'small':   # 8 px line: 3x7 caps at rows 0..6, shadow (edge colour) right and below, 5 px advance
        font = names_patch.TINY; w = 5 * len(text); out = [[0] * w for _ in range(16)]
        for n, ch in enumerate(text):
            for y, r in enumerate(font.get(ch, ['...'] * 7)):
                for x, c in enumerate(r):
                    if c == '#':
                        out[y][5 * n + x] = fill
                        for dy, dx in ((0, 1), (1, 0), (1, 1)):
                            if y + dy < 8 and 5 * n + x + dx < w and not out[y + dy][5 * n + x + dx]: out[y + dy][5 * n + x + dx] = edge or fill
        return out
    off = 0
    if style == 'thin':
        from labels import F5 as font; adv = 6
    elif style == 'cell':   # thin letters one per 8 px cell, so equal letters share tiles across labels
        from labels import F5 as font; adv = 8; off = 1
    else:
        font = names_patch.TINY; adv = 4
    w = adv * len(text) - (0 if off else 1); out = [[0] * max(w, 0) for _ in range(16)]
    for n, ch in enumerate(text):
        g = font.get(ch, ['.' * (adv - 1)] * 7)
        for y, r in enumerate(names_patch.ROWS):
            for x, c in enumerate(g[r]):
                if c == '#': out[names_patch.TOP + y][adv * n + off + x] = fill
    return out
