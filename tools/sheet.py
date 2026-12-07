"""sheet.py out.png img... -- grid contact sheet (4 per row, 2x scale off)."""
import sys
from PIL import Image
out, files = sys.argv[1], sys.argv[2:]
ims = [Image.open(f).convert('RGB') for f in files]
w = max(i.width for i in ims); h = max(i.height for i in ims); cols = min(4, len(ims))
o = Image.new('RGB', (w * cols, h * ((len(ims) + cols - 1) // cols)))
for k, i in enumerate(ims):
    o.paste(i, ((k % cols) * w, (k // cols) * h))
o.save(out)
