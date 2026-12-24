# -*- coding: utf-8 -*-
"""32편 세트A(mg_class·mg_board)를 엔진 위에 설치 (24편 mu_kitc, 28편 pk_kita, 29편 yg_kita 필요). 여러 번 실행해도 안전.

    python mg_installa.py <engine_root>
core/propinfo.py 에 등록: SEATS mg_class s<줄><열> (s00 = 화면 왼쪽 앞, s01 = 소품 mg_desk 자리), 앉는 면 1.0.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "mg_kita.py"), R)
if not os.path.exists(os.path.join(R, "mg_desk_part.py")):              # 책상 기준 모양: 소품2 창 것이 있으면 그대로 둠
    shutil.copy(os.path.join(HERE, "mg_desk_part.py"), R)
for s in ("mg_class", "mg_board"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# mg looks A begin", "# mg looks A end", """
try:
    import mg_kita as _mga  # noqa: F401  (registers mg_class / mg_board looks)
except Exception as _e:
    print("mg_kita:", _e)
""")
seats = {"s%d%d" % (j, i): (x, y, 0.0, 1.0) for j, y in enumerate((4.0, 0.0, -4.0, -8.0)) for i, x in enumerate((5.0, 0.0, -5.0))}
block(os.path.join(B, "core", "propinfo.py"), "# mg seats A begin", "# mg seats A end", 'SEATS["mg_class"] = %r' % seats)
print("mg sets A installed ->", sys.argv[1])
