"""Menu graphics: Japanese labels drawn as pictures in compressed tile blocks are redrawn in English (tools/gfxfont.py).
A label = a byte map in the module ([w][h], tile = block base + byte). All tiles the patched maps of a block use form a
pool; the English pictures are cut into tiles, deduplicated, given pool tile numbers, the maps rewritten, the block
recompressed in place (it must not grow past its packed size)."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import gfxfont
from lz import decompress, compress

# block: module, file offset of the packed block, first VRAM tile it unpacks to;
# labels: (map file offset, English, align 'c'/'l'/'r')
BLOCKS = [
 {'module': 'STEFC', 'block': 0x6f5a6, 'tile': 0x500, 'labels': [
    (0x5bf2, 'PENNANT RACE', 'c'),     # ペナントレース
    (0x5c10, 'EXHIBITION', 'c'),       # エキシビジョン
    (0x5c2e, 'GAMES', 'c'),            # 試合数
 ]},
]


# Labels repainted in place: the English picture goes into the tiles the label already shows (grid = its nametable
# rectangle, from tools/grab.py on a VRAM dump), so no map changes. A tile that several cells share must get the same
# pixels everywhere (checked). base = VRAM tile of the block's tile 0. Colours: bg / fill / edge (outline, 'big' only).
# (module, block, base, grid, text, style, align, (bg, fill, edge))
BIG = (0, 0xF, 0xE)
PAINT = [
 # EDEFC league mark glyphs (standings and other post-game screens): セ / パ -> SE / PA
 ('EDEFC', 0x2dbd8, 0x400, '520 521 / 530 531', 'SE', 'bold', 'c', (0, 0xF, 0)),
 ('EDEFC', 0x2dbd8, 0x400, '522 523 / 532 533', 'PA', 'bold', 'c', (0, 0xF, 0)),
 # boxed marks of the game result (glyph sheet 2f146): 勝 / 敗 (winning / losing pitcher), 本 (home run); S is kept
 ('EDEFC', 0x2f146, 0x400, '421 422 / 431 432', 'W', 'thin+box', 'c', (0, 0xF, 0)),
 ('EDEFC', 0x2f146, 0x400, '423 424 / 433 434', 'L', 'thin+box', 'c', (0, 0xF, 0)),
 ('EDEFC', 0x2f146, 0x400, '427 428 / 437 438', 'HR', 'thin+box', 'c', (0, 0xF, 0)),
 # the same glyphs in the ending's credits font (EDDEMO, not seen on screen)
 ('EDDEMO', 0x4c90c, 0x500, '520 521 / 530 531', 'SE', 'bold', 'c', (0, 0xF, 0)),
 ('EDDEMO', 0x4c90c, 0x500, '522 523 / 532 533', 'PA', 'bold', 'c', (0, 0xF, 0)),
 ('STEFC', 0x62000, 0x000, '00e 001 002 003 004 005 006 007 008 009 00a 00b 00c 00d / 010 011 012 013 014 015 016 017 018 019 01a 01b 01c 01d',
  'TEAM SELECT', 'big', 'c', BIG),                                                       # チームセレクト
 ('STEFC', 0x1d528, 0x200, '220 221 222 223 224 225 226 227 228 229 22a 22b 22c 22d 22e 250 251 252 / 230 231 232 233 234 235 236 237 238 239 23a 23b 23c 23d 23e 260 261 262',
  'JAPAN SERIES', 'big', 'c', BIG),                                                      # 日本シリーズ (Japan Series team select)
 ('STEFC', 0x1d528, 0x200, '240 241 242 243 244 245 246 247 248 249 24a 24b 24c 24d 24e 270 271 272', '', 'big', 'c', BIG),   # its 3rd tile row
 # 移動日... (travel day between Japan Series venues): four 32 x 32 sprites, tiles column-major, in three fade-in frames
 # (0x400 full, 0x440 / 0x480 outline colours 3 6 7); text on the middle tile rows
 ('STEFC', 0x0af90, 0x000, '401 405 409 40d 411 415 419 41d 421 425 429 42d 431 435 439 43d / 402 406 40a 40e 412 416 41a 41e 422 426 42a 42e 432 436 43a 43e', 'TRAVEL DAY...', 'big', 'c', (0, 4, 5)),
 ('STEFC', 0x0af90, 0x000, '400 404 408 40c 410 414 418 41c 420 424 428 42c 430 434 438 43c', '', 'big', 'c', (0, 4, 5)),
 ('STEFC', 0x0af90, 0x000, '403 407 40b 40f 413 417 41b 41f 423 427 42b 42f 433 437 43b 43f', '', 'big', 'c', (0, 4, 5)),
 ('STEFC', 0x0af90, 0x000, '441 445 449 44d 451 455 459 45d 461 465 469 46d 471 475 479 47d / 442 446 44a 44e 452 456 45a 45e 462 466 46a 46e 472 476 47a 47e', 'TRAVEL DAY...', 'big', 'c', (0, 6, 3)),
 ('STEFC', 0x0af90, 0x000, '440 444 448 44c 450 454 458 45c 460 464 468 46c 470 474 478 47c', '', 'big', 'c', (0, 6, 3)),
 ('STEFC', 0x0af90, 0x000, '443 447 44b 44f 453 457 45b 45f 463 467 46b 46f 473 477 47b 47f', '', 'big', 'c', (0, 6, 3)),
 ('STEFC', 0x0af90, 0x000, '481 485 489 48d 491 495 499 49d 4a1 4a5 4a9 4ad 4b1 4b5 4b9 4bd / 482 486 48a 48e 492 496 49a 49e 4a2 4a6 4aa 4ae 4b2 4b6 4ba 4be', 'TRAVEL DAY...', 'big', 'c', (0, 7, 6)),
 ('STEFC', 0x0af90, 0x000, '480 484 488 48c 490 494 498 49c 4a0 4a4 4a8 4ac 4b0 4b4 4b8 4bc', '', 'big', 'c', (0, 7, 6)),
 ('STEFC', 0x0af90, 0x000, '483 487 48b 48f 493 497 49b 49f 4a3 4a7 4ab 4af 4b3 4b7 4bb 4bf', '', 'big', 'c', (0, 7, 6)),
 ('STEFC', 0x20be4, 0x500, '500 501 502 503 504 505 506 507 508 509 50a 50b 50c 50d 50e 50f 520 521 / 510 511 512 513 514 515 516 517 518 519 51a 51b 51c 51d 51e 51f 530 531',
  'HOME PARK SELECT', 'big', 'c', BIG),                                                  # ホーム球場セレクト
 ('STEFC', 0x42930, 0x200, '220 221 222 223 224 225 226 227 / 230 231 232 233 234 235 236 237',
  'PLAYERS', 'big', 'c', BIG),                                                           # 選手名鑑 (directory league/team select)
 ('STEFC', 0x68e9c, 0x000, '060 061 062 063 064 065 066 067 068 069 06a 06b 06c 06d / 070 071 072 073 074 075 076 077 078 079 07a 07b 07c 07d',
  'MODE SELECT', 'big', 'c', (0, 0xF, 0xB)),
 # pennant schedule (block 09e22 at VRAM tile 0x500): セ/パ・リーグ日程表, NEXT n試合目, bottom menu
 ('STEFC', 0x09e22, 0x500, '5a0 5a1 / 5b0 5b1', 'SE', 'bold', 'r', (5, 2, 0)),
 ('STEFC', 0x09e22, 0x500, '5a2 5a3 / 5b2 5b3', 'PA', 'bold', 'r', (5, 2, 0)),
 ('STEFC', 0x09e22, 0x500, '5c8 5c9 5ca 5cb 5cc 5cd / 5d8 5d9 5da 5db 5dc 5dd', '', 'bold', 'l', (5, 3, 0)),   # 試合目: NEXT n
 ('STEFC', 0x09e22, 0x500, '5e6 5e7 5e8 5e9 / 5f6 5f7 5f8 5f9', 'PLAYER', 'tiny', 'r', (0xA, 2, 0)),   # 選手
 ('STEFC', 0x09e22, 0x500, '52c 52d 52e 52f / 53c 53d 53e 53f', 'RANKING', 'tiny', 'r', (0xA, 2, 0)),  # 順位
 ('STEFC', 0x09e22, 0x500, '5ea 5eb 5ec 5ed 5ee 5ef / 5fa 5fb 5fc 5fd 5fe 5ff', ' DATA', 'tiny', 'l', (0xA, 2, 0)),  # データ
 ('STEFC', 0x09e22, 0x500, '54c 54d 54e 54f 56c 56d 590 591 / 55c 55d 55e 55f 56e 56f 592 593', 'SETTINGS', 'tiny', 'l', (0xA, 2, 0)),
 # boxed buttons of the lineup / substitution screens: pre-game copy (STEFC 246e0 at tile 0x200) and the in-match
 # copies (STEFC 42eea, BASEBALL 41eec: same tiles + 0x80)
 *[(m, blk, base, g, t, 'thin+box', 'c', c) for m, blk, base in (('STEFC', 0x246e0, 0x200), ('STEFC', 0x42eea, 0x180), ('BASEBALL', 0x41eec, 0x180))
   for g, t, c in (('260 261 262 263 264 265 / 270 271 272 273 274 275', 'SUBS', (4, 2, 0)),       # 交代 (selected)
                   ('266 267 268 269 26a 26b / 276 277 278 279 27a 27b', 'SUBS', (5, 7, 0)),       # 交代
                   ('240 241 242 243 244 245 / 250 251 252 253 254 255', 'DATA', (4, 2, 0)),       # データ (selected)
                   ('246 247 248 249 24a 24b / 256 257 258 259 25a 25b', 'DATA', (5, 7, 0)),       # データ
                   ('220 221 222 223 224 225 / 230 231 232 233 234 235', 'OK', (4, 2, 0)),         # 決定 (selected)
                   ('226 227 228 229 22a 22b / 236 237 238 239 23a 23b', 'OK', (5, 7, 0)))],       # 決定
 # stat labels on glyph sheet 42eea (STEFC) / 41eec (BASEBALL), drawn by byte maps (STEFC 733c 735a 7d3a 16cdc,
 # BASEBALL 171dc 171fa 17bda): player cards, leader boards
 *[(m, blk, 0x500, g, t, 'thin', 'c', (0, 2, 0)) for m, blk in (('STEFC', 0x42eea), ('BASEBALL', 0x41eec))
   for g, t in (('585 586 587 588 / 595 596 597 598', 'HR'),                 # 本塁打
                ('589 58a 58b 58c / 599 59a 59b 59c', 'OBP'),                # 出塁率
                ('580 581 582 583 584 / 590 591 592 593 594', 'ERA'),        # 防御率
                ('569 56a 56b 56c 56d 56e / 579 57a 57b 57c 57d 57e', 'MIN PA'),     # 規定打席
                ('565 566 567 568 / 575 576 577 578', 'BB'))],                       # 四死球
 # 終了 button (standings / records screens), block 4378a at tile 0x200
 ('STEFC', 0x4378a, 0x200, '200 201 202 203 204 205 / 210 211 212 213 214 215', 'EXIT', 'thin+box', 'c', (4, 2, 0)),
 ('STEFC', 0x4378a, 0x200, '206 207 208 209 20a 20b / 216 217 218 219 21a 21b', 'EXIT', 'thin+box', 'c', (5, 7, 0)),
 # its in-match copy (BASEBALL 4278c, same layout)
 ('BASEBALL', 0x4278c, 0x200, '200 201 202 203 204 205 / 210 211 212 213 214 215', 'EXIT', 'thin+box', 'c', (4, 2, 0)),
 ('BASEBALL', 0x4278c, 0x200, '206 207 208 209 20a 20b / 216 217 218 219 21a 21b', 'EXIT', 'thin+box', 'c', (5, 7, 0)),
 # pitching leader boards (STEFC block 44368 at tile 0x400): 防御率 / 規定回数 (qualifying innings)
 ('STEFC', 0x44368, 0x400, '460 461 462 463 / 470 471 472 473', 'ERA', 'thin', 'c', (0, 2, 0)),
 ('STEFC', 0x44368, 0x400, '464 465 466 467 468 469 / 474 475 476 477 478 479', 'MIN IP', 'thin', 'c', (0, 2, 0)),
 # post-game screens (EDEFC block 45478 at tile 0): 今日の成果, 必要 / あと (points), 終了
 ('EDEFC', 0x45478, 0x000, '180 181 182 183 184 185 186 187 188 189 / 190 191 192 193 194 195 196 197 198 199', 'GAINS', 'bold', 'c', (0, 0xB, 0)),
 ('EDEFC', 0x45478, 0x000, '18a 18b 18c 18d / 19a 19b 19c 19d', 'COST', 'thin', 'c', (0, 0xB, 0)),
 ('EDEFC', 0x45478, 0x000, '18e 18f 1a0 1a1 / 19e 19f 1b0 1b1', 'LEFT', 'thin', 'c', (0, 0xB, 0)),
 ('EDEFC', 0x45478, 0x000, '140 141 142 143 144 145 / 150 151 152 153 154 155', 'EXIT', 'thin+box', 'c', (4, 2, 0)),
 ('EDEFC', 0x45478, 0x000, '146 147 148 149 14a 14b / 156 157 158 159 15a 15b', 'EXIT', 'thin+box', 'c', (5, 7, 0)),
 # in-match scoreboard (BASEBALL block 46000 at tile 0x500): n回 オモテ / ウラ -> n TOP / BOT
 ('BASEBALL', 0x46000, 0x500, '54e', '', 'small', 'l', (0, 2, 0xB)),
 ('BASEBALL', 0x46000, 0x500, '519 51a 51b', 'TOP', 'small', 'l', (0, 2, 0xB)),
 ('BASEBALL', 0x46000, 0x500, '51c 51d', 'BOT', 'small', 'l', (0, 2, 0xB)),
 ('STEFC', 0x68e9c, 0x000, '04e 04f 08a 08b 08c 08d / 05e 05f 09a 09b 09c 09d', ' INN', 'big', 'l', (0, 0xF, 0xB)),   # N回まで                                                       # モードセレクト
]


# Screens whose nametable is itself a compressed word block: the label cells are pointed at new tiles taken from a pool
# of tiles that are blank and unreferenced in the screen's tile block. Blank cells -> tile word 0.
# cells: (x, y, w, h, text, style, align, colours); attribute bits copied from the rectangle's first non-zero word.
REMAP = [
 # newscast board (EDEFC word maps, glyph sheet 2dbd8 at 0x400): 今日 / 明日 / あさっての試合 -> GAMES TODAY / TOMORROW /
 # IN TWO DAYS / JAPAN SERIES. Pool: the glyph tiles only these maps use. Text starts on a cell boundary
 # so the GAMES tiles are shared; leading spaces centre it.
 {'module': 'EDEFC', 'tiles': 0x2dbd8, 'base': 0x400, 'blank': 0x6501, 'pool': [0x104, 0x105, 0x114, 0x115, 0x128, 0x129, 0x12c, 0x12d, 0x138, 0x139, 0x13c, 0x13d, 0x1d0, 0x1d1, 0x1d4, 0x1d5, 0x1d6, 0x1d7, 0x1d8, 0x1d9, 0x1e0, 0x1e1, 0x1e4, 0x1e5, 0x1e6, 0x1e7, 0x1e8, 0x1e9, 0x1f8, 0x1f9, 0x1fa, 0x1fb, 0x1fc, 0x1fd, 0x1fe, 0x1ff, 0x1d2, 0x1d3, 0x1da, 0x1db, 0x1dc, 0x1dd, 0x1de, 0x1df, 0x1f0, 0x1f1, 0x1f4, 0x1f5, 0x1e2, 0x1e3, 0x1ea, 0x1eb, 0x1ec, 0x1ed, 0x1ee, 0x1ef, 0x1f2, 0x1f3, 0x1f6, 0x1f7],
  'freed': [0x104, 0x105, 0x114, 0x115, 0x128, 0x129, 0x12c, 0x12d, 0x138, 0x139, 0x13c, 0x13d, 0x1d0, 0x1d1, 0x1d4, 0x1d5, 0x1d6, 0x1d7, 0x1d8, 0x1d9, 0x1e0, 0x1e1, 0x1e4, 0x1e5, 0x1e6, 0x1e7, 0x1e8, 0x1e9, 0x1f8, 0x1f9, 0x1fa, 0x1fb, 0x1fc, 0x1fd, 0x1fe, 0x1ff, 0x1d2, 0x1d3, 0x1da, 0x1db, 0x1dc, 0x1dd, 0x1de, 0x1df, 0x1f0, 0x1f1, 0x1f4, 0x1f5, 0x1e2, 0x1e3, 0x1ea, 0x1eb, 0x1ec, 0x1ed, 0x1ee, 0x1ef, 0x1f2, 0x1f3, 0x1f6, 0x1f7], 'cells': [], 'wmaps': [
    (0x2a020, '    GAMES TODAY', 'tiny', 'l', (0, 2, 0)),           # 今日の試合
    (0x2b56e, '  GAMES TOMORROW', 'tiny', 'l', (0, 2, 0)),        # 明日の試合
    (0x2b598, '      GAMES IN TWO DAYS', 'tiny', 'l', (0, 2, 0)), # あさっての試合
    (0x2b50e, '      JAPAN SERIES', 'tiny', 'l', (0, 2, 0)),      # 日本シリーズ (its tiles are in the pool too)
 ]},
 # game result and season-end titles (EDEFC word maps, glyph sheet 2f146 at 0x400). Numbers are drawn by code into the
 # maps' blank cells (tile 4ff), so those stay blank and the units go right after them. Pool: glyph tiles only these
 # maps use (tools: scan of every EDEFC word map + standings map 30882; digits 400-41f and the boxed marks excluded).
 # 'cell' letters (one per 8 px cell) share their tiles between labels: 149 tiles in free spacing, 52 in the pool.
 {'module': 'EDEFC', 'tiles': 0x2f146, 'base': 0x400, 'blank_tile': 0x4ff,
  'pool': [0x29, 0x2a, 0x2b, 0x2c, 0x39, 0x3a, 0x3b, 0x3c, 0x46, 0x47, 0x48, 0x49, 0x56, 0x57, 0x58, 0x59, 0x64, 0x65,
           0x68, 0x69, 0x6a, 0x6b, 0x6c, 0x6d, 0x6e, 0x6f, 0x74, 0x75, 0x78, 0x79, 0x7a, 0x7b, 0x7c, 0x7d, 0x7e, 0x7f,
           0x84, 0x85, 0x86, 0x87, 0x88, 0x89, 0x8c, 0x8d, 0x8e, 0x90, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97],
  'freed': 'pool', 'cells': [], 'wmaps': [
    (0x29a8a, 'TITLE WINNERS', 'cell', 'l', (0, 2, 0)),   # タイトル獲得者
    (0x29ac4, 'BATTING', 'cell', 'l', (0, 2, 0)),         # 打者部門
    (0x29bae, 'PITCHING', 'cell', 'l', (0, 2, 0)),        # 投手部門
    (0x2a806, '  GAME', 'cell', 'l', (0, 2, 0)),       # n回戦 (number in cells 0-1)
    (0x2a820, 'GAME', 'tiny', 'l', (0, 2, 0)),            # 第n戦 (Japan Series, number in cells 2-3)
    (0x2a83a, 'W   L   T', 'cell', 'l', (0, 2, 0)),   # n勝 n敗 n分 (numbers in cells 3, 7)
    (0x2a94a, 'W    L    S', 'cell', 'l', (0, 2, 0)), # pitcher n勝 n敗 nS
    (0x2aae0, 'HR', 'cell', 'l', (0, 2, 0)),              # n号 (home run number)
    (0x2acf2, ' CHAMPS', 'cell', 'l', (0, 2, 0)),         # 優勝
    (0x2ad10, 'MAGIC', 'cell', 'l', (0, 2, 0)),           # マジック n
    (0x2add0, 'BEST AVG', 'cell', 'l', (0, 2, 0)),        # 首位打者
    (0x2ae78, 'HOME RUNS', 'cell', 'l', (0, 2, 0)),       # 最多本塁打
    (0x2aea2, 'HR', 'cell', 'l', (0, 2, 0)),              # n本
    (0x2af32, 'RBI', 'cell', 'l', (0, 2, 0)),             # 最多打点
    (0x2af54, 'RBI', 'tiny', 'l', (0, 2, 0)),             # n点
    (0x2afe4, 'STEALS', 'cell', 'l', (0, 2, 0)),          # 最多盗塁
    (0x2b006, '', 'cell', 'l', (0, 2, 0)),                # n個: the unit of both steals and strikeouts, so none
    (0x2b096, 'BEST ERA', 'cell', 'l', (0, 2, 0)),        # 最優秀防御率
    (0x2b14e, 'WINS', 'cell', 'l', (0, 2, 0)),            # 最多勝利
    (0x2b170, 'W', 'cell', 'l', (0, 2, 0)),               # n勝
    (0x2b200, 'STRIKEOUTS', 'cell', 'l', (0, 2, 0)),      # 最多奪三振
    (0x2b2b0, 'SAVES', 'cell', 'l', (0, 2, 0)),           # 最多セーブ
    (0x2b3bc, 'ETC', 'tiny', 'l', (0, 2, 0)),             # 他 (more players tied)
 ]},
 # post-game standings (EDEFC map 30882, glyph sheet 2f146 at 0x400): 1試合現在 勝敗表 -> 1 GAMES STANDINGS,
 # 勝 敗 分 勝率 ゲーム差 -> W L T PCT GB. 試合/勝/敗/分 glyphs are used by other screens, so the cells get pool tiles:
 # the glyphs only this map uses (現 在 表 ゲ ー ム 差) and the sheet's blanks no map references.
 {'module': 'EDEFC', 'nt': 0x30882, 'tiles': 0x2f146, 'base': 0x400, 'blank': 0x6501,
  'pool': [0x4a, 0x4b, 0x5a, 0x5b, 0x4c, 0x4d, 0x5c, 0x5d, 0x4e, 0x4f, 0x5e, 0x5f, 0xc8, 0xc9, 0xd8, 0xd9, 0xca, 0xcb,
           0xda, 0xdb, 0x62, 0x63, 0x72, 0x73, 0x8a, 0x9a, 0x16, 0x1c, 0x1e, 0x30, 0x8b, 0x9b, 0xe3, 0xef],
  'freed': [0x4a, 0x4b, 0x5a, 0x5b, 0x4c, 0x4d, 0x5c, 0x5d, 0x4e, 0x4f, 0x5e, 0x5f, 0xc8, 0xc9, 0xd8, 0xd9, 0xcb,
            0xda, 0xdb, 0x62, 0x63, 0x72, 0x73, 0x8a, 0x9a],
  'cells': [(8, 2, 8, 2, ' GAMES', 'tiny', 'l', (0, 2, 0)), (18, 2, 8, 2, 'STANDINGS', 'tiny', 'l', (0, 2, 0)),
            (7, 6, 1, 2, 'W', 'thin', 'c', (0, 2, 0)), (11, 6, 1, 2, 'L', 'thin', 'c', (0, 2, 0)),
            (15, 6, 1, 2, 'T', 'thin', 'c', (0, 2, 0)), (18, 6, 4, 2, 'PCT', 'thin', 'c', (0, 2, 0)),
            (25, 6, 2, 2, 'GB', 'thin', 'c', (0, 2, 0)),
            (8, 6, 1, 2, '', 'thin', 'c', (0, 2, 0)), (12, 6, 1, 2, '', 'thin', 'c', (0, 2, 0)), (16, 6, 1, 2, '', 'thin', 'c', (0, 2, 0)),
            (23, 6, 2, 2, '', 'thin', 'c', (0, 2, 0)), (27, 6, 3, 2, '', 'thin', 'c', (0, 2, 0))]},
 {'module': 'STEFC', 'nt': 0x495e, 'tiles': 0x68e9c, 'base': 0x000, 'pool': list(range(0xc0, 0x100)), 'cells': [
    (11, 19, 2, 2, '', 'big', 'l', (0, 0xF, 0xB)),          # DH制 -> DH
    (7, 22, 6, 2, 'EXTRA', 'big', 'l', (0, 0xF, 0xB)),      # 延長
    (7, 25, 6, 2, 'FIELD', 'big', 'l', (0, 0xF, 0xB)),      # 守備
 ], 'bmaps': [   # byte maps the code draws with the same tiles (file offset of [w][h] header, text, style, align, colours)
    (0x4880, 'FIELD', 'big', 'l', (0, 0xF, 0xB)),           # 守備 row, redrawn per mode
 ]},
 # pre-game lineup (plane A map 243cc, tiles 246e0 at 0x200): 先発オーダー -> STARTING LINEUP
 {'module': 'STEFC', 'nt': 0x243cc, 'tiles': 0x246e0, 'base': 0x200,
  'pool': [0x09, 0x0d, 0x0e, 0x0f, 0x16] + list(range(0x19, 0x20)) + list(range(0xd4, 0xe0)) + list(range(0xe4, 0x100)),
  'cells': [(4, 2, 4, 4, 'STARTING|LINEUP', 'tiny', 'c', (0, 2, 0))]},
 # main menu: 選手名鑑 (word map 57e8, glyph sheet 6f5a6 at 0x500) -> PLAYERS, in the glyph's own tiles
 {'module': 'STEFC', 'tiles': 0x6f5a6, 'base': 0x500, 'pool': list(range(0xa6, 0xae)) + list(range(0xb6, 0xbe)),
  'freed': list(range(0xa6, 0xae)) + list(range(0xb6, 0xbe)), 'cells': [],
  'wmaps': [(0x57e8, 'PLAYERS', 'big', 'c', (0, 0xF, 0xE))]},
 # loading dialog with Sonic (STEFC map 1cbf4, tiles 1bc90 at 0): 只今 読み込み中です / しばらく / お待ちください... ->
 # NOW LOADING / PLEASE WAIT..., in the glyph tiles only the dialog uses
 {'module': 'STEFC', 'nt': 0x1cbf4, 'tiles': 0x1bc90, 'base': 0x000,
  'pool': [0x0a, 0x0b, 0x0c, 0x0d, 0x0e, 0x0f, 0x1a, 0x1b, 0x1c, 0x1d, 0x1e, 0x1f, 0x2e, 0x2f, 0x3e, 0x3f, 0x4e, 0x4f,
           0x5e, 0x5f, 0x6a, 0x6b, 0x6c, 0x6d, 0x6e, 0x6f, 0x7a, 0x7b, 0x7c, 0x7d, 0x7e, 0x7f, 0x8c, 0x8d, 0x8e, 0x8f,
           0x9c, 0x9d, 0x9e, 0x9f, 0xa0, 0xa1, 0xac, 0xad, 0xae, 0xaf, 0xb0, 0xb1, 0xbc, 0xbd, 0xbe, 0xbf, 0xc0, 0xc1,
           0xca, 0xce, 0xcf, 0xd0, 0xd1, 0xde, 0xdf, 0xe0, 0xe1, 0xe2, 0xe3, 0xee, 0xef, 0xf0, 0xf1, 0xf2, 0xf3, 0xfe, 0xff],
  'freed': 'pool', 'cells': [
    (11, 16, 19, 2, ' NOW LOADING', 'bold', 'l', (0xF, 0xA, 0)),
    (11, 19, 19, 2, ' PLEASE WAIT...', 'bold', 'l', (0xF, 0xA, 0)),
    (11, 22, 19, 2, '', 'bold', 'l', (0xF, 0xA, 0))]},
 # pennant schedule map (byte-mode block): ・リーグ日程表 cells -> SCHEDULE; header tile a8 is also the table filler, kept
 {'module': 'STEFC', 'nt': 0xa9aa, 'tiles': 0x09e22, 'base': 0x500,
  # also the Japan Series header 日本シリーズ (byte map 98fe), whose glyphs share tiles ab/ac/bb/bc with the pool
  'pool': [0x0f, 0x1e, 0x1f] + list(range(0x94, 0xa0)) + [t for t in list(range(0xa4, 0xaf)) + list(range(0xb4, 0xbf)) + [0xc0, 0xc1, 0xd0, 0xd1] if t != 0xa8]
          + list(range(0xc2, 0xc8)) + list(range(0xd2, 0xd8)),
  'freed': [t for t in list(range(0xa4, 0xaf)) + list(range(0xb4, 0xbf)) + [0xc0, 0xc1, 0xd0, 0xd1] if t != 0xa8]
           + list(range(0xc2, 0xc8)) + list(range(0xd2, 0xd8)),
  'cells': [(3, 2, 13, 2, '  SCHEDULE', 'bold', 'l', (5, 2, 0))],
  'bmaps': [(0x98fe, '   JAPAN SERIES', 'bold', 'l', (5, 2, 0))]},
]


def tile_bytes(img, tx, ty):
    return bytes((img[ty * 8 + y][tx * 8 + x] << 4) | img[ty * 8 + y][tx * 8 + x + 1] for y in range(8) for x in range(0, 8, 2))


def picture(text, w, h, align):
    pic = gfxfont.render(text); tw = len(pic[0]); W, H = 8 * w, 8 * h
    assert tw <= W, (text, tw, W)
    x0 = {'l': 0, 'c': (W - tw) // 2, 'r': W - tw}[align]
    y0 = (H - 16) // 2
    img = [[0] * W for _ in range(H)]
    for y in range(16):
        if 0 <= y0 + y < H:
            for x in range(tw): img[y0 + y][x0 + x] = pic[y][x]
    return img


def apply_block(d, b):
    raw = bytearray(decompress(d, b['block'])[0]); packed_len = decompress(d, b['block'])[1] - b['block']
    word = bool(d[b['block'] + 1] & 0x80)
    maps = [(o, d[o], d[o + 1]) for o, *_ in b['labels']]
    pool = sorted({d[o + 2 + i] for o, w, h in maps for i in range(w * h)})
    new_tiles = {}; order = []
    plan = []
    for (o, text, align), (_, w, h) in zip(b['labels'], maps):
        img = picture(text, w, h, align); cells = []
        for ty in range(h):
            for tx in range(w):
                t = tile_bytes(img, tx, ty)
                if t not in new_tiles: new_tiles[t] = len(order); order.append(t)
                cells.append(new_tiles[t])
        plan.append((o, cells))
    assert len(order) <= len(pool), ('%s: %d tiles needed, pool %d' % (hex(b['block']), len(order), len(pool)))
    for k, t in enumerate(order):
        raw[pool[k] * 32:pool[k] * 32 + 32] = t
    for o, cells in plan:
        for i, c in enumerate(cells): d[o + 2 + i] = pool[c]
    return (len(order), len(pool)) + recompress(d, b['block'], raw, 'gfx', b['module'])


def paint_image(text, style, align, colours, W):
    bg, fill, edge = colours
    pic = gfxfont.render_style(text, style, fill, edge); tw = len(pic[0]) if text else 0
    assert tw <= W, (text, tw, W)
    x0 = {'l': 0, 'c': (W - tw) // 2, 'r': W - tw}[align]
    img = [[bg] * W for _ in range(16)]
    for y in range(16):
        for x in range(tw):
            if pic[y][x]: img[y][x0 + x] = pic[y][x]
    return img


def apply_paint(d, m, block, entries):
    raw = bytearray(decompress(d, block)[0]); packed_len = decompress(d, block)[1] - block
    word = bool(d[block + 1] & 0x80); done = {}
    for _, _, base, grid, text, style, align, colours in entries:
        rows = [[int(t, 16) for t in r.split()] for r in grid.split('/')]
        h = len(rows); w = len(rows[0]); assert h in (1, 2) or h % 2 == 0
        img = []
        box = style.endswith('+box'); style = style.replace('+box', '')
        for band in range(0, h, 2):   # each 2-tile band holds one 16 px line; text lines separated by '|'
            line = text.split('|')[band // 2] if band // 2 < len(text.split('|')) else ''
            img += paint_image(line, style, align, colours, 8 * w)
        if h == 1: img = img[:8]   # one 8 px line ('small')
        if box:   # keep the label's 1 px frame from the original tiles
            for y in range(8 * h):
                for x in range(8 * w):
                    if x in (0, 8 * w - 1) or y in (0, 8 * h - 1):
                        k = rows[y // 8][x // 8] - base; b = raw[k * 32 + (y % 8) * 4 + (x % 8) // 2]
                        img[y][x] = b >> 4 if x % 2 == 0 else b & 15
        for ty in range(h):
            for tx in range(w):
                k = rows[ty][tx] - base; t = tile_bytes(img, tx, ty)
                if not 0 <= k < len(raw) // 32:
                    assert t == bytes([colours[0] * 17]) * 32, '%s: tile %03x outside block %05x' % (text, rows[ty][tx], block)
                    continue
                assert done.get(k, t) == t, '%s: shared tile %03x conflicts' % (text, rows[ty][tx])
                done[k] = t; raw[k * 32:k * 32 + 32] = t
    return (len(done),) + recompress(d, block, raw, 'paint', m)


_ORIG = {}


def slot(m, o):
    """packed size of the block in the original module: the room a rewritten block may use"""
    if m not in _ORIG: _ORIG[m] = open(f'work/fs/{m}.BIN', 'rb').read()
    return decompress(_ORIG[m], o)[1] - o


def recompress(d, o, raw, what, m='STEFC'):
    packed_len = slot(m, o)
    new = compress(bytes(raw), word=bool(d[o + 1] & 0x80))
    assert len(new) <= packed_len, ('%s %05x grows: %d > %d' % (what, o, len(new), packed_len))
    d[o:o + len(new)] = new
    return len(new), packed_len


def apply_remap(d, r):
    nt = bytearray(decompress(d, r['nt'])[0]) if r.get('nt') else None; raw = bytearray(decompress(d, r['tiles'])[0])
    pool = list(r['pool']); freed = set(r['pool'] if r.get('freed') == 'pool' else r.get('freed', []))
    assert all(raw[t * 32:t * 32 + 32] == bytes(32) or t in freed for t in pool), 'pool not blank'
    got = {}
    for o, text, style, align, colours in r.get('wmaps', []):   # raw word maps in the module: [w][h] + words
        w, h = d[o], d[o + 1]; words = [int.from_bytes(d[o + 2 + 2 * i:o + 4 + 2 * i], 'big') for i in range(w * h)]
        if 'blank_tile' in r:   # the maps' own empty cell, with each map's attribute bits
            attr = next(x & 0xF800 for x in words if x & 0x7ff != r['blank_tile']); blank = attr | r['blank_tile']
        else: blank = r.get('blank') or max(set(words), key=words.count); attr = next(x & 0xF800 for x in words if x != blank)
        img = []
        for band in range(0, h, 2):
            lines = text.split('|'); img += paint_image(lines[band // 2] if band // 2 < len(lines) else '', style, align, colours, 8 * w)
        for y in range(h):
            for x in range(w):
                t = tile_bytes(img, x, y)
                if t == bytes(32): word = blank
                else:
                    if t not in got: got[t] = pool.pop(0); raw[got[t] * 32:got[t] * 32 + 32] = t
                    word = attr | (r['base'] + got[t])
                d[o + 2 + 2 * (y * w + x):o + 4 + 2 * (y * w + x)] = word.to_bytes(2, 'big')
    for x0, y0, w, h, text, style, align, colours in r['cells']:
        cells = [(x0 + x, y0 + y) for y in range(h) for x in range(w)]
        attr = next((int.from_bytes(nt[(y * 64 + x) * 2:][:2], 'big') & 0xF800 for x, y in cells
                     if int.from_bytes(nt[(y * 64 + x) * 2:][:2], 'big')), 0)
        img = []
        for band in range(0, h, 2):
            lines = text.split('|'); img += paint_image(lines[band // 2] if band // 2 < len(lines) else '', style, align, colours, 8 * w)
        for y in range(h):
            for x in range(w):
                t = tile_bytes(img, x, y)
                if t == bytes([colours[0] * 17]) * 32 and colours[0] == 0: word = r.get('blank', 0)   # the screen's empty cell
                else:
                    if t not in got: got[t] = pool.pop(0); raw[got[t] * 32:got[t] * 32 + 32] = t
                    word = attr | (r['base'] + got[t])
                nt[((y0 + y) * 64 + x0 + x) * 2:((y0 + y) * 64 + x0 + x) * 2 + 2] = word.to_bytes(2, 'big')
    for o, text, style, align, colours in r.get('bmaps', []):
        w, h = d[o], d[o + 1]; img = paint_image(text, style, align, colours, 8 * w)
        for y in range(h):
            for x in range(w):
                t = tile_bytes(img, x, y)
                if t == bytes(32): b = 0
                else:
                    if t not in got: got[t] = pool.pop(0); raw[got[t] * 32:got[t] * 32 + 32] = t
                    b = got[t]; assert b < 0x100
                d[o + 2 + y * w + x] = b
    a = recompress(d, r['nt'], nt, 'map', r['module']) if nt is not None else None; b = recompress(d, r['tiles'], raw, 'tiles', r['module'])
    return len(got), len(r['pool']), a, b


def apply(disc):
    for m in sorted({b['module'] for b in BLOCKS} | {p[0] for p in PAINT} | {r['module'] for r in REMAP}):
        d = bytearray(disc.read(m + '.BIN'))
        for b in BLOCKS:
            if b['module'] == m: print('gfx %s %05x: %d/%d tiles, %d/%d bytes' % ((m, b['block']) + apply_block(d, b)))
        for blk in sorted({p[1] for p in PAINT if p[0] == m}):
            print('paint %s %05x: %d tiles, %d/%d bytes' % ((m, blk) + apply_paint(d, m, blk, [p for p in PAINT if p[0] == m and p[1] == blk])))
        for r in REMAP:
            if r['module'] == m: print('remap %s %05x: %d/%d pool tiles, map %s, tiles %s' % ((m, r['tiles']) + apply_remap(d, r)))
        disc.write(m + '.BIN', bytes(d))
