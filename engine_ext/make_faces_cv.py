# -*- coding: utf-8 -*-
"""17편 표정: 코르소 지시(2026-12-20) "앞으로 만들 영상도 표정 원래꺼" -> 원래 쓰던 만화 표정
(엔진 기본 표정 + make_faces.py 의 kg_ 표정). 16편 make_faces_ct.py 와 같은 대응표로 이름만 cv_<사람>_<표정>.png 으로 복사.
현실감 표정(14·15편)은 쓰지 않음.

    python make_faces_cv.py <engine_root> [sheet.jpg]
-> assets/generated/faces/cv_<사람>_<표정>.png
   사람: doha, serin, mask (주연), extra (택시·배달·대학생·할아버지), cop (경찰), mom (세린 엄마)
   whisper = 쉿 (작게 오므린 입 talk 얼굴. 손가락은 연출 포즈)
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAP = {"neutral": "neutral", "smile": "happy", "laugh": "joy", "cheer": "kg_cheer", "proud": "kg_proud",
       "worried": "worried", "fear": "kg_fear", "shock": "kg_stunned", "teary": "teary", "cry": "cry", "pain": "pain",
       "grit": "kg_grit", "determined": "kg_determined", "scream": "scream", "awe": "shock", "smug": "smug",
       "cold": "kg_cold", "calm_sad": "sad", "sleep": "sleep", "whisper": "talk"}
_MAIN = ("neutral smile laugh proud worried fear shock teary cry pain grit determined scream awe smug cold calm_sad "
         "sleep whisper").split()
PEOPLE = {
    "doha": _MAIN, "serin": _MAIN, "mask": _MAIN,
    "extra": "neutral smile laugh worried fear shock awe calm_sad sleep cold proud whisper".split(),
    "cop": "neutral smile determined shock worried cold proud calm_sad awe".split(),
    "mom": "neutral smile worried fear shock teary cry calm_sad laugh awe".split(),
}


def main():
    eng = sys.argv[1]
    d = os.path.join(eng, "assets", "generated", "faces")
    if not all(os.path.exists(os.path.join(d, v + ".png")) for v in MAP.values()):
        subprocess.run([sys.executable, os.path.join(HERE, "make_faces.py"), eng], check=True)
    names = []
    for who, keys in PEOPLE.items():
        for k in keys:
            nm = "cv_%s_%s" % (who, k)
            shutil.copyfile(os.path.join(d, MAP[k] + ".png"), os.path.join(d, nm + ".png"))
            names.append(nm)
    print("cv faces:", len(names), "->", d)
    if len(sys.argv) > 2:
        sys.path.insert(0, HERE)
        import make_faces_ng as NG
        NG.sheet(d, sys.argv[2], ["cv_doha_" + k for k in _MAIN])


if __name__ == "__main__":
    main()
