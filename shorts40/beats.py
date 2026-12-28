# -*- coding: utf-8 -*-
# 40편 (도둑 100명이 갇힌 금고) 장면 연출. build_clip.py 가 exec 로 읽음. 금고 vt_vault, 골목 vt_alley, 지붕 vt_roof


def solo(at, who, size=0.47, az=4, el=0, fov=52, amount=0.08, **kw):
    return sh(at, who, size * 1.12, "chest", az, el=el, fov=fov, move="push", amount=amount, **{**W, **kw})      # 휴대폰에서 얼굴이 잘 보이게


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


CZ = {"vt_c_note": -1.5, "vt_c_invite": -1.5, "vt_c_clock": -1.2}          # 클로즈업 소품별 카메라 높이 보정 (자막이 글자를 안 가리게)


def close(prop, name="cl", w=6.9, h=6.0, z=0.0, size=0.56, el=2, delay=None, **kw):
    """클로즈업 소품 하나와 카메라."""
    z = CZ.get(prop, z)
    return dict(props=[P(prop, 0.0, 5.0, 0.0, name=name, **({} if delay is None else {"delay": delay})), mk("cv", 0.0, 5.0, z, w, h)], shots=[vshot(0, size=size, el=el, **kw)])


# ---- 40편 자세와 자리
BEHIND = {"arms.swing": (-30, -30), "arms.raise": (-6, -6), "head.nod": -8, "torso.pitch": -4}      # 뒷짐
SOB = {"arms.swing": (118, 118), "arms.raise": (-34, -34), "head.nod": 14, "torso.pitch": 10}
GRAB = {"arms.swing": (86, 86), "arms.raise": (-10, -10), "torso.pitch": 14, "head.nod": 4}          # 앞사람 잡아당기기
GRAB2 = {"arms.swing": (62, 62), "arms.raise": (-6, -6), "torso.pitch": -6, "head.nod": 4}
TURNW = {"arms.swing": (92, 92), "arms.raise": (26, 26), "torso.pitch": 6}                           # 큰 바퀴 잡기
TURNW2 = {"arms.swing": (104, 78), "arms.raise": (20, 20), "torso.pitch": 6, "torso.twist": 10}
PUSH1 = {"rarm.swing": 88, "rarm.raise": 2, "larm.swing": 6, "head.nod": -2}                          # 한 손가락으로 밀기
LISTEN2 = {"rarm.swing": 100, "rarm.raise": 62, "larm.swing": 12, "head.tilt": 10}                     # 귀 옆에 손 (눈을 안 가리게)
LISTEN = {"rarm.swing": 136, "rarm.raise": 30, "larm.swing": 12, "head.tilt": 10}                     # 귀에 손
NOTEH = {"arms.swing": (60, 60), "arms.raise": (-22, -22), "head.nod": 14}                            # 공책에 적기
TIRED = {"arms.swing": (18, 18), "arms.raise": (6, 6), "torso.pitch": 12, "head.nod": 16}
HOLDB2 = {"arms.swing": (84, 84), "arms.raise": (0, 0), "head.nod": 2}                            # 봉투를 두 손으로
BUNH = {"rarm.swing": 78, "rarm.raise": -20, "larm.swing": 10, "head.nod": 2}                         # 찐빵 한 손
KNIT1 = {"arms.swing": (85, 85), "arms.raise": (0, 0), "head.nod": 8, "lleg.swing": 90, "rleg.swing": 90}
KNIT2 = {"arms.swing": (81, 89), "arms.raise": (0, 0), "head.nod": 8, "lleg.swing": 90, "rleg.swing": 90}
YELL1 = {"arms.swing": (78, 52), "arms.raise": (14, 14), "torso.pitch": 4}                            # 얼굴을 안 가리게 주먹 흔들기
YELL2 = {"arms.swing": (52, 78), "arms.raise": (14, 14), "torso.pitch": 6}
VA, AL, RF = "vt_vault", "vt_alley", "vt_roof"
NI, DK, DN, BL, WM = "vt_vault_night", "vt_vault_dark", "vt_vault_dawn", "vt_vault_blue", "vt_vault_warm"
AE, AG_, RN = "vt_alley_eve", "vt_alley_gold", "vt_roof_night"


def DOOR(kind="vt_door", **kw):
    return P(kind, 0.0, -8.0, 0.0, name="door", **kw)


def V(place, look, props=(), door="vt_door", **kw):
    """금고 안 장면: 문 소품을 늘 함께."""
    return B(VA, place, look=look, props=[DOOR(door), *props], **kw)


def C(prop, look=NI, door="vt_door", set_=VA, **kw):
    """금고 안 클로즈업."""
    sfx = kw.pop("sfx", ())
    text = kw.pop("text", None)
    c = close(prop, **kw)
    d = dict(text=text) if text else {}
    return B(set_, {}, look=look, props=[*([DOOR(door)] if set_ == VA else [P("vt_hdoor", 0.0, -6.0, 0.3, name="hd")] if prop == "vt_c_invite" else []), *c["props"]], shots=c["shots"], sfx=sfx, **d)


def crowd(kind="vt_crowd", y=0.0, **kw):
    return P(kind, 0.0, y, 0.0, name="cw", **kw)


def st(*w):
    return still(*w)


def ps(who, p):
    return pose(who, p, 0, keep=True)


