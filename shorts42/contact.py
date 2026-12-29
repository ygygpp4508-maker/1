# 장면별 미리보기 프레임 모음 (검토용): python contact.py <pv_dir> <out.jpg> seg...
import glob, sys
from PIL import Image, ImageDraw
pv, out = sys.argv[1], sys.argv[2]
segs = [int(s) for s in sys.argv[3:]]
tiles = []
for s in segs:
    for f in sorted(glob.glob("%s/%d/frames/*.png" % (pv, s))):
        im = Image.open(f).convert("RGB").resize((144, 256))
        ImageDraw.Draw(im).text((6, 6), "%d" % s, fill=(255, 255, 0))
        tiles.append(im)
cols = 15
rows = (len(tiles) + cols - 1) // cols
c = Image.new("RGB", (144 * cols, 256 * rows))
for i, t in enumerate(tiles):
    c.paste(t, ((i % cols) * 144, (i // cols) * 256))
c.save(out, quality=88)
