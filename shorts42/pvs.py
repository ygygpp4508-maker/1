# 미리보기 모아 보기: python pvs.py out.jpg seg... (공유 폴더 pv/<seg>/*.png)
import sys, glob
from PIL import Image, ImageDraw
P = "/mnt/project-files/42편_답을_다_아는데_0점_맞는_아이/work/pv/"; W, H = 200, 356; T = []
for s in sys.argv[2:]:
    for f in sorted(glob.glob(P + s + "/*.png")):
        im = Image.open(f).convert("RGB").resize((W, H)); ImageDraw.Draw(im).text((5, 5), s, fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0)); T.append(im)
n = 9; c = Image.new("RGB", (W * n, H * ((len(T) + n - 1) // n)))
for i, t in enumerate(T): c.paste(t, (i % n * W, i // n * H))
c.save(sys.argv[1], quality=85); print(len(T))
