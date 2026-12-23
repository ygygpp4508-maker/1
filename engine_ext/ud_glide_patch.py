# -*- coding: utf-8 -*-
"""do:"glide" 추가: 인물을 소품 path 와 똑같이 (직선 보간) 움직인다. 등에 탄 사람용.
{"who", "do": "glide", "pts": [[t, dx, dy, dz], ...]}  값은 처음 자리에서의 차이.   usage: python ud_glide_patch.py <engine_root>
"""
import os
import sys

p = os.path.join(sys.argv[1], "bounce/tools/plan_story.py")
s = open(p, encoding="utf8").read()
if "def glide_to(" not in s:
    s = s.replace("def slide(a, s, dist, dur=0.45):", '''def glide_to(a, pts):
    """Additive root offset, linear between keys (same as a prop path)."""
    @a.layer
    def fn(actor, t):
        k = pts[0]
        for p0, p1 in zip(pts, pts[1:]):
            if t >= p1[0]:
                k = p1
            elif t > p0[0]:
                u = (t - p0[0]) / (p1[0] - p0[0])
                k = [v0 + (v1 - v0) * u for v0, v1 in zip(p0, p1)]
                break
        return {"root.x": k[1], "root.y": k[2], "root.z": k[3]}


def slide(a, s, dist, dur=0.45):''', 1)
    s = s.replace('''        elif verb == "slide":
''', '''        elif verb == "glide":
            glide_to(a, d["pts"])
        elif verb == "slide":
''', 1)
    assert 'verb == "glide"' in s
    open(p, "w", encoding="utf8").write(s)
print("glide ok")
