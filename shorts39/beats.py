# -*- coding: utf-8 -*-
# 39편 (방패만 100개 든 기사) 장면 연출. build_clip.py 가 exec 로 읽음.



def solo(at, who, size=0.47, az=4, el=0, fov=52, amount=0.08, **kw):
    return sh(at, who, min(size * 1.26, 0.62), "chest", az, el=el, fov=fov, move="push", amount=amount, **{**W, **kw})      # 휴대폰에서 얼굴이 잘 보이게


def duo(at, who, size=0.36, az=0, el=4, fov=52, amount=0.06, **kw):
    return sh(at, who, size * 1.08, "chest", az, el=el, fov=fov, move="push", amount=amount, **{**W, **kw})


def lie(who, yaw=90, z=0.0, at=-1.0):
    return dict(who=who, do="lie", at=at, yaw=yaw, z=z)


def seat(who, on, at=-3.0):
    return dict(who=who, do="sit", on=on, at=at, sway=0.2, slow=3.0)


BIG = mk("cv", 0.0, 5.2, 0.7, 6.8, 6.6)                                                  # 클로즈업 소품 틀
PULL = {"rarm.swing": -34, "rarm.raise": 8, "larm.swing": 12, "torso.pitch": 6}            # 얼음 상자를 뒤로 끌기
HOLDB = {"rarm.swing": 74, "rarm.raise": -38, "larm.swing": 60, "larm.raise": -34, "head.nod": 8}
GIVEB = {"rarm.swing": 72, "rarm.raise": -4, "larm.swing": 14, "head.nod": 8}
OPENW = {"arms.swing": (14, 14), "arms.raise": (58, 58), "head.nod": -6}                  # 두 팔 활짝 (허리 높이)
PRAY = {"arms.swing": (60, 60), "arms.raise": (-28, -28), "head.nod": 4}
REACH = {"arms.swing": (74, 74), "arms.raise": (4, 4), "torso.pitch": 4}
BENDH = {"torso.pitch": 14, "head.nod": 12, "rarm.swing": 62, "rarm.raise": -10}
HEARTH = {"rarm.swing": 60, "rarm.raise": -34, "head.nod": 8}                             # 가슴에 손
WEARY = {"torso.pitch": 10, "head.nod": 12, "arms.swing": (10, 10)}
WAVEH = {"rarm.swing": 14, "rarm.raise": 108, "head.tilt": 6}
WAVEH2 = {"rarm.swing": 14, "rarm.raise": 84, "head.tilt": 6}
WADDLE_A = {"torso.roll": 5, "arms.swing": (14, 14), "arms.raise": (34, 34)}
WADDLE_B = {"torso.roll": -5, "arms.swing": (14, 14), "arms.raise": (34, 34)}

CARRY = {"rarm.swing": 90, "rarm.raise": 2, "larm.swing": 12, "larm.raise": 8, "head.nod": 2}      # 바구니를 앞으로 들어 똑바로 매달리게
TIPTOE = {"arms.swing": (34, 34), "arms.raise": (34, 34), "torso.pitch": 10, "head.nod": -4}
COCKY = {**ARMS_X}
HAIRFLIP = {"rarm.swing": 120, "rarm.raise": 34, "larm.swing": -10, "larm.raise": 30, "head.nod": -8, "head.tilt": 6}
NOPE = {"arms.swing": (52, 52), "arms.raise": (22, 22), "torso.pitch": -2}
NOPE2 = {"arms.swing": (52, 52), "arms.raise": (-6, -6), "torso.pitch": -2}
BELLY0 = {"rarm.swing": 46, "rarm.raise": -46, "larm.swing": 46, "larm.raise": -46, "head.nod": 14, "torso.pitch": 6}
BELLY1 = {"rarm.swing": 50, "rarm.raise": -48, "larm.swing": 50, "larm.raise": -48, "head.nod": 18, "torso.pitch": 11}
EAT = {"rarm.swing": 92, "rarm.raise": -42, "larm.swing": 62, "larm.raise": -34, "head.nod": 6}
SNEAKP = {"arms.swing": (56, 56), "arms.raise": (-10, -10), "torso.pitch": 10, "head.nod": 2}
FULL = lambda x=0.0, y=-3.0, z=0.0, w=9.0, h=10.0: mk("cv", x, y, z, w, h)

TALKH = {"arms.swing": (24, 24), "arms.raise": (10, 10)}
HOLDUP = {"arms.swing": (6, 6), "arms.raise": (146, 146), "head.nod": -4}                # 두 팔로 천장 받치기
HANDS = {"rarm.swing": 30, "rarm.raise": 26, "larm.swing": 10, "head.nod": 6}              # 옆 사람 손 잡기
STIFF = {"arms.swing": (4, 4), "arms.raise": (4, 4)}                                       # 가만히 선 인형
CANH = {"rarm.swing": 78, "rarm.raise": -14, "larm.swing": 12, "head.nod": 6}
NOTE = {"arms.swing": (66, 66), "arms.raise": (-16, -16), "head.nod": 12}
PRESSD = {"arms.swing": (88, 88), "arms.raise": (4, 4), "torso.pitch": 12, "head.nod": 8}  # 문을 두 손으로 막기

STILL = {"arms.swing": (3, 3), "arms.raise": (5, 5)}
CARRYM = {"arms.swing": (62, 62), "arms.raise": (-14, -14), "head.nod": 2}                # 작은 측정기를 두 손으로 안기
CANDLE = {"rarm.swing": 78, "rarm.raise": 4, "larm.swing": 8, "head.nod": 4}               # 촛불을 옆으로 들기
PALM = {"rarm.swing": 92, "rarm.raise": 16, "larm.swing": 6, "head.nod": -2}               # 손 얹기
EFFORT = {"arms.swing": (84, 84), "arms.raise": (12, 12), "torso.pitch": 8, "head.nod": 6}  # 있는 힘껏
EFFORT2 = {"arms.swing": (90, 90), "arms.raise": (16, 16), "torso.pitch": 11, "head.nod": 8}
CASTW = {"rarm.swing": 96, "rarm.raise": 2, "larm.swing": -16, "torso.twist": -10, "lleg.swing": 14, "rleg.swing": -12}
GIVEH = {"rarm.swing": 86, "rarm.raise": -2, "larm.swing": 8, "head.nod": -10}
ROUNDCV = mk("cv", 0.0, 5.0, 0.0, 6.0, 6.0)                                                 # 측정기 클로즈업 틀


def still(*who):
    return [pose(w, STILL, 0, keep=True) for w in who]


CZ = {}          # 클로즈업 소품별 카메라 높이 보정


def close(prop, name="cl", w=6.9, h=6.0, z=0.0, size=0.56, el=2, delay=None, **kw):
    """클로즈업 소품 하나와 카메라."""
    z = CZ.get(prop, z)
    return dict(props=[P(prop, 0.0, 5.0, 0.0, name=name, **({} if delay is None else {"delay": delay})), mk("cv", 0.0, 5.0, z, w, h)], shots=[vshot(0, size=size, el=el, **kw)])