BEATS = [
    # 1 도둑 백 명이, / 금고에 갇혔다.
    V({"bg": [0.0, 5.2, 0]}, DK, [crowd("vt_crowd_wide", 3.5, scale=0.8), FULL(0.0, 2.0, 0.0, 9.4, 9.2)],
      do=[fc("bg", "shock"), *ramp("bg", STILL, NOPE, "w0", 0.0)],
      shots=[vshot(0, size=0.62, el=9, fov=56)],
      sfx=[["vt_slam", 0.0, 0.65], ["vt_steps", 0.5, 0.3]]),
    # 2 나는 번개손. / 세계 최고의, 도둑이다.
    V({"bg": [0.0, 4.6, 0]}, NI, [P("vt_flash", 0.0, -1.0, 0.0, name="fl")], text="나는 번개손.",
      do=[fc("bg", "proud"), *ramp("bg", STILL, ARMS_X, "w0", 0.0)],
      shots=[solo(0, "bg", 0.46, 5, -4, amount=0.14)],
      sfx=[["vt_stinger", 0.0, 0.4]]),
    V({"bg": [0.0, 4.8, 0]}, NI, text="세계 최고의, 도둑이다.",
      do=[fc("bg", "wink"), hold("bg", "vt_hpick", 0), ps("bg", {"rarm.swing": 92, "rarm.raise": 30, "larm.swing": -12, "larm.raise": 24, "head.tilt": 5})],
      shots=[solo(0, "bg", 0.56, -4, 0)],
      sfx=[["vt_ding", 0.2, 0.45]]),
    # 3 세상에 없는 보물이 있다는, / 초대장을 받고 왔다.
    C("vt_c_invite", AE, set_=AL, text="세상에 없는 보물이 있다는,", sfx=[["vt_paper", 0.0, 0.5], ["vt_night", 0.0, 0.25]]),
    B(AL, {"bg": [0.0, 4.6, 0]}, look=AE, text="초대장을 받고 왔다.",
      do=[fc("bg", "smug"), hold("bg", "vt_hinvite", 0), ps("bg", {**OFFER, "rarm.raise": 14, "head.nod": -2})],
      props=[P("vt_hdoor", 0.0, -6.0, 0.3, name="hd")],
      shots=[solo(0, "bg", 0.50, 4, 0)],
      sfx=[["vt_night", 0.0, 0.3], ["vt_ding", 0.2, 0.35]]),
    # 4 그런데 금고는, 텅 비어 있었다. / 그리고, 쾅!
    V({"bg": [1.6, 3.2, 30]}, NI, [P("vt_pedestal", -1.4, 1.0, 0.0, name="pd"), FULL(0.4, 2.4, 0.0, 8.0, 8.2)], door="vt_door_opened", text="그런데 금고는, 텅 비어 있었다.",
      do=[fc("bg", "suspicious"), fc("bg", "shock", "w2"), ps("bg", SHRUG_S)],
      shots=[vshot(0, size=0.62, el=4, fov=53)],
      sfx=[["vt_wind", 0.0, 0.3], ["vt_fail", "w2", 0.4]]),
    V({}, DK, [FULL(0.0, -7.0, 0.0, 9.0, 11.0)], door="vt_door_shut", text="그리고, 쾅.",
      shots=[vshot(0, size=0.70, el=3, fov=52)],
      sfx=[["vt_slam", 0.35, 0.7]]),
    # 5 금고 목소리: 이 문으로는, / 딱 한 명만, 나갈 수 있다.
    V({}, DK, [crowd(), FULL(0.0, -4.0, 0.6, 9.6, 11.0)], text="이 문으로는,",
      shots=[vshot(0, size=0.70, el=6, fov=54)],
      sfx=[["vt_silence", 0.0, 0.5]]),
    V({"dc": [3.6, 1.4, 10], "cs": [-3.6, 1.6, 350], "t1": [2.1, 4.6, 0], "t2": [-2.1, 4.6, 0]}, DK, [crowd(), FULL(0.0, 3.0, -0.2, 13.2, 9.4)], text="딱 한 명만, 나갈 수 있다.",
      do=[*fcs("shock", "dc", "t1", "t2"), fc("cs", "suspicious"), *[ps(w, {**STILL, "head.nod": -12}) for w in ("dc", "cs", "t1", "t2")]],
      shots=[vshot(0, size=0.64, el=4, fov=54)],
      sfx=[["vt_silence", 0.0, 0.4], ["vt_ex", "w1", 0.4]]),
    # 6 백 명이, 서로를, 쳐다봤다.
    V({"bg": [0.0, 4.8, 0], "dc": [3.0, 2.2, 35], "cs": [-2.9, 2.2, 325]}, DK, [crowd(), FULL(0.0, 3.2, 0.0, 9.0, 8.8)],
      do=[*fcs("suspicious", "bg", "dc", "cs"), *st("bg", "dc", "cs"), look("bg", 28, 0, 0.2), look("bg", -28, 0, 0.95)],
      shots=[vshot(0, size=0.64, el=3, fov=54)],
      sfx=[["vt_tick", 0.0, 0.4]]),
    # 7 번개손: 비켜! / 자물쇠는, 내가 최고야!
    V({"bg": [0.0, 4.8, 0]}, NI, text="비켜.",
      do=[fc("bg", "determined"), *ramp("bg", STILL, OPENW, "w0", 0.0)],
      shots=[solo(0, "bg", 0.52, 4, 0, amount=0.14)],
      sfx=[["vt_whoosh", 0.0, 0.5]]),
    V({"bg": [0.0, 1.0, 0]}, NI, [P("vt_speed", 0.0, 0.0, 1.5, name="sp"), FULL(0.0, 4.0, 0.0, 7.6, 7.4)], text="자물쇠는, 내가 최고야.",
      do=[fc("bg", "excited"), run("bg", 0.0, 6.6, -0.3, pace=0.8, stop=False)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["vt_steps", 0.0, 0.5]]),
    # 8 내가 제일 먼저, 자물쇠를 돌렸다. / 딸깍.
    V({"bg": [0.0, -5.4, 180]}, NI, [FULL(0.0, -5.6, 0.0, 8.0, 8.8)], door="vt_door_spin", text="내가 제일 먼저, 자물쇠를 돌렸다.",
      do=[fc("bg", "smug"), *shake("bg", TURNW, TURNW2, 0.0, 6, 0.36)],
      shots=[vshot(0, size=0.64, el=5, fov=52)],
      sfx=[["vt_wheel", 0.2, 0.55]]),
    C("vt_c_lock", text="딸깍.", sfx=[["vt_click", 0.45, 0.75]]),
    # 9 문을 밀려는데, / 누가, 내 다리를 당겼다.
    V({"bg": [0.0, 4.4, 0]}, NI, text="문을 밀려는데,",
      do=[fc("bg", "smile"), ps("bg", PRESSD)],
      shots=[solo(0, "bg", 0.52, 4, 0)],
      sfx=[["vt_push", 0.0, 0.4]]),
    V({"bg": [0.4, 4.6, 20], "dc": [-1.4, 1.2, 0]}, NI, [P("vt_dust", 0.4, 3.0, 0.0, name="du"), FULL(-0.3, 3.4, -1.0, 8.0, 8.4)], text="누가, 내 다리를 당겼다.",
      do=[sitf("bg", "scream"), ps("bg", {"arms.swing": (60, 60), "arms.raise": (40, 40), "torso.pitch": -8}), fc("dc", "grit"), ps("dc", GRAB2)],
      shots=[vshot(0, size=0.62, el=9, fov=53)],
      sfx=[["vt_yank", 0.0, 0.6], ["vt_fall", 0.35, 0.6]]),
    # 10 덩치: 어딜! / 나가는 건, 나다!
    V({"dc": [0.0, 4.0, 0]}, NI, [crowd()],
      do=[fc("dc", "rage"), *ramp("dc", STILL, FIST, "w1", -0.1)],
      shots=[solo(0, "dc", 0.52, -4, -3, amount=0.14)],
      sfx=[["vt_stinger", 0.0, 0.35]]),
    # 11 덩치가 돌리면, / 쌍둥이가 끌어내고. / 딸깍.
    V({"dc": [0.0, -5.0, 180]}, NI, [FULL(0.0, -5.4, 0.0, 8.4, 8.8)], door="vt_door_spin", text="덩치가 돌리면,",
      do=[fc("dc", "grit"), *shake("dc", TURNW, TURNW2, 0.0, 4, 0.36)],
      shots=[vshot(0, size=0.64, el=5, fov=52)],
      sfx=[["vt_wheel", 0.0, 0.5]]),
    V({"dc": [0.0, 1.8, 0], "t1": [2.6, 4.4, 40], "t2": [-2.6, 4.4, 320]}, NI, [FULL(0.0, 3.2, 0.0, 8.6, 8.4)], text="쌍둥이가 끌어내고.",
      do=[fc("dc", "scream"), ps("dc", SPREAD), *fcs("grit", "t1", "t2"), *shake("t1", GRAB, GRAB2, 0.0, 5, 0.3), *shake("t2", GRAB, GRAB2, 0.0, 5, 0.3)],
      shots=[vshot(0, size=0.64, el=4, fov=53)],
      sfx=[["vt_yank", 0.0, 0.5], ["vt_comic", 0.3, 0.35]]),
    C("vt_c_lock2", text="딸깍.", sfx=[["vt_click", 0.2, 0.75]]),
    # 12 쌍둥이가 돌리면, / 콧수염이 끌어냈다. / 딸깍.
    V({"t1": [2.0, -5.0, 180], "t2": [-2.0, -5.0, 180]}, NI, [FULL(0.0, -5.4, 0.0, 8.0, 8.4)], door="vt_door_spin", text="쌍둥이가 돌리면,",
      do=[*fcs("excited", "t1", "t2"), *shake("t1", TURNW, TURNW2, 0.0, 4, 0.36), *shake("t2", TURNW2, TURNW, 0.0, 4, 0.36)],
      shots=[vshot(0, size=0.64, el=5, fov=52)],
      sfx=[["vt_wheel", 0.0, 0.5]]),
    V({"cs": [0.0, 1.6, 0], "t1": [2.75, 4.2, 20], "t2": [-2.75, 4.2, 340]}, NI, [FULL(0.0, 3.2, 0.0, 13.0, 8.8)], text="콧수염이 끌어냈다.",
      do=[fc("cs", "smug"), ps("cs", {**OPENW, "head.nod": -2}), *fcs("shock", "t1", "t2"), *shake("t1", FLINCH, SPREAD, 0.0, 4, 0.34), *shake("t2", FLINCH, SPREAD, 0.0, 4, 0.34)],
      shots=[vshot(0, size=0.64, el=4, fov=53)],
      sfx=[["vt_yank", 0.0, 0.5]]),
    C("vt_c_lock2", text="딸깍.", sfx=[["vt_click", 0.2, 0.75]]),
    # 13 밤새도록, / 돌리고, 끌어내고, 또 돌렸다.
    C("vt_c_clock", text="밤새도록,", sfx=[["vt_tick", 0.0, 0.5]]),
    V({"e1": [3.0, 1.4, 30], "e2": [-3.0, 1.4, 330]}, NI, [P("vt_pile", 0.0, -3.4, 0.0, name="pl"), FULL(0.0, 0.0, 0.0, 9.4, 9.4)], text="돌리고, 끌어내고, 또 돌렸다.",
      do=[*fcs("angry", "e1", "e2"), *shake("e1", YELL1, YELL2, 0.0, 6, 0.32), *shake("e2", YELL2, YELL1, 0.0, 6, 0.32)],
      shots=[vshot(0, size=0.64, el=5, fov=54)],
      sfx=[["vt_brawl", 0.0, 0.55], ["vt_click", 0.5, 0.45], ["vt_click", 1.1, 0.45], ["vt_click", 1.6, 0.45]]),
    # 14 그런데 딱 한 명, / 문을 안 보는 녀석이 있었다.
    V({"bg": [0.0, 4.8, 0]}, NI, [P("vt_q", 0.0, 4.6, 6.5, name="q", delay=0.4)], text="그런데 딱 한 명,",
      do=[fc("bg", "suspicious"), ps("bg", THINK), look("bg", 24, 0, 0.2)],
      shots=[solo(0, "bg", 0.50, 4, 0)],
      sfx=[["vt_ask", 0.4, 0.45]]),
    V({"kg": [0.0, 4.2, 0], "e3": [3.4, -1.6, 180], "e4": [-3.4, -1.6, 180]}, NI, [P("vt_pile", 0.0, -5.0, 0.0, name="pl"), P("vt_sack", 2.4, 2.6, 0.0, name="sk"), FULL(0.4, 2.8, 0.0, 7.8, 7.6)], text="문을 안 보는 녀석이 있었다.",
      do=[fc("kg", "neutral"), hold("kg", "vt_hnote", 0), ps("kg", NOTEH), *fcs("angry", "e3", "e4"), *shake("e3", CHEER_HAT, FIST, 0.0, 6, 0.4), *shake("e4", FIST, CHEER_HAT, 0.0, 6, 0.4)],
      shots=[vshot(0, size=0.62, el=7, fov=53)],
      sfx=[["vt_brawl", 0.0, 0.25], ["vt_pencil", 0.4, 0.45], ["vt_pencil", 1.1, 0.45]]),
    # 15 백 번째 도둑. / 막내, 콩이.
    V({"kg": [0.0, 5.0, 0]}, NI, [P("vt_glow", 0.0, 2.6, 0.0, name="gl")],
      do=[fc("kg", "neutral"), fc("kg", "smile", "w2"), hold("kg", "vt_hnote", 0), ps("kg", NOTEH)],
      shots=[solo(0, "kg", 0.52, 4, 0, amount=0.14)],
      sfx=[["vt_ding", 0.0, 0.45]]),
    # 16 번개손: 꼬마야. / 넌, 안 나가고 싶어?
    V({"bg": [1.7, 3.2, 35], "kg": [-1.7, 4.0, 330]}, NI, [FULL(0.3, 3.6, 0.0, 7.8, 8.3)],
      do=[fc("bg", "suspicious"), ps("bg", {**CHAT, "head.nod": 12, "torso.pitch": 8}), fc("kg", "neutral"), hold("kg", "vt_hnote", 0), ps("kg", NOTEH)],
      shots=[vshot(0, size=0.62, el=3, fov=52)],
      sfx=[["vt_pop", 0.0, 0.35]]),
    # 17 콩이: 쉿. / 지금, 세고 있어요.
    V({"kg": [0.0, 5.0, 0]}, NI,
      do=[fc("kg", "whisper"), *ramp("kg", HUSH, LISTEN2, "w1", 0.0)],
      shots=[solo(0, "kg", 0.56, -4, 0)],
      sfx=[["vt_pop", 0.0, 0.3], ["vt_click", "w2", 0.35]]),
    # 18 새벽이 되자, / 모두, 지쳐서 쓰러졌다.
    V({}, DN, [FULL(0.0, -7.0, 0.0, 9.0, 11.0)], text="새벽이 되자,",
      shots=[vshot(0, size=0.76, el=1, fov=54)],
      sfx=[["vt_morn", 0.0, 0.45]]),
    V({"bg": [2.3, 4.2, 10], "dc": [-2.5, 2.6, 345]}, DN, [crowd("vt_crowd_sleep"), FULL(-0.2, 2.8, -0.4, 10.4, 8.4)], text="모두, 지쳐서 쓰러졌다.",
      do=[sitf("bg", "dizzy"), ps("bg", TIRED), sitf("dc", "sleep"), ps("dc", TIRED)],
      shots=[vshot(0, size=0.64, el=10, fov=54)],
      sfx=[["vt_fall", 0.1, 0.5], ["vt_thud", 0.6, 0.4]]),
    # 19 그때 콩이가, / 일어나서, 문 앞으로 갔다.
    V({"kg": [0.0, 5.0, 0]}, DN, text="그때 콩이가,",
      do=[fc("kg", "determined"), *st("kg")],
      shots=[solo(0, "kg", 0.54, 4, 0, amount=0.14)],
      sfx=[["vt_rise", 0.0, 0.35]]),
    V({"kg": [0.0, 1.0, 180]}, DN, [FULL(0.0, -3.0, 0.0, 8.6, 9.6)], text="일어나서, 문 앞으로 갔다.",
      do=[fc("kg", "determined"), stroll("kg", 0.0, -5.6, pace=0.75)],
      shots=[vshot(0, size=0.62, el=6, fov=54)],
      sfx=[["vt_wind", 0.0, 0.2]]),
    # 20 콩이: 딸깍 소리가, / 아흔여덟 번 났어요.
    C("vt_c_count", DN, text="딸깍 소리가,", sfx=[["vt_flip", 0.0, 0.5]]),
    C("vt_c_note", DN, text="아흔여덟 번 났어요.", sfx=[["vt_paper", 0.0, 0.4], ["vt_ding", 0.4, 0.45]]),
    # 21 덩치: 그래서, 뭐!
    V({"dc": [0.0, 4.0, 0]}, DN, [crowd()],
      do=[fc("dc", "angry"), ps("dc", SHRUG)],
      shots=[solo(0, "dc", 0.56, -4, -2, amount=0.12)],
      sfx=[["vt_comic", 0.0, 0.4]]),
    # 22 콩이: 한 번 돌리면 잠기고, / 또 돌리면, 열려요.
    C("vt_c_bolt", DN, sfx=[["vt_click", 0.4, 0.65], ["vt_click", 1.4, 0.65]]),
    # 23 콩이: 아흔여덟은 짝수니까, / 지금은, 열려 있어요.
    C("vt_c_pair", DN, text="아흔여덟은 짝수니까,", sfx=[["vt_pop", 0.1, 0.35], ["vt_pop", 0.4, 0.35], ["vt_ding", 0.8, 0.4]]),
    V({"kg": [0.0, 5.0, 0]}, DN, text="지금은, 열려 있어요.",
      do=[fc("kg", "smile"), *ramp("kg", STILL, {"rarm.swing": 60, "rarm.raise": 60, "larm.swing": 6, "head.nod": -4}, "w0", 0.0)],
      shots=[solo(0, "kg", 0.54, 4, 0, amount=0.14)],
      sfx=[["vt_truth", 0.0, 0.5]]),
    # 24 콩이가, 손가락 하나로, / 문을 밀었다.
    V({"kg": [0.0, -5.4, 180], "bg": [3.9, -3.0, 200], "dc": [-4.3, -3.2, 160]}, DN, [FULL(-0.1, -4.0, 0.0, 12.0, 9.4)], text="콩이가, 손가락 하나로,",
      do=[fc("kg", "smile"), *ramp("kg", STILL, PUSH1, "w0", 0.2), *st("bg", "dc")],
      shots=[vshot(0, size=0.64, el=5, fov=53)],
      sfx=[["vt_silence", 0.0, 0.35]]),
    C("vt_c_finger", DN, text="문을 밀었다.", sfx=[["vt_push", 0.1, 0.45], ["vt_light", 0.2, 0.45]]),
    # 25 끼이익. / 문이, 열렸다.
    V({"kg": [0.0, -3.4, 180]}, DN, [P("vt_light", 0.0, -8.0, 0.0, name="lt"), FULL(0.0, -5.0, -1.4, 9.0, 11.6)], door="vt_door_open",
      do=[fc("kg", "awe"), *st("kg")],
      shots=[vshot(0, size=0.68, el=5, fov=54)],
      sfx=[["vt_creak", 0.0, 0.7], ["vt_light", 0.5, 0.45]]),
    # 26 번개손: 잠깐. / 그럼, 맨 처음에는?
    V({"bg": [0.0, 4.8, 0]}, DN, [crowd(), P("vt_q", 0.0, 4.6, 6.5, name="q", delay=0.8)], door="vt_door_opened",
      do=[fc("bg", "shock"), fc("bg", "suspicious", "w1"), *ramp("bg", {**STOP, "rarm.raise": 44}, THINK, "w1", 0.0)],
      shots=[solo(0, "bg", 0.50, -4, 0)],
      sfx=[["vt_ask", 0.8, 0.45]]),
    # 27 콩이: 처음부터, / 안 잠겨 있었어요.
    V({"kg": [0.0, 4.8, 0]}, DN, [P("vt_glow", 0.0, 2.4, 0.0, name="gl")], door="vt_door_opened",
      do=[fc("kg", "neutral"), fc("kg", "smile", "w1"), ps("kg", STILL)],
      shots=[solo(0, "kg", 0.54, 4, 0, amount=0.16)],
      sfx=[["vt_truth", 0.0, 0.6]]),
    # 28 콩이: 잠근 건, / 아저씨예요.
    V({"kg": [-1.6, 4.4, 320], "bg": [2.0, 3.4, 30]}, DN, [P("vt_ex", 2.0, 3.2, 6.6, name="ex", delay=0.8), FULL(0.3, 3.6, 0.0, 7.8, 9.0)], door="vt_door_opened",
      do=[fc("kg", "smile"), *ramp("kg", STILL, {**POINT, "rarm.raise": 6}, "w1", 0.0), fc("bg", "shock", "w2"), fc("bg", "neutral", -1.0), *st("bg")],
      shots=[vshot(0, size=0.62, el=2, fov=52)],
      sfx=[["vt_ex", 0.8, 0.5]]),
    # 29 아흔아홉 명이, 나를, / 노려봤다.
    V({"bg": [0.0, 5.0, 0], "dc": [3.0, 2.0, 35], "cs": [-2.9, 2.0, 325]}, DN, [P("vt_crowd_look", 1.3, 0.0, 0.0, name="cw"), FULL(0.0, 3.2, 0.0, 9.0, 8.8)], door="vt_door_opened",
      do=[fc("bg", "flustered"), ps("bg", NOPE), *fcs("angry", "dc", "cs"), ps("dc", CROSS), ps("cs", CROSS)],
      shots=[vshot(0, size=0.64, el=4, fov=54)],
      sfx=[["vt_silence", 0.0, 0.5], ["vt_comic", 0.9, 0.4]]),
    # 30 덩치: 됐고! / 한 명은, 나야!
    V({"dc": [0.0, 4.0, 0]}, DN, [crowd()], door="vt_door_opened",
      do=[fc("dc", "determined"), *ramp("dc", STILL, THUMB, "w1", 0.0)],
      shots=[solo(0, "dc", 0.52, 4, -3, amount=0.14)],
      sfx=[["vt_stinger", 0.0, 0.35]]),
    # 31 또 싸움이 나려는데, / 콩이가, 고개를 갸웃했다.
    V({"dc": [3.6, 1.4, 30], "cs": [-3.6, 1.6, 330], "t1": [2.1, 4.6, 0], "t2": [-2.1, 4.6, 0]}, DN, [crowd(), FULL(0.0, 3.0, 0.0, 12.2, 9.4)], door="vt_door_opened", text="또 싸움이 나려는데,",
      do=[*fcs("grit", "dc", "cs", "t1", "t2"), ps("dc", GUARD), ps("cs", FIST), ps("t1", FIST), ps("t2", FIST)],
      shots=[vshot(0, size=0.64, el=4, fov=54)],
      sfx=[["vt_steps", 0.0, 0.45]]),
    V({"kg": [0.0, 5.0, 0]}, DN, [P("vt_q", 0.0, 4.6, 4.2, name="q", delay=0.4)], door="vt_door_opened", text="콩이가, 고개를 갸웃했다.",
      do=[fc("kg", "suspicious"), *ramp("kg", STILL, {**STILL, "head.tilt": 18}, "w1", 0.0)],
      shots=[solo(0, "kg", 0.50, -4, 0)],
      sfx=[["vt_ask", 0.4, 0.45]]),
    # 32 콩이: 한 명이 나가서, / 밖에서, 열어 주면 되잖아요.
    V({"kg": [0.0, 4.8, 0]}, DN, door="vt_door_opened",
      do=[fc("kg", "neutral"), fc("kg", "smile", "w3"), *ramp("kg", STILL, SHRUG_S, "w3", 0.0)],
      shots=[solo(0, "kg", 0.52, 4, 0, amount=0.16)],
      sfx=[["vt_truth", 0.0, 0.45]]),
    # 33 조용해졌다. / 다들, 알고는 있었다.
    V({"dc": [3.6, 1.4, 10], "cs": [-3.6, 1.6, 350], "t1": [2.1, 4.6, 0], "t2": [-2.1, 4.6, 0]}, DN, [crowd(), FULL(0.0, 3.0, 0.0, 12.2, 9.4)], door="vt_door_opened",
      do=[*fcs("flustered", "dc", "t1", "t2"), fc("cs", "neutral"), *st("dc", "cs", "t1", "t2"), look("dc", 30, 10, 0.4), look("cs", -30, 10, 0.4), look("t1", 26, 6, 0.7), look("t2", -26, 6, 0.7)],
      shots=[vshot(0, size=0.64, el=4, fov=54)],
      sfx=[["vt_silence", 0.0, 0.5], ["vt_tick", 0.4, 0.3]]),
    # 34 하지만 도둑은, / 도둑을, 안 믿는다.
    V({"bg": [0.0, 4.8, 0]}, DN, door="vt_door_opened",
      do=[fc("bg", "cold"), ps("bg", CROSS)],
      shots=[solo(0, "bg", 0.52, -4, 0, amount=0.14)],
      sfx=[["vt_silence", 0.0, 0.4]]),
    # 35 쌍둥이: 나가면, / 누가 돌아오겠어?
    V({"t1": [2.1, 4.2, 12], "t2": [-2.1, 4.2, 348]}, DN, [FULL(0.0, 4.2, 0.0, 9.0, 7.2)], door="vt_door_opened",
      do=[*fcs("sulky", "t1", "t2"), ps("t1", {"rarm.swing": 40, "rarm.raise": 46, "larm.swing": 4, "larm.raise": 0, "head.tilt": 8}), ps("t2", {"larm.swing": 40, "larm.raise": 46, "rarm.swing": 4, "rarm.raise": 0, "head.tilt": -8})],
      shots=[vshot(0, size=0.62, el=2, fov=52)],
      sfx=[["vt_fail", 0.2, 0.35]]),
    # 36 그러자 콩이가, / 커다란 자루를, 내려놓았다.
    V({"kg": [-1.2, 4.4, 10]}, DN, [P("vt_sack", 1.5, 4.0, 0.0, name="sk"), FULL(0.1, 4.2, 0.0, 6.4, 6.0)], door="vt_door_opened", text="그러자 콩이가,",
      do=[fc("kg", "smile"), ps("kg", {"rarm.swing": 30, "rarm.raise": 58, "larm.swing": 8})],
      shots=[vshot(0, size=0.60, el=4, fov=52)],
      sfx=[["vt_pop", 0.0, 0.35]]),
    V({"kg": [-1.9, 3.8, 340]}, DN, [P("vt_sack_open", 1.2, 4.0, 0.0, name="sk"), FULL(0.0, 3.8, -0.4, 7.0, 6.6)], door="vt_door_opened", text="커다란 자루를, 내려놓았다.",
      do=[fc("kg", "smile"), ps("kg", LOWOFFER)],
      shots=[vshot(0, size=0.62, el=6, fov=52)],
      sfx=[["vt_sack", 0.05, 0.6], ["vt_wallets", 0.35, 0.5]]),
    # 37 콩이: 이거, 아저씨들 지갑이에요. / 다, 돌려드릴게요.
    C("vt_c_wallets", DN, door="vt_door_opened", text="이거, 아저씨들 지갑이에요.", sfx=[["vt_wallets", 0.0, 0.5]]),
    V({"kg": [0.0, 5.0, 0]}, DN, door="vt_door_opened", text="다, 돌려드릴게요.",
      do=[fc("kg", "smile"), hold("kg", "vt_hwallet", 0), ps("kg", OFFER)],
      shots=[solo(0, "kg", 0.54, 4, 0)],
      sfx=[["vt_warm", 0.0, 0.4]]),
    # 38 우리가 싸우는 동안, / 전부, 훔친 거였다.
    V({"kg": [0.4, 4.6, 340]}, NI, [P("vt_pile", 0.0, -2.6, 0.0, name="pl"), FULL(0.2, 2.6, 0.0, 7.6, 7.4)], text="우리가 싸우는 동안,",
      do=[fc("kg", "shy"), hold("kg", "vt_hwallet", 0), *shake("kg", {**TIPTOE, "torso.roll": 3}, {**TIPTOE, "torso.roll": -3}, 0.0, 6, 0.3)],
      shots=[vshot(0, size=0.62, el=5, fov=53)],
      sfx=[["vt_brawl", 0.0, 0.35], ["vt_pop", 0.4, 0.4]]),
    V({"dc": [2.6, 3.0, 10], "cs": [-2.5, 3.0, 350], "bg": [0.0, 4.6, 0]}, DN, [P("vt_crowd", 1.3, 0.0, 0.0, name="cw"), FULL(0.0, 3.2, 0.0, 8.8, 8.8)], door="vt_door_opened", text="전부, 훔친 거였다.",
      do=[*fcs("shock", "dc", "cs", "bg"), *[ps(w, {"arms.swing": (24, 24), "arms.raise": (-14, -14), "head.nod": 16}) for w in ("dc", "cs", "bg")]],
      shots=[vshot(0, size=0.64, el=4, fov=54)],
      sfx=[["vt_comic", 0.0, 0.5]]),
    # 39 훔친 걸 돌려주는 도둑은, / 처음 봤다.
    V({"bg": [1.7, 3.2, 30], "kg": [-1.7, 4.2, 335]}, DN, [P("vt_wallets", 0.1, 5.4, 0.0, name="wl", scale=0.55), FULL(0.3, 3.6, 0.0, 7.8, 8.3)], door="vt_door_opened", text="훔친 걸 돌려주는 도둑은,",
      do=[fc("bg", "awe"), hold("bg", "vt_hwallet", 0), ps("bg", {**OFFER, "head.nod": 12}), fc("kg", "smile"), *st("kg")],
      shots=[vshot(0, size=0.60, el=3, fov=52)],
      sfx=[["vt_warm", 0.0, 0.4]]),
    V({"bg": [0.0, 5.0, 0]}, DN, door="vt_door_opened", text="처음 봤다.",
      do=[fc("bg", "awe"), fc("bg", "smile", "w1"), *st("bg")],
      shots=[solo(0, "bg", 0.58, -4, 0, amount=0.14)],
      sfx=[["vt_ding", 0.2, 0.35]]),
    # 40 번개손: 좋아. / 네가, 나가라.
    V({"bg": [0.0, 4.6, 0]}, DN, door="vt_door_opened",
      do=[fc("bg", "determined"), *ramp("bg", CROSS, {**THUMB, "head.turn": 0}, "w1", 0.0)],
      shots=[solo(0, "bg", 0.50, 4, 0, amount=0.12)],
      sfx=[["vt_stinger", 0.0, 0.3]]),
    # 41 콩이: 꼭, 돌아올게요.
    V({"kg": [0.0, -3.6, 0]}, DN, [P("vt_light_on", 0.0, -8.0, 0.0, name="lt"), FULL(0.0, -3.8, 0.0, 6.0, 6.2)], door="vt_door_opened",
      do=[fc("kg", "smile"), *shake("kg", WAVEH, WAVEH2, 0.0, 6, 0.3)],
      shots=[vshot(0, size=0.60, el=4, fov=52)],
      sfx=[["vt_warm", 0.0, 0.45]]),
    # 42 쿵. 문이 닫혔다. / 일 분. 십 분. / 한 시간.
    V({}, BL, [FULL(0.0, -7.0, 0.0, 9.0, 11.0)], door="vt_door_shut", text="쿵. 문이 닫혔다.",
      shots=[vshot(0, size=0.70, el=3, fov=52)],
      sfx=[["vt_slam", 0.1, 0.65]]),
    C("vt_c_clock", BL, text="일 분. 십 분.", sfx=[["vt_tick", 0.0, 0.6]]),
    V({"bg": [2.3, 4.2, 10], "dc": [-2.5, 2.6, 345]}, BL, [crowd("vt_crowd_sleep"), FULL(-0.1, 3.0, -0.6, 11.6, 8.2)], text="한 시간.",
      do=[sitf("bg", "worried"), ps("bg", TIRED), sitf("dc", "sulky"), ps("dc", TIRED)],
      shots=[vshot(0, size=0.64, el=9, fov=54)],
      sfx=[["vt_silence", 0.0, 0.4]]),
    # 43 콩이는, / 오지 않았다.
    V({"bg": [0.0, 0.6, 180]}, BL, [FULL(0.0, -2.6, 0.0, 8.8, 10.0)],
      do=[fc("bg", "calm_sad"), ps("bg", SAD)],
      shots=[vshot(0, size=0.66, el=5, fov=54)],
      sfx=[["vt_wind", 0.0, 0.35]]),
    # 44 그럴 줄 알았다. / 나도, 그랬으니까.
    V({"bg": [0.0, 4.8, 0]}, BL, text="그럴 줄 알았다.",
      do=[fc("bg", "cold"), ps("bg", CROSS)],
      shots=[solo(0, "bg", 0.50, 4, 0, amount=0.12)],
      sfx=[["vt_silence", 0.0, 0.35]]),
    V({"bg": [0.0, 5.0, 0]}, BL, text="나도, 그랬으니까.",
      do=[fc("bg", "calm_sad"), *ramp("bg", STILL, SAD, "w0", 0.2)],
      shots=[solo(0, "bg", 0.62, -4, 0, amount=0.14)],
      sfx=[["vt_tear", 0.4, 0.4]]),
    # 45 십 년 전, / 나는 친구를 두고, / 혼자 도망쳤다.
    B(RF, {"bg": [2.05, 3.8, 20], "fr": [-2.05, 3.8, 340]}, look=RN, text="십 년 전,",
      do=[*fcs("laugh", "bg", "fr"), ps("bg", CHAT), *st("fr")],
      props=[FULL(0.0, 3.8, 0.0, 8.0, 8.4)],
      shots=[vshot(0, size=0.62, el=3, fov=52)],
      sfx=[["vt_night", 0.0, 0.4]]),
    B(RF, {"bg": [2.0, 4.2, 20], "fr": [-2.0, 0.6, 340]}, look=RN, text="나는 친구를 두고,",
      do=[fc("bg", "worried"), ps("bg", {**STOP, "rarm.raise": 44}), fc("fr", "worried"), sitf("fr"), ps("fr", {**REACH, "torso.pitch": 0})],
      props=[FULL(0.0, 2.6, 0.0, 8.2, 8.2)],
      shots=[vshot(0, size=0.62, el=5, fov=53)],
      sfx=[["vt_wind", 0.0, 0.4]]),
    B(RF, {"bg": [0.6, 1.0, 0]}, look=RN, text="혼자 도망쳤다.",
      do=[fc("bg", "pain"), run("bg", 0.6, 7.0, -0.3, pace=0.8, stop=False)],
      props=[FULL(0.4, 4.0, 0.0, 7.6, 7.6)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["vt_steps", 0.0, 0.45]]),
    # 46 금방 온다고, 해 놓고.
    B(RF, {"fr": [0.0, 2.4, 0]}, look=RN,
      do=[sitf("fr", "calm_sad"), ps("fr", {**TIRED, "head.nod": 4})],
      props=[FULL(0.0, 2.4, 0.0, 7.0, 6.6)],
      shots=[vshot(0, size=0.56, el=6, fov=53)],
      sfx=[["vt_wind", 0.0, 0.4]]),
    # 47 그때였다. / 딸깍.
    V({"bg": [0.0, 5.0, 0]}, BL, text="그때였다.",
      do=[fc("bg", "calm_sad"), fc("bg", "shock", 0.6), *ramp("bg", SAD, STILL, "w0", 0.3)],
      shots=[solo(0, "bg", 0.58, 4, 0, amount=0.12)],
      sfx=[["vt_silence", 0.0, 0.3]]),
    V({}, WM, [FULL(0.0, -7.0, 0.0, 9.0, 11.0)], door="vt_door_open", text="딸깍.",
      shots=[vshot(0, size=0.66, el=3, fov=53)],
      sfx=[["vt_click", 0.0, 0.8], ["vt_creak", 0.35, 0.5]]),
    # 48 콩이: 늦어서 죄송해요! / 찐빵 백 개를, 사느라고요!
    V({"kg": [0.0, 4.8, 0]}, WM, [P("vt_light_on", 0.0, -8.0, 0.0, name="lt")], door="vt_door_opened", text="늦어서 죄송해요.",
      do=[fc("kg", "excited"), hold("kg", "vt_hbunbag", 0), ps("kg", HOLDB2)],
      shots=[solo(0, "kg", 0.50, 4, 0, amount=0.14)],
      sfx=[["vt_light", 0.0, 0.5]]),
    V({"kg": [-2.0, 3.6, 345]}, WM, [P("vt_buns", 1.5, 0.8, 0.0, name="bn"), FULL(-0.2, 3.0, 0.0, 10.2, 7.2)], door="vt_door_opened", text="찐빵 백 개를, 사느라고요.",
      do=[fc("kg", "laugh"), *ramp("kg", STILL, {"rarm.swing": 40, "rarm.raise": 62, "larm.swing": 8, "head.nod": -4}, "w0", 0.0)],
      shots=[vshot(0, size=0.62, el=4, fov=52)],
      sfx=[["vt_steam", 0.0, 0.5], ["vt_ding", 0.3, 0.4]]),
    # 49 훔친 게 아니라, / 샀단다.
    V({"bg": [0.0, 4.8, 0]}, WM, door="vt_door_opened",
      do=[fc("bg", "awe"), fc("bg", "tearsmile", "w3"), hold("bg", "vt_hbun", 0), ps("bg", BUNH)],
      shots=[solo(0, "bg", 0.52, -4, 0, amount=0.12)],
      sfx=[["vt_warm", 0.0, 0.45]]),
    # 50 도둑 아흔여덟 명이, 찐빵을 물고, / 엉엉 울었다.
    C("vt_c_buns", WM, door="vt_door_opened", text="도둑 아흔여덟 명이, 찐빵을 물고,", sfx=[["vt_steam", 0.0, 0.45], ["vt_munch", 0.6, 0.45], ["vt_munch", 1.2, 0.4]]),
    V({"dc": [3.6, 1.4, 10], "cs": [-3.6, 1.6, 350], "t1": [2.1, 4.6, 0], "t2": [-2.1, 4.6, 0]}, WM, [crowd("vt_crowd_cry"), FULL(0.0, 3.0, 0.0, 12.2, 9.4)], door="vt_door_opened", text="엉엉 울었다.",
      do=[*fcs("cry", "dc", "cs", "t1", "t2"), *[hold(w, "vt_hbun", 0) for w in ("dc", "cs", "t1", "t2")], *[ps(w, BUNH) for w in ("dc", "cs", "t1", "t2")]],
      shots=[vshot(0, size=0.64, el=4, fov=54)],
      sfx=[["vt_sob", 0.0, 0.5], ["vt_tear", 0.4, 0.4]]),
    # 51 콩이: 할머니. / 할머니가, 금고 주인이죠?
    V({"hm": [0.0, 3.6, 0]}, WM, [P("vt_chair", 0.0, 3.6, 0.0, name="ch"), FULL(0.0, 3.6, 0.0, 6.4, 6.4)], door="vt_door_opened", text="할머니.",
      do=[fc("hm", "smile"), hold("hm", "vt_hknit", 0), *shake("hm", KNIT1, KNIT2, 0.0, 6, 0.3)],
      shots=[vshot(0, size=0.60, el=4, fov=52)],
      sfx=[["vt_rock", 0.0, 0.4]]),
    V({"kg": [0.0, 5.0, 0]}, WM, door="vt_door_opened", text="할머니가, 금고 주인이죠?",
      do=[fc("kg", "smile"), ps("kg", {**CHAT, "head.tilt": 8})],
      shots=[solo(0, "kg", 0.56, 4, 0, amount=0.14)],
      sfx=[["vt_truth", 0.0, 0.5]]),
    # 52 콩이: 저 말고, 문을 안 만진 사람은, / 할머니뿐이에요.
    V({"hm": [1.6, 3.2, 15], "e1": [3.4, -4.0, 180], "e2": [-3.0, -4.2, 180]}, NI, [P("vt_pile", 0.0, -5.4, 0.0, name="pl"), P("vt_chair", 1.6, 3.2, 0.0, name="ch", yaw=15), FULL(0.4, 1.6, 0.0, 8.0, 7.8)], text="저 말고, 문을 안 만진 사람은,",
      do=[fc("hm", "smile"), hold("hm", "vt_hknit", 0), *shake("hm", KNIT1, KNIT2, 0.0, 8, 0.34), *shake("e1", CHEER_HAT, FIST, 0.0, 6, 0.4), *shake("e2", FIST, CHEER_HAT, 0.0, 6, 0.4)],
      shots=[vshot(0, size=0.62, el=6, fov=54)],
      sfx=[["vt_brawl", 0.0, 0.25], ["vt_rock", 0.0, 0.4]]),
    V({"bg": [0.0, 4.8, 0]}, WM, [crowd("vt_crowd"), P("vt_ex", 0.0, 4.6, 6.5, name="ex", delay=0.2)], door="vt_door_opened", text="할머니뿐이에요.", mute=True,
      do=[fc("bg", "shock"), ps("bg", FLINCH)],
      shots=[solo(0, "bg", 0.50, -4, 0)],
      sfx=[["vt_ex", 0.2, 0.5]]),
    # 53 할머니: 호호. / 이십 년 동안, 스무 명이, 나갔단다.
    V({"hm": [0.0, 4.8, 0]}, WM, door="vt_door_opened",
      do=[fc("hm", "laugh"), fc("hm", "smile", "w1"), ps("hm", BEHIND)],
      shots=[solo(0, "hm", 0.52, 4, 0, amount=0.16)],
      sfx=[["vt_clap", 0.0, 0.35]]),
    # 54 할머니: 돌아온 도둑은, / 네가, 처음이야.
    V({"hm": [1.7, 3.8, 35], "kg": [-1.5, 4.2, 330]}, WM, [FULL(0.2, 3.8, 0.0, 7.0, 7.2)], door="vt_door_opened",
      do=[fc("hm", "smile"), ps("hm", GIVEB), fc("kg", "awe"), *st("kg")],
      shots=[vshot(0, size=0.62, el=3, fov=52)],
      sfx=[["vt_warm", 0.0, 0.5]]),
    # 55 할머니: 세상에 없는 보물이, / 이제야, 들어왔구나.
    V({"hm": [0.0, 5.0, 0]}, WM, door="vt_door_opened", text="세상에 없는 보물이,",
      do=[fc("hm", "tearsmile"), ps("hm", HEARTH)],
      shots=[solo(0, "hm", 0.56, -4, 0, amount=0.12)],
      sfx=[["vt_rise", 0.0, 0.35]]),
    V({"kg": [0.0, 4.6, 0]}, WM, [P("vt_glow", 0.0, 2.2, 0.0, name="gl"), P("vt_conf", 0.0, 1.0, 0.0, name="cf"), P("vt_light_on", 0.0, -8.0, 0.0, name="lt"), FULL(0.0, 4.4, 0.0, 6.4, 6.0)], door="vt_door_opened", text="이제야, 들어왔구나.", mute=True,
      do=[fc("kg", "tearsmile"), *st("kg")],
      shots=[vshot(0, size=0.58, el=2, fov=52)],
      sfx=[["vt_light", 0.0, 0.5], ["vt_warm", 0.3, 0.4]]),
    # 56 그날 저녁, / 나는 십 년 만에, 친구 집에 갔다.
    B(AL, {"bg": [0.0, 6.4, 180]}, look=AE,
      do=[fc("bg", "worried"), hold("bg", "vt_hbunbag", 0), ps("bg", HOLDB2), stroll("bg", 0.0, -1.6, pace=0.8)],
      props=[P("vt_hdoor", 0.0, -6.0, 0.3, name="hd"), FULL(0.0, -0.6, 0.0, 9.0, 10.0)],
      shots=[vshot(0, size=0.64, el=5, fov=54)],
      sfx=[["vt_night", 0.0, 0.45]]),
    # 57 자물쇠를 따려다가, / 그냥, 밀어 봤다.
    C("vt_c_hdoor", AE, set_=AL, sfx=[["vt_pop", 0.0, 0.3], ["vt_push", "w3", 0.4]]),
    # 58 끼이익. / 문은, 잠겨 있지 않았다.
    B(AL, {"bg": [0.0, -1.4, 180]}, look=AG_, text="끼이익.",
      do=[*st("bg")],
      props=[P("vt_hdoor_open", 0.0, -6.0, 0.3, name="hd"), FULL(0.0, -3.4, 0.0, 7.6, 8.8)],
      shots=[vshot(0, size=0.66, el=5, fov=53)],
      sfx=[["vt_creak2", 0.0, 0.6]]),
    B(AL, {"bg": [0.0, 4.8, 0]}, look=AG_, text="문은, 잠겨 있지 않았다.",
      do=[fc("bg", "teary"), *st("bg")],
      props=[P("vt_hdoor_opened", 0.0, -6.0, 0.3, name="hd")],
      shots=[solo(0, "bg", 0.56, -4, 0, amount=0.16)],
      sfx=[["vt_truth", 0.0, 0.4], ["vt_tear", 0.8, 0.4]]),
    # 59 친구: 늦었네. / 십 년 동안, 안 잠갔어.
    B(AL, {"fr": [0.0, -3.4, 0]}, look=AG_, text="늦었네.",
      do=[fc("fr", "smile"), *st("fr")],
      props=[P("vt_hdoor_opened", 0.0, -6.0, 0.3, name="hd"), FULL(0.0, -3.4, 0.0, 6.6, 7.4)],
      shots=[vshot(0, size=0.62, el=3, fov=52)],
      sfx=[["vt_warm", 0.0, 0.5]]),
    B(AL, {"fr": [0.0, 4.2, 0]}, look=AG_, text="십 년 동안, 안 잠갔어.",
      do=[fc("fr", "tearsmile"), ps("fr", {**CHAT, "head.tilt": 4})],
      props=[P("vt_hdoor_opened", 0.0, -6.0, 0.3, name="hd")],
      shots=[solo(0, "fr", 0.56, 4, 0, amount=0.14)],
      sfx=[["vt_warm", 0.0, 0.35]]),
    # 60 번개손: 미안. / 찐빵, 사 왔어.
    B(AL, {"bg": [0.0, 4.8, 0]}, look=AG_, text="미안.",
      do=[fc("bg", "cry"), hold("bg", "vt_hbunbag", 0), ps("bg", HOLDB2)],
      props=[P("vt_hdoor_opened", 0.0, -6.0, 0.3, name="hd")],
      shots=[solo(0, "bg", 0.56, -4, 0, amount=0.12)],
      sfx=[["vt_tear", 0.2, 0.45]]),
    B(AL, {"bg": [2.2, 3.6, 30], "fr": [-2.2, 3.4, 330]}, look=AG_, text="찐빵, 사 왔어.",
      do=[fc("bg", "tearsmile"), hold("bg", "vt_hbunbag", 0), ps("bg", HOLDB2), fc("fr", "laugh"), ps("fr", LOWOFFER)],
      props=[P("vt_hdoor_opened", 0.0, -6.0, 0.3, name="hd"), FULL(0.0, 3.6, 0.0, 8.8, 8.4)],
      shots=[vshot(0, size=0.62, el=3, fov=52)],
      sfx=[["vt_steam", 0.0, 0.4], ["vt_warm", 0.2, 0.45]]),
]
