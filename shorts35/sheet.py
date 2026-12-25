# 장면별 시험 프레임을 크게 모아 보기: python sheet.py <tf_dir> <out.jpg> seg...
import glob, sys
from PIL import Image, ImageDraw
W, H = 225, 400
tiles = []
for s in sys.argv[3:]:
    for f in sorted(glob.glob("%s/%s/frames/*.png" % (sys.argv[1], s))):
        im = Image.open(f).convert("RGB").resize((W, H)); ImageDraw.Draw(im).text((6, 6), s, fill=(255, 255, 0)); tiles.append(im)
c = Image.new("RGB", (W * 8, H * ((len(tiles) + 7) // 8)))
for i, t in enumerate(tiles):
    c.paste(t, ((i % 8) * W, (i // 8) * H))
c.save(sys.argv[2], quality=85)
