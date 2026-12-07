"""Font-based labels. A screen caches some 16x16 font glyphs in VRAM (glyph-cache list: u16 codes, tools/cachelists.py);
cached glyph k occupies 4 tiles at base + 4k (top-left, top-right, bottom-left, bottom-right) and the labels are byte
tilemaps (w, h, then w*h bytes = tile - 0x300; 0xF3 = blank tile) in the module. English: the cache lists load
'pair' glyphs (two 8 px letters, drawn here into font slots that only the Japanese names used), so every 8 px column
is one letter, and the maps are rewritten (same w, h) to spell the English labels."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import names_patch, compact
from charmap import FULL

F5 = {  # 5x7 caps
 'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'], 'B': ['####.', '#...#', '#...#', '####.', '#...#', '#...#', '####.'],
 'C': ['.###.', '#...#', '#....', '#....', '#....', '#...#', '.###.'], 'D': ['####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.'],
 'E': ['#####', '#....', '#....', '####.', '#....', '#....', '#####'], 'F': ['#####', '#....', '#....', '####.', '#....', '#....', '#....'],
 'G': ['.###.', '#...#', '#....', '#.###', '#...#', '#...#', '.###.'], 'H': ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
 'I': ['.###.', '..#..', '..#..', '..#..', '..#..', '..#..', '.###.'], 'J': ['..###', '...#.', '...#.', '...#.', '...#.', '#..#.', '.##..'],
 'K': ['#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'], 'L': ['#....', '#....', '#....', '#....', '#....', '#....', '#####'],
 'M': ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'], 'N': ['#...#', '##..#', '#.#.#', '#..##', '#...#', '#...#', '#...#'],
 'O': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'], 'P': ['####.', '#...#', '#...#', '####.', '#....', '#....', '#....'],
 'Q': ['.###.', '#...#', '#...#', '#...#', '#.#.#', '#..#.', '.##.#'], 'R': ['####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'],
 'S': ['.###.', '#...#', '#....', '.###.', '....#', '#...#', '.###.'], 'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
 'U': ['#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'], 'V': ['#...#', '#...#', '#...#', '#...#', '#...#', '.#.#.', '..#..'],
 'W': ['#...#', '#...#', '#...#', '#.#.#', '#.#.#', '##.##', '#...#'], 'X': ['#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#'],
 'Y': ['#...#', '#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..'], 'Z': ['#####', '....#', '...#.', '..#..', '.#...', '#....', '#####'],
 '/': ['....#', '...#.', '...#.', '..#..', '.#...', '.#...', '#....'], '.': ['.....', '.....', '.....', '.....', '.....', '.##..', '.##..'],
 '-': ['.....', '.....', '.....', '#####', '.....', '.....', '.....'], "'": ['..#..', '..#..', '.#...', '.....', '.....', '.....', '.....'],
 '1': ['..#..', '.##..', '..#..', '..#..', '..#..', '..#..', '.###.'], '2': ['.###.', '#...#', '....#', '...#.', '..#..', '.#...', '#####'],
 '3': ['.###.', '#...#', '....#', '..##.', '....#', '#...#', '.###.'],
 ' ': ['.....'] * 7,
}
ROWS = names_patch.ROWS     # same vertical stretch as the names (7 -> 11 rows)
TOP = names_patch.TOP
BLANK_TILE = 0xF3


LEFT_X = (2, 9)   # cell x of each letter: the cache draws in compact mode (tools/compact.py), reachable x = 2..13


def pair_glyph(p):
    rows = [0] * 16
    xs = (5,) if len(p) == 1 else LEFT_X   # a single letter is centred
    for n, ch in enumerate(p):
        for y, r in enumerate(ROWS):
            for x, c in enumerate(F5[ch][r]):
                if c == '#': rows[TOP + y] |= 1 << (15 - (xs[n] + x))
    return b''.join(r.to_bytes(2, 'big') for r in compact.design(rows))


# A screen: cache lists (file offset, count, VRAM tile of entry 0, contents) and maps (file offset, text lines).
# Contents: list of PAIRS (or None = keep the original code). A map's text has one line per 2 tile rows, w chars;
# a char missing from the screen's pairs is an error. '~' = leave this column's original tiles (drawn by code).
CARD_A = ['R ', 'L ', 'S '] + ['*'] * 12     # '*' = letter carriers, chosen by fill_letters()
CARD_B = ['/ ', '*'] + [None] * 12          # '/' at the same tile on both cards (shared map 0x73C8)
CARD_BP = ['/ ', '*'] + [None] * 16
POSLIST = ['PL', 'AY', 'ER', 'S ', None, None, None, None, None]   # 選手名鑑　捕内外投 (positions: POSITIONS)
# position kanji redrawn in place in every module, so each screen that shows a position shows English
POSITIONS = {'捕': 'C', '内': 'IF', '外': 'OF', '投': 'P'}
# in-game batter card list 0x16B08 (28): hands, label letters, then at-bat result pairs (old glyphs unused)
BCARD = ['L ', 'R ', 'S ', 'SA', 'HR', '*', '*', '*', '*', '*',   # SA, HR: also in the results table
         'OU', 'T ', 'K ', 'WA', 'LK', 'HB', 'P ', 'SI', 'NG', 'LE', 'C ', 'DO', 'UB', 'TR', 'IP', 'ER', 'RO', None]
# Standings / leaders (STEFC, 順位データ): lists 0x1F88C (32 glyphs, tile 0x300) + 0x1F8CC (12, tile 0x380).
# Byte maps [w][h] (menu), table maps [attr][w-1] + 2 rows, leader column maps [attr] + 2 rows (width implied).
# Blank = glyph 27 '　' (tiles 0x36C/0x36E): this screen has no 0xF3 blank tile.
STAND_TEXT = {
 'maps': [(0x1595e, ['STANDINGS ']), (0x15974, ['RECORD']), (0x15aa0, ['LEAGUE']), (0x15d6a, [' GAMES  ']),
          (0x15982, [' AVG  ~~  ', '  HR  ~~  ', ' RBI  ~~  ', '  SB  ~~  ']),       # label, '20' (other map), 傑
          (0x159f6, [' ERA  ~~  ', 'WINS  ~~  ', '  SO  ~~  ', 'SAVES ~~  ']),
          (0x16bdc + 2, ['  ']),                                                       # 傑 after a leader title
          ] + [(0x16c3e + 14 * k, [t]) for k, t in enumerate(
              ['  AVG ', '   HR ', '  RBI ', '   SB ', '  ERA ', ' WINS ', '   SO ', 'SAVES '])],
 'rmaps': [(0x1602a, '  W'), (0x16032, '  L'), (0x1603a, '  T'), (0x16042, ' PCT'), (0x1605c, '  RS'),
           (0x16066, '  RA'), (0x1607a, '  SB'), (0x16084, ' AVG'),
           (0x16a87, '  AVG'), (0x16a92, '  PA'), (0x16a9b, '  AB'), (0x16aa4, '   H'), (0x16ab6, ' RBI'),
           (0x16abf, '  SB'), (0x16ad1, ' SAC'), (0x16aef, '  IP'), (0x16af8, '   H'), (0x16b0a, '  SO'),
           (0x16b13, '  ER'), (0x16b1c, '  W '), (0x16b25, '  L '), (0x16b2e, ' SV '), (0x16b37, ' PCT')],
}


STAND_A = ['*'] * 32; STAND_A[20:22] = ['SE', 'PA']; STAND_A[27] = None   # セ/パ drawn by code; 27 = blank
STAND_B = ['*'] * 12
SCREENS = {
 'STEFC': [
  {'lists': [(0x6c3e, 3, 0x308, ['ER', 'S ', '  '])], 'maps': []},     # データ over 名鑑　 -> header still PLAYERS
  {'lists': [(0x15cf6, 2, 0x3c0, ['*', '*'])], 'maps': [],             # 優勝 (pennant winner mark, 7x2 word map)
   'wmaps': [(0x201fa, 0x20208, ' TITLE ')]},
  {'lists': [(0x1588c, 32, 0x300, STAND_A), (0x158cc, 12, 0x380, STAND_B)], 'blank': (0x36C, 0x36E),
   'maps': STAND_TEXT['maps'], 'rmaps': STAND_TEXT['rmaps']},
  {'lists': [(0x6c2c, 9, 0x300, POSLIST)], 'maps': []},    # roster: header glyphs in order, positions as 2x2 glyphs
  {'mirror': True, 'lists': [(0x7190, 15, 0x340, CARD_A), (0x71ae, 14, 0x37c, CARD_B)],   # player card, batter
   'maps': [(0x73c8, ['/ ~~  ']),                                       # hand glyphs drawn around it: R / L
            (0x7494, ['C     ']), (0x74a2, ['INF   ']), (0x74b0, ['OF    ']),
            (0x7314, ['   G   PA    H  AVG']),
            (0x7346, [' RBI   SB']),
            (0x7364, ['MEET  ', 'POWER ', 'EYE   ', 'SPEED ']),
            (0x7396, ['CLUTCH', 'VS LHP', 'FIELD ', 'ARM   '])]},
  {'mirror': True, 'lists': [(0x7190, 15, 0x340, CARD_A), (0x7ae2, 18, 0x37c, CARD_BP)],  # player card, pitcher
   'maps': [(0x7d46, ['P     ']),
            (0x7cf6, ['   G   IP   ER   SO']),
            (0x7d1e, [' W  L SV  PCT']),
            (0x7c86, ['VELO  ', 'L BRK ', 'R BRK ', 'DROP  ', 'CTRL  ']),
            (0x7cc4, ['TECH  ', 'STEADY', 'RECOV ', 'FIELD '])]},
 ],
 'EDEFC': [
  # post-game 今日の成果 (rating gains): 14 maps 6x2 from 0x31328, tile = 0x200 + byte, blank = glyph 25 '　'
  {'lists': [(0x311d2, 26, 0x200, ['*'] * 25 + [None])], 'tbase': 0x200, 'blank': (0x264, 0x266),
   'maps': [(0x31328 + 14 * k, [t]) for k, t in enumerate(
       ['MEET  ', 'POWER ', 'EYE   ', 'SPEED ', 'CLUTCH', 'VS LHP', 'ARM   ', 'FIELD ',     # 巧打 長打 選球 走 対得点 対左 肩 守備
        'VELO  ', 'BREAK ', 'CTRL  ', 'TECH  ', 'STEADY', 'RECOV '])]},                   # 球速 切れ 制球 投球術 安定性 回復
  # ーポイントを振り分ける / 必要があります。 : sprites, one per glyph, in list order (sprite list PRG 0x3C34E):
  # line 1 = k0..k10, line 2 = k11..k14 k7 k15..k17 (り k7 shared -> blank). UNVERIFIED on screen.
  {'lists': [(0x31206, 18, 0x268, ['YO', 'U ', 'ST', 'IL', 'L ', 'HA', 'VE', '  ', 'PO', 'IN', 'TS',   # YOU STILL HAVE  POINTS
                                    'TO', ' S', 'PE', 'ND', '  ', '  ', '  '])], 'maps': []},          # TO SPEND
 ],
 'BASEBALL': [
  {'lists': [(0x16b02, 9, 0x300, ['PL', 'AY', 'ER', 'S ', '  '])], 'maps': []},  # in-game 選手データ header
  {'lists': [(0x0cb08, 28, 0x340, BCARD)],
   'maps': [],                                     # in-game batter card (word tilemap 18x11 at PRG 0x16B5C)
   'wmaps': [(0x16b5c + 2 * 9, 0x16b5c + 36 + 2 * 9, '~~/ ~~  '),       # 右投左打 -> R / L (hands drawn by code)
             (0x16b5c + 72 + 2 * 9, 0x16b5c + 108 + 2 * 9, 'POS '),     # 守備
             (0x16b5c + 144 + 2 * 9, 0x16b5c + 180 + 2 * 9, 'AVG '),    # 打率
             (0x16b5c + 216 + 2 * 9, 0x16b5c + 252 + 2 * 9, 'HR    '),  # 本塁打
             (0x16b5c + 288 + 2 * 9, 0x16b5c + 324 + 2 * 9, 'RBI '),    # 打点
             (0x16f96, 0x16fb0, 'TODAY     ')],                         # 今日の成績 (two 12x1 maps)
   # today's at-bat results: 10 entries x 3 glyph words (top-left tile of a cached 2x2 glyph; 0 = blank)
   'tables': [(0x16f22, 3, 0x340, BCARD, ['OUT', 'K', 'WALK', 'HBP', 'SINGLE', 'SAC',     # 凡打 三振 四球 死球 安打 犠打
                                          'DOUBLE', 'TRIPLE', 'HR', 'ERROR'])]},          # 二塁打 三塁打 本塁打 エラー
  {'lists': [(0x1458a, 6, 0x340, ['1B', '2B', '3B', '*', '*', '*']),      # SUB RUN runner select: 一ニ三 塁走者
             (0x14596, 3, 0x358, ['*', '*', '*'])],                       # 決　定
   'maps': [],                                     # (unverified on screen: needs a runner on base)
   'wmaps': [(0x1e796, 0x1e796 + 12, ' RUNNR'),    # row: base glyph (code, x=3) + 6x2 map 塁走者 (x=5)
             (0x1e7b0, 0x1e7b0 + 12, '  OK  ')]},  # 決　定 button
  {'lists': [(0x149ba, 9, 0x300, ['  ', 'UN', '1B', '2B', '3B', ' R', 'NR', None, ' R'])], 'maps': []},
  # SUB RUN screen 代走一ニ三塁者力　: glyphs drawn one by one: header 代　走 (k0 k8 k1) = '   RUN' (走 is shared
  # with the rows, 3 glyphs cannot hold 'SUB RUN'),
  # rows 一塁走者 (k2..4, k5, k1, k6) = 1B  R UN NR -> "1B RUNNR"; 力 (k7) not seen
  {'lists': [(0x1333c, 3, 0x34e, ['R ', 'L ', 'S '])], 'maps': []},               # relief: 右左両 throwing hand
  {'lists': [(0x1515a, 7, 0x300, ['SU', 'B ', 'DE', 'F ', '*', '*', '*'])], 'blank': (0x3FF, 0x3FF),
   'maps': [(0x157e0, ['FIELD ']), (0x157ee, ['ARM   ']), (0x157fc, ['SPEED '])]},  # 守備交代 header + 守備力 肩力 走力
  {'lists': [(0x15ae8, 4, 0x300, ['PO', 'SI', 'TI', 'ON'])], 'maps': []},        # 守備位置 header
 ],
}
# BASEBALL holds the same card (in-game player data): the STEFC screens marked 'mirror', found by content
MIRROR = {'BASEBALL': 'STEFC'}
# Fixed-length font strings: (module, PRG address, bytes, English). Each 2-byte code becomes one pair glyph, so
# bytes / 2 * 2 letters at most; shorter text is padded with the blank glyph.
STRINGS = [
 ('BASEBALL', 0x17e1c, 8, 'SUB BAT'),    # 代　打　  in-match menu, offense
 ('BASEBALL', 0x17e24, 8, 'SUB RUN'),    # 代　走　
 ('BASEBALL', 0x17e2c, 8, 'STATS'),      # 選手データ (both menus)
 ('BASEBALL', 0x182c8, 8, 'RELIEF'),     # リリーフ   in-match menu, defense
 ('BASEBALL', 0x1d334, 8, 'RELIEF'),     # リリーフ   relief screen header
 ('BASEBALL', 0x1841e, 8, 'HIT R'),      # 右狙い     SIMULATION orders, offense
 ('BASEBALL', 0x18426, 8, 'HIT L'),      # 左狙い
 ('BASEBALL', 0x1842e, 8, 'POWER'),      # 一発狙い
 ('BASEBALL', 0x18436, 8, 'TAKE'),       # 待て
 ('BASEBALL', 0x1843e, 8, 'BUNT'),       # バント
 ('BASEBALL', 0x18446, 8, 'STEAL'),      # 盗塁
 ('BASEBALL', 0x1844e, 8, 'OK'),         # 決定
 ('BASEBALL', 0x186ec, 8, 'PITCHOUT'),   # ウエスト   SIMULATION orders, defense
 ('BASEBALL', 0x186f4, 8, 'CAREFUL'),    # 打者警戒
 ('BASEBALL', 0x186fc, 8, 'HOLD RNR'),   # 走者警戒
 ('BASEBALL', 0x18704, 8, 'FASTBALL'),   # 速球勝負
 ('BASEBALL', 0x1870c, 8, 'CONSERVE'),   # 体力温存
 ('BASEBALL', 0x182d0, 8, 'SUB DEF'),    # 守備交代
 ('BASEBALL', 0x182d8, 8, 'POSITION'),   # 守備位置
 ('STEFC', 0x1fce6, 8, 'GB'),            # ゲーム差   standings W-L table
 # mode names (VS banner before a match); spelled to reuse pairs (centred in 14 letters), the font slots are full
 ('BASEBALL', 0x175da, 14, '    SEASON'),    # ペナントレース
 ('BASEBALL', 0x175e8, 14, '  EXHIBITION'),  # エキシビジョン
 ('BASEBALL', 0x175f6, 14, 'JAPAN  SERIES'), # 日本シリーズ
]
# Half-width strings (1 byte per pair glyph): the half font is the name pairs (names_patch), so only pairs the
# romanized names already use can be spelled. (module, PRG address, bytes, English)
HALF_STRINGS = [
 ('STEFC', 0x1fcf0, 5, 'MAGIC'),         # マジック   standings (magic number)
]


# Code patches: (module, PRG address, original bytes, new bytes)
def _ph_header():
    """pinch-hit screen header: 2 cached glyphs (代 打, drawn 2x2 at x=2 and x=6) -> the string renderer that the
    relief header uses (0x17E34: a0 string, d0 first tile, d2 length - 1; 7x2 tiles row-major) on the translated
    menu string 0x17E1C, drawn as one 7x2 block."""
    lea = (0x41FA).to_bytes(2, 'big') + (0x17e1c - 0x1d8cc).to_bytes(2, 'big', signed=True)
    load = lea + bytes.fromhex('303c0340 343c0007 4eb900017e34 4e714e71')
    return [('BASEBALL', 0x1d8ca, bytes.fromhex('41fa003c 327c6800 303c0002 323c0120 4eb90001732c'), load),
            ('BASEBALL', 0x1d9fa, bytes.fromhex('303c0002'), bytes.fromhex('303c0007')),
            ('BASEBALL', 0x1da0a, bytes.fromhex('103c0006 123c0001 4eb86fdc 303c0002 323c0002 343ce344 4eb86f3c'),
             bytes.fromhex('4e71') * 14)]


CODE = _ph_header()


def pairs_of(text): return [text[i:i + 2].ljust(2) for i in range(0, len(text), 2)]


def _screen_letters(scr):
    texts = [l for _, ls in scr.get('maps', []) for l in ls] + [t for *_, t in scr.get('wmaps', [])] \
        + [t for _, t in scr.get('rmaps', [])]
    return {c for t in texts for c in t if c not in ' ~'}


def fill_letters():
    """Replace '*' list entries (in place: lists shared by screens are filled once) by pairs carrying the letters the
    screen's maps spell, reusing pairs other strings/lists need anyway so the font slots last."""
    fixed = {p for scrs in SCREENS.values() for scr in scrs for *_, c in scr['lists'] for p in c
             if p and p != '*' and p.strip()} | {p for *_, t in STRINGS for p in pairs_of(t) if p.strip()}
    for scrs in SCREENS.values():
        for scr in scrs:
            have = {ch for *_, c in scr['lists'] for p in c if p and p != '*' for ch in p}
            need = _screen_letters(scr) - have
            slots = [(c, k) for *_, c in scr['lists'] for k, p in enumerate(c) if p == '*']
            for c, k in slots:
                if not need: c[k] = None; continue
                best = max(sorted(fixed), key=lambda p: len(set(p) & need))
                cover = len(set(best) & need)
                if cover < 2 and not (cover == 1 and len(slots) - slots.index((c, k)) >= len(need)):
                    l = sorted(need); best = (l[0] + (l[1] if len(l) > 1 else ' ')); fixed.add(best)
                c[k] = best; need -= set(best)
            assert not need, ('letters left', need)
    return fixed


