"""dis.py file base addr [count] -- disassemble 68000 code from a raw big-endian dump loaded at base."""
import sys, capstone
d = open(sys.argv[1], 'rb').read(); base = int(sys.argv[2], 16); a = int(sys.argv[3], 16)
n = int(sys.argv[4]) if len(sys.argv) > 4 else 40
md = capstone.Cs(capstone.CS_ARCH_M68K, capstone.CS_MODE_BIG_ENDIAN | capstone.CS_MODE_M68K_000)
for i in md.disasm(d[a - base:], a):
    print(f'{i.address:06x}  {i.bytes.hex():<20} {i.mnemonic} {i.op_str}')
    n -= 1
    if n <= 0: break
