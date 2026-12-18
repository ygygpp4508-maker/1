"""5편 썸네일 (평범한 버전, 정체를 숨김): 학교 복도 랭킹표 앞, 1cm 떠 있는 꼴찌 하준과 비웃는 류진·친구들."""
import os, sys
B = os.path.join(os.path.expanduser("~"), "town-story-engine", "bounce")
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "render")]
import anim, shots as C, act as A, propinfo  # noqa


def build():
    S = anim.Scene("ilcm_thumb2", duration=2 / 24, set_name="school_hall")
    S.look = "hall"
    h = S.actor("hajun", avatar="c1_hajun", x=0.0, y=-1.0, yaw=0)
    h.face(0, "kg_tearsmile")
    A.pose(h, 0.0, {"rarm.swing": 150, "rarm.twist": 30, "head.tilt": 10})        # 머리 긁적
    h.move(0.0, 0.01, {"root.z": 0.35})
    r = S.actor("ryujin", avatar="c1_ryujin", x=-3.4, y=-2.8, yaw=25)
    r.face(0, "kg_smirk")
    A.pose(r, 0.0, "point")
    for i, (x, y, yaw, av, f) in enumerate([(3.4, -3.0, -25, "c1_st02", "joy"), (4.8, -4.6, -20, "c1_st05", "grin"),
                                            (-4.8, -4.8, 20, "c1_st08", "joy")]):
        a = S.actor("s%d" % i, avatar=av, x=x, y=y, yaw=yaw)
        a.face(0, f)
        if i == 0:
            A.pose(a, 0.0, "point")
    S.props.append(dict(kind="lib", prop="rank_board", name="rank", pos=(0.0, -7.0, 0.0), yaw=0, scale=1.0,
                        size=propinfo.size("rank_board")))
    C.shot(S, 0 / 24, h, size="medium", height="chest", az=0, move="hold")
    S.cut(1 / 24, tx=0.0, ty=-2.5, tz=4.0, dist=15, az=0, el=6, fov=55)
    return S