# every pair glyph any screen or string uses
PAIRS = sorted(p for p in fill_letters() if p.strip())


def codes_for_pairs():
    """pair -> font code, in kanji slots names_patch leaves free (taken from the top)"""
    free = names_patch.free_quads()
    slots = [c for c in free if c > names_patch.half_slot(0xFE)][::-1]
    assert len(slots) >= len(PAIRS)
    return dict(zip(PAIRS, slots))


def apply_screen(d, scr, code, orig=None, find=None):
    """d: module bytes (bytearray). find(offset, length) maps a STEFC offset to this module (mirrors)."""
    loc = find or (lambda o, n: o)
    cols = {}   # char -> (top tile, bottom tile)
    for off, n, base, content in scr['lists']:
        o = loc(off, 2 * n)
        for k, p in enumerate(content):
            if p is None: continue
            d[o + 2 * k:o + 2 * k + 2] = (code[p] if p.strip() else FULL.index('　')).to_bytes(2, 'big')
            for c, ch in enumerate(p):
                if ch != ' ': cols.setdefault(ch, (base + 4 * k + c, base + 4 * k + 2 + c))
    for top, bot, text in scr.get('wmaps', []):   # word tilemaps (PRG addresses): keep the attribute bits
        for x, ch in enumerate(text):
            if ch == '~': continue
            t = (0, 0) if ch == ' ' else cols[ch]
            for a, tile in ((top, t[0]), (bot, t[1])):
                o = a - names_patch.BASE + 2 * x
                w = int.from_bytes(d[o:o + 2], 'big')
                d[o:o + 2] = ((w & 0xF800 if w else 0xE000) | tile if tile else 0).to_bytes(2, 'big')
    for a, n, base, content, texts in scr.get('tables', []):   # tables of glyph words, one entry per text
        for e, t in enumerate(texts):
            ps = pairs_of(t); assert len(ps) <= n, t
            ws = [0xE000 | base + 4 * content.index(p) for p in ps] + [0] * (n - len(ps))
            o = a - names_patch.BASE + 2 * n * e
            d[o:o + 2 * n] = b''.join(w.to_bytes(2, 'big') for w in ws)
    blank = scr.get('blank', (0x3F3, 0x3F3))
    for a, text in scr.get('rmaps', []):   # 2-row byte maps without header: row 0 at a, row 1 at a + len(text)
        w = len(text)
        for x, ch in enumerate(text):
            if ch == '~': continue
            t = blank if ch == ' ' else cols[ch]
            d[a + x] = t[0] - scr.get('tbase', 0x300); d[a + w + x] = t[1] - scr.get('tbase', 0x300)
    for off, lines in scr['maps']:
        src = orig or d
        w, h = src[off], src[off + 1]
        assert h == 2 * len(lines) and all(len(l) == w for l in lines), (hex(off), w, h, lines)
        o = loc(off, 2 + w * h)
        assert d[o:o + 2] == bytes([w, h])
        for li, line in enumerate(lines):
            for x, ch in enumerate(line):
                if ch == '~': continue
                if ch == ' ': t = blank
                else:
                    assert ch in cols, (hex(off), ch)
                    t = cols[ch]
                for r in range(2):
                    d[o + 2 + (2 * li + r) * w + x] = t[r] - scr.get('tbase', 0x300)


