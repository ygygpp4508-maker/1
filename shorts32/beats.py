# -*- coding: utf-8 -*-
# 32편 장면 연출 (build_clip.py 가 exec 로 읽음). +y 앞(카메라), +x 화면 왼쪽. 마왕 옥좌는 (0, -12), 문은 (0, -12)


def sink(who, to, at, dur=0.5):
    return dict(who=who, do="sink", to=to, at=at, dur=dur)


def hop(who, at):
    return dict(who=who, do="hop", at=at)


def tag(n, x, y, z=5.95, name=None, **kw):
    """머리 위 레벨 숫자판. n: 숫자 또는 drop80 같은 움직이는 이름. z = 머리 끝 바로 위."""
    return P("lv_tag_%s" % n, x, y, z, name=name or "tg", **kw)


def cv(x, y, z, w, h, name="cv"):
    return mk(name, x, y, z, w, h)


def cam(who, size, az=0, el=2, fov=52, amount=0.07, at=0, **kw):
    return sh(at, who, size, "chest", az, el=el, fov=fov, move="push", amount=amount, **W, **kw)


def kp(who, p, at=0):
    return pose(who, p, at, keep=True)


def sword(who, item="lv_sword"):
    return hold(who, item, 0)


# 자세: 칼 (오른손)
SW_LOW = {"rarm.swing": 34, "rarm.raise": 16, "larm.swing": -8, "larm.raise": 12}                                 # 칼을 옆에 내려 듦
SW_RDY = {"rarm.swing": 74, "rarm.raise": 12, "larm.swing": 26, "larm.raise": 16, "torso.pitch": 8, "lleg.swing": 16, "rleg.swing": -14, "head.nod": -4}
SW_UP = {"rarm.swing": 150, "rarm.raise": 26, "larm.swing": 20, "larm.raise": 26, "torso.pitch": -6, "torso.twist": -14, "lleg.swing": 20, "rleg.swing": -16, "head.nod": -6}
SW_DN = {"rarm.swing": 52, "rarm.raise": -22, "larm.swing": -22, "larm.raise": 20, "torso.pitch": 18, "torso.twist": 20, "lleg.swing": 28, "rleg.swing": -24, "head.nod": -6}
SW_SKY = {"rarm.swing": 116, "rarm.raise": 24, "larm.swing": 6, "larm.raise": 18, "head.nod": -10}
SW_TWO = {"rarm.swing": 66, "rarm.raise": -20, "larm.swing": 62, "larm.raise": -26, "torso.pitch": 10, "head.nod": 6}   # 두 손으로 겨우
SW_TWOU = {"rarm.swing": 88, "rarm.raise": -18, "larm.swing": 84, "larm.raise": -24, "torso.pitch": 2, "head.nod": 2}
TIRED = {"torso.pitch": 16, "head.nod": 12, "arms.swing": (24, 24), "arms.raise": (4, 4)}
LOGUP = {"rarm.swing": 168, "rarm.raise": 10, "larm.swing": -6, "larm.raise": 26}
CHASED = {"arms.swing": (128, 128), "arms.raise": (30, 30), "torso.pitch": 8, "head.nod": -4}
BRACE = {"rarm.swing": 96, "rarm.raise": -30, "larm.swing": 92, "larm.raise": -28, "torso.pitch": 14, "head.nod": 8}
M_IDLE = {"arms.swing": (6, 6), "arms.raise": (20, 20), "head.nod": 8}
M_OPEN = {"arms.swing": (24, 24), "arms.raise": (62, 62), "head.nod": 4, "torso.pitch": -4}
M_POINT = {"rarm.swing": 88, "rarm.raise": 0, "larm.swing": -6, "larm.raise": 22, "head.nod": 8}
M_LAUGH = {"arms.swing": (-8, -8), "arms.raise": (34, 34), "torso.pitch": -10, "head.nod": -14}
M_UP = {"rarm.swing": 118, "rarm.raise": 24, "larm.swing": 30, "larm.raise": 30, "torso.pitch": -6, "head.nod": 10}
M_REEL = {"arms.swing": (60, 60), "arms.raise": (56, 56), "torso.pitch": -18, "head.nod": -16}
REACH = {"arms.swing": (62, 62), "arms.raise": (4, 4), "head.nod": 12}


def strike(who, at, d=0.0):
    """칼을 들었다가 내려침 (잘게 나눠 팔이 튀지 않게)."""
    return [kp(who, SW_UP)] + ramp(who, SW_UP, SW_DN, at, d, 5, 0.05)


# 구해 준 사람들: (이름, x, y, 숫자판 높이)
V10 = {"v0": (4.4, 1.6), "v1": (-4.4, 1.6), "v2": (2.2, 4.4), "v4": (-2.2, 4.4), "v3": (6.8, -0.6), "v5": (-6.8, -0.6),
       "v6": (0.0, 0.2), "v7": (3.0, -2.6), "v8": (-3.2, -2.8), "v9": (0.0, -4.4)}
VZ = {"v0": 5.7, "v1": 5.4, "v2": 4.6, "v3": 5.2, "v4": 4.3, "v5": 5.8, "v6": 5.7, "v7": 5.6, "v8": 6.2, "v9": 5.9}
VTOOL = {"v0": "lv_rake", "v5": "lv_axe", "v6": "lv_pan", "v8": "lv_rake", "v3": "lv_pan"}


VS7 = ["v2", "v4", "v0", "v1", "v6", "v3", "v5"]
VALL = VS7 + ["v7", "v8", "v9"]


def people(ks, dy=0.0, dx=0.0, yaw=0):
    return {k: [V10[k][0] + dx, V10[k][1] + dy, yaw] for k in ks}


def ones(ks, dy=0.0, dx=0.0, **kw):
    return [tag(1, V10[k][0] + dx, V10[k][1] + dy, VZ[k], name="t" + k, scale=0.72, **kw) for k in ks]


def tools(ks):
    out = []
    for k in ks:
        if k in VTOOL:
            out += [hold(k, VTOOL[k], 0), kp(k, {"rarm.swing": 84, "rarm.raise": 14, "larm.swing": 6})]
    return out


def mote_to(name, a, b, t0, t1, up=2.4, n=10):
    """금빛 불빛 하나가 a 에서 b 로 둥글게 날아감."""
    pts = []
    for i in range(n + 1):
        u = i / n
        pts.append(["%s%+.2f" % (t0, t1 * u) if isinstance(t0, str) else t0 + t1 * u, a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 0, a[2] + (b[2] - a[2]) * u + up * 4 * u * (1 - u)])
    return P("lv_mote", a[0], a[1], a[2], name=name, path=pts, show=t0, hide=pts[-1][0])


