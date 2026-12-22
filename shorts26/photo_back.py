# -*- coding: utf-8 -*-
"""손 사진 뒷면(인화지 뒷면) 그림과 gp_photo.py 뒷면 재질. usage: photo_back.py <engine_ext> <font.ttf>"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

X, FONT = sys.argv[1], sys.argv[2]
im = Image.new("RGB", (970, 670), "#e9dfc8")
d = ImageDraw.Draw(im)
d.rounded_rectangle((36, 36, 934, 634), 24, outline="#b9a57f", width=8)
f1, f2 = ImageFont.truetype(FONT, 170), ImageFont.truetype(FONT, 92)
d.text((485, 270), "졸업 사진", font=f1, fill="#7a5f3c", anchor="mm")
d.text((485, 440), "우리 반 모두 함께", font=f2, fill="#94794f", anchor="mm")
im.save(os.path.join(X, "gp_photos", "gp_back.jpg"), quality=92)
p = os.path.join(X, "gp_photo.py")
s = open(p, encoding="utf-8").read()
if "gp_back" not in s:
    s = s.replace("    M += [0] * 5\n", "    M += [2 if d < 0 else 0] + [0] * 4\n")
    s = s.replace("extra=((PAPER, 0.9, 0.0),))", "extra=((PAPER, 0.9, 0.0),) * (2 if d < 0 else 1))")
    s = s.replace("    ob.data.materials[1] = _mat(img)\n", "    ob.data.materials[1] = _mat(img)\n    if d < 0:\n        ob.data.materials[2] = _mat(\"gp_back\")\n")
    s = s.replace("    return ob\n", "        if p.material_index == 2:                       # 뒷면 (반대쪽에서 보므로 좌우를 뒤집음)\n"
                  "            for li in p.loop_indices:\n                c = ob.data.vertices[ob.data.loops[li].vertex_index].co\n"
                  "                uv.data[li].uv = (0.5 + d * c.x / (2 * (w + b)), c.z / (h + 2 * b))\n    return ob\n", 1)
    open(p, "w", encoding="utf-8").write(s)
