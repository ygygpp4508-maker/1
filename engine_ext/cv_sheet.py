# -*- coding: utf-8 -*-
"""스틸 png 들을 이름표 붙여 한 장으로: python cv_sheet.py <dir> <out.jpg> [cols] [cell]"""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6
cell = int(sys.argv[4]) if len(sys.argv) > 4 else 320
fs = sorted(glob.glob(os.path.join(d, "still_*.png")))
rows = (len(fs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cell, rows * (cell + 26)), (24, 26, 30))
dr = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/home/user/eng/assets/fonts/Montserrat-800.ttf", 17)
except Exception:
    font = ImageFont.load_default()
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB").resize((cell, cell), Image.LANCZOS)
    x, y = (i % cols) * cell, (i // cols) * (cell + 26)
    sheet.paste(im, (x, y + 26))
    dr.text((x + 6, y + 4), os.path.basename(f)[6:-4], fill=(240, 240, 240), font=font)
sheet.save(out, quality=88)
print(out, len(fs))
