"""코르소 프로필: 공원에서 손 흔드는 상반신 클로즈업. FACE / SET / AZ 환경변수로 바꿔 렌더.

    FACE=grin python bounce/run.py <this> --fps 24 --res 1080x1080 --samples 16 --quality final --sheet-only
"""
import os
import sys

B = "/tmp/eng/bounce"
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402
import act as A  # noqa: E402
import shots as C  # noqa: E402

F = anim.F30


def build():
    face = os.environ.get("FACE", "grin")
    S = anim.Scene("profile_" + face, duration=1.6, set_name=os.environ.get("SET", "park"))
    me = S.actor("corso", avatar="k_corso", x=float(os.environ.get("X", "0")), y=float(os.environ.get("Y", "0")),
                 yaw=float(os.environ.get("YAW", "0")))
    me.face(0.0, face)
    A.wave(me, 0.1, side="r", n=3, face=face)
    C.shot(S, 0.0, me, size=(lambda v: float(v) if v[0].isdigit() else v)(os.environ.get("SIZE", "close")), top_y=float(os.environ.get("TOPY", "0.35")), side=float(os.environ.get("SIDE", "0")), height="chest",
           az=float(os.environ.get("AZ", "18")), move="hold", amount=0.0, drift=0.0)
    return S
