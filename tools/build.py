"""build.py -- apply all patches to the track-1 ISO and write build/disc/ (cue + bin, audio tracks unchanged)."""
import os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from disc import Disc

os.chdir(os.path.join(os.path.dirname(__file__), '..'))
PATCHES = sys.argv[1:] or ["names_patch", "labels", "gfxlabels", "bkupchr", "license"]   # patch modules with apply(disc)


def main():
    d = Disc()
    for name in PATCHES:
        __import__(name).apply(d)
    os.makedirs('build/disc', exist_ok=True)
    open('build/t01.iso', 'wb').write(d.iso)
    out = 'build/disc/Pro Yakyuu Super League CD (English).bin'
    subprocess.run([sys.executable, 'tools/rebuild_bin.py', 'work/disc.bin', 'build/t01.iso', out], check=True)
    cue = open('work/disc.cue').read().replace('"disc.bin"', '"' + os.path.basename(out) + '"')
    open(out[:-4] + '.cue', 'w').write(cue)


if __name__ == '__main__':
    main()
