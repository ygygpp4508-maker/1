# -*- coding: utf-8 -*-
"""유튜브 채널 배너 2560x1440: 엔진 렌더(1920x1080) 를 키우고, 가운데 안전영역(1546x423) 안에 글자.

    python banner.py <frame.png> <fonts_dir> <out.jpg> [guide.jpg]
"""
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shorts6"))
import overlay as O  # noqa: E402

W, H = 2560, 1440
SAFE = ((W - 1546) // 2, (H - 423) // 2, (W + 1546) // 2, (H + 423) // 2)


def make(src, out, guide=None):
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.08).convert("RGBA")
    T = lambda xy, s, txt, col: O.stroke_text(im, xy, txt, s, col, max(3, round(s * 0.07)))
    T((745, 660), 176, "코르소", (255, 255, 255))
    T((745, 820), 60, "로블록스 상상 숏폼", (255, 170, 70))
    T((1810, 665), 92, "만약 이런", (255, 230, 90))
    T((1810, 785), 92, "세상이라면?", (255, 230, 90))
    im.convert("RGB").save(out, quality=95)
    if guide:
        g = im.convert("RGB")
        d = ImageDraw.Draw(g)
        d.rectangle(SAFE, outline=(255, 40, 40), width=6)
        d.rectangle(((W - 2560) // 2, (H - 423) // 2, W, (H + 423) // 2), outline=(255, 255, 0), width=0)
        g.resize((1280, 720), Image.LANCZOS).save(guide, quality=90)


if __name__ == "__main__":
    O.ctx["fonts"] = sys.argv[2]
    make(sys.argv[1], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
