# -*- coding: utf-8 -*-
"""story.py -> 사람이 보는 대본.md. usage: python make_md.py"""
import os
from story import LINES
HERE = os.path.dirname(os.path.abspath(__file__))
D = "/mnt/project-files/32편_1분_뒤가_보이는_안경/대본.md"
NAME = {"narr": "유찬(내레이션)", "hero": "유찬", "girl": "윤슬", "teach": "선생님", "kid": "반 친구"}
rows = ["| %d | %s | %s |" % (i, NAME[l["spk"]], l["cap"]) for i, l in enumerate(LINES, 1)]
open(D, "w", encoding="utf8").write(open(HERE + "/대본_머리말.md", encoding="utf8").read() + "\n## 대본\n| 번호 | 화자 | 대사(자막) |\n|---|---|---|\n" + "\n".join(rows) + "\n")
print(len(rows))
