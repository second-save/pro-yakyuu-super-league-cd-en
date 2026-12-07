"""Track-1 ISO helpers: file table (from the ISO9660 root) and read/write of a file inside the ISO."""
import struct

ISO = 'work/t01.iso'


def files(iso):
    pvd = iso[16 * 2048:17 * 2048]
    lba, size = struct.unpack('<I', pvd[158:162])[0], struct.unpack('<I', pvd[166:170])[0]
    b = iso[lba * 2048:lba * 2048 + size]; out = {}; i = 0
    while i < len(b):
        n = b[i]
        if n == 0: i = (i // 2048 + 1) * 2048; continue
        r = b[i:i + n]; name = r[33:33 + r[32]].decode('latin1').split(';')[0]
        if name not in ('\0', '\1'): out[name] = (struct.unpack('<I', r[2:6])[0] * 2048, struct.unpack('<I', r[10:14])[0])
        i += n
    return out


class Disc:
    def __init__(self, path=ISO):
        self.iso = bytearray(open(path, 'rb').read()); self.table = files(self.iso)

    def read(self, name):
        o, n = self.table[name]; return bytes(self.iso[o:o + n])

    def write(self, name, data):
        o, n = self.table[name]
        assert len(data) == n, f'{name}: size {len(data):#x} != {n:#x}'
        self.iso[o:o + n] = data
