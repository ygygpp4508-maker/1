# -*- coding: utf-8 -*-
"""26편 졸업 사진 그림 만들기: 엔진(blender_render.py)으로 gp_steps 에 인물을 세워 정지 렌더 (1536x1024).

    /tmp/bvenv/bin/python make_gp_photos.py <engine_root> <out_dir> [--test] [--res 1536x1024] [--only a,b,...]
--test: 인물·세트가 나오기 전에 24편 인물(mu_)과 상자 계단으로 자리만 확인.
결과: <out_dir>/gp_pic_<그림>.jpg, gp_zoom_<그림>.jpg. 모든 사진이 같은 카메라·같은 30명 자리.
"""
import json, math, os, subprocess, sys
from PIL import Image
A = sys.argv[1:]
ENG, OUT = A[0], A[1]
TEST = "--test" in A
RES = A[A.index("--res") + 1] if "--res" in A else "1536x1024"
AV = os.path.join(ENG, "assets", "avatars_classic")

# ------------------------------------------------------------------ 자리 (줄 번호 -> 바닥 z, y)
ROW = {1: (0.0, 2.0), 2: (1.3, -0.6), 3: (2.6, -3.2), 4: (3.9, -5.8)}
STAG = (-0.42, 0.6)                                         # 옆 사람 팔끼리 파고들지 않게 앞뒤로 번갈아 (차이 1.02 > 팔 두께)
R1 = [s * x for x in (2.35, 5.15, 7.95, 10.75) for s in (1, -1)]           # 1줄 8명, 가운데 비움
R2 = [11.2 - 2.8 * i for i in range(9)]                                    # 2줄 8명 + 끝자리
R3 = [10.15 - 2.9 * i for i in range(8)]                                   # 3·4줄 7명 + 끝자리
FRONT = (0.0, 5.4, 0.0)


def spot(r, i):
    z, y = ROW[r]
    xs = {1: sorted(R1, reverse=True), 2: R2, 3: R3, 4: R3}[r]
    return (xs[i], y + STAG[i % 2], z)


SEATS = [spot(1, i) for i in range(8)] + [spot(2, i) for i in range(8)] + [spot(3, i) for i in range(7)] + [spot(4, i) for i in range(7)]
END = {4: spot(4, 7), 3: spot(3, 7), 2: spot(2, 8)}
assert len(SEATS) == 30

# ------------------------------------------------------------------ 인물
def have(n):
    return os.path.isdir(os.path.join(AV, n))


if TEST:
    pool = ["mu_mate0", "mu_mate1", "mu_mate2", "mu_mate3", "mu_seo_kid", "mu_kang_kid", "dr_lost0", "dr_lost1", "dr_lost2", "dr_yuna"]
    mates, chae, roun, kid, teach, gkid = [pool[i % 10] for i in range(28)], "dr_yuna", "mu_seo", "dr_jio", "dr_dad", "mu_kang_kid"
    SET, LOOK = "gp_steps", "gp_steps_day"
else:
    mates, chae, roun, kid, teach, gkid = ["gp_mate%d" % i for i in range(28)], "gp_chae", "gp_roun", "gp_kid", "gp_teach", "gp_gkid"
    SET, LOOK = "gp_steps", "gp_steps_day"
    miss = [n for n in mates + [chae, roun, kid, teach, gkid] if not have(n)]
    if miss:
        sys.exit("인물 없음: " + " ".join(miss))


def hgt(n):
    return json.load(open(os.path.join(AV, n, "avatar.json"))).get("height", 1.0)


# 1줄 가운데 양옆이 채이와 로운. 같은 줄 안에서는 키 큰 사람을 바깥쪽·뒷줄로
order = sorted(range(28), key=lambda i: (hgt(mates[i]), i))
who = {3: "chae", 4: "roun"}                                  # SEATS 번호 -> 이름
free = [i for i in range(30) if i not in who]
CAST = {"chae": chae, "roun": roun, "kid": kid, "teach": teach, "gkid": gkid}
for s, m in zip(free, order):
    who[s] = "m%d" % m
    CAST["m%d" % m] = mates[m]
EXTRA = ["smile", "laugh", "proud", "smile", "neutral", "smile", "laugh"]


def face(p, e):
    return "gp_%s_%s" % ("extra" if p in ("kid", "gkid") else p, e) if not TEST else None   # 옛 아이들은 gp_extra_ 표정


R = math.radians
REST = {"Left Arm": (0, R(3), 0), "Right Arm": (0, R(-3), 0), "Left Leg": (0, 0, 0), "Right Leg": (0, 0, 0), "Torso": (0, 0, 0), "Head": (0, 0, 0)}


def st(loc, yaw=0.0, f=None, vis=True, **j):
    joints = {k: list(v) for k, v in REST.items()}
    joints.update({k.replace("_", " "): [R(a) for a in v] for k, v in j.items()})
    d = dict(loc=list(loc), yaw=R(yaw), vis=vis, joints=joints)
    if f:
        d["face"] = f
    return d


def aim(loc):
    """사진기를 살짝 바라보는 몸 방향."""
    return math.degrees(math.atan2(-(CAM[0] - loc[0]), CAM[1] - loc[1])) * 0.5


