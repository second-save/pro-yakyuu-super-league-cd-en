"""extract.py -- work/disc.bin (single-bin image) -> work/t01.iso (track-1 user data) + work/fs/ (its files)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from disc import files

os.chdir(os.path.join(os.path.dirname(__file__), '..'))
SECTORS = 21975   # track 01 (MODE1/2352); track 02 starts at 04:53:00
b = open('work/disc.bin', 'rb').read()
iso = b''.join(b[s * 2352 + 16:s * 2352 + 2064] for s in range(SECTORS))
open('work/t01.iso', 'wb').write(iso)
os.makedirs('work/fs', exist_ok=True)
for name, (o, n) in files(iso).items():
    open(f'work/fs/{name}', 'wb').write(iso[o:o + n])
print(f'{len(files(iso))} files in work/fs')
