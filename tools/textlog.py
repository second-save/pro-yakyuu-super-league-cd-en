"""textlog.py < hits -- decode renderer hits (bp s x 7d82) into: return addr, a0, text."""
import sys; sys.path.insert(0, 'tools')
from charmap import decode
seen = set()
for l in sys.stdin:
    if not l.startswith('hit'): continue
    f = dict(x.split('=', 1) for x in l.split() if '=' in x and not x.startswith('(a0)'))
    ret = l.split('stack:')[1].split()[0]; raw = bytes.fromhex(l.split('(a0):')[1].strip())
    r = decode(raw + b'\xff'); t = r[0] if r else '?' + raw.hex()
    key = (ret, f['a0'], t)
    if key in seen: continue
    seen.add(key); print(f'ret={ret[-5:]} a0={f["a0"]:>6} d2={f["d2"]:>3} {t}')
