# -*- coding: utf-8 -*-
"""9:16 썸네일 (1080x1920): 엔진 프레임 한 장 (1080x1920 렌더) + 제목.

프레임 렌더:  SEG=<beat> python bounce/run.py <clip>/story.py --fps 24 --res 1080x1920 --samples 8 --quality final \
                  --sheet-only --frames N-N --out /tmp/thumb/<beat>
사용법: python thumbnail.py <frame.png> <fonts_dir> <out.jpg>
"""
import sys

from PIL import Image, ImageEnhance

import overlay as O


def make(src, out):
    im = Image.open(src).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.2)).enhance(1.08).convert("RGBA")
    # 글자 안전 구역 (코르소 규칙): 1080x1920 기준 세로 430~1500, 가운데 폭 880 안
    SAFE_Y0, SAFE_Y1, SAFE_W = 430, 1500, 880
    g = Image.new("L", (1, 1920))
    for y in range(1920):                       # 글자 줄 뒤만 어둡게 (위 430~720, 아래 1210~1500)
        a = max(0.0, 1 - abs(y - 575) / 260) if y < 1000 else max(0.0, 1 - abs(y - 1355) / 260)
        g.putpixel((0, y), int(170 * min(1.0, a * 1.4)))
    shade = Image.merge("RGBA", [Image.new("L", (1080, 1920), 0)] * 3 + [g.resize((1080, 1920))])
    im.alpha_composite(shade)
    lines = [(510, "들어온 건 7명", 112, (255, 255, 255), 12), (650, "나간 건 6명", 124, (255, 214, 90), 13),
             (1290, "새벽 3시 편의점", 100, (255, 255, 255), 11), (1425, "사라진 1명은 누구?", 104, (140, 230, 255), 12)]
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