GL = (0.0, -11.0)              # 바위 거인 자리
BEATS = [
    # ================= 1 나는, 이길 때마다 약해진다.
    B(SW, {"he": [-1.7, 5.4, 0]}, look=SWD,
      do=[sword("he"), kp("he", SW_DN), fc("he", "determined"), fc("he", "flustered", "w2"), *ramp("he", SW_DN, SW_LOW, "w1", 0.0), look("he", 0, -22, "w2")],
      props=[P("lv_toad_flip", 3.6, -4.6, 0.0, name="td", delay=-0.3), tag("drop80", -1.7, 5.4, delay="w2"), cv(0.2, 3.4, 0.0, 9.0, 9.4)],
      shots=[vshot(0, size=0.58, el=4, fov=54)],
      sfx=[["lv_hit_big", 0.0, 0.5], ["lv_splash", 0.1, 0.4], ["lv_leveldown", "w2", 0.55]]),
    # 2a 남들은 레벨 0으로 태어나는데,
    B(VL, {"v0": [3.1, 4.6, 8], "v4": [0.0, 6.0, 0], "v1": [-3.1, 4.6, 352]}, look=VD, text="남들은 레벨 영으로 태어나는데,",
      do=fcs("smile", "v0", "v1", "v4") + [look("v0", 0, -18, "w1"), look("v1", 0, -18, "w1"), look("v4", 0, -18, "w1")],
      props=[tag(0, 3.1, 4.6, 5.7, name="t0", scale=0.85), tag(0, 0.0, 6.0, 4.3, name="t1", scale=0.85), tag(0, -3.1, 4.6, 5.4, name="t2", scale=0.85), cv(0.0, 4.0, 0.0, 9.6, 8.6)],
      shots=[vshot(0, size=0.50, el=4, fov=54)],
      sfx=[["lv_birds", 0.0, 0.35], ["lv_tag", "w1", 0.4]]),
    # 2b 나는, 레벨 99로 태어났다.
    B(VL, {"he": [0.0, 6.0, 0]}, look=VD, text="나는, 레벨 구십구로 태어났다.",
      do=[sword("he"), kp("he", SW_LOW), fc("he", "smug"), fc("he", "proud", "w2"), *ramp("he", SW_LOW, SW_SKY, "w2", -0.1)],
      props=[tag(99, 0.0, 6.0, 6.0), P("lv_motes", 0.0, 1.0, 0.0, name="mt"), cv(0.0, 6.0, 0.0, 8.4, 9.4)],
      shots=[vshot(0, size=0.56, el=-3, fov=54)],
      sfx=[["lv_levelup", "w2", 0.5], ["lv_birds", 0.0, 0.25]]),
    # 3a 촌장: 오오!
    B(VL, {"el": [0.0, 6.4, 0]}, look=VD, text="오오.",
      do=[fc("el", "excited"), kp("el", {"arms.swing": (66, 66), "arms.raise": (20, 20), "head.nod": -12})],
      shots=[cam("el", 0.50, 4, 0)],
      sfx=[["lv_comic", 0.0, 0.35]]),
    # 3b 마왕을 쓰러뜨릴, 용사님이시다!
    B(VL, {"he": [0.0, 2.0, 0], "el": [3.0, 5.4, 150], "bk": [-3.0, 5.2, 205], "v1": [-5.0, 2.6, 250], "v0": [5.0, 2.4, 110]}, look=VD, text="마왕을 쓰러뜨릴, 용사님이시다.",
      do=[sword("he"), kp("he", SW_SKY), fc("he", "laugh"), kp("el", SIDE_UP), kp("bk", SIDE_UP), kp("v1", CLAP), kp("v0", CLAP), hop("bk", "w1"), hop("bk", "w2")] + fcs("cheer", "bk", "v0", "v1") + [fc("el", "excited")],
      props=[tag(99, 0.0, 2.0, 6.0), cv(0.0, 2.6, 0.0, 11.6, 10.6)],
      shots=[vshot(0, size=0.58, el=5, fov=54)],
      sfx=[["lv_cheer_clap", 0.0, 0.5]]),
    # 4a 마왕의 레벨은 100.
    B(HL, {"mt": [0.0, -12.0, 0]}, look=HD, text="마왕의 레벨은 백.",
      do=[dict(who="mt", do="sit", on="throne", at=-1.0, sway=0.25, slow=3.0), fc("mt", "cold"), kp("mt", {"arms.swing": (52, 52), "arms.raise": (22, 22), "head.nod": 8}, 0), fc("mt", "smug", "w2")],
      props=[tag(100, 0.0, -10.4, 13.4, scale=1.5), cv(0.0, -12.0, 1.4, 11.0, 14.4)],
      shots=[vshot(0, size=0.60, el=-4, fov=54)],
      sfx=[["lv_dark", 0.0, 0.6], ["lv_fire", 0.0, 0.25]]),
    # 4b 딱 하나만 더 올리면 됐다.
    B(VL, {"he": [0.0, 6.6, 0]}, look=VD, text="딱 하나만 더 올리면 됐다.",
      do=[fc("he", "wink"), *ramp("he", {}, {"rarm.swing": 122, "rarm.raise": 20, "head.tilt": 6}, "w0", 0.0)],
      props=[tag(99, 0.0, 6.6, 6.0)],
      shots=[cam("he", 0.42, -5, -1)],
      sfx=[["lv_tag", "w1", 0.45], ["lv_birds", 0.0, 0.25]]),
    # 5a 열일곱 살, 첫 괴물을 만났다.
    B(GR, {}, look=GD, text="열일곱 살, 첫 괴물을 만났다.",
      props=[P("lv_golem_walk", 0.0, -20.0, 0.0, name="gl", path=[[0.0, 0.0, -20.0, 0, 0.0], [3.4, 0.0, -6.4, 0, 0.0]]), cv(0.0, -10.0, 0.0, 13.0, 14.0)],
      shots=[vshot(0, size=0.62, el=0, fov=56)],
      sfx=[["lv_stomps", 0.0, 0.65], ["lv_golem_roar", "w2", 0.45]]),
    # 5b 바위 거인이, 빵집 아이를 쫓고 있었다.
    B(GR, {"bk": [0.0, 0.0, 0]}, look=GD, text="바위 거인이, 빵집 아이를 쫓고 있었다.",
      do=[run("bk", 0.0, 16.0, 0.0, pace=0.8, stride=0.8), fc("bk", "scream")],
      props=[P("lv_golem_walk", 0.0, -12.0, 0.0, name="gl", path=[[0.0, 0.0, -13.0, 0, 0.0], [3.2, 0.0, -0.2, 0, 0.0]])],
      shots=[sh(0, "bk", 0.27, "chest", 0, el=9, fov=58, follow=True, **W)],
      sfx=[["lv_stomps", 0.0, 0.6], ["lv_run", 0.0, 0.5]]),
    # 6a 용사: 멈춰라!
    B(GR, {"he": [0.0, 6.2, 0]}, look=GD, text="멈춰라.",
      do=[sword("he"), kp("he", SW_LOW), *ramp("he", SW_LOW, SW_RDY, "w0", 0.0), fc("he", "determined")],
      props=[tag(99, 0.0, 6.2, 6.0)],
      shots=[cam("he", 0.42, 10, -4, 54, 0.12)],
      sfx=[["lv_armor", 0.0, 0.5], ["lv_sting", 0.0, 0.4]]),
    # 6b 내가 상대다!
    B(GR, {"he": [0.0, 5.0, 180]}, look=GD, text="내가 상대다.",
      do=[sword("he"), kp("he", SW_RDY), fc("he", "determined")],
      props=[P("lv_golem_roar", 0.0, -8.0, 0.0, name="gl", delay=0.1), tag(99, 0.0, 5.0, 6.0, yaw=0), cv(0.0, -2.0, 0.0, 11.6, 12.4)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["lv_golem_roar", 0.0, 0.6]]),
    # 7a 한 방이었다.
    B(GR, {"he": [0.6, 1.6, 180]}, look=GD, text="한 방이었다.",
      do=[sword("he"), *strike("he", "w0", 0.05)],
      props=[P("lv_golem_break", 0.0, -6.0, 0.0, name="gl", delay=0.35), P("lv_slash", 0.0, -1.0, 4.6, name="sl", show=0.18, hide=0.62, delay=0.18), P("lv_hit", 0.0, -1.6, 5.0, name="ht", show=0.32, hide=0.7, delay=0.32), P("lv_dust", 0.0, -5.0, 0.0, name="ds", show=0.6, delay=0.6), cv(0.0, -2.0, 0.0, 11.6, 12.0)],
      shots=[vshot(0, size=0.62, el=4, fov=56)],
      sfx=[["lv_swing_big", 0.05, 0.6], ["lv_hit_big", 0.3, 0.65], ["lv_crumble", 0.5, 0.6]]),
    # 7b 그런데, 머리 위 숫자가 뚝 떨어졌다. 98.   (불빛 하나가 아이에게 날아가는 것을 가온만 못 봄)
    B(GR, {"he": [0.9, 5.4, 0], "bk": [-3.0, 1.0, 20]}, look=GD, text="그런데, 머리 위 숫자가 뚝 떨어졌다. 구십팔.",
      do=[sword("he"), kp("he", SW_LOW), fc("he", "proud"), fc("he", "shock", "w4"), look("he", 0, -26, "w4"), fc("bk", "relief"), fc("bk", "awe", "w5+0.5")],
      props=[P("lv_golem_break", 0.0, -9.0, 0.0, name="gl", delay=-3.0), tag("drop", 0.9, 5.4, 6.0, delay="w3"), mote_to("mo1", (0.9, 5.2, 6.6), (-3.0, 1.0, 4.0), "w4", 0.9), cv(-0.8, 3.0, 0.0, 10.0, 10.2)],
      shots=[vshot(0, size=0.58, el=4, fov=54)],
      sfx=[["lv_leveldown", "w3", 0.65], ["lv_mote", "w4", 0.35], ["lv_comic", "w5", 0.4]]),
    # 8 용사: 어? 이겼는데, 왜 내려가?
    B(GR, {"he": [0.0, 6.4, 0]}, look=GD,
      do=[fc("he", "shock"), look("he", 0, -26, 0.0), look("he", 0, 0, "w1"), fc("he", "flustered", "w1"), *ramp("he", {}, SHRUG_S, "w1", 0.0)],
      props=[tag(98, 0.0, 6.4, 6.0)],
      shots=[cam("he", 0.42, -6, 1)],
      sfx=[["lv_comic", "w0", 0.4]]),
    # 9a 안 싸우면 그만이었다.
    B(RD, {"he": [0.0, 3.0, 0]}, look=RDW, text="안 싸우면 그만이었다.",
      do=[fc("he", "smug"), kp("he", {"arms.swing": (150, 150), "arms.raise": (34, 34), "head.nod": -4}), stroll("he", 0.0, 12.0, 0.6, 0.7)],
      shots=[sh(0, "he", 0.38, "chest", 6, el=2, fov=54, follow=True, **W)],
      sfx=[["lv_steps", 0.0, 0.4], ["lv_wind", 0.0, 0.25]]),
    # 9b 그런데 괴물은, 늘 누군가를 쫓고 있었다.
    B(SW, {"gr": [0.6, 1.0, 0]}, look=SWD, text="그런데 괴물은, 늘 누군가를 쫓고 있었다.",
      do=[run("gr", 0.6, 16.0, 0.0, pace=0.7, stride=0.8), fc("gr", "fear")],
      props=[P("lv_toad_hop", 0.0, -9.0, 0.0, name="td", path=[[0.0, 0.0, -10.0, 0, 0.0], [3.2, 0.0, -0.5, 0, 0.0]])],
      shots=[sh(0, "gr", 0.29, "chest", 0, el=9, fov=58, follow=True, **W)],
      sfx=[["lv_toad", 0.1, 0.55], ["lv_splash", 0.8, 0.5], ["lv_toad", 1.5, 0.5], ["lv_splash", 1.9, 0.5], ["lv_run", 0.0, 0.4]]),
    # 10 할머니: 사람 살려요!
    B(SW, {"gr": [0.0, 6.4, 0]}, look=SWD,
      do=[fc("gr", "scream"), kp("gr", CHASED)],
      props=[P("lv_toad", 0.0, -5.0, 0.0, name="td")],
      shots=[cam("gr", 0.44, 0, 2, 56, 0.12)],
      sfx=[["lv_sting", 0.0, 0.4], ["lv_toad", 0.2, 0.4]]),
    # 11a 늪 두꺼비를 이기고, 80.
    B(SW, {"he": [0.4, 2.4, 180]}, look=SWD, text="늪 두꺼비를 이기고, 팔십.",
      do=[sword("he"), *strike("he", "w1", -0.1)],
      props=[P("lv_toad_flip", 0.0, -6.0, 0.0, name="td", delay="w1+0.12"), P("lv_slash", 0.0, -1.0, 3.8, name="sl", show="w1", hide="w1+0.4", delay="w1"), P("lv_hit", 0.0, -1.4, 4.0, name="ht", show="w1+0.12", hide="w1+0.5", delay="w1+0.12"),
             tag("drop80", 0.4, 2.4, 6.0, delay="w3"), mote_to("m1", (0.4, 2.2, 6.6), (-7.0, 7.0, 6.0), "w3", 0.8), cv(0.0, -1.0, 0.0, 11.2, 11.4)],
      shots=[vshot(0, size=0.60, el=6, fov=56)],
      sfx=[["lv_swing_big", "w1-0.1", 0.55], ["lv_hit_big", "w1+0.1", 0.55], ["lv_splash", "w1+0.5", 0.5], ["lv_leveldown", "w3", 0.55]]),
    # 11b 얼음 새를 이기고, 50.
    B(IC, {"he": [0.0, 3.0, 180]}, look=ICD, text="얼음 새를 이기고, 오십.",
      do=[sword("he"), *strike("he", "w1", 0.0), hop("he", "w0+0.1")],
      props=[P("lv_bird_dive", 0.0, -8.0, 9.0, name="b0", path=[[0.0, 0.0, -12.0, 0, 12.0], ["w1+0.1", 0.0, -4.0, 0, 5.4]], hide="w1+0.1"), P("lv_bird_fall", 0.0, -5.0, 0.0, name="b1", show="w1+0.1", delay="w1+0.1"),
             P("lv_slash", 0.0, -1.0, 4.4, name="sl", show="w1", hide="w1+0.4", delay="w1"), P("lv_hit", 0.0, -2.0, 5.0, name="ht", show="w1+0.1", hide="w1+0.48", delay="w1+0.1"), tag("drop50", 0.0, 3.0, 6.0, delay="w3"), cv(0.0, -1.0, 0.0, 11.4, 11.8)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["lv_screech", 0.0, 0.5], ["lv_flap", 0.0, 0.4], ["lv_swing_big", "w1-0.1", 0.55], ["lv_ice", "w1+0.1", 0.6], ["lv_leveldown", "w3", 0.55]]),
    # 12a 할머니: 고마워요, 용사님.
    B(SW, {"gr": [1.9, 6.0, 25], "he": [-1.9, 5.4, 335]}, look=SWD, text="고마워요, 용사님.",
      do=[fc("gr", "tearsmile"), *ramp("gr", {}, BOW, "w0", 0.1), sword("he"), kp("he", SW_LOW), fc("he", "smile"), look("he", 0, 14, 0.0)],
      props=[tag(80, -1.9, 5.4, 6.0), tag(1, 1.9, 6.0, 4.75, name="t1", scale=0.7), cv(0.0, 5.0, 0.0, 8.8, 9.0)],
      shots=[vshot(0, size=0.56, el=3, fov=52)],
      sfx=[["lv_warm", 0.0, 0.35], ["lv_swamp", 0.0, 0.2]]),
    # 12b 어머, 몸이 왜 이리 가볍지?
    B(SW, {"gr": [0.0, 6.2, 0]}, look=SWD, text="어머, 몸이 왜 이리 가볍지?",
      do=[fc("gr", "awe"), fc("gr", "excited", "w1"), hop("gr", "w1"), hop("gr", "w3"), kp("gr", {"arms.swing": (30, 30), "arms.raise": (40, 40)})],
      props=[tag(1, 0.0, 6.2, 5.6, name="t1", scale=0.8), cv(0.0, 6.0, 0.0, 7.0, 7.6)],
      shots=[vshot(0, size=0.58, el=0, fov=52)],
      sfx=[["lv_mote", 0.0, 0.4], ["lv_comic", "w1", 0.35], ["lv_comic", "w3", 0.35]]),
    # 13a 할머니는 통나무를, 한 손으로 들고 가셨다.
    B(RD, {"gr": [0.0, 1.0, 0]}, look=RDW, text="할머니는 통나무를, 한 손으로 들고 가셨다.",
      do=[hold("gr", "lv_log", 0), kp("gr", LOGUP), dict(stroll("gr", 0.0, 12.0, 0.7, 0.8), rarm=168), fc("gr", "smile"), fc("gr", "laugh", "w3")],
      shots=[sh(0, "gr", 0.31, "chest", 0, el=2, fov=56, follow=True, **W)],
      sfx=[["lv_log", 0.0, 0.55], ["lv_steps", 0.0, 0.45], ["lv_comic", "w2", 0.35]]),
    # 13b 요즘 할머니들은, 참 힘이 세다.
    B(RD, {"he": [0.0, 6.4, 0]}, look=RDW, text="요즘 할머니들은, 참 힘이 세다.",
      do=[fc("he", "shock"), fc("he", "flustered", "w2"), look("he", 24, 0, 0.0), *ramp("he", {}, THINK, "w2", -0.2)],
      props=[tag(50, 0.0, 6.4, 6.0)],
      shots=[cam("he", 0.42, 6, 1)],
      sfx=[["lv_comic", "w3", 0.4], ["lv_wind", 0.0, 0.2]]),
    # 14a 그렇게 삼 년.
    B(RD, {"ho": [0.0, 1.0, 0]}, look=RDS, text="그렇게 삼 년.",
      do=[sword("ho", "lv_sword_old"), kp("ho", TIRED), fc("ho", "calm_sad"), stroll("ho", 0.0, 9.0, 0.45, 0.5)],
      shots=[sh(0, "ho", 0.34, "chest", 5, el=4, fov=54, follow=True, **W)],
      sfx=[["lv_wind", 0.0, 0.45], ["lv_drag", 0.1, 0.4]]),
    # 14b 갑옷은 무거워지고,
    B(RD, {"ho": [0.0, 6.4, 0]}, look=RDS, text="갑옷은 무거워지고,",
      do=[fc("ho", "sweat" if False else "worried"), *ramp("ho", {}, TIRED, "w0", 0.1)],
      props=[tag(20, 0.0, 6.4, 6.0)],
      shots=[cam("ho", 0.42, -6, 1)],
      sfx=[["lv_armor", "w0+0.2", 0.55], ["lv_wind", 0.0, 0.3]]),
    # 14c 검은, 두 손으로 겨우 들었다.
    B(RD, {"ho": [0.0, 6.0, 0]}, look=RDS, text="검은, 두 손으로 겨우 들었다.",
      do=[sword("ho", "lv_sword_old"), fc("ho", "grit"), *shake("ho", SW_TWO, SW_TWOU, -0.3, 6, 0.42)],
      props=[tag(10, 0.0, 6.0, 6.0)],
      shots=[cam("ho", 0.40, 8, 0)],
      sfx=[["lv_armor", 0.1, 0.4], ["lv_drag", "w1", 0.35]]),
    # 15a 어느 날은, 아기 슬라임이 길을 막았다.
    B(RD, {"ho": [0.6, -1.4, 0]}, look=RDS, text="어느 날은, 아기 슬라임이 길을 막았다.",
      do=[sword("ho", "lv_sword_old"), kp("ho", SW_LOW), fc("ho", "awe"), look("ho", 0, 24, "w1")],
      props=[P("lv_slime_angry", 0.0, 7.0, 0.0, name="sm", scale=1.35, yaw=180), cv(0.0, 2.6, 0.0, 9.0, 8.8)],
      shots=[vshot(0, size=0.58, el=6, fov=54)],
      sfx=[["lv_slime_hop", 0.0, 0.5], ["lv_slime", "w2", 0.4]]),
    # 15b 레벨은, 고작 1.
    B(RD, {}, look=RDS, text="레벨은, 고작 일.",
      props=[P("lv_slime_big", 0.0, 5.0, 0.6, name="sb", scale=0.9), tag(1, 0.0, 5.0, 5.2, scale=1.3), cv(0.0, 5.2, 0.4, 7.0, 7.4)],
      shots=[vshot(0, size=0.52, el=3)],
      sfx=[["lv_tag", "w1", 0.5], ["lv_slime", 0.0, 0.45]]),
    # 16a 용사: 너랑은, 안 싸울래.
    B(RD, {"ho": [0.0, 6.4, 0]}, look=RDW, text="너랑은, 안 싸울래.",
      do=[fc("ho", "calm_sad"), fc("ho", "smile", "w1"), look("ho", 0, 18, 0.0)],
      props=[tag(10, 0.0, 6.4, 6.0)],
      shots=[cam("ho", 0.44, 5, 4)],
      sfx=[["lv_wind", 0.0, 0.2]]),
    # 16b 같이 갈래?
    B(RD, {"ho": [1.6, 3.4, 330]}, look=RDW, text="같이 갈래?",
      do=[fc("ho", "smile"), sink("ho", KNEELZ, -1.0, 0.1), *ramp("ho", {}, REACH, "w0", -0.1)],
      props=[P("lv_slime_happy", -1.5, 5.0, 0.0, name="sm", scale=1.2, yaw=20), cv(0.0, 4.0, 0.0, 6.8, 6.6)],
      shots=[vshot(0, size=0.60, el=5, fov=52)],
      sfx=[["lv_slime", "w0", 0.45], ["lv_warm", 0.0, 0.35]]),
    # 17 처음으로, 싸우지 않고 얻은, 친구였다.
    B(RD, {"ho": [0.0, 1.0, 0]}, look=RDW,
      do=[fc("ho", "smile"), fc("ho", "laugh", "w3"), kp("ho", {"arms.swing": (8, 8), "arms.raise": (12, 12)}), look("ho", -20, -4, "w2")],
      props=[P("lv_slime_sit", -1.55, 1.0, 4.05, name="sm"), tag(10, 0.4, 1.0, 6.1), cv(0.0, 1.0, 0.0, 6.6, 8.0)],
      shots=[vshot(0, size=0.62, el=2, fov=52)],
      sfx=[["lv_slime_hop", 0.2, 0.45], ["lv_warm", "w3", 0.45], ["lv_birds", 0.0, 0.2]]),
]
BEATS += [
    # 18a 마침내 마왕성.
    B(CS, {"ho": [0.0, 7.0, 180]}, look=CSD, text="마침내 마왕성.",
      do=[sword("ho", "lv_sword_old"), kp("ho", SW_LOW)],
      props=[P("lv_slime_sit", 1.55, 7.0, 4.05, name="sm", yaw=180), tag(2, -0.3, 7.0, 6.1), cv(0.0, -2.0, 0.0, 14.0, 16.0)],
      shots=[vshot(0, size=0.62, el=2, fov=58)],
      sfx=[["lv_dark", 0.0, 0.55], ["lv_wind", 0.0, 0.3]]),
    # 18b 문지기를 이기고,
    B(CS, {"ho": [0.0, 2.6, 180]}, look=CSD, text="문지기를 이기고,",
      do=[sword("ho", "lv_sword_old"), *strike("ho", "w0", 0.15)],
      props=[P("lv_lock_open", 0.0, -5.0, 0.0, name="lk", delay=0.5), P("lv_slash", 0.0, -1.0, 4.0, name="sl", show=0.3, hide=0.72, delay=0.3), P("lv_hit", 0.0, -1.6, 4.6, name="ht", show=0.42, hide=0.8, delay=0.42), cv(0.0, -1.6, 0.0, 11.2, 11.6)],
      shots=[vshot(0, size=0.62, el=4, fov=56)],
      sfx=[["lv_chain", 0.0, 0.5], ["lv_swing_big", 0.2, 0.55], ["lv_unlock", 0.55, 0.65]]),
    # 18c 갇힌 사람을 구했다.
    B(CS, {"v9": [2.4, 3.6, 330], "ho": [-1.9, 4.8, 60]}, look=CSD, text="갇힌 사람을 구했다.",
      do=[fc("v9", "tearsmile"), kp("v9", {"arms.swing": (56, 56), "arms.raise": (-26, -26), "head.nod": 12}), fc("ho", "smile"), kp("ho", {"larm.swing": 60, "larm.raise": 8, "rarm.swing": 4})],
      props=[tag(2, -1.9, 4.8, 6.0), cv(0.2, 4.0, 0.0, 9.0, 9.0)],
      shots=[vshot(0, size=0.56, el=3, fov=52)],
      sfx=[["lv_warm", 0.0, 0.4]]),
    # 18d 레벨 1.
    B(CS, {"ho": [0.0, 6.4, 0]}, look=CSD, text="레벨 일.",
      do=[fc("ho", "worried"), look("ho", 0, -22, 0.0), sword("ho", "lv_sword_old"), kp("ho", SW_LOW)],
      props=[P("lv_slime_sit", -1.55, 6.4, 4.05, name="sm"), tag("drop1", 0.3, 6.4, 6.1, delay=0.1)],
      shots=[cam("ho", 0.40, 0, 0)],
      sfx=[["lv_leveldown", 0.1, 0.65], ["lv_heart", 0.3, 0.35]]),
    # 19 마왕: 어서 와라. 레벨 1짜리 용사야.
    B(HL, {"mo": [0.0, -5.0, 0], "ho": [0.0, 7.6, 180]}, look=HD,
      do=[fc("mo", "smug"), kp("mo", M_IDLE), *ramp("mo", M_IDLE, M_OPEN, "w2", -0.1), sword("ho", "lv_sword_old"), kp("ho", SW_LOW)],
      props=[tag(100, 0.0, -5.0, 10.4, name="t1", scale=1.5), tag(1, 0.0, 7.6, 6.0), cv(0.0, 0.0, 0.0, 12.6, 14.0)],
      shots=[vshot(0, size=0.62, el=4, fov=56)],
      sfx=[["lv_dark", 0.0, 0.5], ["lv_hall", 0.0, 0.35], ["lv_steps", 0.0, 0.2]]),
    # 20a 그 괴물들은, 내가 보냈다.
    B(HL, {"mo": [0.0, 2.0, 0]}, look=HD, text="그 괴물들은, 내가 보냈다.",
      do=[fc("mo", "smug"), *ramp("mo", M_IDLE, M_POINT, "w2", -0.1), kp("mo", M_IDLE, 0)],
      props=[cv(0.0, 2.0, 3.0, 7.6, 7.6)],
      shots=[vshot(0, size=0.56, el=-4, fov=52)],
      sfx=[["lv_fire", 0.0, 0.3], ["lv_dark", "w2", 0.4]]),
    # 20b 네가 이기고, 또 이겨서, 약해지라고.   (지나온 싸움들)
    B(GR, {"he": [0.6, 1.6, 180]}, look=GD, text="네가 이기고,", mute=True,
      do=[sword("he"), *strike("he", "w0", 0.0)],
      props=[P("lv_golem_break", 0.0, -6.0, 0.0, name="gl", delay=0.2), P("lv_slash", 0.0, -1.0, 4.6, name="sl", show=0.1, hide=0.5, delay=0.1), P("lv_hit", 0.0, -1.6, 5.0, name="ht", show=0.2, hide=0.6, delay=0.2), cv(0.0, -2.0, 0.0, 11.6, 12.0)],
      shots=[vshot(0, size=0.62, el=4, fov=56)],
      sfx=[["lv_swing_big", 0.0, 0.4], ["lv_hit_big", 0.2, 0.45]]),
    B(SW, {"he": [-0.6, 1.8, 180]}, look=SWD, text="또 이겨서,", mute=True,
      do=[sword("he"), *strike("he", "w0", 0.0)],
      props=[P("lv_toad_flip", 0.0, -6.0, 0.0, name="td", delay=0.2), P("lv_slash", 0.0, -1.0, 3.8, name="sl", show=0.1, hide=0.5, delay=0.1), P("lv_hit", 0.0, -1.6, 4.0, name="ht", show=0.2, hide=0.6, delay=0.2), cv(0.0, -2.0, 0.0, 11.0, 11.4)],
      shots=[vshot(0, size=0.62, el=6, fov=56)],
      sfx=[["lv_swing_big", 0.0, 0.4], ["lv_hit_big", 0.2, 0.45]]),
    B(HL, {"mo": [0.0, 2.0, 0]}, look=HD, text="약해지라고.",
      do=[fc("mo", "laugh"), kp("mo", M_LAUGH)],
      props=[cv(0.0, 2.0, 3.4, 7.0, 7.0)],
      shots=[vshot(0, size=0.56, el=-6, fov=52)],
      sfx=[["lv_sting", 0.0, 0.5], ["lv_hall", 0.0, 0.3]]),
    # 21a 전부, 함정이었다.
    B(HL, {"ho": [0.0, 6.4, 0]}, look=HD, text="전부, 함정이었다.",
      do=[fc("ho", "shock"), sword("ho", "lv_sword_old"), kp("ho", SW_LOW)],
      props=[tag(1, 0.0, 6.4, 6.0)],
      shots=[cam("ho", 0.40, -5, 0, 54, 0.14)],
      sfx=[["lv_truth", 0.0, 0.5], ["lv_heart", 0.2, 0.4]]),
    # 21b 나는 이길 때마다, 지고 있었다.
    B(HL, {"ho": [0.0, 6.4, 0]}, look=HD, text="나는 이길 때마다, 지고 있었다.",
      do=[fc("ho", "calm_sad"), fc("ho", "teary", "w3"), *ramp("ho", {}, TIRED, "w1", 0.0)],
      shots=[cam("ho", 0.50, 6, 4, 50)],
      sfx=[["lv_heart", 0.0, 0.4], ["lv_hall", 0.0, 0.3]]),
    # 22a 용사: 그래도, 후회는 안 해.
    B(HL, {"ho": [0.0, 6.4, 0]}, look=HD, text="그래도, 후회는 안 해.",
      do=[fc("ho", "calm_sad"), fc("ho", "determined", "w1"), *ramp("ho", TIRED, {"rarm.swing": 6, "larm.swing": 6}, "w1", -0.1), kp("ho", TIRED, 0)],
      shots=[cam("ho", 0.49, -5, 0, 50)],
      sfx=[["lv_warm", "w1", 0.35]]),
    # 22b 다들, 살았으니까.
    B(VL, {"bk": [2.6, 5.4, 12], "gr": [-2.6, 5.4, 348], "v1": [0.0, 3.2, 0], "v2": [4.6, 2.2, 10], "v6": [-4.6, 2.2, 350]}, look=VS, text="다들, 살았으니까.", mute=True,
      do=fcs("smile", "gr", "v1", "v2", "v6") + [fc("bk", "laugh"), kp("bk", WAVE_M), kp("v1", WAVE_M), kp("gr", WAVE_M)],
      props=[cv(0.0, 4.0, 0.0, 10.0, 9.0)],
      shots=[vshot(0, size=0.54, el=4, fov=54)],
      sfx=[["lv_warm", 0.0, 0.45], ["lv_birds", 0.0, 0.25]]),
    # 23a 마왕: 어리석군.
    B(HL, {"mo": [0.0, 2.0, 0]}, look=HD, text="어리석군.",
      do=[fc("mo", "cold"), kp("mo", M_IDLE), look("mo", 0, 10, 0.0)],
      props=[cv(0.0, 2.0, 4.0, 6.4, 6.4)],
      shots=[vshot(0, size=0.58, el=-2, fov=50)],
      sfx=[["lv_dark", 0.0, 0.4]]),
    # 23b 네 레벨은 다 사라졌고, 넌, 혼자다.
    B(HL, {"mo": [0.0, -3.0, 0], "ho": [0.0, 7.0, 180]}, look=HD, text="네 레벨은 다 사라졌고, 넌, 혼자다.",
      do=[fc("mo", "smug"), hold("mo", "lv_msword", 0), kp("mo", {"rarm.swing": 40, "rarm.raise": 20, "head.nod": 10}), *ramp("mo", {"rarm.swing": 40, "rarm.raise": 20, "head.nod": 10}, M_UP, "w4", -0.1), sword("ho", "lv_sword_old"), kp("ho", SW_RDY)],
      props=[tag(1, 0.0, 7.0, 6.0), cv(0.0, 0.6, 0.0, 11.4, 13.0)],
      shots=[vshot(0, size=0.62, el=5, fov=56)],
      sfx=[["lv_fire", 0.0, 0.3], ["lv_dark", "w4", 0.55]]),
    # 24a 검이 부러졌다.
    B(HL, {"ho": [0.0, 6.0, 0]}, look=HD, text="검이 부러졌다.",
      do=[hold("ho", "lv_sword_old", 0, "w1"), hold("ho", "lv_sword_broken", "w1"), kp("ho", BRACE), fc("ho", "grit"), fc("ho", "shock", "w1"), *ramp("ho", BRACE, {"rarm.swing": 70, "rarm.raise": 6, "larm.swing": 20, "torso.pitch": -8, "head.nod": 4}, "w1", 0.0)],
      props=[P("lv_sword_bits", 0.0, 7.4, 2.8, name="bt", show="w1", delay="w1"), P("lv_hit", 0.0, 7.6, 3.4, name="ht", show="w1", hide="w1+0.36", delay="w1", scale=0.8)],
      shots=[cam("ho", 0.40, 6, 0, 54, 0.1)],
      sfx=[["lv_swing_big", 0.0, 0.5], ["lv_snap", "w1", 0.7]]),
    # 24b 마왕의 그림자가, 나를 덮었다.
    B(HL, {"ho": [0.0, 7.0, 0], "mo": [0.0, -1.0, 0]}, look=HD, text="마왕의 그림자가, 나를 덮었다.",
      do=[sink("ho", KNEELZ, -1.0, 0.1), kp("ho", {"arms.swing": (30, 30), "arms.raise": (6, 6), "torso.pitch": 8}), fc("ho", "worried"), fc("ho", "calm_sad", "w2"), hold("mo", "lv_msword", 0), kp("mo", M_UP), fc("mo", "rage"), stroll("mo", 0.0, 2.6, 0.35, 0.4)],
      props=[P("lv_slime_sit", -1.5, 7.0, 2.5, name="sm"), cv(0.0, 3.0, 0.0, 10.6, 12.0)],
      shots=[vshot(0, size=0.62, el=0, fov=56)],
      sfx=[["lv_shadow", 0.0, 0.6], ["lv_heart", 0.4, 0.4]]),
    # 25 그때, 성문이, 활짝 열렸다.
    B(HR, {}, look=HRO,
      props=[P("lv_doors_open", 0.0, -12.0, 0.0, name="dr", delay="w2-0.1"), cv(0.0, -10.0, 0.0, 12.6, 14.0)],
      shots=[vshot(0, size=0.62, el=0, fov=56)],
      sfx=[["lv_doors", "w2-0.1", 0.75], ["lv_whoosh", "w2+0.3", 0.35]]),
    # 26a 밤이: 용사님!
    B(HR, {"bb": [0.0, 6.2, 0]}, look=HRO, text="용사님.",
      do=[fc("bb", "scream"), fc("bb", "excited", "w0+0.4"), kp("bb", {"arms.swing": (30, 30), "arms.raise": (46, 46), "torso.pitch": 6, "head.nod": -8})],
      props=[P("lv_doors_open", 0.0, -12.0, 0.0, name="dr", delay=-3.0), tag(1, 0.0, 6.2, 4.45, name="t1", scale=0.8)],
      shots=[cam("bb", 0.44, 4, -2)],
      sfx=[["lv_mote", 0.0, 0.4]]),
    # 26b 저희가 왔어요!
    B(HR, dict({"bb": [0.0, 1.6, 0], "gr": [2.6, -0.8, 0]}, **{"v8": [-2.8, -1.0, 0], "v5": [5.0, -3.4, 0], "v1": [-5.0, -3.4, 0], "v0": [0.4, -4.0, 0], "v7": [2.8, -6.0, 0], "v9": [-2.6, -6.4, 0]}), look=HRO, text="저희가 왔어요.",
      do=[run(k, x, y, -0.6, pace=0.7, stride=0.8) for k, x, y in (("bb", 0.0, 15.0), ("gr", 2.6, 12.6), ("v8", -2.8, 12.4), ("v5", 5.0, 10.0), ("v1", -5.0, 10.0), ("v0", 0.4, 9.4), ("v7", 2.8, 7.4), ("v9", -2.6, 7.0))] + fcs("cheer", "bb", "gr", "v8", "v1") + fcs("determined", "v5", "v0", "v7", "v9") + [hold("v5", "lv_axe", 0), hold("v8", "lv_rake", 0)],
      props=[P("lv_doors_open", 0.0, -12.0, 0.0, name="dr", delay=-3.0)],
      shots=[sh(0, "bb", 0.25, "chest", 0, el=6, fov=58, follow=True, **W)],
      sfx=[["lv_crowdrun", 0.0, 0.7]]),
    # 27a 빵집 아이였다.
    B(HL, {"ho": [0.0, 6.4, 0]}, look=HD, text="빵집 아이였다.",
      do=[fc("ho", "awe"), fc("ho", "teary", "w1"), kp("ho", {"arms.swing": (16, 16)})],
      props=[tag(1, 0.0, 6.4, 6.0)],
      shots=[cam("ho", 0.42, 5, 0)],
      sfx=[["lv_heart", 0.0, 0.3]]),
    # 27b 그런데 머리 위에, 숫자 1이, 빛나고 있었다.
    B(HR, {"bb": [0.0, 6.2, 0]}, look=HRO, text="그런데 머리 위에, 숫자 일이, 빛나고 있었다.",
      do=[fc("bb", "smile"), look("bb", 0, -24, "w2"), fc("bb", "laugh", "w4"), *ramp("bb", {}, {"rarm.swing": 10, "rarm.raise": 128}, "w3", 0.0)],
      props=[P("lv_doors_open", 0.0, -12.0, 0.0, name="dr", delay=-3.0), tag(1, 0.0, 6.2, 4.45, name="t1"), P("lv_motes", 0.0, 1.0, 1.0, name="mt", scale=0.7), cv(0.0, 6.2, 0.6, 5.6, 6.2)],
      shots=[vshot(0, size=0.60, el=-3, fov=50)],
      sfx=[["lv_mote", "w3", 0.55], ["lv_truth", "w3", 0.45]]),
    # 28a 할머니: 나도 있지!
    B(HR, {"gr": [0.0, 6.2, 0]}, look=HRO, text="나도 있지.",
      do=[hold("gr", "lv_log", 0), kp("gr", LOGUP), fc("gr", "smug"), hop("gr", "w0+0.2")],
      props=[P("lv_doors_open", 0.0, -12.0, 0.0, name="dr", delay=-3.0), cv(0.0, 6.2, 0.0, 7.2, 8.4)],
      shots=[vshot(0, size=0.60, el=-4, fov=54)],
      sfx=[["lv_log", 0.0, 0.6]]),
    # 28b 통나무도 가져왔어!
    B(HR, {"gr": [0.0, 5.0, 0], "bb": [3.0, 6.4, 335], "v8": [-3.4, 3.4, 10], "v5": [4.2, 1.6, 350]}, look=HRO, text="통나무도 가져왔어.",
      do=[hold("gr", "lv_log", 0), kp("gr", LOGUP), fc("gr", "laugh"), fc("bb", "cheer"), fc("v8", "laugh"), fc("v5", "shock"), kp("bb", SIDE_UP), kp("v8", CLAP), look("v5", -30, -14, 0.0)],
      props=[P("lv_doors_open", 0.0, -12.0, 0.0, name="dr", delay=-3.0), cv(0.0, 5.0, 0.0, 9.6, 9.0)],
      shots=[vshot(0, size=0.58, el=0, fov=54)],
      sfx=[["lv_cheer_clap", 0.0, 0.5], ["lv_comic", "w1", 0.35]]),
    # 29a 레벨은, 사라진 게 아니었다.
    B(GR, {"he": [2.2, 4.6, 20], "bk": [-2.4, 3.2, 20]}, look=GD, text="레벨은, 사라진 게 아니었다.",
      do=[fc("he", "flustered"), look("he", 0, -26, 0.0), kp("he", SHRUG_S), fc("bk", "awe"), look("bk", 0, -20, "w2")],
      props=[tag(98, 2.2, 4.6, 6.0), mote_to("mo1", (2.0, 4.4, 6.4), (-2.4, 3.2, 4.0), 0.1, 1.2, 1.4), tag(1, -2.4, 3.2, 3.8, name="t1", scale=0.8, show=1.3), cv(0.0, 3.6, 0.0, 9.0, 9.2)],
      shots=[vshot(0, size=0.58, el=3, fov=52)],
      sfx=[["lv_mote", 0.1, 0.5], ["lv_levelup", 1.3, 0.35]]),
    # 29b 내가 구한 사람들에게, 하나씩, 가 있었다.
    B(HR, dict(people(VS7), bb=[0.0, 7.0, 0]), look=HRO, text="내가 구한 사람들에게, 하나씩, 가 있었다.",
      do=fcs("smile", *VS7) + [fc("bb", "cheer")] + tools(VS7),
      props=[P("lv_doors_open", 0.0, -12.0, 0.0, name="dr", delay=-3.0)] + [dict(t, show="w%d%+.2f" % (1 + k // 3, 0.18 * (k % 3))) for k, t in enumerate(ones(VS7))] + [tag(1, 0.0, 7.0, 4.45, name="tb", scale=0.72), cv(0.0, 2.6, 0.0, 12.0, 11.0)],
      shots=[vshot(0, size=0.58, el=9, fov=54)],
      sfx=[["lv_mote", "w1", 0.45], ["lv_mote", "w2", 0.5], ["lv_mote", "w3", 0.5], ["lv_warm", "w3", 0.5]]),
    # 30a 아흔여덟 명, 그리고 나.
    B(HR, dict(people(VALL, dy=-1.0), bb=[2.4, 6.2, 340], gr=[-2.4, 6.2, 20], ho=[0.0, 6.6, 0], **{"w%d" % i: [-7.0 + 2.8 * i, -7.4 - 0.4 * (i % 2), 0] for i in range(6)}), look=HRO, text="아흔여덟 명, 그리고 나.",
      do=fcs("determined", *VALL) + fcs("smile", "bb", "gr") + [fc("ho", "tearsmile")] + tools(VALL) + [sword("ho", "lv_sword_broken"), kp("ho", SW_LOW)],
      props=[P("lv_doors_open", 0.0, -12.0, 0.0, name="dr", delay=-3.0)] + ones(VALL, dy=-1.0) + [tag(1, 0.0, 6.6, 6.0), cv(0.0, 1.6, 0.0, 12.6, 12.0)],
      shots=[vshot(0, size=0.58, el=11, fov=56)],
      sfx=[["lv_warm", 0.0, 0.5], ["lv_armor", "w2", 0.4]]),
    # 30b 모두 합쳐, 99.
    B(HR, {}, look=HRO, text="모두 합쳐, 구십구.",
      props=[P("lv_tag_sum", 0.0, 4.0, 2.4, name="ts"), P("lv_motes", 0.0, 0.0, 1.0, name="mt"), cv(0.0, 4.4, 0.0, 7.6, 7.6)],
      shots=[vshot(0, size=0.54, el=2)],
      sfx=[["lv_tag", "w2", 0.55], ["lv_motes", 0.0, 0.3]]),
    # 31 마왕: 하! 나는 100이다. 하나가, 모자라는구나!
    B(HL, {"mo": [0.0, 1.0, 0]}, look=HD,
      do=[fc("mo", "laugh"), kp("mo", M_LAUGH), *ramp("mo", M_LAUGH, M_POINT, "w3", -0.1), fc("mo", "smug", "w3")],
      props=[tag(100, 0.0, 1.0, 10.4, name="t1", scale=1.5), cv(0.0, 1.0, 2.6, 8.4, 9.8)],
      shots=[vshot(0, size=0.60, el=-5, fov=54)],
      sfx=[["lv_dark", 0.0, 0.45], ["lv_sting", "w3", 0.45]]),
    # 32 그때, 내 어깨에서, 작은 친구가 폴짝 뛰었다.
    B(HL, {"ho": [1.0, 5.0, 0]}, look=HD,
      do=[fc("ho", "worried"), fc("ho", "awe", "w4"), kp("ho", {"rarm.swing": 10, "larm.swing": 6}), look("ho", -24, 0, "w2"), look("ho", -16, 14, "w5+0.4")],
      props=[P("lv_slime_sit", -0.55, 5.0, 4.05, name="s0", hide="w4"), P("lv_slime_leap", -0.55, 5.0, 4.05, name="s1", show="w4", delay="w4", scale=0.9,
             path=[["w4%+.2f" % (0.07 * k), -0.55 - 1.5 * k / 9, 5.0 + 3.0 * k / 9, 0, 4.05 * (1 - (k / 9) ** 2) + 2.6 * 4 * (k / 9) * (1 - k / 9) * 0.6] for k in range(10)]), cv(0.0, 5.0, 0.0, 7.4, 8.2)],
      shots=[vshot(0, size=0.58, el=3, fov=52)],
      sfx=[["lv_slime", "w3", 0.45], ["lv_slime_leap", "w4", 0.6], ["lv_plop", "w4+0.63", 0.45]]),
    # 33a 아기 슬라임. 레벨 1.
    B(HL, {}, look=HD, text="아기 슬라임. 레벨 일.",
      props=[P("lv_slime_big_brave", 0.0, 5.0, 0.5, name="sb", scale=0.9), tag(1, 0.0, 5.0, 5.1, scale=1.3, show="w2"), cv(0.0, 5.2, 0.3, 7.0, 7.4)],
      shots=[vshot(0, size=0.52, el=3)],
      sfx=[["lv_slime", 0.0, 0.5], ["lv_tag", "w2", 0.55]]),
    # 33b 딱, 100이었다.
    B(HR, {}, look=HRO, text="딱, 백이었다.",
      props=[P("lv_tag_sum100", 0.0, 4.0, 2.4, name="ts", delay="w0"), P("lv_motes", 0.0, 0.0, 1.0, name="mt"), cv(0.0, 4.4, 0.0, 7.6, 7.6)],
      shots=[vshot(0, size=0.54, el=2)],
      sfx=[["lv_levelup", "w0", 0.7], ["lv_truth", "w1", 0.5]]),
    # 34 마왕: 백 대 백. 그럼, 누가 이기지?
    B(HL, {"mo": [0.0, 2.0, 0]}, look=HD,
      do=[fc("mo", "worried"), fc("mo", "flustered", "w3"), kp("mo", M_IDLE), *ramp("mo", M_IDLE, {"arms.swing": (30, 30), "arms.raise": (26, 26), "torso.pitch": -8, "head.nod": -2}, "w3", 0.0)],
      props=[cv(0.0, 2.0, 3.4, 7.0, 7.0)],
      shots=[vshot(0, size=0.58, el=-3, fov=50)],
      sfx=[["lv_heart", 0.0, 0.45]]),
    # 35 용사: 혼자가, 아닌 쪽!
    B(HR, dict(people(VS7, dy=-0.6), bb=[2.7, 5.4, 350], gr=[-2.7, 5.4, 10], ho=[0.0, 7.0, 0]), look=HRO,
      do=fcs("determined", "bb", "gr", *VS7) + tools(VS7) + [fc("ho", "determined"), fc("ho", "rage", "w1"), sword("ho", "lv_sword_broken"), kp("ho", SW_LOW), *ramp("ho", SW_LOW, SW_SKY, "w1", -0.15), kp("bb", FIST), kp("gr", FIST)],
      props=[P("lv_doors_open", 0.0, -12.0, 0.0, name="dr", delay=-3.0), cv(0.0, 5.0, 0.0, 9.4, 9.6)],
      shots=[vshot(0, size=0.60, el=-2, fov=54)],
      sfx=[["lv_sting", 0.0, 0.4], ["lv_armor", "w1", 0.5], ["lv_cheer_clap", "w1", 0.4]]),
    # 36a 백 개의 빛이, 부러진 검에 모였다.
    B(HR, dict(people(VS7, dy=-1.6), ho=[0.0, 5.4, 0]), look=HRO, text="백 개의 빛이, 부러진 검에 모였다.",
      do=fcs("awe", *VS7) + [fc("ho", "grit"), fc("ho", "determined", "w3"), hold("ho", "lv_sword_broken", 0, "w4"), hold("ho", "lv_sword_light", "w4"), kp("ho", SW_SKY)],
      props=[P("lv_doors_open", 0.0, -12.0, 0.0, name="dr", delay=-3.0), P("lv_stream", -1.4, 6.2, 8.2, name="st", delay=0.3), P("lv_motes", 0.0, 0.0, 0.4, name="mt"), P("lv_burst", -1.4, 5.6, 8.4, name="bs", show="w4", hide="w4+0.58", delay="w4", scale=0.8), cv(0.0, 4.6, 0.0, 10.4, 12.4)],
      shots=[vshot(0, size=0.62, el=2, fov=56)],
      sfx=[["lv_motes", 0.0, 0.55], ["lv_charge", 0.6, 0.65], ["lv_beam", "w4", 0.5]]),
    # 36b 마왕이, 쓰러졌다.
    B(HL, {"mo": [0.0, -4.0, 0], "ho": [0.0, 4.4, 180]}, look=HG, text="마왕이, 쓰러졌다.",
      do=[hold("ho", "lv_sword_light", 0), *strike("ho", "w0", 0.0), fc("mo", "shock"), kp("mo", GUARD), *ramp("mo", GUARD, M_REEL, "w0", 0.25), fc("mo", "dizzy", "w1"), dict(who="mo", do="hide", at="w1+0.45")],
      props=[P("lv_slash_gold", 0.0, 0.0, 5.2, name="sl", show="w0+0.12", hide="w0+0.62", delay="w0+0.12"), P("lv_burst", 0.0, -2.0, 5.4, name="bs", show="w0+0.3", hide="w0+0.95", delay="w0+0.3", scale=1.6), P("lv_dust", 0.0, -3.0, 0.0, name="ds", show="w1+0.25", delay="w1+0.25", scale=1.5), P("lv_crown_drop", 0.0, -1.0, 0.0, name="cr", show="w1+0.4", delay="w1+0.4", scale=1.4), cv(0.0, 0.0, 0.0, 11.8, 13.0)],
      shots=[vshot(0, size=0.62, el=4, fov=56)],
      sfx=[["lv_swing_big", "w0", 0.6], ["lv_blast", "w0+0.2", 0.75], ["lv_crown", "w1+0.5", 0.45]]),
    # 37a 그리고 내 레벨은, 0이 됐다.
    B(HL, {"ho": [0.0, 6.2, 0]}, look=HDW, text="그리고 내 레벨은, 영이 됐다.",
      do=[fc("ho", "neutral"), look("ho", 0, -24, "w2"), sword("ho", "lv_sword_broken"), kp("ho", {"rarm.swing": 16, "rarm.raise": 10})],
      props=[P("lv_slime_happy", -2.2, 7.0, 0.0, name="sm"), tag("drop0", 0.0, 6.2, 6.0, delay="w3-0.1"), cv(0.0, 6.2, 0.0, 7.6, 8.8)],
      shots=[vshot(0, size=0.58, el=1, fov=52)],
      sfx=[["lv_leveldown", "w3-0.1", 0.45], ["lv_hall", 0.0, 0.25]]),
    # 37b 이상하게, 하나도 안 무서웠다.
    B(HL, {"ho": [0.0, 5.0, 0], "bb": [2.7, 5.8, 330], "gr": [-2.7, 5.8, 30], "v1": [4.6, 2.6, 340], "v8": [-4.8, 2.6, 20], "v0": [2.0, 1.4, 350], "v6": [-1.8, 1.4, 10]}, look=HDW, text="이상하게, 하나도 안 무서웠다.",
      do=[fc("ho", "relief"), fc("ho", "tearsmile", "w1"), kp("bb", SIDE_UP), kp("v0", SIDE_UP), kp("v6", SIDE_UP), kp("gr", CLAP), kp("v1", CLAP), kp("v8", CLAP), hop("bb", "w1"), hop("bb", "w3")] + fcs("cheer", "bb", "v0", "v6") + fcs("laugh", "gr", "v1", "v8"),
      props=[tag(0, 0.0, 5.0, 6.0), P("lv_motes", 0.0, 0.0, 0.5, name="mt"), cv(0.0, 4.0, 0.0, 10.8, 10.2)],
      shots=[vshot(0, size=0.58, el=4, fov=54)],
      sfx=[["lv_cheer_clap", 0.0, 0.55], ["lv_warm", 0.0, 0.4]]),
    # 38a 며칠 뒤, 심심한 슬라임이 덤벼들었다.
    B(HI, {"hh": [1.2, 2.0, 0]}, look=HID, text="며칠 뒤, 심심한 슬라임이 덤벼들었다.",
      do=[fc("hh", "smile"), fc("hh", "shock", "w4"), kp("hh", {"arms.swing": (6, 6)}), *ramp("hh", {}, AWAKE, "w4", 0.1), look("hh", -10, 10, 0.0)],
      props=[P("lv_slime_hop", -2.4, 7.4, 0.0, name="s0", scale=1.1, hide="w4", yaw=150), P("lv_slime_leap", -2.4, 7.4, 0.0, name="s1", show="w4", delay="w4", scale=1.1,
             path=[["w4%+.2f" % (0.07 * k), -2.4 + 3.4 * k / 10, 7.4 - 3.4 * k / 10, 150, 3.4 * (k / 10) + 1.6 * 4 * (k / 10) * (1 - k / 10)] for k in range(11)]), tag(0, 1.2, 2.0, 6.0), cv(0.0, 3.6, 0.0, 9.0, 9.2)],
      shots=[vshot(0, size=0.58, el=4, fov=54)],
      sfx=[["lv_birds", 0.0, 0.3], ["lv_slime_hop", 0.3, 0.5], ["lv_slime_hop", 1.2, 0.5], ["lv_slime_leap", "w4", 0.6]]),
    # 38b 나는, 태어나 처음으로 졌다.
    B(HI, {"hh": [0.0, 3.0, 0]}, look=HID, text="나는, 태어나 처음으로 졌다.",
      do=[sitf("hh", "dizzy"), kp("hh", {"arms.swing": (24, 24), "arms.raise": (34, 34), "head.nod": 2}, -0.8), fc("hh", "flustered", "w2")],
      props=[P("lv_slime_happy", 0.0, 3.05, 3.35, name="sm", scale=0.95), cv(0.0, 3.4, 0.0, 6.6, 6.8)],
      shots=[vshot(0, size=0.58, el=6, fov=52)],
      sfx=[["lv_plop", 0.0, 0.6], ["lv_slime", 0.3, 0.45], ["lv_comic", "w3", 0.4]]),
    # 39 띠링. 숫자가 올라갔다. 1.
    B(HI, {"hh": [0.0, 6.2, 0]}, look=HID,
      do=[fc("hh", "flustered"), fc("hh", "awe", "w1"), look("hh", 0, -26, "w1")],
      props=[tag("up1", 0.0, 6.2, 6.0, delay="w0")],
      shots=[cam("hh", 0.42, -4, 0)],
      sfx=[["lv_levelup", "w0", 0.75]]),
    # 40 용사: 잠깐. 지면, 올라가는 거였어?
    B(HI, {"hh": [0.0, 6.4, 0]}, look=HID,
      do=[fc("hh", "shock"), fc("hh", "excited", "w2"), kp("hh", STOP), *ramp("hh", STOP, SHRUG_S, "w1", 0.0)],
      props=[tag(1, 0.0, 6.4, 6.0)],
      shots=[cam("hh", 0.44, 5, 0)],
      sfx=[["lv_comic", 0.0, 0.4], ["lv_warm", "w2", 0.35]]),
    # 41a 그날부터 나는, 매일 졌다.   (작아진 마왕은 빵집 앞치마를 두르고 숫자 1)
    B(VL, {"ms": [-3.6, 2.4, 20], "hh": [1.0, 4.6, 0], "v4": [3.6, 5.6, 40]}, look=VD, text="그날부터 나는, 매일 졌다.",
      do=[hold("ms", "lv_tray", 0), kp("ms", {"rarm.swing": 78, "rarm.raise": -10}), fc("ms", "sulky"), fc("hh", "laugh"), kp("hh", SHRUG_S), fc("v4", "cheer"), kp("v4", SIDE_UP), hop("v4", "w2")],
      props=[tag(10, 1.0, 4.6, 6.0), tag(1, -3.6, 2.4, 3.75, name="t1", scale=0.72), cv(0.0, 3.8, 0.0, 9.8, 9.6)],
      shots=[vshot(0, size=0.58, el=4, fov=54)],
      sfx=[["lv_birds", 0.0, 0.3], ["lv_levelup", "w3", 0.45]]),
    # 41b 팔씨름도 지고,
    B(VL, {"hh": [2.9, 4.0, 90], "gr": [-2.9, 4.0, 270]}, look=VD, text="팔씨름도 지고,",
      do=[kp("hh", {"rarm.swing": 78, "rarm.raise": 6, "torso.pitch": 6}), *ramp("hh", {"rarm.swing": 78, "rarm.raise": 6, "torso.pitch": 6}, {"rarm.swing": 50, "rarm.raise": 26, "torso.pitch": 10, "torso.roll": 8}, "w1", -0.1), kp("gr", {"rarm.swing": 86, "rarm.raise": 6, "torso.pitch": 6}), fc("hh", "pain"), fc("gr", "smug"), look("hh", -34, 0, 0.0), look("gr", 34, 0, 0.0)],
      props=[P("lv_table", 0.0, 4.0, 0.0, name="tb"), tag(30, 2.9, 4.0, 6.0), cv(0.0, 4.0, 0.0, 9.6, 8.8)],
      shots=[vshot(0, size=0.58, el=5, fov=54)],
      sfx=[["lv_hit", "w1", 0.4], ["lv_levelup", "w1+0.2", 0.4]]),
    # 41c 달리기도 지고.
    B(HI, {"v2": [2.0, 1.0, 0], "bb": [-2.0, 0.6, 0], "hh": [0.0, -5.0, 0]}, look=HID, text="달리기도 지고.",
      do=[run("v2", 2.0, 15.0, -0.4, pace=0.7, stride=0.8), run("bb", -2.0, 14.6, -0.4, pace=0.7, stride=0.8), run("hh", 0.0, 9.0, -0.4, pace=0.65, stride=0.8), fc("v2", "laugh"), fc("bb", "cheer"), fc("hh", "laugh")],
      shots=[sh(0, ["v2", "bb"], 0.29, "chest", 0, el=8, fov=58, follow=True, **W)],
      sfx=[["lv_run", 0.0, 0.5], ["lv_levelup", "w1", 0.45]]),
    # 42 밤이: 용사님, 또 졌다!
    B(HI, {"bb": [1.8, 6.4, 345], "hh": [-1.7, 5.2, 20]}, look=HID,
      do=[fc("bb", "laugh"), kp("bb", POINT), *ramp("bb", POINT, SIDE_UP, "w1", 0.0), hop("bb", "w2"), sitf("hh", "laugh"), kp("hh", {"arms.swing": (30, 30), "arms.raise": (26, 26)}, -0.8)],
      props=[tag(80, -1.7, 5.2, 4.6), cv(0.0, 5.8, 0.0, 8.0, 7.4)],
      shots=[vshot(0, size=0.58, el=4, fov=52)],
      sfx=[["lv_cheer_clap", 0.0, 0.35], ["lv_comic", "w1", 0.4]]),
    # 43a 그렇게 나는, 다시 레벨 99가 됐다.
    B(HI, {"hh": [0.0, 5.4, 0]}, look=HIS, text="그렇게 나는, 다시 레벨 구십구가 됐다.",
      do=[fc("hh", "smile"), fc("hh", "proud", "w3"), *ramp("hh", {}, ARMS_X, "w3", -0.1)],
      props=[tag("climb", 0.0, 5.4, 6.0, delay=0.1), P("lv_slime_happy", -2.6, 6.2, 0.0, name="sm"), cv(0.0, 5.4, 0.0, 8.0, 9.2)],
      shots=[vshot(0, size=0.58, el=0, fov=52)],
      sfx=[["lv_levelclimb", 0.1, 0.6], ["lv_levelup", 1.8, 0.45]]),
    # 43b 지는 게, 이렇게 즐거울 줄이야.
    B(HI, {"hh": [0.0, 3.4, 0], "bb": [3.0, 5.2, 340], "gr": [-3.0, 5.0, 20], "v4": [4.6, 2.4, 345], "ms": [-4.7, 2.6, 15], "v2": [1.9, 1.0, 0], "el": [-1.9, 0.8, 0]}, look=HIS, text="지는 게, 이렇게 즐거울 줄이야.",
      do=[fc("hh", "laugh"), kp("hh", SIDE_UP), kp("bb", SIDE_UP), kp("v4", SIDE_UP), kp("gr", CLAP), kp("el", CLAP), fc("ms", "shy"), kp("ms", CLAP), hop("bb", "w1"), hop("v4", "w2"), hop("bb", "w3")] + fcs("cheer", "bb", "v4", "v2") + fcs("laugh", "gr", "el"),
      props=[tag(99, 0.0, 3.4, 6.0), tag(1, -4.7, 2.6, 3.75, name="t1", scale=0.72), P("lv_slime_happy", 0.0, 7.4, 0.0, name="sm"), P("lv_motes", 0.0, 0.0, 1.0, name="mt"), cv(0.0, 3.6, 0.0, 11.4, 10.4)],
      shots=[vshot(0, size=0.58, el=4, fov=54)],
      sfx=[["lv_cheer_clap", 0.0, 0.5], ["lv_warm", 0.0, 0.45], ["lv_slime", "w2", 0.4]]),
]

# 소리의 세기 봉우리가 늦게 오는 효과음은 그만큼 먼저 틀어 화면 동작과 맞춤 (README 표를 받으면 채움)
SFX_LEAD = {"lv_golem_roar": 0.3, "lv_unlock": 0.12, "lv_armor": 0.1, "lv_truth": 0.35, "lv_whoosh": 0.2, "lv_slime_leap": 0.1}
for _b in BEATS:
    for _s in _b["sfx"]:
        _d = SFX_LEAD.get(_s[0])
        if _d and isinstance(_s[1], str):
            _m = re.match(r"(w\d+)([+-][\d.]+)?$", _s[1])
            _s[1] = "%s%+.2f" % (_m.group(1), float(_m.group(2) or 0) - _d)
