"""4편 캐릭터 시안 렌더: python bounce/run.py <this> --fps 24 --sheet-only --res 720x1280
프레임 1: 전체 라인업(와이드) / 2: 주인공 소녀 정면 / 3: 소녀 옆뒤(땋은 머리) / 4: 엄마·아빠 / 5: 촌장·상인.
CAST env 로 줄을 바꿀 수 있음."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C  # noqa

ROW = os.environ.get("CAST", "sj_granny,sj_farmer,sj_villager_w,sj_chief,sj_mom,sj_girl,sj_dad,sj_merchant,sj_man,sj_woman2,sj_boy,sj_youth").split(",")
FACES = dict(sj_girl=os.environ.get("GFACE", "happy"), sj_chief="smug", sj_mom="happy", sj_dad="happy")


def build():
    S = anim.Scene("castsheet", duration=6 / 24, set_name=os.environ.get("SET", "baseplate"))
    A = {}
    n = len(ROW)
    for i, nm in enumerate(ROW):
        a = S.actor(nm + "_%d" % i, avatar=nm, x=(i - (n - 1) / 2) * 3.2, y=0.0, yaw=0)
        a.face(0, FACES.get(nm, "happy"))
        A[nm] = a
    g = A["sj_girl"]
    C.shot(S, 0 / 24, list(A.values()), size="wide", height="chest", az=0, move="hold")
    C.shot(S, 1 / 24, g, size="medium", height="chest", az=0, move="hold")
    C.shot(S, 2 / 24, g, size="close", height="chest", az=25, move="hold")
    C.shot(S, 3 / 24, g, size="medium", height="chest", az=140, move="hold")
    C.shot(S, 4 / 24, [A["sj_mom"], A["sj_girl"], A["sj_dad"]], size="medium", height="chest", az=0, move="hold")
    C.shot(S, 5 / 24, [A["sj_chief"], A["sj_merchant"]], size="medium", height="chest", az=15, move="hold")
    return S