# ---- 39편 자세와 자리
SHP = {"rarm.swing": 66, "rarm.raise": -12, "larm.swing": 6, "larm.raise": 8, "head.nod": 0}                      # 방패를 앞에 듦 (얼굴은 보이게)
SHN = {**SHP, "rarm.swing": 92, "rarm.raise": -16}                                   # 이름판이 자막 위로 보이게 높이 듦
SHP2 = {**SHP, "rarm.swing": 74, "torso.pitch": 4}
SHB = {"rarm.swing": 80, "rarm.raise": -10, "larm.swing": 20, "larm.raise": 14, "torso.pitch": 6, "lleg.swing": 16, "rleg.swing": -14}   # 버티기
SWUP = {"rarm.swing": 150, "rarm.raise": 14, "larm.swing": 30, "larm.raise": 14, "torso.pitch": -4}
SWDN = {"rarm.swing": 62, "rarm.raise": 2, "larm.swing": -10, "larm.raise": 10, "torso.pitch": 14, "lleg.swing": 18, "rleg.swing": -16}
YAWN = {"rarm.swing": 14, "rarm.raise": 12, "larm.swing": 14, "larm.raise": 12, "torso.pitch": -5, "head.nod": -14}
TIRED = {"torso.pitch": 22, "head.nod": -14, "arms.swing": (34, 34), "arms.raise": (-4, -4)}
TIRED2 = {**TIRED, "torso.pitch": 32}
FISTS = {"arms.swing": (16, 16), "arms.raise": (12, 12), "head.nod": 4, "torso.pitch": 4}
ORDERP = {"rarm.swing": 98, "rarm.raise": 6, "larm.swing": -14, "larm.raise": 28, "head.nod": -4}
KN = {"torso.pitch": 16, "head.nod": 14, "arms.swing": (20, 20), "arms.raise": (4, 4)}
COVER = {"arms.swing": (112, 112), "arms.raise": (-20, -20), "torso.pitch": 14, "head.nod": 4}
UPSH = {"rarm.swing": 92, "rarm.raise": -8, "larm.swing": 84, "larm.raise": -20, "torso.pitch": 6, "lleg.swing": 18, "rleg.swing": -16}
BR, FI, VI = "sd_bridge", "sd_field", "sd_village"
BD, BE, BN, BS, BW, BM = ("sd_bridge_" + k for k in ("day", "eve", "night", "storm", "dawn", "morn"))
FD, FE, FS, FW, FM = ("sd_field_" + k for k in ("day", "eve", "storm", "dawn", "morn"))
VD, VF, VA = ("sd_village_" + k for k in ("day", "fire", "ash"))


def st(*w):
    return still(*w)


def ps(who, p):
    return pose(who, p, 0, keep=True)


def tired(*who):
    return [x for k, w in enumerate(who) for x in shake(w, TIRED, TIRED2, 0.1 * k, 6, 0.5)]


def swing(who, item, at="w0", d=0.1):
    return [hold(who, item, 0), *ramp(who, SWUP, SWDN, at, d, n=4, step=0.05)]


def V(size=0.64, el=4, fov=52, at=0, **kw):
    return [vshot(at, size=size, el=el, fov=fov, **kw)]


HILL = P("sd_cannon", 0.0, -1.5, 0.0, name="cn")
FIRE = P("sd_fire", 0.0, 6.4, 0.0, name="fr", scale=0.8)

