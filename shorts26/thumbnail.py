# -*- coding: utf-8 -*-
"""9:16 썸네일 (1080x1920): 엔진 프레임 한 장 (1080x1920 렌더) + 제목.

프레임 렌더:  SEG=<beat> python bounce/run.py <clip>/story.py --fps 24 --res 1080x1920 --samples 8 --quality final \
                  --sheet-only --frames N-N --out /tmp/thumb/<beat>
사용법: python thumbnail.py <frame.png> <fonts_dir> <out.jpg>
"""
import sys

from PIL import Image, ImageDraw, ImageEnhance

import overlay as O

BOY = (768, 926)


def make(src, out):
    im = Image.open(src).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.2)).enhance(1.08).convert("RGBA")
    # 글자 안전 구역 (코르소 규칙): 1080x1920 기준 세로 430~1500, 가운데 폭 880 안
    SAFE_Y0, SAFE_Y1, SAFE_W = 430, 1500, 880
    lines = [(494, "우리 반은 30명인데", 104, (255, 255, 255), 11), (620, "사진엔 31명?", 134, (255, 214, 90), 14)]
    for y, text, size, col, sw in lines:
        while True:
            t = O.outlined(text, size, col, sw)
            if t.width <= SAFE_W and y - t.height / 2 >= SAFE_Y0 and y + t.height / 2 <= SAFE_Y1:
                break
            size -= 2
            sw = max(8, int(size * 0.105))
        im.alpha_composite(t, (int(540 - t.width / 2), int(y - t.height / 2)))
        print("line", text, "size", size, "box", int(540 - t.width / 2), int(y - t.height / 2), t.width, t.height)
    k = 4                                        # 맨 뒷줄 끝 그 애에게 빨간 동그라미 (검정 테두리)
    r = Image.new("RGBA", (220 * k, 220 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(r)
    d.ellipse((14 * k, 14 * k, 206 * k, 206 * k), outline=(0, 0, 0, 255), width=22 * k)
    d.ellipse((19 * k, 19 * k, 201 * k, 201 * k), outline=(255, 48, 48, 255), width=12 * k)
    im.alpha_composite(r.resize((220, 220), Image.LANCZOS), (BOY[0] - 110, BOY[1] - 110))
    im.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    O.ctx["fonts"] = sys.argv[2]
    make(sys.argv[1], sys.argv[3])
