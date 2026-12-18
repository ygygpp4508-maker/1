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
        bot = max(0.0, min(1.0, (y - 1180) / 300))   # 위쪽은 그대로 둬서 머리 위 빨간 0 이 보이게, 아래만 어둡게
        g.putpixel((0, y), int(205 * bot))
    shade = Image.merge("RGBA", [Image.new("L", (1080, 1920), 0)] * 3 + [g.resize((1080, 1920))])
    im.alpha_composite(shade)
    # 글자는 모두 아래쪽에 (위쪽 빨간 0 을 가리지 않게)
    O.stroke_text(im, (540, 1400), "신용 점수 0이면", 128, (255, 255, 255), 10)
    O.stroke_text(im, (540, 1570), "지워지는 세상", 150, (60, 240, 255), 11)
    O.stroke_text(im, (540, 1770), "오늘 아침, 내 점수가 0이 됐다", 84, (255, 70, 90), 8)
    im.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    O.ctx["fonts"] = sys.argv[2]
    make(sys.argv[1], sys.argv[3])
