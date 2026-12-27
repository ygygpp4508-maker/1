# 여러 장면 한 장씩 모아 보기: python grid.py <dir> <out.jpg> <열> seg...
import glob, sys
from PIL import Image, ImageDraw
n = int(sys.argv[3]); W, H = 1960 // n, 1960 // n * 16 // 9; T = []
for s in sys.argv[4:]:
    for f in sorted(glob.glob("%s/%s/frames/*.png" % (sys.argv[1], s))):
        im = Image.open(f).convert("RGB").resize((W, H)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 26, 14), fill=(0, 0, 0)); d.text((3, 1), s, fill=(255, 255, 0))
        d.line((0, int(H * .72), 12, int(H * .72)), fill=(255, 0, 0)); T.append(im)
c = Image.new("RGB", (W * n, H * -(-len(T) // n)))
for i, t in enumerate(T): c.paste(t, (i % n * W, i // n * H))
c.save(sys.argv[2], quality=88)