CAM, TGT, FOV = (0.0, 35.5, 11.5), (0.0, 0.0, 5.7), 31.5
KID = {"a": END[4], "b": END[3], "c": END[2], "d": FRONT, "point": FRONT, "wave": FRONT}
KFACE = {"a": "smile", "b": "smile", "c": "smile", "d": "smile", "point": "neutral", "wave": "laugh"}
KJ = {"point": dict(Right_Arm=(0, -86, 0), Head=(0, 0, -16)), "wave": dict(Right_Arm=(0, -146, 0), Head=(0, 5, 0))}
PICS = ["a", "b", "c", "d", "point", "wave", "gone", "new", "new2"]
COUNT = dict(a=31, b=31, c=31, d=31, point=31, wave=31, gone=30, new=31, new2=32)


def actors(p):
    d = {}
    for i, n in who.items():
        f = face(n, "smile" if n == "chae" else "laugh") if n in ("chae", "roun") else face("extra", EXTRA[(i * 5 + i // 7) % 7])
        d[n] = st(SEATS[i], aim(SEATS[i]), f)
    k = KID.get(p)
    d["kid"] = st(k or FRONT, aim(k or FRONT), face("kid", KFACE.get(p, "smile")), k is not None, **KJ.get(p, {}))
    d["teach"] = st(FRONT, 0, face("teach", "laugh"), p in ("new", "new2"))
    d["gkid"] = st(END[4], aim(END[4]), face("gkid", "laugh"), p == "new2")
    n = sum(1 for v in d.values() if v["vis"])
    assert n == COUNT[p], (p, n)
    return d


def zoom(p):
    c = KID.get(p) or (END[4] if p == "new2" else FRONT)
    if p == "point":
        return (c[0] + 1.6, c[1], c[2] + 3.3), 10.5
    if p == "wave":
        return (c[0] + 0.4, c[1], c[2] + 3.5), 10.0
    if p in ("new", "gone"):
        return (c[0], c[1], c[2] + 3.4), 10.0
    return (c[0] + (0.6 if c[0] else 0), c[1], c[2] + 3.0), 8.6


only = A[A.index("--only") + 1].split(",") if "--only" in A else PICS
frames, names = [], []
for p in only:
    act = actors(p)
    for z in (False, True):
        cam = dict(pos=CAM, target=TGT, roll=0.0, fov=FOV, sx=0.0, sy=0.0)
        if z:
            t, w = zoom(p)
            D = math.dist(CAM, t)
            cam.update(target=t, fov=math.degrees(2 * math.atan(w / 1.5 / 2 / D)))
        frames.append(dict(t=len(frames) / 24.0, actors=act, cam=cam, cut=len(frames)))
        names.append("gp_%s_%s" % ("zoom" if z else "pic", p))
props = []
data = dict(name="gp_photo", fps=24, set=SET, frames=frames, look=LOOK, actors=CAST, captions=[], effects=[], props=props, events=[], held={},
            joint_order={"Torso": "XYZ", "Head": "XYZ", "Left Arm": "XZY", "Right Arm": "XZY", "Left Leg": "XZY", "Right Leg": "XZY"})
os.makedirs(OUT, exist_ok=True)
W = os.path.join(OUT, "_work")
os.makedirs(W, exist_ok=True)
bk = os.path.join(W, "bake.json")
json.dump(data, open(bk, "w"))
N = len(frames)
import glob
for f in ([] if "--keep" in A else glob.glob(os.path.join(W, "*.png"))):
    os.remove(f)
fails = 0
while True:                                                   # 그림 하나(2장)씩 끊어서, 멈추면 남은 장부터 (인물 33명이라 메모리 약 7GB: 한 번에 하나만 돌릴 것)
    left = [i for i in range(1, N + 1) if not os.path.exists(os.path.join(W, "%04d.png" % i))]
    if not left:
        break
    fr = "%d-%d" % (left[0], left[0] + left[0] % 2)       # 그림이 바뀔 때 같은 프로세스로 이어 가면 메모리 부족으로 멈춤
    r = subprocess.run(["/tmp/bvenv/bin/python", "/tmp/bvenv/blender_shim.py", "-b", "--python", os.path.join(ENG, "bounce/render/blender_render.py"), "--", bk, W,
                        "--res", RES, "--samples", "16" if not TEST else "4", "--blur", "0", "--dof", "-1", "--quality", "final" if not TEST else "preview", "--frames", fr],
                       capture_output=True, text=True)
    now = [i for i in left if os.path.exists(os.path.join(W, "%04d.png" % i))]
    print("frames", fr, "code", r.returncode, "done", len(now), flush=True)
    for i in now:                                             # 덜 써진 장은 지우고 다시
        f = os.path.join(W, "%04d.png" % i)
        try:
            Image.open(f).load()
        except Exception:
            os.remove(f)
    fails = 0 if now else fails + 1
    if fails >= 3:
        sys.exit(r.stdout[-2500:] + r.stderr[-2500:])
for i, n in enumerate(names):
    Image.open(os.path.join(W, "%04d.png" % (i + 1))).convert("RGB").save(os.path.join(OUT, n + ".jpg"), quality=95, subsampling=0)
print("OK", len(names), "->", OUT, COUNT)
