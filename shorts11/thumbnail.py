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
    g = Image.new("L", (1, 1920))
    for y in range(1920):                       # 위쪽과 아래쪽을 어둡게 해서 글자가 잘 보이게
        top = max(0.0, 1 - y / 760)
        bot = max(0.0, (y - 1450) / 470)
        g.putpixel((0, y), int(190 * max(top, bot)))
    shade = Image.merge("RGBA", [Image.new("L", (1080, 1920), 0)] * 3 + [g.resize((1080, 1920))])
    im.alpha_composite(shade)
    O.stroke_text(im, (540, 200), "F급 쓰레기 지팡이가", 116, (255, 255, 255), 12)
    O.stroke_text(im, (540, 370), "태초의 지팡이였다", 132, (255, 213, 106), 13)
    O.stroke_text(im, (540, 1650), "마을 1위도 진 보스를", 104, (255, 255, 255), 11)
    O.stroke_text(im, (540, 1800), "꼴찌인 내가 잡았다", 118, (190, 150, 255), 12)
    im.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    O.ctx["fonts"] = sys.argv[2]
    make(sys.argv[1], sys.argv[3])
