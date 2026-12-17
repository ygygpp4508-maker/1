# -*- coding: utf-8 -*-
"""9:16 thumbnail (1080x1920) from one engine frame rendered at full res.

render the frame:  SEG=<beat> python bounce/run.py <clip>/story.py --res 1080x1920 --samples 8 --quality final \
                       --sheet-only --frames N-N --out /tmp/thumb/<x>
usage: python thumbnail.py <frame.png> <fonts_dir> <out.jpg> "<bottom line>" [badge text] [badge colour r,g,b | rainbow]
"""
import sys

from PIL import Image, ImageEnhance

import overlay as O


def make(src, out, sub=None, badge=None, panel=None):
    im = Image.open(src).convert("RGB")
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.2)).enhance(1.06).convert("RGBA")
    a = Image.new("L", (1, 1920))
    for y in range(1920):
        a.putpixel((0, y), int(170 * max(0, 1 - y / 700)))
    im.alpha_composite(Image.merge("RGBA", [Image.new("L", (1080, 1920), 0)] * 3 + [a.resize((1080, 1920))]))
    O.stroke_text(im, (540, 190), "울면 눈물이", 160, (255, 255, 255), 14)
    O.sub_line.__globals__["SUB_Y"] = 390
    pieces = O.outlined("보석", 190, (110, 200, 255), 16), O.outlined("이 되는", 170, (255, 226, 60), 16)
    w = pieces[0].width + pieces[1].width - 50
    im.alpha_composite(pieces[0], (540 - w // 2, 390 - pieces[0].height // 2))
    im.alpha_composite(pieces[1], (540 - w // 2 + pieces[0].width - 50, 390 - pieces[1].height // 2 + 8))
    O.stroke_text(im, (540, 585), "세상", 190, (255, 226, 60), 16)
    if badge:
        b = O.badge_img(badge, panel)
        b = b.resize((int(b.width * 1.25), int(b.height * 1.25)), Image.LANCZOS)
        im.alpha_composite(b, (540 - b.width // 2, 1380))
    if sub:
        O.stroke_text(im, (540, 1680), sub, 110, (255, 255, 255), 12)
    im.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    O.ctx["fonts"] = sys.argv[2]
    badge = sys.argv[5] if len(sys.argv) > 5 else None
    pc = sys.argv[6] if len(sys.argv) > 6 else "29,78,216"
    panel = None if pc == "rainbow" else tuple(int(v) for v in pc.split(","))
    make(sys.argv[1], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None, badge, panel)
