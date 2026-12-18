# -*- coding: utf-8 -*-
"""5편 썸네일 글씨: 자막과 같은 기준 (테두리 글자 크기 7%, 2배로 그려 축소, 흐린 반투명 그림자).
usage: python thumbnail.py <render.png> <out.jpg>"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "BlackHanSans-Regular.ttf")


def text_layer(parts, size):
    SS = 2
    f = ImageFont.truetype(FONT, size * SS)
    sw = int(size * SS * 0.07)
    m = ImageDraw.Draw(Image.new("L", (1, 1)))
    ws = [m.textlength(t, font=f) for t, _ in parts]
    pad = sw * 4
    L = Image.new("RGBA", (int(sum(ws) + 2 * pad), int(size * SS * 1.4 + 2 * pad)), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    x = pad
    for (t, c), w in zip(parts, ws):
        d.text((x, pad), t, font=f, fill=c, stroke_width=sw, stroke_fill=(18, 18, 22))
        x += w
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0))
    sh.putalpha(L.getchannel("A").filter(ImageFilter.GaussianBlur(sw)).point(lambda p: int(p * 0.6)))
    out = Image.new("RGBA", L.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (int(sw * 0.4), int(sw * 1.0)))
    out.alpha_composite(L)
    return out.resize((L.width // SS, L.height // SS), Image.LANCZOS)


im = Image.open(sys.argv[1]).convert("RGBA").resize((1080, 1920), Image.LANCZOS)
LINES = [([("꼴찌 능력", (255, 255, 255))], 170, 110), ([("1cm", (255, 216, 74)), ("의 정체", (255, 255, 255))], 200, 300)]
if len(sys.argv) > 3 and sys.argv[3] == "plain":      # 정체를 숨기는 평범한 버전
    LINES = [([("내 능력은", (255, 255, 255))], 150, 1330), ([("1cm ", (255, 216, 74)), ("뜨기", (255, 255, 255))], 210, 1520)]
for parts, size, y in LINES:
    L = text_layer(parts, size)
    im.alpha_composite(L, ((1080 - L.width) // 2, y))
im.convert("RGB").save(sys.argv[2], quality=93)
