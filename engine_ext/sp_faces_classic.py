"""14편 표정을 이전(만화) 스타일로: 코르소 피드백 '표정 원래대로' (10편 wz_faces_classic.py 와 같은 방식).
sp_<사람>_<표정>.png 이름은 그대로 두고, 내용만 엔진 기본 표정 / kg_ 표정으로 바꾼다. 머리(머릿결 헤어)는 그대로.
python sp_faces_classic.py <engine_root>
"""
import glob, os, shutil, sys

MAP = {"neutral": "neutral", "smile": "happy", "laugh": "joy", "cheer": "joy", "proud": "kg_proud", "smug": "smug",
       "awe": "shock", "shock": "kg_stunned", "fear": "kg_fear", "terror": "terror", "scream": "scream",
       "worried": "worried", "calm_sad": "sad", "ashamed": "kg_regret", "determined": "kg_determined", "grit": "kg_grit",
       "cold": "kg_cold", "cry": "cry", "teary": "teary", "tearsmile": "kg_tearsmile", "sleep": "sleep",
       "struggle": "pain", "pain": "pain", "longing": "sad", "eyes_closed_tight": "pain"}
d = os.path.join(sys.argv[1], "assets", "generated", "faces")
for p in sorted(glob.glob(os.path.join(d, "sp_*.png"))):
    expr = os.path.basename(p)[3:-4].split("_", 1)[1]
    src = os.path.join(d, MAP.get(expr, "neutral") + ".png")
    shutil.copyfile(src, p)
    print(os.path.basename(p), "<-", MAP.get(expr, "neutral"))
