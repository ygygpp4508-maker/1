# -*- coding: utf-8 -*-
"""25편 신문 소품(nw_paper.py)을 엔진에 설치 (여러 번 실행해도 안전).

    python nw_paper_install.py <engine_root> [--keep-photos]

- bounce/render/ 에 코드, 글자 윤곽선, nw_paper_art/ 그림 복사. --keep-photos 면 엔진에 이미 있는 nw_photo*.png 는 덮지 않음
- 사진을 손 소품 그림에 다시 붙임 (pillow 가 있을 때)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
keep = "--keep-photos" in sys.argv
R = os.path.join(eng, "bounce", "render")
for f in ("nw_paper.py", "nw_paper_layout.py", "nw_paper_text.py", "nw_paper_letters.json"):
    shutil.copy(os.path.join(HERE, f), R)
A = os.path.join(R, "nw_paper_art")
os.makedirs(A, exist_ok=True)
for f in sorted(os.listdir(os.path.join(HERE, "nw_paper_art"))):
    if f.endswith(".png") and not (keep and f.startswith("nw_photo") and os.path.exists(os.path.join(A, f))):
        shutil.copy(os.path.join(HERE, "nw_paper_art", f), A)
sys.path.insert(0, HERE)
try:
    import nw_paper_layout
    nw_paper_layout.bake_hands(A)
except ImportError as e:
    print("nw_paper: pillow 없음, 손 소품 사진은 들어 있던 그림 그대로:", e)

p = os.path.join(R, "kingdom_props.py")
t = open(p, encoding="utf8").read()
if "# nw_paper" in t:
    i, j = t.index("# nw_paper"), t.find("# end nw_paper")
    t = t[:i].rstrip() + "\n" + (t[j + len("# end nw_paper"):] if j >= 0 else "")
open(p, "w", encoding="utf8").write(t.rstrip() + """

# nw_paper (25편, engine_ext/nw_paper_install.py)
try:
    import nw_paper as _nwp
    BUILDERS.update(_nwp.BUILDERS)
    SIZES.update(_nwp.SIZES)
except ImportError as _e:
    print("nw_paper:", _e)
# end nw_paper
""")
print("nw_paper installed ->", eng)
