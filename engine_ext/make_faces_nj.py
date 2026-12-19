# -*- coding: utf-8 -*-
"""13편 사부님(할아버지) 현실감 표정: 9편 make_faces_ng 얼굴 + 주름, 굵은 흰 눈썹 (전부 자체 그림, 상업용 OK).

    python make_faces_nj.py <engine_root> [sheet.jpg]
-> assets/generated/faces/nj_ms_<표정>.png

장면 표정 이름 -> 사부님 얼굴: MS_FACES (build_clip 에서 "ms" 의 표정을 이 표로 바꿔 쓴다).
"""
import inspect
import os
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_faces_ng as NG  # noqa: E402
import make_faces_wz as WZ  # noqa: E402
from make_faces_ng import Face  # noqa: E402


def _old_eye_fn():
    """make_faces_ng 의 눈을 할아버지 눈으로: 바깥 속눈썹(여성스러워 보임)을 빼고, 윗눈꺼풀 선을 가늘게,
    눈을 조금 가늘게, 처진 눈꺼풀 주름을 한 줄 더."""
    src = textwrap.dedent(inspect.getsource(Face.eye))
    src = src.replace("w, h = 112, 50 * open_ + 18 * wide", "w, h = 108, 44 * open_ + 18 * wide")
    src = src.replace("wd = int((6 + 9 * math.sin(math.pi * min(1, u * 1.2))) * S)",
                      "wd = int((5 + 5 * math.sin(math.pi * min(1, u * 1.2))) * S)")
    src = src.replace("d.line(P(ox, oy, ox - side * 20, oy - 10), fill=self.ink, width=7 * S)", "pass")
    src = src.replace("for k in range(3):                                   # 바깥 속눈썹 몇 가닥", "for k in range(0):")
    src = src.replace("for k in range(4):", "for k in range(0):")                 # 감은 눈 속눈썹
    src = src.replace("        self.comp(lay, 0.6)\n",
                      "        crease2 = bez((outer + side * 4, cy - h * 0.2 + lid_tilt * 14 + 6), (cx - side * w * 0.2, ty - h * 1.25 - 16),\n"
                      "                      (inner - side * 26, cy - h * 0.75))\n"
                      "        d.line([tuple(P(*p)) for p in crease2], fill=self.ink[:3] + (60,), width=3 * S, joint=\"curve\")\n"
                      "        self.comp(lay, 0.6)\n", 1)
    ns = dict(vars(NG))
    exec(src, ns)
    return ns["eye"]


class OldFace(Face):
    eye = _old_eye_fn()

    def brows(self, y=372, **kw):                     # 굵고 숱 많은 흰 눈썹
        kw.setdefault("thick", 1.55)
        Face.brows(self, y, **kw)


def X_battlecry(f):       # 호통 / 외침 (아이들을 지키며 막아섬)
    f.brows(inner_down=1.0); f.eyes(open_=1.0, wide=0.4, pupil=0.85); f.nose(); f.cheeks(40); f.mouth(open_=0.9, w=1.0)


def X_pain(f):            # 아픔 (쓰러짐)
    f.brows(inner_down=0.6, inner_up=0.6); f.eyes(open_=0.25, squint=0.7); f.nose(); f.cheeks(30); f.mouth("sad", open_=0.25, w=0.9)
    f.sweat()


def X_cheer(f):           # 함께 크게 웃음 (축제)
    f.brows(raise_=0.5); f.eyes(open_=0.45, squint=0.75); f.nose(); f.cheeks(85); f.mouth(open_=0.6, smile=1.3, w=1.05)


ALL = dict(WZ.ALL, battlecry=X_battlecry, pain=X_pain, cheer=X_cheer)
SPEC = dict(iris="#3a2a20", brow="#eeece6", lip="#a8665e", seed=41, old=True, tired=True)
KEYS = "neutral cold smile worried battlecry pain longing sleep cheer shock determined awe calm_sad".split()

# 장면에서 쓰는 표정 이름 -> 사부님 얼굴
MS_FACES = {"neutral": "nj_ms_neutral", "kg_cold": "nj_ms_cold", "happy": "nj_ms_smile", "kg_worry": "nj_ms_worried",
            "worried": "nj_ms_worried", "kg_battlecry": "nj_ms_battlecry", "pain": "nj_ms_pain",
            "kg_tearsmile": "nj_ms_longing", "sleep": "nj_ms_sleep", "kg_cheer": "nj_ms_cheer", "shock": "nj_ms_shock",
            "kg_determined": "nj_ms_determined", "kg_proud": "nj_ms_smile", "sad": "nj_ms_calm_sad",
            "terror": "nj_ms_shock", "kg_fear": "nj_ms_shock", "joy": "nj_ms_cheer", "grin": "nj_ms_smile"}


def main():
    eng = sys.argv[1]
    out = os.path.join(eng, "assets", "generated", "faces")
    os.makedirs(out, exist_ok=True)
    names = []
    for k in KEYS:
        f = OldFace(SPEC)
        f.wrinkles(1.15)
        ALL[k](f)
        nm = "nj_ms_" + k
        f.save(os.path.join(out, nm + ".png"))
        names.append(nm)
    print("faces", len(names))
    if len(sys.argv) > 2:
        NG.sheet(out, sys.argv[2], names)


if __name__ == "__main__":
    main()
