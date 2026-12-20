# -*- coding: utf-8 -*-
"""15편 표정 2차: 코르소 지시(2026-12-20) "15편도 표정 원래대로" -> 만화 표정 (엔진 기본 표정 + make_faces.py 의 kg_ 표정).
16편 make_faces_ct.py 와 같은 대응표. gm_<인물>_<표정>.png 를 만화 표정으로 덮어쓴다 (현실감 표정 make_faces_gm.py 는 쓰지 않음).

    python make_faces_gm_ct.py <engine_root>
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAP = {"neutral": "neutral", "smile": "happy", "laugh": "joy", "cheer": "kg_cheer", "proud": "kg_proud",
       "worried": "worried", "fear": "kg_fear", "shock": "kg_stunned", "teary": "teary", "cry": "cry", "pain": "pain",
       "grit": "kg_grit", "determined": "kg_determined", "scream": "scream", "awe": "shock", "smug": "smug",
       "cold": "kg_cold", "calm_sad": "sad", "sleep": "sleep", "tearsmile": "teary"}
PEOPLE = ["haru", "roko", "bera", "kai", "quest", "newbie", "player", "npc"]

if __name__ == "__main__":
    eng = sys.argv[1]
    d = os.path.join(eng, "assets", "generated", "faces")
    if not all(os.path.exists(os.path.join(d, v + ".png")) for v in MAP.values()):
        subprocess.run([sys.executable, os.path.join(HERE, "make_faces.py"), eng], check=True)
    n = 0
    for who in PEOPLE:
        for e, src in MAP.items():
            shutil.copyfile(os.path.join(d, src + ".png"), os.path.join(d, "gm_%s_%s.png" % (who, e)))
            n += 1
    av = os.path.join(eng, "assets", "avatars_classic")            # 인물 기본 얼굴도 만화 neutral 로
    for a in os.listdir(av):
        if a.startswith("gm_") and os.path.isdir(os.path.join(av, a)):
            shutil.copyfile(os.path.join(d, "neutral.png"), os.path.join(av, a, "face.png"))
    print("gm cartoon faces:", n, "->", d)