def apply(disc):
    code = codes_for_pairs()
    for m in ('STEFC', 'BASEBALL', 'EDEFC'):
        d = bytearray(disc.read(m + '.BIN'))
        font = names_patch.MOD[m][0]
        for k, p in POSITIONS.items():
            c = FULL.index(k); d[font + c * 32:font + c * 32 + 32] = pair_glyph(p)
        for p in PAIRS:
            d[font + code[p] * 32:font + code[p] * 32 + 32] = pair_glyph(p)
        if m in SCREENS:
            for scr in SCREENS[m]: apply_screen(d, scr, code)
        for mm, a, n, t in STRINGS:
            if mm != m: continue
            ps = pairs_of(t); assert 2 * len(ps) <= n, t
            cs = [code[p] if p.strip() else FULL.index('　') for p in ps] + [FULL.index('　')] * (n // 2 - len(ps))
            d[a - names_patch.BASE:a - names_patch.BASE + n] = b''.join(c.to_bytes(2, 'big') for c in cs)
        for mm, a, n, t in HALF_STRINGS:
            if mm != m: continue
            if not names_patch.PAIR_CODES: names_patch.build()
            cs = [names_patch.PAIR_CODES[p] for p in pairs_of(t)]; assert len(cs) <= n, t
            d[a - names_patch.BASE:a - names_patch.BASE + n] = bytes(cs + [names_patch.PAIR_CODES['  ']] * (n - len(cs)))
        for mm, a, old, new in CODE:
            if mm != m: continue
            o = a - names_patch.BASE
            assert d[o:o + len(old)] == old and len(old) == len(new), (m, hex(a))
            d[o:o + len(new)] = new
        if m in MIRROR:
            src = open('work/fs/%s.BIN' % MIRROR[m], 'rb').read()   # originals: maps are located by content
            mine = open('work/fs/%s.BIN' % m, 'rb').read()

            def find(o, n, src=src, mine=mine):
                i = mine.find(src[o:o + n]); assert i >= 0 and mine.count(src[o:o + n]) == 1, (m, hex(o)); return i
            for scr in [x for x in SCREENS[MIRROR[m]] if x.get('mirror')]: apply_screen(d, scr, code, orig=src, find=find)
        disc.write(m + '.BIN', bytes(d))