BEATS = [
    # 1 이 기사는, / 칼이 없다.
    B(BR, {"brp": [0.0, 3.6, 0]}, look=BD, text="이 기사는,",
      do=[fc("brp", "neutral"), hold("brp", "sd_hshield", 0), ps("brp", SHP)],
      props=[FULL(0.0, 3.6, 0.0, 8.0, 9.4)], shots=V(0.66, -3, 54),
      sfx=[["sd_hero", 0.0, 0.5], ["sd_wind", 0.0, 0.3]]),
    B(BR, {"br": [0.0, 4.6, 0]}, look=BD, text="칼이 없다.",
      do=[fc("br", "flustered"), ps("br", SHRUG_S)],
      shots=[solo(0, "br", 0.50, 4, 0)],
      sfx=[["sd_comic", 0.0, 0.5]]),
    # 2 대신, 방패만, 백 개다.
    B(BR, {"br": [0.0, 6.0, 0]}, look=BD,
      do=[fc("br", "proud"), ps("br", OPENW)],
      props=[P("sd_wall_open", 0.0, 1.0, 0.0, name="wl", delay=0.15), FULL(0.0, 3.0, 0.0, 9.4, 10.4)], shots=V(0.66, 2, 56),
      sfx=[["sd_fan", 0.15, 0.65], ["sd_hero", "w2", 0.4]]),
    # 3 그리고 한 번도, / 공격한 적이 없다.
    B(BR, {"brp": [0.0, 4.4, 0]}, look=BD, text="그리고 한 번도,",
      do=[fc("brp", "sleep"), ps("brp", STILL)],
      shots=[solo(0, "brp", 0.50, -4, 0)],
      sfx=[["sd_birds", 0.0, 0.35]]),
    B(BR, {"brp": [1.8, 2.6, 8], "s3": [-2.0, 4.6, 200]}, look=BD, text="공격한 적이 없다.",
      do=[fc("brp", "smile"), hold("brp", "sd_hshield", 0), ps("brp", SHP), *swing("s3", "sd_hsword", "w0", 0.2)],
      props=[P("sd_clang", 0.4, 4.4, 2.8, name="cl", delay=0.45), FULL(0.0, 3.2, 0.0, 8.4, 9.0)], shots=V(0.64, 4, 53),
      sfx=[["sd_clang", 0.42, 0.55]]),
    # 4 나는 로안. / 저 기사를, 이기러 온 병사다.
    B(FI, {"ro": [0.0, 4.8, 0]}, look=FD, text="나는 로안.",
      do=[fc("ro", "determined"), hold("ro", "sd_hsword", 0), ps("ro", {"rarm.swing": 30, "rarm.raise": 14, "larm.swing": 4})],
      shots=[solo(0, "ro", 0.50, -4, -2, amount=0.12)],
      sfx=[["sd_ding", 0.0, 0.4], ["sd_wind", 0.0, 0.25]]),
    B(FI, {"ro": [0.0, 4.0, 0], "so": [2.6, 1.8, 10], "s2": [-2.6, 1.8, 350]}, look=FD, text="저 기사를, 이기러 온 병사다.",
      do=[fc("ro", "determined"), fc("so", "determined"), fc("s2", "cold"), hold("ro", "sd_hsword", 0), hold("so", "sd_hsword", 0),
          *[ps(w, {"rarm.swing": 40, "rarm.raise": 16, "larm.swing": 6}) for w in ("ro", "so")], ps("s2", FISTS)],
      props=[FULL(0.0, 2.8, 0.0, 8.8, 8.4)], shots=V(0.64, 3, 53),
      sfx=[["sd_steps", 0.0, 0.35]]),
    # 5 대장: 돌격! / 저 다리를, 뚫어라!
    B(FI, {"ge": [0.0, 4.2, 0]}, look=FD,
      do=[fc("ge", "rage"), *ramp("ge", FISTS, ORDERP, "w0", 0.0)],
      shots=[solo(0, "ge", 0.50, -4, -3, amount=0.16)],
      sfx=[["sd_horn", 0.0, 0.32]]),
    # 6 우리는 백 명. / 상대는, 딱 한 명.
    B(FI, {}, look=FD, text="우리는 백 명.",
      props=[P("sd_crowd_run", 0.0, 0.6, 0.0, name="c1"), P("sd_crowd_run", 0.0, -7.0, 0.0, name="c2"), FULL(0.0, 1.0, -1.6, 9.0, 8.4)], shots=V(0.64, 9, 56),
      sfx=[["sd_charge", 0.0, 0.6]]),
    B(BR, {"brp": [0.0, 0.6, 0]}, look=BD, text="상대는, 딱 한 명.",
      do=[fc("brp", "neutral"), hold("brp", "sd_hshield", 0), ps("brp", SHP)],
      props=[FULL(0.0, 0.6, 0.0, 10.4, 11.0)], shots=V(0.66, 4, 56),
      sfx=[["sd_wind", 0.0, 0.5], ["sd_pop", "w2", 0.4]]),
    # 7 금방, 끝날 줄 알았다.
    B(FI, {"ro": [1.95, 4.6, 10], "so": [-2.05, 4.4, 350]}, look=FD,
      do=[fc("ro", "smug"), hold("ro", "sd_hsword", 0), ps("ro", {"rarm.swing": 34, "rarm.raise": 16, "larm.swing": 4}), fc("so", "laugh"), *shake("so", FISTS, {**FISTS, "arms.swing": (28, 28)}, 0.0, 6, 0.3)],
      shots=[duo(0, ["ro", "so"], 0.42, 0, 2)],
      sfx=[["sd_ding", 0.0, 0.35]]),
    # 8 깡! / 칼이, 휘어졌다.
    B(BR, {"brp": [1.9, 2.4, 5], "so": [-2.3, 4.2, 248]}, look=BD, text="깡.",
      do=[fc("brp", "neutral"), hold("brp", "sd_hshield", 0), ps("brp", SHB), *swing("so", "sd_hsword", "w0", -0.15)],
      props=[P("sd_clang", 0.5, 4.6, 2.9, name="cl", delay=0.1), FULL(0.0, 3.2, 0.0, 8.0, 8.8)], shots=V(0.64, 3, 53),
      sfx=[["sd_clang", 0.08, 0.6]]),
    B(BR, {}, look=BD, text="칼이, 휘어졌다.", **close("sd_c_bend"),
      sfx=[["sd_bend", 0.25, 0.6]]),
    # 9 깡! / 창도, 부러졌다.
    B(BR, {"brp": [1.9, 2.4, 5], "s2": [-2.0, 5.0, 205]}, look=BD, text="깡.",
      do=[fc("brp", "neutral"), hold("brp", "sd_hshield", 0), ps("brp", SHB), hold("s2", "sd_hspear", 0), *ramp("s2", {"rarm.swing": 50, "torso.pitch": -2}, {"rarm.swing": 88, "torso.pitch": 12, "lleg.swing": 18, "rleg.swing": -16}, "w0", -0.15, n=4, step=0.05)],
      props=[P("sd_clang", 0.5, 4.6, 2.9, name="cl", delay=0.1), FULL(0.0, 3.2, 0.0, 8.0, 8.8)], shots=V(0.64, 3, 53),
      sfx=[["sd_clang2", 0.08, 0.6]]),
    B(BR, {}, look=BD, text="창도, 부러졌다.", **close("sd_c_break"),
      sfx=[["sd_snap", 0.25, 0.6]]),
    # 10 한 시간을 때렸는데, / 기사는, 하품을 했다.
    B(BR, {"brp": [0.0, 1.8, 0], "so": [2.9, 4.6, 160], "s3": [-2.9, 4.6, 200]}, look=BD, text="한 시간을 때렸는데,",
      do=[fc("brp", "neutral"), hold("brp", "sd_hshield", 0), ps("brp", SHP), hold("so", "sd_hswordbent", 0), hold("s3", "sd_hsword", 0),
          *shake("so", SWUP, SWDN, 0.0, 6, 0.36), *shake("s3", SWDN, SWUP, 0.0, 6, 0.36)],
      props=[FULL(0.0, 3.0, 0.0, 9.4, 9.4)], shots=V(0.64, 5, 54),
      sfx=[["sd_clang", 0.1, 0.45], ["sd_clang", 0.5, 0.4], ["sd_clang2", 0.9, 0.45], ["sd_clang", 1.3, 0.35]]),
    B(BR, {"brp": [0.0, 4.4, 0]}, look=BD, text="기사는, 하품을 했다.",
      do=[fc("brp", "sleep"), *ramp("brp", STILL, YAWN, "w0", 0.1)],
      props=[P("sd_zzz", 0.7, 5.6, 4.7, name="zz")],
      shots=[solo(0, "brp", 0.48, 4, 0)],
      sfx=[["sd_yawn", 0.2, 0.55]]),
    # 11 기사: 저기, 물 좀, 마시고 하세요.
    B(BR, {"brp": [0.0, 4.4, 0]}, look=BD,
      do=[fc("brp", "smile"), hold("brp", "sd_hcup", 0), ps("brp", OFFER)],
      shots=[solo(0, "brp", 0.48, -4, 0, amount=0.12)],
      sfx=[["sd_pop", 0.0, 0.35]]),
    # 12 보리: 헉, 헉. / 고맙습니다.
    B(BR, {"so": [0.0, 4.8, 0]}, look=BD, text="헉, 헉.",
      do=[fc("so", "dizzy"), *tired("so")],
      props=[P("sd_sweat", 0.0, 4.6, 5.0, name="sw")],
      shots=[solo(0, "so", 0.54, 4, 0)],
      sfx=[["sd_fail", 0.0, 0.25]]),
    B(BR, {"brp": [2.0, 2.8, 20], "so": [-1.9, 4.0, 335]}, look=BD, text="고맙습니다.",
      do=[fc("brp", "smile"), ps("brp", {"rarm.swing": 24, "rarm.raise": 20, "larm.swing": 6}), fc("so", "relief"), hold("so", "sd_hcup", 0), *ramp("so", OFFER, {**OFFER, "torso.pitch": 14, "head.nod": 14}, "w0", 0.1)],
      props=[FULL(0.2, 3.4, 0.0, 8.2, 8.8)], shots=V(0.64, 3, 53),
      sfx=[["sd_ding", 0.0, 0.3]]),
    # 13 적한테, 물을 얻어 마셨다.
    B(BR, {}, look=BD, **close("sd_c_water"),
      sfx=[["sd_water", 0.0, 0.55], ["sd_gulp", 1.3, 0.5]]),
    # 14 둘째 날도, 실패였다.
    B(BR, {"brp": [0.0, 0.8, 0], "ro": [2.6, 4.8, 165], "s2": [-2.6, 4.8, 195]}, look=BE,
      do=[fc("brp", "sleep"), hold("brp", "sd_hshield", 0), ps("brp", SHP), hold("ro", "sd_hsword", 0), hold("s2", "sd_hspearbk", 0),
          *shake("ro", SWUP, SWDN, 0.0, 6, 0.4), *tired("s2")],
      props=[P("sd_brokenw", 3.6, 1.0, 0.0, name="bw", scale=0.8), FULL(0.0, 2.6, 0.0, 9.6, 9.6)], shots=V(0.64, 5, 54),
      sfx=[["sd_clang", 0.2, 0.45], ["sd_clang2", 1.0, 0.45]]),
    # 15 셋째 날, / 친구가, 칼을 던졌다.
    B(BR, {"so": [0.0, 4.6, 0]}, look=BE, text="셋째 날, 친구가,",
      do=[fc("so", "sulky"), hold("so", "sd_hsword", 0), ps("so", {"rarm.swing": 74, "rarm.raise": -8, "head.nod": 4})],
      shots=[solo(0, "so", 0.40, -4, 0)],
      sfx=[["sd_wind", 0.0, 0.35]]),
    B(BR, {}, look=BE, text="칼을 던졌다.", **close("sd_c_drop"),
      sfx=[["sd_drop", 0.35, 0.65]]),
    # 16 보리: 항복! / 팔이, 너무 아파!
    B(BR, {"so": [0.0, 4.4, 0]}, look=BE,
      do=[fc("so", "cry"), fc("so", "pain", "w1"), hold("so", "sd_hflag", 0), *shake("so", {"rarm.swing": 104, "rarm.raise": -4, "larm.swing": 20}, {"rarm.swing": 104, "rarm.raise": 16, "larm.swing": 24}, 0.0, 10, 0.24)],
      shots=[solo(0, "so", 0.38, -8, 0, amount=0.10)],
      sfx=[["sd_comic", 0.0, 0.28], ["sd_fail", "w1", 0.28]]),
    # 17 때리다가 지쳐서, / 항복한 거다.
    B(BR, {"so": [2.4, 4.4, 10], "s2": [0.0, 3.0, 0], "s3": [-2.4, 4.4, 350]}, look=BE, text="때리다가 지쳐서,",
      do=[fc("so", "dizzy"), fc("s2", "worried"), fc("s3", "pain"), *tired("so", "s2", "s3")],
      props=[P("sd_sweat", 0.0, 3.0, 5.4, name="sw"), FULL(0.0, 3.6, 0.0, 8.4, 7.4)], shots=V(0.64, 4, 53),
      sfx=[["sd_slump", 0.1, 0.45]]),
    B(BR, {"brp": [0.0, 4.4, 0]}, look=BE, text="항복한 거다.",
      do=[fc("brp", "flustered"), hold("brp", "sd_hflag", 0), ps("brp", {**SHRUG_S, "rarm.swing": 80, "rarm.raise": -8})],
      shots=[solo(0, "brp", 0.40, -6, 0)],
      sfx=[["sd_comic", 0.0, 0.5]]),
    # 18 하지만 나는, / 포기할 수 없었다.
    B(BR, {"ro": [0.0, 4.8, 0]}, look=BE,
      do=[fc("ro", "angry"), *ramp("ro", STILL, {**FIST, "rarm.swing": 70}, "w1", 0.2)],
      shots=[solo(0, "ro", 0.52, 4, 0, amount=0.16)],
      sfx=[["sd_stinger", 0.0, 0.45]]),
    # 19 십 년 전, / 우리 마을이, 불탔다.
    B(VI, {"ro0": [0.0, 4.6, 0], "v1": [2.6, 2.6, 12], "v2": [-2.6, 2.6, 348]}, look=VD, text="십 년 전,",
      do=[*fcs("laugh", "ro0", "v2"), fc("v1", "smile"), ps("ro0", OPENW), *st("v1"), ps("v2", TALKH)],
      props=[FULL(0.0, 3.2, 0.0, 8.8, 8.4)], shots=V(0.64, 4, 53),
      sfx=[["sd_memory", 0.0, 0.5], ["sd_birds", 0.0, 0.3]]),
    B(VI, {"ro0": [0.0, 3.6, 180]}, look=VF, text="우리 마을이, 불탔다.",
      do=[ps("ro0", STILL)],
      props=[P("sd_ember", 0.0, 0.0, 0.0, name="em"), FULL(0.0, 1.0, 0.0, 10.4, 10.0)], shots=V(0.66, 3, 56),
      sfx=[["sd_burn", 0.0, 0.6]]),
    # 20 지켜 준다던 기사는, / 그날, 없었다.
    B(VI, {"br0": [1.8, 3.0, 25], "ro0": [-1.6, 4.4, 330]}, look=VD, text="지켜 준다던 기사는,",
      do=[fc("br0", "smile"), hold("br0", "sd_hsword0", 0), ps("br0", {"rarm.swing": 20, "rarm.raise": 14, "larm.swing": 60, "larm.raise": 20}), fc("ro0", "awe"), ps("ro0", {**STILL, "head.nod": -16})],
      props=[FULL(0.2, 3.4, 0.0, 7.8, 8.6)], shots=V(0.64, 2, 53),
      sfx=[["sd_warm", 0.0, 0.35]]),
    B(VI, {"ro0": [0.0, 4.6, 0]}, look=VF, text="그날, 없었다.",
      do=[fc("ro0", "teary"), ps("ro0", {"arms.swing": (40, 40), "arms.raise": (-20, -20), "head.nod": 2})],
      shots=[solo(0, "ro0", 0.54, 4, 0, amount=0.14)],
      sfx=[["sd_burn", 0.0, 0.45], ["sd_tear", 0.4, 0.4]]),
    # 21 그게 바로, / 저 사람이다.
    B(BR, {"ro": [0.0, 5.0, 0]}, look=BE, text="그게 바로,",
      do=[fc("ro", "cold"), ps("ro", STILL)],
      shots=[solo(0, "ro", 0.62, -4, 0, amount=0.14)],
      sfx=[["sd_truth", 0.0, 0.5]]),
    B(BR, {"brp": [0.0, 1.0, 0]}, look=BE, text="저 사람이다.",
      do=[fc("brp", "calm_sad"), hold("brp", "sd_hshield", 0), ps("brp", SHP)],
      props=[FULL(0.0, 1.0, 0.0, 8.4, 10.0)], shots=V(0.66, 1, 54),
      sfx=[["sd_wind", 0.0, 0.45]]),
    # 22 그날 밤, / 나는, 몰래 다가갔다.
    B(BR, {"br": [0.0, 1.8, 0]}, look=BN, text="그날 밤,",
      do=[sitf("br", "sleep")],
      props=[P("sd_pile", 2.6, -3.4, 0.0, name="pl", scale=0.9), P("sd_fire", 3.1, 3.4, 0.0, name="fr", scale=0.8), FULL(0.6, 2.0, -0.6, 9.6, 8.4)], shots=V(0.64, 6, 53),
      sfx=[["sd_fire", 0.0, 0.45], ["sd_night", 0.0, 0.35]]),
    B(BR, {"ro": [0.0, 0.6, 0]}, look=BN, text="나는, 몰래 다가갔다.",
      do=[stroll("ro", 0.0, 4.2, pace=0.5, stride=0.55), fc("ro", "suspicious")],
      props=[FULL(0.0, 2.6, 0.0, 7.4, 7.0)], shots=V(0.64, 4, 53),
      sfx=[["sd_steps", 0.0, 0.5], ["sd_night", 0.0, 0.35]]),
    # 23 그런데 방패마다, / 이름이 적혀 있었다.
    B(BR, {"ro": [-1.9, 4.4, 305]}, look=BN, text="그런데 방패마다,",
      do=[fc("ro", "awe"), *ramp("ro", STILL, {**TOUCH, "rarm.swing": 70}, "w0", 0.2)],
      props=[P("sd_pile", 1.8, 2.4, 0.0, name="pl", scale=1.1), FULL(0.0, 3.4, 0.0, 8.0, 7.4)], shots=V(0.64, 4, 53),
      sfx=[["sd_wood", 0.6, 0.45]]),
    B(BR, {}, look=BN, text="이름이 적혀 있었다.", **close("sd_c_names", w=6.6),
      sfx=[["sd_wood", 0.0, 0.4], ["sd_wood", 0.25, 0.4], ["sd_wood", 0.5, 0.4], ["sd_wood", 0.75, 0.4]]),
    # 24 로안: 이게, 다 누구예요?
    B(BR, {"ro": [0.0, 4.8, 0]}, look=BN,
      do=[fc("ro", "suspicious"), hold("ro", "sd_hsh_mari", 0), ps("ro", SHN)],
      shots=[solo(0, "ro", 0.50, 4, 0)],
      sfx=[["sd_fire", 0.0, 0.35]]),
    # 25 기사: 내가, 못 지킨 사람들이야.
    B(BR, {"br": [0.0, 4.6, 0]}, look=BN,
      do=[fc("br", "calm_sad"), ps("br", SAD)],
      shots=[solo(0, "br", 0.54, -4, 0, amount=0.14)],
      sfx=[["sd_fire", 0.0, 0.35], ["sd_truth", 0.0, 0.3]]),
    # 26 이건 마리 할머니. / 빵을, 참 잘 구우셨지.
    B(BR, {}, look=BN, text="이건 마리 할머니.", **close("sd_c_mari"),
      sfx=[["sd_wood", 0.0, 0.45], ["sd_warm", 0.1, 0.3]]),
    B(VI, {"v1": [0.0, 4.6, 0]}, look=VD, text="빵을, 참 잘 구우셨지.",
      do=[fc("v1", "laugh"), hold("v1", "sd_hbread", 0), ps("v1", {"arms.swing": (46, 46), "arms.raise": (-8, -8)})],
      shots=[solo(0, "v1", 0.48, 4, 0)],
      sfx=[["sd_ding", 0.0, 0.3], ["sd_birds", 0.0, 0.3]]),
    # 27 이건 토토 아저씨. / 노래를, 정말 못했어.
    B(BR, {}, look=BN, text="이건 토토 아저씨.", **close("sd_c_toto"),
      sfx=[["sd_wood", 0.0, 0.45]]),
    B(VI, {"v2": [0.8, 3.8, 0], "ro0": [-2.4, 4.6, 350]}, look=VD, text="노래를, 정말 못했어.",
      do=[fc("v2", "scream"), *shake("v2", OPENW, {**OPENW, "torso.pitch": -8, "head.nod": -12}, 0.0, 6, 0.4), fc("ro0", "pain"), ps("ro0", {"arms.swing": (128, 128), "arms.raise": (30, 30)})],
      props=[FULL(-0.4, 4.0, 0.0, 7.8, 7.2)], shots=V(0.64, 3, 53),
      sfx=[["sd_comic", 0.0, 0.45], ["sd_yawn", 0.6, 0.35]]),
    # 28 나도, 아는 이름이었다.
    B(BR, {"ro": [0.0, 5.0, 0]}, look=BN,
      do=[fc("ro", "awe"), fc("ro", "worried", "w1"), ps("ro", STILL)],
      shots=[solo(0, "ro", 0.60, 4, 0, amount=0.16)],
      sfx=[["sd_heart", 0.0, 0.5]]),
    # 29 전부, / 우리 마을 사람들이었다.
    B(VI, {"v1": [2.4, 3.2, 10], "v2": [-2.4, 3.2, 350], "ro0": [0.0, 4.8, 0]}, look=VD,
      do=[*fcs("smile", "v1", "ro0"), fc("v2", "laugh"), *st("v1", "v2"), *shake("ro0", WAVEH, WAVEH2, 0.0, 8, 0.32)],
      props=[P("sd_petals", 0.0, 0.8, 0.0, name="pt"), FULL(0.0, 3.6, 0.0, 8.4, 7.8)], shots=V(0.64, 3, 53),
      sfx=[["sd_memory", 0.0, 0.4], ["sd_warm", 0.2, 0.3]]),
    # 30 로안: 그날, / 왜 없었어요?
    B(BR, {"ro": [0.0, 4.8, 0]}, look=BN,
      do=[fc("ro", "angry"), *ramp("ro", STILL, FISTS, "w0", 0.0)],
      shots=[solo(0, "ro", 0.56, -4, 0, amount=0.14)],
      sfx=[["sd_fire", 0.0, 0.3]]),
    # 31 기사: 그땐 나도, / 칼을 들고 있었어.
    B(VI, {"br0": [0.0, 4.2, 0]}, look=VD, mute=True,
      do=[fc("br0", "smug"), hold("br0", "sd_hsword0", 0), *ramp("br0", {"rarm.swing": 20, "rarm.raise": 12}, {"rarm.swing": 140, "rarm.raise": 24, "head.nod": -6}, "w1", 0.0)],
      shots=[solo(0, "br0", 0.44, 4, -2, amount=0.12)],
      sfx=[["sd_memory", 0.0, 0.35]]),
    # 32 도망치는 적을, / 끝까지 쫓아갔지.
    B(FI, {"br0": [0.0, -2.0, 0]}, look=FE, mute=True,
      do=[dict(who="br0", do="run", to=[0.0, 5.4], at=-0.3, pace=1.0, stop=False), fc("br0", "rage"), hold("br0", "sd_hsword0", 0)],
      props=[P("sd_speed", 0.0, -2.0, 0.0, name="sp"), FULL(0.0, 1.6, 0.0, 8.0, 8.0)], shots=V(0.60, 3, 54),
      sfx=[["sd_charge", 0.0, 0.4], ["sd_whoosh", 0.3, 0.4]]),
    # 33 돌아와 보니, / 마을이, 없었어.
    B(VI, {"br0": [0.0, 4.4, 180]}, look=VA, text="돌아와 보니,",
      do=[ps("br0", SAD)],
      props=[FULL(0.0, 1.0, 0.0, 10.2, 10.4)], shots=V(0.66, 3, 56),
      sfx=[["sd_wind", 0.0, 0.5]]),
    B(VI, {"br0": [0.0, 4.6, 0]}, look=VA, mute=True, text="마을이, 없었어.",
      do=[fc("br0", "cry"), *ramp("br0", STILL, KN, "w0", 0.1)],
      shots=[solo(0, "br0", 0.54, 4, 0, amount=0.14)],
      sfx=[["sd_tear", 0.3, 0.5], ["sd_wind", 0.0, 0.35]]),
    # 34 그래서 그는, 칼을 버렸다.
    B(VI, {}, look=VA, **close("sd_c_swordgrave"),
      sfx=[["sd_drop", 0.2, 0.35], ["sd_wind", 0.0, 0.4]]),
    # 35 그리고 방패에, 이름을 새겼다. / 백 개를.
    B(VI, {"br": [0.0, 4.4, 0]}, look=VA, text="그리고 방패에, 이름을 새겼다.",
      do=[fc("br", "teary"), hold("br", "sd_hsh_toto", 0), *shake("br", SHN, {**SHN, "torso.pitch": 4}, 0.0, 6, 0.4)],
      shots=[solo(0, "br", 0.46, -4, 0, amount=0.14)],
      sfx=[["sd_carve", 0.0, 0.5], ["sd_carve", 1.2, 0.4]]),
    B(VI, {"br": [0.0, 5.6, 180]}, look=VA, text="백 개를.",
      do=[*st("br")],
      props=[P("sd_wall", 0.0, 0.4, 0.0, name="wl"), FULL(0.0, 2.0, 0.0, 10.0, 11.0)], shots=V(0.66, 3, 56),
      sfx=[["sd_fan", 0.0, 0.4], ["sd_truth", 0.1, 0.4]]),
    # 36 로안: 마지막 방패는, 누구예요?
    B(BR, {"br": [2.0, 3.0, 25], "ro": [-1.8, 3.8, 330]}, look=BN,
      do=[fc("br", "calm_sad"), *st("br"), fc("ro", "worried"), ps("ro", {**CHAT, "head.tilt": 0})],
      props=[P("sd_pile", 0.0, -2.6, 0.0, name="pl"), FULL(0.2, 3.4, 0.0, 8.0, 8.8)], shots=V(0.64, 3, 53),
      sfx=[["sd_fire", 0.0, 0.35]]),
    # 37 기사: 제일 작은 아이였어. / 이름이.
    B(BR, {"br": [0.0, 4.6, 0]}, look=BN,
      do=[fc("br", "teary"), ps("br", HEARTH)],
      shots=[solo(0, "br", 0.54, 4, 0, amount=0.16)],
      sfx=[["sd_heart", 0.4, 0.4]]),
    # 38 쾅! / 그때, 하늘이 번쩍했다.
    B(BR, {}, look=BS, text="쾅.",
      props=[P("sd_boom", 0.0, 0.6, 0.0, name="bm", scale=1.2), FULL(0.0, 0.6, 0.0, 9.0, 9.6)], shots=V(0.66, 3, 55),
      sfx=[["sd_boom", 0.0, 0.7]]),
    B(BR, {"br": [2.0, 3.6, 15], "ro": [-1.8, 4.4, 345]}, look=BS, text="그때, 하늘이 번쩍했다.",
      do=[fc("br", "shock"), fc("ro", "shock"), ps("br", {**STILL, "head.nod": -14}), ps("ro", {**FLINCH, "head.nod": -10})],
      props=[P("sd_flash", 0.0, -2.0, 1.5, name="fl"), FULL(0.2, 3.8, 0.0, 7.8, 8.6)], shots=V(0.64, 2, 53),
      sfx=[["sd_boom2", 0.2, 0.5], ["sd_stinger", 0.0, 0.4]]),
    # 39 대장: 쓸모없는 놈들! / 다 같이, 날려 버려!
    B(FI, {"ge": [0.0, 4.4, 0]}, look=FS, text="쓸모없는 놈들.",
      do=[fc("ge", "rage"), *shake("ge", FISTS, {**FISTS, "arms.swing": (30, 30)}, 0.0, 6, 0.3)],
      shots=[solo(0, "ge", 0.54, -4, -3, amount=0.14)],
      sfx=[["sd_stinger", 0.0, 0.25]]),
    B(FI, {"ge": [1.8, 3.6, 0]}, look=FS, text="다 같이, 날려 버려.",
      do=[fc("ge", "rage"), ps("ge", ORDERP)],
      props=[P("sd_cannon", -2.5, 3.0, 0.0, name="cn"), FULL(0.0, 3.2, 0.0, 9.8, 9.4)], shots=V(0.62, 1, 53),
      sfx=[["sd_rise", 0.0, 0.25]]),
    # 40 대장이, 우리한테, / 대포를 쐈다.
    B(FI, {}, look=FS, text="대장이, 우리한테,",
      props=[P("sd_cannon", 0.0, 3.0, 0.0, name="cn", scale=1.5), FULL(0.0, 3.0, 0.0, 6.6, 7.6)], shots=V(0.62, 0, 53),
      sfx=[["sd_rise", 0.0, 0.4]]),
    B(FI, {}, look=FS, text="대포를 쐈다.",
      props=[P("sd_cannon", 0.0, -1.0, 0.0, name="cn", scale=1.4), P("sd_ball", 0.0, 1.4, 3.6, name="bl", delay=0.1), P("sd_smoke", 0.0, 1.6, 2.4, name="sm", delay=0.05), FULL(0.0, 0.0, 0.0, 8.0, 9.4)], shots=V(0.64, 1, 55),
      sfx=[["sd_boom", 0.0, 0.65], ["sd_ball", 0.2, 0.4]]),
    # 41 지친 병사들은, / 도망칠 힘도 없었다.
    B(BR, {"so": [2.5, 4.0, 28, 0.0], "s3": [-2.5, 4.0, 332], "s4": [0.0, 1.6, 0]}, look=BS,
      do=[sitf("so", "fear"), sitf("s3", "worried"), sitf("s4", "dizzy"), *[ps(w, {"arms.swing": (10, 10), "arms.raise": (14, 14), "torso.pitch": -6, "head.nod": -12}) for w in ("so", "s3", "s4")]],
      props=[FULL(0.0, 3.2, -0.6, 10.4, 7.8)], shots=V(0.64, 7, 53),
      sfx=[["sd_slump", 0.1, 0.5], ["sd_ball", 0.8, 0.4]]),
    # 42 그런데 기사가, / 우리 앞을, 막아섰다.
    B(BR, {"brp": [0.0, -2.0, 0]}, look=BS, text="그런데 기사가,",
      do=[dict(who="brp", do="run", to=[0.0, 5.0], at=-0.3, pace=1.0, stop=False), fc("brp", "determined")],
      props=[P("sd_speed", 0.0, -2.0, 0.0, name="sp"), FULL(0.0, 1.6, 0.0, 8.0, 9.0)], shots=V(0.60, 2, 54),
      sfx=[["sd_whoosh", 0.0, 0.55], ["sd_charge", 0.0, 0.3]]),
    B(BR, {"brp": [0.0, 5.2, 0], "so": [2.9, 0.6, 5], "ro": [-2.9, 0.6, 355]}, look=BS, text="우리 앞을, 막아섰다.",
      do=[fc("brp", "determined"), ps("brp", BLOCK), fc("so", "awe"), fc("ro", "awe"), *st("so", "ro")],
      props=[FULL(0.0, 3.6, 0.0, 9.4, 9.8)], shots=V(0.66, -1, 54),
      sfx=[["sd_hero", 0.1, 0.55]]),
    # 43 로안: 왜요? / 우린, 적이잖아요!
    B(BR, {"ro": [0.0, 4.8, 0]}, look=BS,
      do=[fc("ro", "shock"), fc("ro", "worried", "w1"), ps("ro", {**SHRUG_S, "head.tilt": 0})],
      shots=[solo(0, "ro", 0.54, 4, 0, amount=0.14)],
      sfx=[["sd_wind", 0.0, 0.35]]),
    # 44 기사: 내 뒤에 있으면, / 다, 지킬 사람이야.
    B(BR, {"brp": [0.0, 4.4, 0]}, look=BS,
      do=[fc("brp", "determined"), fc("brp", "smile", "w3"), *st("brp")],
      shots=[solo(0, "brp", 0.50, -4, -2, amount=0.16)],
      sfx=[["sd_warm", 0.0, 0.4]]),
    # 45 방패 백 개가, / 한꺼번에, 펼쳐졌다.
    B(BR, {"br": [0.0, 5.8, 0]}, look=BS,
      do=[fc("br", "determined"), *ramp("br", FISTS, OPENW, "w1", 0.0)],
      props=[P("sd_wall_open", 0.0, 1.0, 0.0, name="wl", delay="w1"), FULL(0.0, 3.0, 0.0, 9.6, 10.6)], shots=V(0.66, 1, 56),
      sfx=[["sd_rise", 0.0, 0.35], ["sd_fan", "w1", 0.7], ["sd_hero", "w3", 0.5]]),
    # 46 쾅! 쾅! / 방패가, 하나씩, 날아갔다.
    B(BR, {}, look=BS, text="쾅. 쾅.",
      props=[P("sd_wall", 0.0, 0.6, 0.0, name="wl"), P("sd_boom", 2.4, 3.0, 2.6, name="b1", scale=0.55), P("sd_boom", -2.4, 3.0, 4.6, name="b2", scale=0.55, delay=0.5), FULL(0.0, 1.0, 0.0, 9.8, 10.2)], shots=V(0.66, 2, 56),
      sfx=[["sd_boom", 0.0, 0.6], ["sd_block", 0.05, 0.5], ["sd_boom", 0.5, 0.6]]),
    B(BR, {}, look=BS, text="방패가, 하나씩, 날아갔다.",
      props=[P("sd_wall_break", 0.0, 0.6, 0.0, name="wl"), FULL(0.0, 1.0, 0.0, 10.4, 11.0)], shots=V(0.66, 2, 57),
      sfx=[["sd_fly", 0.1, 0.5], ["sd_fly", 0.6, 0.5], ["sd_boom2", 0.8, 0.45], ["sd_fly", 1.2, 0.5]]),
    # 47 쉰 개. / 스무 개. / 열 개.
    B(BR, {"br": [0.0, 4.6, 0]}, look=BS, text="쉰 개.",
      do=[fc("br", "grit"), hold("br", "sd_hshield", 0), *shake("br", SHB, {**SHB, "torso.pitch": 10}, 0.0, 6, 0.2)],
      shots=[solo(0, "br", 0.46, 4, 0)],
      sfx=[["sd_block", 0.0, 0.6]]),
    B(BR, {"br": [0.0, 3.0, 0]}, look=BS, text="스무 개.",
      do=[fc("br", "pain"), ps("br", SHB)],
      props=[P("sd_flyshield", 0.0, -1.4, 0.0, name="fs"), FULL(0.0, 3.0, 0.0, 8.6, 8.8)], shots=V(0.64, 2, 54),
      sfx=[["sd_fly", 0.0, 0.6], ["sd_boom2", 0.2, 0.5]]),
    B(BR, {"br": [0.0, 4.8, 0]}, look=BS, text="열 개.",
      do=[fc("br", "grit"), hold("br", "sd_hshield", 0), *shake("br", SHB, {**SHB, "torso.pitch": 12}, 0.0, 6, 0.16)],
      shots=[solo(0, "br", 0.56, -4, 0, amount=0.14)],
      sfx=[["sd_block", 0.0, 0.6], ["sd_heart", 0.1, 0.4]]),
    # 48 마지막 하나로, / 기사가, 나를 가렸다.
    B(BR, {"br": [0.0, 4.8, 180], "ro": [0.0, 1.4, 0, 0.4]}, look=BS, text="마지막 하나로,",
      do=[ps("br", STILL), fc("ro", "fear"), ps("ro", COVER)],
      props=[P("sd_scatter", 0.0, 0.0, 0.0, name="sc"), FULL(0.0, 2.0, 0.0, 8.6, 8.8)], shots=V(0.64, 7, 54),
      sfx=[["sd_ball", 0.2, 0.5]]),
    B(BR, {"br": [1.3, 4.2, 8], "ro": [-2.3, 2.2, 10, 0.6]}, look=BS, text="기사가, 나를 가렸다.",
      do=[fc("br", "grit"), hold("br", "sd_hshield", 0), ps("br", SHB), fc("ro", "awe"), ps("ro", FLINCH)],
      props=[P("sd_scatter", 0.0, -1.0, 0.0, name="sc"), FULL(-0.2, 3.4, 0.0, 8.0, 8.6)], shots=V(0.64, 3, 53),
      sfx=[["sd_block", 0.2, 0.65], ["sd_boom2", 0.2, 0.5]]),
    # 49 거기 적힌, 이름이 보였다.
    B(BR, {"ro": [0.0, 5.0, 0]}, look=BS,
      do=[fc("ro", "awe"), ps("ro", {**STILL, "head.nod": -4})],
      shots=[solo(0, "ro", 0.62, 4, 0, amount=0.18)],
      sfx=[["sd_heart", 0.0, 0.6]]),
    # 50 로안. / 내 이름이었다.
    B(BR, {}, look=BW, text="로안.", **close("sd_c_roan", size=0.60),
      sfx=[["sd_truth", 0.0, 0.6]]),
    B(BR, {"ro": [0.0, 5.0, 0]}, look=BW, text="내 이름이었다.",
      do=[fc("ro", "teary"), ps("ro", HEARTH)],
      shots=[solo(0, "ro", 0.60, -4, 0, amount=0.16)],
      sfx=[["sd_tear", 0.3, 0.5]]),
    # 51 로안: 아저씨. / 제가, 로안이에요.
    B(BR, {"br": [2.0, 3.2, 30], "ro": [-1.8, 4.0, 325]}, look=BW, text="아저씨.",
      do=[fc("br", "worried"), hold("br", "sd_hsh_roan", 0), ps("br", SHN), fc("ro", "teary"), *st("ro")],
      props=[FULL(0.2, 3.6, 0.0, 8.0, 8.8)], shots=V(0.64, 3, 53),
      sfx=[["sd_wind", 0.0, 0.3]]),
    B(BR, {"ro": [0.0, 4.8, 0]}, look=BW, text="제가, 로안이에요.",
      do=[fc("ro", "teary"), ps("ro", HEARTH)],
      shots=[solo(0, "ro", 0.54, 4, 0, amount=0.12)],
      sfx=[["sd_warm", 0.0, 0.35]]),
    # 52 로안: 저, 살아 있어요.
    B(BR, {"ro": [0.0, 5.0, 0]}, look=BW,
      do=[fc("ro", "tearsmile"), ps("ro", HEARTH)],
      shots=[solo(0, "ro", 0.62, -4, 0, amount=0.14)],
      sfx=[["sd_tear", 0.2, 0.45]]),
    # 53 한 번도 안 쓰러진 기사가, / 무릎을 꿇었다.
    B(BR, {"br": [0.0, 4.8, 0]}, look=BW, text="한 번도 안 쓰러진 기사가,",
      do=[fc("br", "shock"), fc("br", "teary", "w2"), ps("br", STILL)],
      shots=[solo(0, "br", 0.56, 4, 0, amount=0.16)],
      sfx=[["sd_heart", 0.0, 0.5]]),
    B(BR, {"br": [0.3, 4.2, 0], "ro": [-2.6, 1.4, 340]}, look=BW, text="무릎을 꿇었다.",
      do=[fc("br", "teary"), sink("br", 1.5, 0.15, 0.4), *ramp("br", STILL, KN, "w0", 0.1), fc("ro", "awe"), *st("ro")],
      props=[P("sd_ring", 0.3, 4.4, 0.0, name="du", delay=0.4), FULL(0.0, 3.2, 0.0, 7.8, 7.6)], shots=V(0.62, 3, 53),
      sfx=[["sd_knee", 0.45, 0.65]]),
    # 54 기사: 살아 있었구나. / 늦어서, 미안하다.
    B(BR, {"br": [0.0, 4.8, 0]}, look=BW, text="살아 있었구나.",
      do=[fc("br", "cry"), ps("br", HEARTH)],
      shots=[solo(0, "br", 0.58, -4, 0, amount=0.14)],
      sfx=[["sd_tear", 0.1, 0.5]]),
    B(BR, {"br": [1.7, 4.0, 40, 1.5], "ro": [-1.6, 4.0, 320]}, look=BW, text="늦어서, 미안하다.",
      do=[fc("br", "cry"), ps("br", {**KN, "head.nod": 4}), fc("ro", "tearsmile"), ps("ro", {"rarm.swing": 62, "rarm.raise": 6, "larm.swing": 40})],
      props=[P("sd_petals", 0.0, 0.8, 0.0, name="pt"), mk("cv", 0.2, 4.0, 0.2, 8.4, 6.6)], shots=V(0.60, 3, 52),
      sfx=[["sd_warm", 0.0, 0.5]]),
    # 55 그때, / 대포알이, 또 날아왔다.
    B(BR, {"ro": [0.0, 4.8, 0]}, look=BW, text="그때,",
      do=[fc("ro", "shock"), ps("ro", {**STILL, "head.nod": -10})],
      shots=[solo(0, "ro", 0.60, 4, 0)],
      sfx=[["sd_boom2", 0.0, 0.6]]),
    B(FI, {}, look=FW, text="대포알이, 또 날아왔다.",
      props=[P("sd_ball", 0.0, 1.0, 3.4, name="bl"), P("sd_cannon", 0.0, -3.0, 0.0, name="cn", scale=1.3), FULL(0.0, 0.0, 0.0, 7.4, 7.6)], shots=V(0.64, 1, 55),
      sfx=[["sd_ball", 0.0, 0.7]]),
    # 56 이번엔 내가, / 방패를 들었다.
    B(BR, {"ro": [0.0, 5.0, 0], "br": [2.0, 0.4, 5, 1.5]}, look=BW, text="이번엔 내가,",
      do=[fc("ro", "determined"), hold("ro", "sd_hsh_roan", 0), *ramp("ro", {**SHP, "rarm.swing": 40}, SHN, "w0", 0.0), fc("br", "awe"), *st("br")],
      props=[FULL(0.3, 3.6, 0.0, 7.6, 7.4)], shots=V(0.64, 0, 53),
      sfx=[["sd_grab", 0.0, 0.6], ["sd_hero", 0.2, 0.4]]),
    B(BR, {"ro": [0.0, 4.2, 0]}, look=BW, text="방패를 들었다.",
      do=[fc("ro", "rage"), hold("ro", "sd_hsh_roan", 0), ps("ro", {**SHB, "rarm.swing": 94, "rarm.raise": -14})],
      props=[P("sd_flash", 0.0, -1.0, 0.6, name="fl"), P("sd_ballback", 1.5, 6.6, 2.7, name="bb", delay=0.2), FULL(0.0, 4.0, 0.0, 7.2, 7.4)], shots=V(0.64, -2, 53),
      sfx=[["sd_block", 0.2, 0.7], ["sd_bounce", 0.3, 0.55]]),
    # 57 병사들도, / 하나씩, 주워 들었다.
    B(BR, {"so": [2.4, 4.0, 10], "s2": [0.0, 2.8, 0], "s3": [-2.4, 4.0, 350]}, look=BW, text="병사들도,",
      do=[*fcs("determined", "so", "s2", "s3"), *[x for w in ("so", "s2", "s3") for x in ramp(w, TIRED, STILL, "w0", 0.0)]],
      props=[FULL(0.0, 3.4, 0.0, 8.4, 7.6)], shots=V(0.64, 3, 53),
      sfx=[["sd_steps", 0.0, 0.4]]),
    B(BR, {"so": [2.4, 4.0, 8], "s2": [-2.4, 4.0, 352], "s3": [0.0, 1.8, 0]}, look=BW, text="하나씩, 주워 들었다.",
      do=[*fcs("determined", "so", "s2", "s3"), *[hold(w, "sd_hshield", 0) for w in ("so", "s2", "s3")],
          *[ps(w, {"rarm.swing": 16, "rarm.raise": 2, "torso.pitch": 24, "head.nod": 10}) for w in ("so", "s2", "s3")],
          *[x for i, w in enumerate(("so", "s2", "s3")) for x in ramp(w, {"rarm.swing": 16, "rarm.raise": 2, "torso.pitch": 24, "head.nod": 10}, SHP, "w0", 0.05 + 0.28 * i)]],
      props=[FULL(0.0, 3.0, 0.0, 10.0, 8.6)], shots=V(0.64, 3, 53),
      sfx=[["sd_grab", 0.1, 0.55], ["sd_grab", 0.45, 0.5], ["sd_grab", 0.8, 0.5]]),
    # 58 방패 백 개에, / 우리도, 백 명이었다.
    B(BR, {"ro": [0.0, 5.0, 0], "so": [2.7, 3.2, 5], "s3": [-2.7, 3.2, 355]}, look=BW, text="방패 백 개에,",
      do=[*fcs("determined", "ro", "so", "s3"), hold("ro", "sd_hsh_roan", 0), hold("so", "sd_hshield", 0), hold("s3", "sd_hshield", 0), ps("ro", SHN), *[ps(w, SHP) for w in ("so", "s3")]],
      props=[FULL(0.0, 3.8, 0.0, 8.8, 7.8)], shots=V(0.64, 0, 53),
      sfx=[["sd_block", 0.0, 0.5], ["sd_hero", 0.0, 0.5]]),
    B(FI, {"ro": [0.0, 5.0, 0]}, look=FW, text="우리도, 백 명이었다.",
      do=[fc("ro", "determined"), hold("ro", "sd_hsh_roan", 0), ps("ro", SHN)],
      props=[P("sd_troops_sh", 0.0, 0.0, 0.0, name="tr"), FULL(0.0, 2.6, 0.0, 9.8, 9.6)], shots=V(0.66, 4, 56),
      sfx=[["sd_hero", 0.0, 0.65], ["sd_cheer", 0.3, 0.35]]),
    # 59 대장은 밤새 쏘다가, / 털썩, 주저앉았다.
    B(FI, {"ge": [1.7, 3.8, 5]}, look=FS, text="대장은 밤새 쏘다가,",
      do=[fc("ge", "dizzy"), *shake("ge", {**TIRED, "torso.pitch": 12, "head.nod": -20}, {**TIRED, "torso.pitch": 18, "head.nod": -26}, 0.0, 6, 0.5)],
      props=[P("sd_cannon", -2.4, 3.0, 0.0, name="cn"), P("sd_smoke", -2.4, 4.8, 2.4, name="sm"), P("sd_sweat", 1.7, 3.8, 6.4, name="sw"), FULL(-0.1, 3.2, 0.0, 9.4, 9.2)], shots=V(0.62, 2, 53),
      sfx=[["sd_boom2", 0.0, 0.5], ["sd_boom2", 0.7, 0.45], ["sd_boom2", 1.3, 0.35]]),
    B(FI, {"ge": [0.0, 3.6, 0]}, look=FM, text="털썩, 주저앉았다.",
      do=[sitf("ge", "dizzy"), ps("ge", {"arms.swing": (20, 20), "arms.raise": (12, 12), "head.tilt": 8, "head.nod": -14})],
      props=[P("sd_puff", 0.0, 2.6, 0.0, name="pf"), P("sd_balls0", 3.0, 2.0, 0.0, name="b0"), FULL(0.0, 3.4, -1.4, 7.8, 7.2)], shots=V(0.64, 8, 53),
      sfx=[["sd_slump", 0.0, 0.65]]),
    # 60 대장: 항복! / 팔이, 너무 아파!
    B(FI, {"ge": [0.0, 4.4, 0]}, look=FM,
      do=[fc("ge", "cry"), fc("ge", "pain", "w1"), hold("ge", "sd_hflag", 0), *shake("ge", {"rarm.swing": 104, "rarm.raise": -4, "larm.swing": 20}, {"rarm.swing": 104, "rarm.raise": 16, "larm.swing": 24}, 0.0, 10, 0.24)],
      shots=[solo(0, "ge", 0.38, -8, 0, amount=0.10)],
      sfx=[["sd_comic", 0.0, 0.28], ["sd_fail", "w1", 0.28]]),
    # 61 우리는 한 번도, / 공격하지 않았다.
    B(BR, {"br": [2.4, 3.0, 8], "ro": [0.0, 4.8, 0], "so": [-2.5, 3.4, 350]}, look=BM,
      do=[fc("br", "smile"), fc("ro", "smile"), fc("so", "laugh"), hold("ro", "sd_hsh_roan", 0), ps("ro", SHN), hold("so", "sd_hshield", 0), ps("so", SHP), *st("br")],
      props=[FULL(0.0, 3.6, 0.0, 10.4, 9.2)], shots=V(0.64, 3, 53),
      sfx=[["sd_birds", 0.0, 0.35], ["sd_ding", 0.0, 0.35]]),
    # 62 그리고 아무도, / 다치지 않았다.
    B(BR, {"so": [2.0, 4.0, 10], "ge": [-1.9, 3.0, 345]}, look=BM,
      do=[fc("so", "smile"), hold("so", "sd_hcup", 0), ps("so", OFFER), fc("ge", "shy"), ps("ge", {**SAD, "torso.pitch": 0, "head.nod": -4})],
      props=[FULL(0.0, 3.4, 0.0, 8.4, 9.0)], shots=V(0.64, 3, 53),
      sfx=[["sd_water", 0.0, 0.35], ["sd_warm", 0.2, 0.35]]),
    # 63 다음 날, / 나는, 방패를 하나 더 만들었다.
    B(BR, {"ro": [0.0, 4.6, 0]}, look=BM, text="다음 날,",
      do=[fc("ro", "smile"), ps("ro", {"arms.swing": (-24, -24), "arms.raise": (-4, -4), "head.tilt": 6})],
      shots=[solo(0, "ro", 0.48, 4, 0)],
      sfx=[["sd_birds", 0.0, 0.4]]),
    B(BR, {}, look=BM, text="나는, 방패를 하나 더 만들었다.", **close("sd_c_carve0"),
      sfx=[["sd_carve", 0.0, 0.55], ["sd_carve", 1.1, 0.5]]),
    # 64 기사: 백한 번째? / 누구, 이름이니?
    B(BR, {"br": [0.0, 4.6, 0]}, look=BM,
      do=[fc("br", "awe"), ps("br", {**THINK, "head.tilt": 6})],
      shots=[solo(0, "br", 0.52, -4, 0, amount=0.12)],
      sfx=[["sd_pop", 0.0, 0.35]]),
    # 65 브람. / 아저씨, 이름이었다.
    B(BR, {}, look=BM, text="브람.", **close("sd_c_bram", size=0.60),
      sfx=[["sd_truth", 0.0, 0.5], ["sd_ding", 0.4, 0.35]]),
    B(BR, {"br": [0.0, 4.8, 0]}, look=BM, text="아저씨, 이름이었다.",
      do=[fc("br", "tearsmile"), ps("br", HEARTH)],
      shots=[solo(0, "br", 0.56, 4, 0, amount=0.14)],
      sfx=[["sd_tear", 0.2, 0.45], ["sd_warm", 0.0, 0.35]]),
    # 66 로안: 이번엔 제가, / 지킬 사람이에요.
    B(BR, {"ro": [0.0, 4.6, 0]}, look=BM,
      do=[fc("ro", "smile"), hold("ro", "sd_hsh_bram", 0), ps("ro", SHN)],
      shots=[solo(0, "ro", 0.50, -4, 0, amount=0.14)],
      sfx=[["sd_warm", 0.0, 0.45]]),
    # 67 기사: 그럼, 백 개는, / 네가 들어 줄래?
    B(BR, {"br": [2.0, 3.2, 20], "ro": [-2.0, 4.2, 340]}, look=BM,
      do=[fc("br", "wink"), ps("br", {"rarm.swing": 66, "rarm.raise": 34, "larm.swing": 6}), fc("ro", "smile"), fc("ro", "shock", "w3"), *st("ro")],
      props=[P("sd_pile", 0.0, -1.6, 0.0, name="pl", scale=1.2), FULL(0.2, 3.4, 0.0, 8.4, 9.0)], shots=V(0.64, 3, 53),
      sfx=[["sd_comic", "w3", 0.45]]),
    # 68 기사: 사실, / 허리가, 너무 아파.
    B(BR, {"br": [2.1, 3.6, 10], "ro": [-1.6, 4.0, 350]}, look=BM,
      do=[fc("br", "whisper"), fc("br", "pain", "w1"), *shake("br", {"torso.pitch": 14, "head.nod": -4, "arms.swing": (-24, -24), "arms.raise": (-4, -4)}, {"torso.pitch": 22, "head.nod": -10, "arms.swing": (-32, -32), "arms.raise": (-4, -4)}, 0.0, 9, 0.5), fc("ro", "laugh"), *shake("ro", {**LAUGH, "arms.swing": (24, 24)}, {**LAUGH, "arms.swing": (38, 38), "head.nod": -12}, 0.15, 12, 0.36)],
      props=[P("sd_pile", 0.0, -1.6, 0.0, name="pl", scale=1.2), FULL(0.5, 3.4, 0.0, 10.2, 9.2)], shots=V(0.64, 3, 53),
      sfx=[["sd_comic", 0.0, 0.5], ["sd_hero", 0.8, 0.35]]),
]
