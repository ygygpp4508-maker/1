# -*- coding: utf-8 -*-
"""9:16 썸네일 (1080x1920): 엔진 프레임 한 장 (1080x1920 렌더) + 제목.

프레임 렌더:  SEG=<beat> python bounce/run.py <clip>/story.py --fps 24 --res 1080x1920 --samples 8 --quality final \
                  --sheet-only --frames N-N --out /tmp/thumb/<beat>
사용법: python thumbnail.py <frame.png> <fonts_dir> <out.jpg>
"""
import sys

from PIL import Image, ImageDraw, ImageEnhance

import overlay as O

def make(src, out):
    im = Image.open(src).convert("RGB").crop((120, 300, 1500, 2753)).resize((1080, 1920), Image.LANCZOS)            # 1620x2880 렌더에서 잘라 인물을 글자 위로 올림
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.2)).enhance(1.06)
    im = ImageEnhance.Brightness(im).enhance(1.0).convert("RGBA")
    # 글자 안전 구역 (코르소 규칙): 1080x1920 기준 세로 430~1500, 가운데 폭 880 안
    SAFE_Y0, SAFE_Y1, SAFE_W = 430, 1500, 880
    lines = [(1232, "레벨 1만 뽑는", 150, (255, 255, 255), 16), (1396, "꼴찌 길드", 200, (255, 214, 64), 21)]
    for y, text, size, col, sw in lines:
        while True:
            t = O.outlined(text, size, col, sw)
            if t.width <= SAFE_W and y - t.height / 2 >= SAFE_Y0 and y + t.height / 2 <= SAFE_Y1:
                break
            size -= 2
            sw = max(8, int(size * 0.105))
        im.alpha_composite(t, (int(540 - t.width / 2), int(y - t.height / 2)))
        print("line", text, "size", size, "box", int(540 - t.width / 2), int(y - t.height / 2), t.width, t.height)
    im.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    O.ctx["fonts"] = sys.argv[2]
    make(sys.argv[1], sys.argv[3])
