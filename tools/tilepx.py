"""tilepx.py VRAMDUMP ROWS -- print 4bpp tiles as colour indices; ROWS = 't,t,t/t,t,t' (rows of tile numbers, hex)."""
import sys
v = open(sys.argv[1], 'rb').read()
for row in sys.argv[2].split('/'):
    ts = [int(t, 16) for t in row.split(',')]
    for y in range(8):
        print(''.join(('.' if c == 0 else '%x' % c) for t in ts for c in
                      [(v[t * 32 + y * 4 + x // 2] >> (4 if x % 2 == 0 else 0)) & 15 for x in range(8)]))
