"""5편 썸네일 장면: 공중에 뜬 운동장 흙덩이·골대, 가운데 보랏빛 눈의 하준, 바닥에 납작 붙은 류진.
usage: python bounce/run.py <this> --fps 24 --res 1080x1920 --samples 32 --sheet-only --out /tmp/thumb"""
import os, sys
B = os.path.join(os.path.expanduser("~"), "town-story-engine", "bounce")
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "render")]
import anim, shots as C, act as A, use as U, propinfo  # noqa


def lib(S, name, x, y, z=0.0, yaw=0, scale=1.0, pitch=0):
    p = dict(kind="lib", prop=name, name=name, pos=(x, y, z), yaw=yaw, scale=scale,
             size=tuple(v * scale for v in propinfo.size(name)))
    if pitch:
        p["path"] = [(0.0, x, y, yaw, z, pitch)]
    S.props.append(p)


def build():
    S = anim.Scene("ilcm_thumb", duration=2 / 24, set_name="ilcm_field")
    S.look = "ilcm_purple"
    h = S.actor("hajun", avatar="c1_hajun", x=0.0, y=-1.5, yaw=0)
    h.face(0, "il_glow")
    A.pose(h, 0.0, {"rarm.swing": 95, "rarm.raise": 5, "rarm.twist": 30, "larm.raise": 25, "head.nod": 4})
    h.move(0.0, 0.01, {"root.z": 3.6})
    r = S.actor("ryujin", avatar="c1_ryujin", x=0.0, y=0.0, yaw=0)
    U.lie(r, 0.0, 0.3, 3.6, -0.15, 0, dur=0.01, face="sob")
    lib(S, "crater", 0.3, 3.6, 0.0)
    lib(S, "grav_ring", 0, -1.5, 0.3, scale=3.4)
    for i, (x, y, z, n) in enumerate([(-5, -3, 7, "dirt_chunk"), (5.5, -4, 9, "dirt_chunk"), (-3, -8, 12, "dirt_chunk_s"),
                                      (4, -10, 4, "dirt_chunk_s"), (-7, -12, 3, "dirt_chunk"), (7.5, 1, 5, "dirt_chunk_s")]):
        lib(S, n, x, y, z, yaw=30 * i)
    lib(S, "soccer_goal", -6, -16, 10, yaw=25, pitch=14)
    lib(S, "soccer_ball", 3.5, -2, 6.5)
    lib(S, "roof_panel", 8, -20, 13, yaw=-20, pitch=-18)
    C.shot(S, 0 / 24, h, size="medium", height="ground", az=0, move="hold")
    S.cut(1 / 24, tx=0.2, ty=1.0, tz=4.6, dist=15, az=0, el=24, fov=60)
    return S
