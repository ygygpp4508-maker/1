"""4편 썸네일 장면: 머리를 숙여 입을 벌린 산지기, 이빨 사이로 걸어 들어가는 엄마 뒷모습, 앞에서 손 뻗는 소녀.
python bounce/run.py <this> --fps 24 --sheet-only --res 1080x1920 --samples 16 --out /tmp/thumb"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa
import act as A  # noqa


def build():
    S = anim.Scene("sjthumb", duration=1 / 24, set_name="sj_summit")
    S.look = os.environ.get("LOOK", "sj_dawn")
    mom = S.actor("mom", avatar="sj_mom_pack", x=0.3, y=-7.5, yaw=180)
    g = S.actor("g", avatar="sj_girl", x=-1.3, y=2.5, yaw=20)
    g.face(0, "sjg_scream")
    A.pose(g, 0, "hands_on_head")
    keys = [(0.0, 0.0, -75.0, 0.0, 0.0, 0.0), (1.0, 0.0, -75.0, 0.0, 0.0, 0.0)]
    S.props.append(dict(kind="turkey", pos=(0.0, -75.0, 0.0), yaw=0.0, scale=5.0, path=keys, style="sanjigi:bow:open", vis=[[0.0, True]]))
    S.cut(0, tx=-0.6, ty=-6, tz=4.2, dist=21, az=-6, el=3, fov=55)
    return S
