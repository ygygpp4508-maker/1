import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C  # noqa
ROW = os.environ.get("CAST", "k_me,k_dad").split(",")
FACES = dict(x.split(":") for x in os.environ.get("FACES", "").split(",") if x)

def build():
    S = anim.Scene("castsheet", duration=4 / 24, set_name=os.environ.get("SET", "baseplate"))
    A = []
    n = len(ROW)
    for i, nm in enumerate(ROW):
        a = S.actor(nm + "_%d" % i, avatar=nm, x=(i - (n - 1) / 2) * 3.2, y=0.0, yaw=0)
        a.face(0, FACES.get(nm, "happy"))
        A.append(a)
    C.shot(S, 0 / 24, A, size="wide", height="chest", az=0, move="hold")
    C.shot(S, 1 / 24, A[0], size="medium", height="chest", az=0, move="hold")
    C.shot(S, 2 / 24, A[0], size="close", height="chest", az=25, move="hold")
    C.shot(S, 3 / 24, A[min(1, n - 1)], size="medium", height="chest", az=140, move="hold")
    return S
