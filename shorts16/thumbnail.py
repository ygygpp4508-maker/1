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
        top = max(0.0, 1 - abs(y - 560) / 330) if y < 900 else 0.0
        bot = max(0.0, 1 - abs(y - 1400) / 300) if y > 1100 else 0.0
        g.putpixel((0, y), int(190 * max(top, bot)))
    shade = Image.merge("RGBA", [Image.new("L", (1080, 1920), 0)] * 3 + [g.resize((1080, 1920))])
    im.alpha_composite(shade)
    # 쇼츠 목록·검색에서 위아래·양옆이 잘려 보여도 안 잘리게 글자는 가운데 안전 구역(y 430~1500, 폭 880 안)에만
    O.stroke_text(im, (540, 490), "뚱뚱한 고양이가", 96, (255, 255, 255), 11)
    O.stroke_text(im, (540, 625), "전설의 검사였다", 108, (255, 214, 90), 12)
    O.stroke_text(im, (540, 1330), "무시받던 대장간 소녀와", 80, (255, 255, 255), 10)
    O.stroke_text(im, (540, 1450), "마왕을 다시 봉인하다", 88, (200, 225, 255), 11)
    im.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    O.ctx["fonts"] = sys.argv[2]
    make(sys.argv[1], sys.argv[3])
