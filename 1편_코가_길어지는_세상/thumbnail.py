# -*- coding: utf-8 -*-
"""9:16 thumbnail (1080x1920) from one engine frame rendered at full res.

render the frame:  SEG=<beat> python bounce/run.py <clip>/story.py --res 1080x1920 --samples 8 --sheet-only \
                       --frames N-N --out /tmp/thumb/<beat>
usage: python thumbnail.py <frame.png> <fonts_dir> <out.jpg> "<bottom line>"
"""
import sys

from PIL import Image, ImageEnhance

import overlay as O


def make(src, out, sub=None):
    im = Image.open(src).convert("RGB")
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.25)).enhance(1.08).convert("RGBA")
    a = Image.new("L", (1, 1920))
    for y in range(1920):
        a.putpixel((0, y), int(170 * max(0, 1 - y / 700)))
    im.alpha_composite(Image.merge("RGBA", [Image.new("L", (1080, 1920), 0)] * 3 + [a.resize((1080, 1920))]))
    O.stroke_text(im, (540, 200), "거짓말을 하면", 150, (255, 255, 255), 14)
    O.stroke_text(im, (540, 380), "코가 길어지는", 170, (255, 226, 60), 16)
    O.stroke_text(im, (540, 570), "세상", 190, (255, 226, 60), 16)
    if sub:
        O.stroke_text(im, (540, 1660), sub, 110, (255, 255, 255), 12)
    im.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    O.ctx["fonts"] = sys.argv[2]
    make(sys.argv[1], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
