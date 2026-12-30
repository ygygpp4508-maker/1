import os
from story import LINES
N = dict(narr="찬들(내레이션)", cd="찬들", gm="순이 할머니", gd="황금 길드장", v2="레벨 2 지원자", vl="줄 선 사람", kg="몽실이", su="꼬마 순이")
O = "/mnt/project-files/43편_레벨_1만_뽑는_길드/"
os.makedirs(O + "work/음성", exist_ok=True); os.makedirs(O + "music", exist_ok=True)
H = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "head.md"), encoding="utf8").read()
open(O + "대본.md", "w", encoding="utf8").write(H + "".join("| %d | %s | %s |\n" % (i + 1, N[l["spk"]], l["cap"]) for i, l in enumerate(LINES)))
