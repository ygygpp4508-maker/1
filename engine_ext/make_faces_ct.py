# -*- coding: utf-8 -*-
"""16편 표정: 코르소 지시(2026-12-20) "앞으로 표정 원래꺼" → 만화 표정 (엔진 기본 표정 + make_faces.py 의 kg_ 표정).
wz_faces_classic.py 처럼 이름만 ct_<인물>_<표정>.png 으로 복사한다. 현실감 표정은 쓰지 않음.

    python make_faces_ct.py <engine_root>
-> assets/generated/faces/ct_<인물>_<표정>.png  (인물: danbi ducheol cheonhwi guard vil)
kg_ 표정이 없으면 make_faces.py 를 먼저 돌린다.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXPR = "neutral smile laugh cheer proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad sleep".split()
MAP = {"neutral": "neutral", "smile": "happy", "laugh": "joy", "cheer": "kg_cheer", "proud": "kg_proud",
       "worried": "worried", "fear": "kg_fear", "shock": "kg_stunned", "teary": "teary", "cry": "cry", "pain": "pain",
       "grit": "kg_grit", "determined": "kg_determined", "scream": "scream", "awe": "shock", "smug": "smug",
       "cold": "kg_cold", "calm_sad": "sad", "sleep": "sleep"}
PEOPLE = ["danbi", "ducheol", "cheonhwi", "guard", "vil"]

if __name__ == "__main__":
    eng = sys.argv[1]
    d = os.path.join(eng, "assets", "generated", "faces")
    if not all(os.path.exists(os.path.join(d, v + ".png")) for v in MAP.values()):
        subprocess.run([sys.executable, os.path.join(HERE, "make_faces.py"), eng], check=True)
    n = 0
    for who in PEOPLE:
        for e in EXPR:
            shutil.copyfile(os.path.join(d, MAP[e] + ".png"), os.path.join(d, "ct_%s_%s.png" % (who, e)))
            n += 1
    print("ct faces:", n, "->", d)
