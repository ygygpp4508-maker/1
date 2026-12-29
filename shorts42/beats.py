# -*- coding: utf-8 -*-
# 42편 (답을 다 아는데 0점 맞는 아이) 장면 연출. build_clip.py 가 exec 로 읽음. 시험장 zt_hall, 다락방 zt_room, 기계 속 zt_core, 옥상 광장 zt_plaza


def solo(at, who, size=0.47, az=4, el=0, fov=52, amount=0.08, **kw):
    size *= 0.82 if who in ("tj", "kg") else 0.88          # 팔이 화면 끝에서 안 잘리게
    return sh(at, who, size * 1.30, "chest", az, el=el, fov=fov, move="push", amount=amount, **{**W, **kw})      # 휴대폰에서 얼굴이 잘 보이게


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


CZ = {"zt_c_letter5": -2.2, "zt_c_code": -1.8, "zt_c_pick": -1.6, "zt_c_57": -1.4, "zt_c_mark": -1.4, "zt_c_letter": -2.2, "zt_c_rows": -1.6, "zt_c_sheet0": -1.4}          # 클로즈업 소품별 카메라 높이 보정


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

def st(*w):
    return still(*w)


def ps(who, p):
    return pose(who, p, 0, keep=True)


# ---- 42편 자리와 자세
HD, HK, HW = "zt_hall_day", "zt_hall_dark", "zt_hall_warm"
RN = "zt_room_night"
CD, CG = "zt_core_dim", "zt_core_glow"
PD, PG = "zt_plaza_day", "zt_plaza_gold"
SHEET = {"arms.swing": (66, 66), "arms.raise": (0, 0), "head.nod": 2}                  # 시험지·편지를 두 손으로 (얼굴을 안 가리게 낮게)
SHEETR = {**SHEET, "head.nod": 12}                                                     # 들고 읽기
PENH = {"rarm.swing": 80, "rarm.raise": 14, "larm.swing": 8, "head.nod": 2}            # 연필 들기
WHISP = {"rarm.swing": 84, "rarm.raise": -16, "larm.swing": 12, "torso.pitch": 6, "head.nod": 4}
BECKON = {"rarm.swing": 52, "rarm.raise": 24, "larm.swing": 10, "head.tilt": 6}
OPENS = {"arms.swing": (24, 24), "arms.raise": (46, 46), "head.nod": -4}               # 두 팔 벌려 자랑
UPH = {"rarm.swing": 20, "rarm.raise": 96, "larm.swing": 8, "head.nod": -10}           # 하늘 가리키기
HUSHL = {"rarm.swing": 128, "rarm.raise": 4, "larm.swing": 8, "head.nod": 2}          # 쉿
FIVE = {"rarm.swing": 88, "rarm.raise": 26, "larm.swing": 8, "head.nod": 0}            # 손바닥 펴 막기
LIFT = (0.0, -8.0, 0.0)                                                                # 엘리베이터 자리
MACH = (0.0, -5.0, 0.0)                                                                # 기계 자리


def H(place, look=HD, props=(), lift="zt_lift", ldelay=None, **kw):
    """시험장: 뒤 가운데 황금 승강기를 늘 함께."""
    l = [P(lift, *LIFT, name="lift", **({} if ldelay is None else {"delay": ldelay}))] if lift else []
    return B("zt_hall", place, look=look, props=[*l, *props], **kw)


def R(place, look=RN, props=(), **kw):
    return B("zt_room", place, look=look, props=list(props), **kw)


def K(place, look=CD, props=(), kids=True, **kw):
    """기계 속: 뒤에 나팔관에 속삭이는 아이들."""
    return B("zt_core", place, look=look, props=[*([P("zt_kids", 0.0, -0.4, 0.0, name="kids")] if kids else []), *props], **kw)


def Z(place, look=PD, props=(), mach="zt_mach", mdelay=None, **kw):
    """옥상 광장: 뒤 가운데 기계."""
    m = [P(mach, *MACH, name="mach", **({} if mdelay is None else {"delay": mdelay}))] if mach else []
    return B("zt_plaza", place, look=look, props=[*m, *props], **kw)


def C(prop, look=HD, set_="zt_hall", extra=(), **kw):
    """클로즈업 장면."""
    sfx, text = kw.pop("sfx", ()), kw.pop("text", None)
    late = kw.pop("late", None)                              # 첫 모습으로 멈춰 있다가 late 초부터 움직임
    c = close(prop, **kw)
    if late:
        c["props"][0].update(delay=late, show=-1.0)
    return B(set_, {}, look=look, props=[*extra, *c["props"]], shots=c["shots"], sfx=sfx, **(dict(text=text) if text else {}))


def crowd(kind="zt_crowd", y=0.0, x=0.0, **kw):
    return P(kind, x, y, 0.0, name="cw", **kw)


def desk(x, y, **kw):
    return P("zt_desk", x, y, 0.0, name=kw.pop("name", "dk"), **kw)


def V(size=0.66, el=3, fov=53, **kw):
    size *= 0.9 if size <= 0.70 else 0.94
    return [vshot(0, size=size, el=el, fov=fov, **kw)]


TOWER = dict(w=9.0, h=12.6, size=0.80, el=0)


BEATS = [
    # 1 나는 답을, 다 안다. / 그래서, 영점을 맞는다.
    H({"hs": [0.0, 4.8, 0]}, text="나는 답을, 다 안다.",
      do=[fc("hs", "smug"), ps("hs", ARMS_X)],
      shots=[solo(0, "hs", 0.50, 4, -2, amount=0.16)],
      sfx=[["zt_think", 0.0, 0.5]]),
    C("zt_c_sheet0", HD, text="그래서, 영점을 맞는다.", sfx=[["zt_stamp", 0.3, 0.65], ["zt_star", 0.7, 0.4]]),
    # 2 탑 주인: 해솔이, 또 영점. / 백 문제를, 전부 틀렸다.
    H({"tj": [0.0, 4.2, 0]}, text="해솔이, 또 영점.",
      do=[fc("tj", "smug"), hold("tj", "zt_hsheet0", 0), ps("tj", SHEET)],
      shots=[solo(0, "tj", 0.46, 4, 0, amount=0.12)],
      sfx=[["zt_paper", 0.0, 0.5], ["zt_ex", 0.4, 0.4]]),
    H({"hs": [0.0, 4.8, 0], "k5": [3.0, 2.2, 25], "k6": [-3.0, 2.2, 335]}, HD, [FULL(0.0, 3.4, 0.0, 9.8, 8.4)], text="백 문제를, 전부 틀렸다.",
      do=[fc("hs", "shy"), *ramp("hs", STILL, SHRUG_S, "w0", 0.0), *fcs("laugh", "k5", "k6"), *ramp("k5", STILL, POINT, "w0", 0.0), ps("k6", TALKH)],
      shots=V(0.70, 4), sfx=[["zt_laugh", 0.0, 0.5], ["zt_boing", 0.5, 0.4]]),
    # 3 여기는 구름 위, 시험 탑이다. / 나는, 꼴찌로 유명하다.
    C("zt_c_up", PD, "zt_plaza", text="여기는 구름 위, 시험 탑이다.", late=0.5, sfx=[["zt_wind", 0.0, 0.5]], **TOWER),
    H({"hs": [0.0, 4.6, 0], "bm": [2.9, 2.0, 15], "k2": [-2.9, 2.0, 345]}, HD, [FULL(0.0, 3.4, 0.0, 8.6, 8.0)], text="나는, 꼴찌로 유명하다.",
      do=[fc("hs", "proud"), hold("hs", "zt_hsheet0", 0), ps("hs", SHEET), fc("bm", "worried"), *st("bm"), fc("k2", "laugh"), ps("k2", TALKH)],
      shots=V(0.68, 3), sfx=[["zt_boing", 0.2, 0.45]]),
    # 4 이 탑에서 만점을 맞으면, / 황금 엘리베이터를 탄다.
    H({"k2": [0.0, 4.6, 0]}, HD, [P("vt_conf", 0.0, 2.0, 0.0, name="cf")], text="이 탑에서 만점을 맞으면,",
      do=[fc("k2", "cheer"), *ramp("k2", STILL, SIDE_UP, "w0", 0.0)],
      shots=[solo(0, "k2", 0.44, 4, 0)], sfx=[["zt_star", 0.0, 0.5]]),
    H({"k2": [0.0, 2.0, 180]}, HD, [FULL(0.0, -4.0, 0.0, 7.8, 9.2)], lift="zt_lift_open", text="황금 엘리베이터를 탄다.",
      do=[stroll("k2", 0.0, -5.2, pace=0.6)],
      shots=V(0.66, 5), sfx=[["zt_lift_ding", 0.0, 0.6], ["zt_door", 0.2, 0.45]]),
    # 5 탑 주인: 축하한다. / 너는 이제, 천재의 나라로 간다.
    H({"tj": [0.0, 4.2, 0]}, text="축하한다.",
      do=[fc("tj", "cheer"), *ramp("tj", STILL, OPENS, "w0", 0.0)],
      shots=[solo(0, "tj", 0.44, -4, 0, amount=0.12)], sfx=[["zt_fanfare", 0.0, 0.4]]),
    H({"tj": [2.4, 2.6, 15], "k2": [-2.3, 4.0, 345]}, HD, [FULL(0.0, 3.2, 0.0, 8.6, 8.8)], text="너는 이제, 천재의 나라로 간다.",
      do=[fc("tj", "smile"), *ramp("tj", STILL, {"rarm.swing": 72, "rarm.raise": 36, "larm.swing": 8, "head.nod": -4}, "w0", 0.0), fc("k2", "excited"), ps("k2", PRAY)],
      shots=V(0.68, 2), sfx=[["zt_star", 0.4, 0.4]]),
    # 6 모두, 박수를 쳤다. / 그런데 돌아온 아이는, 없었다.
    H({"bm": [0.0, 4.6, 0], "k5": [2.9, 2.6, 15], "k6": [-2.9, 2.6, 345]}, HD, [FULL(0.0, 3.6, 0.0, 8.6, 8.0)], text="모두, 박수를 쳤다.",
      do=[*fcs("happy", "bm", "k5", "k6"), *[d for w in ("bm", "k5", "k6") for d in shake(w, CLAP, CLAP2, 0.0, 8, 0.2)]],
      shots=V(0.68, 3), sfx=[["zt_clap", 0.0, 0.6]]),
    C("zt_c_up", PG, "zt_plaza", text="그런데 돌아온 아이는, 없었다.", sfx=[["zt_lift_go", 0.0, 0.5], ["zt_silence", 0.4, 0.45]], **TOWER),
    # 7 보미: 해솔아. 나, 구십구 점이야. / 다음엔, 꼭 만점 맞을 거야.
    H({"bm": [0.0, 4.8, 0]}, text="해솔아. 나, 구십구 점이야.",
      do=[fc("bm", "excited"), hold("bm", "zt_hsheet99", 0), ps("bm", SHEET)],
      shots=[solo(0, "bm", 0.48, 4, 0, amount=0.12)], sfx=[["zt_paper", 0.0, 0.5], ["zt_star", 0.8, 0.4]]),
    H({"bm": [0.0, 4.9, 0]}, text="다음엔, 꼭 만점 맞을 거야.",
      do=[fc("bm", "determined"), *ramp("bm", STILL, FIST, "w0", 0.0)],
      shots=[solo(0, "bm", 0.54, -4, 0, amount=0.14)], sfx=[["zt_ex", 0.1, 0.45]]),
    # 8 해솔: 보미야. / 하나만, 틀리면 안 돼?
    H({"hs": [0.0, 4.9, 0]}, text="보미야.",
      do=[fc("hs", "worried"), *st("hs")],
      shots=[solo(0, "hs", 0.56, 4, 0)], sfx=[["zt_silence", 0.0, 0.3]]),
    H({"hs": [-2.2, 4.4, 330], "bm": [2.2, 3.4, 25]}, HD, [FULL(0.0, 3.8, 0.0, 7.8, 7.6)], text="하나만, 틀리면 안 돼?",
      do=[fc("hs", "worried"), *ramp("hs", STILL, BECKON, "w0", 0.0), fc("bm", "shock"), ps("bm", STILL)],
      shots=V(0.66, 3, 52), sfx=[["zt_ask", 0.4, 0.45]]),
    # 9 보미: 너, 지금, 질투하는 거야?
    H({"bm": [0.0, 4.9, 0]}, 
      do=[fc("bm", "angry"), *ramp("bm", STILL, ARMS_X, "w0", 0.0)],
      shots=[solo(0, "bm", 0.54, 4, -2, amount=0.14)], sfx=[["zt_stomp", 0.0, 0.5]]),
    # 10 나는, 말할 수 없었다. / 이 탑은, 벽에도 귀가 있으니까.
    H({"hs": [0.0, 5.0, 0]}, HK, text="나는, 말할 수 없었다.",
      do=[fc("hs", "calm_sad"), ps("hs", SAD)],
      shots=[solo(0, "hs", 0.58, -4, 0, amount=0.14)], sfx=[["zt_silence", 0.0, 0.45]]),
    H({"hs": [-2.0, 5.0, 350], "tj": [2.5, 0.4, 340]}, HK, [FULL(0.0, 2.8, 0.0, 8.0, 8.8)], text="이 탑은, 벽에도 귀가 있으니까.",
      do=[fc("hs", "flustered"), *st("hs"), fc("tj", "suspicious"), *ramp("tj", STILL, LISTEN2, "w0", 0.0)],
      shots=V(0.68, 3), sfx=[["zt_think", 0.3, 0.45]]),
    # 11 일 년 전, 우리 누나가, / 만점을 맞고 올라갔다.
    H({"nu": [-2.1, 3.6, 345], "hs": [2.1, 4.2, 15]}, HW, [FULL(0.0, 3.8, 0.0, 7.8, 8.0)], text="일 년 전, 우리 누나가,",
      do=[fc("nu", "smile"), ps("nu", {**STILL, "head.turn": 14}), fc("hs", "happy"), ps("hs", {**STILL, "head.turn": -14})],
      shots=V(0.68, 3, 52), sfx=[["zt_warm", 0.0, 0.45]]),
    H({"nu": [0.0, -3.6, 0], "hs": [2.6, 3.4, 170]}, HW, [FULL(0.4, -2.2, 0.0, 8.4, 9.2)], lift="zt_lift_open", ldelay=-2.0, text="만점을 맞고 올라갔다.",
      do=[fc("nu", "tearsmile"), *shake("nu", WAVEH2, {**WAVEH2, "rarm.raise": 98}, 0.0, 8, 0.28), *st("hs")],
      shots=V(0.66, 5), sfx=[["zt_lift_ding", 0.0, 0.5], ["zt_lift_go", 0.6, 0.35]]),
    # 12 얼마 뒤, 편지가 왔다. / 정말, 행복하다고.
    R({"hs": [0.0, 4.6, 0]}, text="얼마 뒤, 편지가 왔다.",
      do=[fc("hs", "excited"), hold("hs", "zt_hletter", 0), ps("hs", SHEET)],
      shots=[solo(0, "hs", 0.48, 4, 0)], sfx=[["zt_letter", 0.0, 0.5]]),
    C("zt_c_letter", RN, "zt_room", text="정말, 행복하다고.", sfx=[["zt_warm", 0.0, 0.4]]),
    # 13 그런데 편지에, 틀린 글자가, / 다섯 개 있었다.
    R({"hs": [0.0, 4.9, 0]}, text="그런데 편지에, 틀린 글자가,",
      do=[fc("hs", "suspicious"), hold("hs", "zt_hletter", 0), ps("hs", SHEETR)],
      shots=[solo(0, "hs", 0.56, -4, 0, amount=0.14)], sfx=[["zt_think", 0.1, 0.5]]),
    C("zt_c_letter", RN, "zt_room", text="다섯 개 있었다.", size=0.60, sfx=[["zt_silence", 0.0, 0.4]]),
    # 14 누나는, 한 번도, / 글자를 틀린 적이 없다.
    H({"nu": [0.0, 4.6, 0]}, HW, text="누나는, 한 번도,",
      do=[fc("nu", "proud"), hold("nu", "zt_hpencil", 0), ps("nu", PENH)],
      shots=[solo(0, "nu", 0.50, 4, 0)], sfx=[["zt_pencil", 0.0, 0.5]]),
    R({"hs": [0.0, 4.9, 0]}, props=[P("vt_q", 0.0, 4.4, 5.6, name="q", delay=0.4)], text="글자를 틀린 적이 없다.",
      do=[fc("hs", "suspicious"), *ramp("hs", STILL, THINK, "w0", 0.0)],
      shots=[solo(0, "hs", 0.50, 4, 0, amount=0.12)], sfx=[["zt_ask", 0.4, 0.45]]),
    # 15 나는, 틀린 글자만, 이어서 읽었다.
    R({"hs": [0.0, 5.0, 0]}, 
      do=[fc("hs", "determined"), fc("hs", "shock", "w3"), hold("hs", "zt_hletter", 0), ps("hs", SHEETR)],
      shots=[solo(0, "hs", 0.60, 4, 0, amount=0.18)], sfx=[["zt_tick", 0.0, 0.5]]),
    # 16 누나: 만점. 맞지, 마.
    C("zt_c_letter5", RN, "zt_room", sfx=[["zt_pop1", 0.17, 0.6], ["zt_pop2", 0.54, 0.6], ["zt_pop3", 0.92, 0.6], ["zt_pop4", 1.29, 0.6], ["zt_pop5", 1.67, 0.65]]),
    # 17 그날부터 나는, / 백 문제를, 전부 틀렸다.
    H({"hs": [2.0, 7.0, 34]}, HD, lift=None, text="그날부터 나는,",
      do=[fc("hs", "determined"), hold("hs", "zt_hpencil", 0), ps("hs", PENH)],
      shots=[solo(0, "hs", 0.40, 48, 2, amount=0.10)], sfx=[["zt_truth", 0.0, 0.5]]),          # 뒤 벽에 "임금님 오시는 날" 벽보
    C("zt_c_rows", HD, text="백 문제를, 전부 틀렸다.", sfx=[["zt_slash", x, 0.45] for x in (0.02, 0.17, 0.38, 0.54, 0.75, 0.92, 1.13, 1.29)]),
    # 18 찍으면, 안 된다. / 찍으면, 스무 개는 맞는다.
    H({"hs": [0.0, 4.8, 0]}, text="찍으면, 안 된다.",
      do=[fc("hs", "determined"), *ramp("hs", STILL, FIVE, "w0", 0.0)],
      shots=[solo(0, "hs", 0.50, 4, 0, amount=0.12)], sfx=[["zt_ex", 0.0, 0.5]]),
    H({"k5": [0.0, 4.6, 0]}, HD, [P("zt_paper", 0.0, 0.6, 0.0, name="pp")], text="찍으면, 스무 개는 맞는다.",
      do=[fc("k5", "dizzy"), fc("k5", "excited", "w2"), hold("k5", "zt_hpencil", 0), *shake("k5", PENH, {**PENH, "rarm.raise": 30, "head.tilt": 8}, 0.0, 9, 0.24)],
      shots=[solo(0, "k5", 0.46, -4, 0)], sfx=[["zt_boing", 0.0, 0.4], ["zt_star", 0.9, 0.5]]),
    # 19 전부 틀리려면, 정답을, / 전부 알아야 한다.
    C("zt_c_pick", HD, text="전부 틀리려면, 정답을,", sfx=[["zt_think", 0.0, 0.45], ["zt_pencil", 0.5, 0.5]]),
    H({"hs": [0.0, 5.0, 0]}, HD, [P("vt_flash", 0.0, -1.0, 0.0, name="fl", scale=0.8)], text="전부 알아야 한다.",
      do=[fc("hs", "smug"), hold("hs", "zt_hpencil", 0), ps("hs", PENH)],
      shots=[solo(0, "hs", 0.56, 4, -2, amount=0.16)], sfx=[["zt_truth", 0.0, 0.5]]),
    # 20 그런데 어느 날, 탑 주인이, / 내 시험지를 집었다.
    H({"tj": [1.6, 0.4, 10]}, HK, [FULL(0.4, 2.4, 0.0, 7.4, 8.6)], text="그런데 어느 날, 탑 주인이,",
      do=[fc("tj", "suspicious"), stroll("tj", 0.2, 4.4, pace=0.5)],
      shots=V(0.62, 3), sfx=[["zt_stomp", 0.1, 0.4], ["zt_stomp", 0.7, 0.4], ["zt_tick", 0.0, 0.4]]),
    H({"tj": [2.3, 2.6, 10], "hs": [-2.3, 4.4, 335]}, HK, [FULL(0.0, 3.4, 0.0, 8.4, 9.0)], text="내 시험지를 집었다.",
      do=[fc("tj", "suspicious"), hold("tj", "zt_hsheet0", 0), ps("tj", {**SHEET, "head.nod": 6}), fc("hs", "flustered"), *st("hs")],
      shots=V(0.68, 3), sfx=[["zt_paper", 0.0, 0.55]]),
    # 21 탑 주인: 이상하군. / 찍어도, 스무 개는 맞는데.
    H({"tj": [0.0, 4.4, 0]}, HK, text="이상하군.",
      do=[fc("tj", "suspicious"), *ramp("tj", STILL, THINK, "w0", 0.0)],
      shots=[solo(0, "tj", 0.52, 4, 0)], sfx=[["zt_think", 0.0, 0.5]]),
    H({"hs": [0.0, 5.0, 0]}, HK, [P("yr_sweat", 0.0, 5.0, 3.9, name="sw")], text="찍어도, 스무 개는 맞는데.",
      do=[fc("hs", "flustered"), *st("hs")],
      shots=[solo(0, "hs", 0.56, -4, 0, amount=0.16)], sfx=[["zt_tick", 0.0, 0.5], ["zt_heart", 0.4, 0.5]]),
    # 22 탑 주인: 영점이라고? / 너, 답을 전부 아는구나.
    H({"tj": [0.0, 4.4, 0]}, HK, text="영점이라고?",
      do=[fc("tj", "shock"), ps("tj", {**STILL, "torso.pitch": 6})],
      shots=[solo(0, "tj", 0.56, -4, 0, amount=0.14)], sfx=[["zt_alarm", 0.1, 0.45]]),
    H({"tj": [2.5, 2.8, 25], "hs": [-2.5, 4.4, 345]}, HK, [P("vt_hit", 0.0, -3.4, 4.6, name="ht"), FULL(0.0, 3.4, 0.0, 8.6, 9.0)], text="너, 답을 전부 아는구나.",
      do=[fc("tj", "rage"), *ramp("tj", STILL, POINT, "w0", 0.0), fc("hs", "shock"), ps("hs", {**FLINCH, "head.nod": 2})],
      shots=V(0.68, 2), sfx=[["zt_truth", 0.1, 0.6]]),
    # 23 들켰다. / 나는, 황금 엘리베이터에 태워졌다.
    H({"hs": [0.0, 5.0, 0]}, HK, [P("vt_flash", 0.0, -1.0, 0.0, name="fl", scale=0.8)], text="들켰다.",
      do=[fc("hs", "shock"), ps("hs", STILL)],
      shots=[solo(0, "hs", 0.62, 0, 0, amount=0.18)], sfx=[["zt_alarm", 0.0, 0.6]]),
    H({"hs": [0.0, -5.4, 0], "tj": [3.9, -3.0, 20]}, HK, [FULL(0.9, -3.6, 0.0, 9.4, 9.6)], lift="zt_lift_open", ldelay=-2.0, text="나는, 황금 엘리베이터에 태워졌다.",
      do=[fc("hs", "worried"), *st("hs"), fc("tj", "smug"), ps("tj", ARMS_X)],
      shots=V(0.66, 4), sfx=[["zt_lift_ding", 0.0, 0.6], ["zt_door", 0.4, 0.4]]),
    # 24 보미: 해솔아. 안 돼. / 어디 가.
    H({"bm": [1.4, 0.8, 15]}, HK, [FULL(0.3, 3.0, 0.0, 6.8, 7.4)], text="해솔아. 안 돼.",
      do=[fc("bm", "scream"), run("bm", -0.2, 5.0, -0.2, pace=0.75, stop=False)],
      shots=V(0.62, 3), sfx=[["zt_run", 0.0, 0.5]]),
    H({"bm": [0.0, 4.9, 0]}, HK, [P("yr_tear", 0.0, 4.9, 3.6, name="te")], text="어디 가.",
      do=[fc("bm", "cry"), *ramp("bm", STILL, OFFER, "w0", 0.0)],
      shots=[solo(0, "bm", 0.54, 4, 0, amount=0.14)], sfx=[["zt_lift_go", 0.0, 0.5]]),
    # 25 문이 열렸다. / 천재의 나라는, 없었다.
    K({}, CD, [P("zt_lift_open", 0.0, -1.0, 0.0, name="lift"), P("zt_burst", 0.0, -4.9, 4.4, name="bu"), FULL(0.0, -0.6, 0.0, 6.6, 9.0)], kids=False, text="문이 열렸다.",
      shots=V(0.72, 3), sfx=[["zt_lift_ding", 0.0, 0.5], ["zt_door", 0.2, 0.55]]),
    K({"hs": [0.0, 4.9, 0]}, CD, text="천재의 나라는, 없었다.",
      do=[fc("hs", "shock"), *ramp("hs", STILL, {**STILL, "torso.pitch": -4, "head.nod": -6}, "w0", 0.0)],
      shots=[solo(0, "hs", 0.52, 4, 0, amount=0.16)], sfx=[["zt_silence", 0.0, 0.5], ["zt_machine", 0.0, 0.35]]),
    # 26 커다란 기계 속에, / 만점 받은 아이들이, 갇혀 있었다.
    K({"hs": [1.6, 5.4, 180]}, CD, [FULL(0.0, 0.0, 0.0, 9.4, 9.2)], text="커다란 기계 속에,",
      do=[*st("hs")], shots=V(0.66, 7, 54), sfx=[["zt_machine", 0.0, 0.5], ["zt_steam", 0.3, 0.4]]),
    K({"k2": [0.0, 4.6, 0], "k1": [2.9, 2.8, 15], "k4": [-2.9, 2.8, 345]}, CD, [FULL(0.0, 3.6, 0.0, 8.4, 7.8)], text="만점 받은 아이들이, 갇혀 있었다.",
      do=[fc("k2", "teary"), fc("k1", "sad"), fc("k4", "dizzy"), ps("k2", PRAY), ps("k1", TIRED), ps("k4", TIRED)],
      shots=V(0.68, 3), sfx=[["zt_silence", 0.0, 0.5]]),
    # 27 탑 주인: 세상 모든 답을 아는, 내 기계다. / 속은, 비밀이지.
    K({"tj": [0.0, 4.0, 0]}, CD, text="세상 모든 답을 아는, 내 기계다.",
      do=[fc("tj", "proud"), *ramp("tj", STILL, OPENS, "w0", 0.0)],
      shots=[solo(0, "tj", 0.42, 4, -2, amount=0.12)], sfx=[["zt_steam", 0.0, 0.5]]),
    K({"tj": [0.0, 4.4, 0]}, CD, text="속은, 비밀이지.",
      do=[fc("tj", "whisper"), *ramp("tj", STILL, HUSHL, "w0", 0.0)],
      shots=[solo(0, "tj", 0.54, -4, 0, amount=0.12)], sfx=[["zt_think", 0.0, 0.4]]),
    # 28 사람들이 물으면, / 아이들이 몰래, 대신 답하는 거였다.
    Z({"v1": [2.4, 2.6, 160], "v2": [-2.4, 2.6, 200]}, PD, [FULL(0.0, -1.2, 0.0, 9.6, 10.6)], mach="zt_mach_talk", text="사람들이 물으면,",
      do=[ps("v1", BECKON), *st("v2")], shots=V(0.74, 4, 54), sfx=[["zt_horn", 0.1, 0.45]]),
    K({"k2": [0.0, 4.8, 12]}, CD, text="아이들이 몰래, 대신 답하는 거였다.",
      do=[fc("k2", "whisper"), hold("k2", "zt_hsheet", 0), ps("k2", WHISP)],
      shots=[solo(0, "k2", 0.48, -4, 0, amount=0.12)], sfx=[["zt_machine", 0.0, 0.4], ["zt_paper", 0.4, 0.4]]),
    # 29 그 안에, / 우리 누나도 있었다.
    K({"hs": [0.0, 5.0, 0]}, CD, text="그 안에,",
      do=[fc("hs", "awe"), *st("hs")],
      shots=[solo(0, "hs", 0.58, 4, 0)], sfx=[["zt_heart", 0.0, 0.5]]),
    K({"nu": [0.0, 4.8, 0]}, CG, text="우리 누나도 있었다.",
      do=[fc("nu", "tearsmile"), *ramp("nu", STILL, HEARTH, "w0", 0.0)],
      shots=[solo(0, "nu", 0.52, -4, 0, amount=0.16)], sfx=[["zt_warm", 0.0, 0.55]]),
    # 30 탑 주인: 오늘은 임금님이 오신다. / 너도, 답이나 해라.
    K({"tj": [0.0, 4.2, 0]}, CD, text="오늘은 임금님이 오신다.",
      do=[fc("tj", "excited"), ps("tj", ARMS_X)],
      shots=[solo(0, "tj", 0.46, 4, -2, amount=0.12)], sfx=[["zt_fanfare", 0.0, 0.35]]),
    K({"tj": [2.5, 2.8, 25], "hs": [-2.5, 4.4, 345]}, CD, [FULL(0.0, 3.4, 0.0, 8.4, 9.0)], text="너도, 답이나 해라.",
      do=[fc("tj", "angry"), *ramp("tj", STILL, POINT, "w0", 0.0), fc("hs", "smug"), ps("hs", BEHIND)],
      shots=V(0.68, 2), sfx=[["zt_stomp", 0.0, 0.5]]),
    # 31 온 나라 사람들이, / 기계 앞에 모였다.
    Z({"kg": [0.0, 3.8, 0], "v1": [3.2, 2.0, 15], "v2": [-3.2, 2.0, 345]}, PD, [crowd(y=-1.4), FULL(0.0, 2.8, 0.0, 9.4, 8.2)], mach=None, text="온 나라 사람들이,",
      do=[fc("kg", "smile"), *shake("kg", {"rarm.swing": 72, "rarm.raise": 30, "larm.swing": 8}, {"rarm.swing": 72, "rarm.raise": 50, "larm.swing": 8}, 0.0, 6, 0.3), *fcs("happy", "v1", "v2"), *st("v1", "v2")],
      shots=V(0.70, 4, 54), sfx=[["zt_fanfare", 0.0, 0.5], ["zt_clap", 0.3, 0.4]]),
    Z({}, PD, [P("zt_steam", 0.0, -5.0, 9.4, name="stm"), FULL(0.0, -5.0, 0.0, 9.6, 11.0)], text="기계 앞에 모였다.",
      shots=V(0.80, 2, 53), sfx=[["zt_machine", 0.0, 0.5], ["zt_steam", 0.2, 0.5]]),
    # 32 탑 주인: 무엇이든 물어보십시오. / 절대, 틀리지 않습니다.
    Z({"tj": [0.0, 3.6, 0]}, PD, [FULL(0.0, 0.0, 0.0, 9.0, 10.4)], text="무엇이든 물어보십시오.",
      do=[fc("tj", "cheer"), *ramp("tj", STILL, OPENS, "w0", 0.0)],
      shots=V(0.72, 2, 54), sfx=[["zt_star", 0.0, 0.4]]),
    Z({"tj": [0.0, 4.4, 0]}, PD, text="절대, 틀리지 않습니다.",
      do=[fc("tj", "smug"), *ramp("tj", STILL, FIST, "w0", 0.0)],
      shots=[solo(0, "tj", 0.45, 4, -2, amount=0.14)], sfx=[["zt_ex", 0.0, 0.45]]),
    # 33 임금님: 그럼, 일 더하기 일은?
    Z({"kg": [0.0, 4.6, 0]}, PD, [crowd(y=-1.0)], mach=None,
      do=[fc("kg", "smile"), *ramp("kg", STILL, BECKON, "w0", 0.0)],
      shots=[solo(0, "kg", 0.48, 4, 0, amount=0.12)], sfx=[["zt_ask", 0.5, 0.45]]),
    # 34 기계가, 잠깐, / 조용해졌다.
    Z({}, PD, [FULL(0.0, -5.0, 0.0, 9.6, 11.0)], mach="zt_mach_q", text="기계가, 잠깐,",
      shots=V(0.84, 2, 53), sfx=[["zt_quiet", 0.0, 0.6]]),
    K({"nu": [-2.3, 3.8, 340], "hs": [2.3, 4.4, 20]}, CG, [FULL(0.0, 3.8, 0.0, 7.8, 8.0)], text="조용해졌다.",
      do=[fc("nu", "wink"), ps("nu", STILL), fc("hs", "smug"), *ramp("hs", STILL, THUMB, "w0", 0.0)],
      shots=V(0.68, 3, 52), sfx=[["zt_tick", 0.0, 0.5]]),
    # 35 기계: 고구마.
    Z({}, PD, [P("zt_word_goguma", 0.0, 0.0, 8.6, name="wd", scale=0.9), P("zt_sweet", 0.0, 1.4, 3.8, name="sw", scale=0.9), FULL(0.0, -3.4, 0.0, 9.6, 11.4)], mach="zt_mach_talk",
      shots=V(0.80, 2, 53), sfx=[["zt_horn", 0.0, 0.6], ["zt_sweet", 0.2, 0.6]]),
    # 36 임금님: 하늘은, 무슨 색이냐?
    Z({"kg": [0.0, 4.6, 0]}, PD, [crowd("zt_crowd_gasp", y=-1.0)], mach=None,
      do=[fc("kg", "flustered"), *ramp("kg", STILL, {"rarm.swing": 72, "rarm.raise": 36, "larm.swing": 8, "head.nod": -4}, "w0", 0.0)],
      shots=[solo(0, "kg", 0.44, -4, 0, amount=0.12)], sfx=[["zt_gasp", 0.0, 0.5], ["zt_ask", 0.6, 0.4]]),
    # 37 기계: 수박 맛이요.
    Z({}, PD, [P("zt_word_subak", 0.0, 0.0, 8.6, name="wd", scale=0.9), P("zt_melon", 0.0, 1.4, 3.5, name="sw", scale=0.9), FULL(0.0, -3.4, 0.0, 9.6, 11.4)], mach="zt_mach_talk",
      shots=V(0.80, 2, 53), sfx=[["zt_horn", 0.0, 0.6], ["zt_sweet", 0.2, 0.6]]),
    # 38 탑 주인: 이, 이럴 리가. / 다시, 물어보십시오.
    Z({"tj": [0.0, 4.4, 0]}, PD, [P("yr_sweat", 0.0, 4.4, 5.2, name="sw")], text="이, 이럴 리가.",
      do=[fc("tj", "shock"), *ramp("tj", STILL, NOPE, "w0", 0.0)],
      shots=[solo(0, "tj", 0.50, 4, 0, amount=0.14)], sfx=[["zt_boing", 0.0, 0.5]]),
    Z({"tj": [0.0, 3.8, 0]}, PD, [crowd("zt_crowd_laugh", y=-1.4), FULL(0.0, 3.0, 0.0, 8.4, 9.2)], mach=None, text="다시, 물어보십시오.",
      do=[fc("tj", "flustered"), *shake("tj", PRAY, {**PRAY, "torso.pitch": 8, "head.nod": 8}, 0.0, 6, 0.3)],
      shots=V(0.70, 3, 54), sfx=[["zt_laugh", 0.0, 0.6]]),
    # 39 임금님: 그럼, 이 기계는, / 누가 만들었느냐?
    Z({"kg": [2.0, 3.4, 170]}, PD, [FULL(0.0, -1.4, 0.0, 9.4, 10.8)], text="그럼, 이 기계는,",
      do=[*st("kg")], shots=V(0.74, 4, 54), sfx=[["zt_silence", 0.0, 0.4]]),
    Z({"kg": [0.0, 4.8, 0]}, PD, [crowd(y=-1.0)], mach=None, text="누가 만들었느냐?",
      do=[fc("kg", "suspicious"), ps("kg", BEHIND)],
      shots=[solo(0, "kg", 0.54, 4, 0, amount=0.16)], sfx=[["zt_ask", 0.3, 0.45]]),
    # 40 기계: 저희가요. / 저희가, 안에 있어요.
    C("zt_c_horn", PD, "zt_plaza", text="저희가요.", sfx=[["zt_horn", 0.0, 0.5]]),
    K({"hs": [0.0, 4.8, 0], "k1": [2.9, 2.8, 15], "nu": [-2.9, 2.6, 345]}, CG, [FULL(0.0, 3.6, 0.0, 8.6, 8.2)], text="저희가, 안에 있어요.",
      do=[*fcs("excited", "hs", "k1", "nu"), *ramp("hs", STILL, OPENS, "w0", 0.0), ps("k1", TALKH), ps("nu", TALKH)],
      shots=V(0.68, 3), sfx=[["zt_truth", 0.0, 0.45]]),
    # 41 기계가 말한, / 단 하나의, 정답이었다.
    Z({"kg": [0.0, 4.4, 0], "v1": [3.1, 2.4, 15], "v2": [-3.1, 2.4, 345]}, PD, [crowd("zt_crowd_gasp", y=-1.4), FULL(0.0, 3.2, 0.0, 9.0, 8.2)], mach=None, text="기계가 말한,",
      do=[*fcs("shock", "kg", "v1", "v2"), *st("kg"), ps("v1", HANDS_LOOK | {"head.nod": 0}), ps("v2", TALKH)],
      shots=V(0.70, 3, 54), sfx=[["zt_gasp", 0.0, 0.6]]),
    K({"hs": [0.0, 5.0, 0]}, CG, text="단 하나의, 정답이었다.",
      do=[fc("hs", "proud"), *ramp("hs", STILL, FIST, "w1", 0.0)],
      shots=[solo(0, "hs", 0.54, 4, -2, amount=0.16)], sfx=[["zt_star", 0.3, 0.55], ["zt_warm", 0.3, 0.45]]),
    # 42 기계 문이 열리고, / 아이들이, 쏟아져 나왔다.
    Z({}, PD, [P("zt_burst", 0.0, -10.5, 5.4, name="bu", scale=1.65), FULL(0.0, -4.6, -1.0, 9.6, 11.6)], mach="zt_mach_open", text="기계 문이 열리고,",
      shots=V(0.80, 2, 53), sfx=[["zt_open", 0.0, 0.65]]),
    Z({"hs": [0.0, -0.4, 0], "k1": [2.4, -1.2, 10], "k3": [-2.4, -1.2, 350], "k2": [1.2, -3.2, 0], "k4": [-1.2, -3.2, 0]}, PD, [FULL(0.0, 2.6, 0.0, 9.6, 9.8)], mach="zt_mach_open", mdelay=-3.0, text="아이들이, 쏟아져 나왔다.",
      do=[*fcs("joy", "hs", "k1", "k3"), *fcs("cheer", "k2", "k4"), run("hs", 0.0, 3.4, 0.0, pace=0.6, stop=False), run("k1", 3.0, 1.8, 0.0, pace=0.6, stop=False), run("k3", -3.0, 1.8, 0.0, pace=0.6, stop=False), run("k2", 1.5, -0.4, 0.0, pace=0.6, stop=False), run("k4", -1.4, 1.2, 0.0, pace=0.6, stop=False)],
      shots=V(0.70, 5, 54), sfx=[["zt_run", 0.0, 0.6], ["zt_clap", 0.2, 0.5]]),
    # 43 탑 주인: 너희, 도대체 언제, 짠 거냐.
    Z({"tj": [0.0, 4.4, 0]}, PD, [P("vt_hit", 0.0, 1.0, 3.8, name="ht")],
      do=[fc("tj", "rage"), *shake("tj", YELL1, YELL2, 0.0, 8, 0.3)],
      shots=[solo(0, "tj", 0.48, -4, 0, amount=0.14)], sfx=[["zt_stomp", 0.0, 0.55], ["zt_steam", 0.4, 0.45]]),
    # 44 탑 주인은, 몰랐다. / 시험지를, 누가 채점하는지.
    Z({"tj": [0.0, 4.2, 0]}, PD, [P("vt_q", 0.0, 4.0, 6.8, name="q", delay=0.2)], text="하지만 그는, 몰랐다.",
      do=[fc("tj", "dizzy"), *ramp("tj", STILL, SHRUG_S, "w0", 0.0)],
      shots=[solo(0, "tj", 0.44, 4, 0)], sfx=[["zt_boing", 0.0, 0.4]]),
    K({"nu": [0.0, 4.6, 0]}, CD, [P("zt_paper", 0.0, 0.4, 0.0, name="pp")], text="시험지를, 누가 채점하는지.",
      do=[fc("nu", "determined"), hold("nu", "zt_hpencil", 0), *shake("nu", PENH, {**PENH, "rarm.swing": 66, "rarm.raise": 2, "head.nod": 8}, 0.0, 8, 0.28)],
      shots=[solo(0, "nu", 0.48, -4, 0, amount=0.14)], sfx=[["zt_pencil", 0.0, 0.55]]),
    # 45 빨간 줄 끝의, 작은 별. / 우리 누나의, 표시였다.
    C("zt_c_mark", CG, "zt_core", text="빨간 줄 끝의, 작은 별.", sfx=[["zt_slash", 0.05, 0.6], ["zt_star", 0.45, 0.65]]),
    K({"nu": [0.0, 5.0, 0]}, CG, [P("zt_stars", 0.0, 3.0, 1.0, name="ss")], text="우리 누나의, 표시였다.",
      do=[fc("nu", "wink"), hold("nu", "zt_hpencil", 0), ps("nu", PENH)],
      shots=[solo(0, "nu", 0.54, 4, 0, amount=0.14)], sfx=[["zt_warm", 0.0, 0.5]]),
    # 46 그래서 나는, 틀린 답으로, / 편지를 썼다.
    H({"hs": [0.0, 3.2, 0]}, HW, [desk(0.0, 3.2), FULL(0.0, 4.0, 0.0, 6.4, 6.4)], text="그래서 나는, 틀린 답으로,",
      do=[fc("hs", "smug"), hold("hs", "zt_hpencil", 0), *shake("hs", {**WRITE, "head.nod": 0, "torso.pitch": 6}, {**WRITE, "rarm.raise": 2, "head.nod": 2, "torso.pitch": 6}, 0.0, 8, 0.28)],
      shots=V(0.68, 4, 52), sfx=[["zt_pencil", 0.0, 0.6]]),
    H({"hs": [0.0, 4.8, 0]}, HW, [P("zt_stars", 0.0, 2.8, 1.0, name="ss")], text="편지를 썼다.",
      do=[fc("hs", "smile"), hold("hs", "zt_hsheet0", 0), ps("hs", SHEET)],
      shots=[solo(0, "hs", 0.50, -4, 0, amount=0.14)], sfx=[["zt_letter", 0.0, 0.55]]),
    # 47 틀린 번호를 이으면, / 우리 둘만 아는, 글자가 된다.
    C("zt_c_code", HW, text="틀린 번호를 이으면,", sfx=[["zt_code", 0.0, 0.6]]),
    R({"hs": [2.2, 4.2, 18], "nu": [-2.2, 3.6, 342]}, props=[FULL(0.0, 3.8, 0.0, 7.4, 7.8)], text="우리 둘만 아는, 글자가 된다.",
      do=[*fcs("happy", "hs", "nu"), ps("hs", HUSHL), ps("nu", {**HUSHL, "rarm.swing": 100})],
      shots=V(0.68, 3, 52), sfx=[["zt_warm", 0.0, 0.5]]),
    # 48 누나: 임금님이 오면, / 다 같이, 틀리자.
    K({"nu": [0.0, 4.6, 0], "k1": [2.9, 2.6, 25], "k4": [-2.9, 2.6, 335]}, CD, [FULL(0.0, 3.4, 0.0, 8.6, 8.4)], kids=False, text="임금님이 오면,",
      do=[fc("nu", "whisper"), ps("nu", HUSHL), *fcs("awe", "k1", "k4"), *st("k1", "k4")],
      shots=V(0.68, 3), sfx=[["zt_think", 0.0, 0.45]]),
    K({"nu": [0.0, 4.9, 0]}, CG, text="다 같이, 틀리자.",
      do=[fc("nu", "determined"), *ramp("nu", STILL, FIST, "w0", 0.0)],
      shots=[solo(0, "nu", 0.54, 4, -2, amount=0.16)], sfx=[["zt_truth", 0.0, 0.5]]),
    # 49 내 영점은, 전부, / 누나에게 보낸, 편지였다.
    C("zt_c_sheet0", HW, text="내 영점은, 전부,", delay=-0.7, sfx=[["zt_heart", 0.2, 0.5]]),
    Z({"hs": [2.2, 4.4, 18], "nu": [-2.2, 3.8, 342]}, PG, [FULL(0.0, 4.0, 0.0, 7.4, 7.8)], text="누나에게 보낸, 편지였다.",
      do=[*fcs("tearsmile", "hs", "nu"), *ramp("hs", STILL, HEARTH, "w0", 0.0), *ramp("nu", STILL, HEARTH, "w0", 0.1)],
      shots=V(0.68, 3, 52), sfx=[["zt_warm", 0.0, 0.55], ["zt_heart", 0.6, 0.4]]),
    # 50 그날 황금 엘리베이터가, / 처음으로, 모두를 태우고 내려왔다.
    C("zt_c_down", PG, "zt_plaza", text="그날 황금 엘리베이터가,", sfx=[["zt_lift_go", 0.0, 0.5]], **TOWER),
    H({"k1": [2.0, -3.4, 0], "k2": [0.0, -2.2, 0], "k3": [-2.0, -3.4, 0]}, HW, [FULL(0.0, 1.4, 0.0, 9.2, 9.4)], lift="zt_lift_open", ldelay=-2.0, text="처음으로, 모두를 태우고 내려왔다.",
      do=[*fcs("joy", "k1", "k2", "k3"), run("k1", 2.8, 0.6, 0.0, pace=0.5, stop=False), run("k2", 0.0, 2.2, 0.0, pace=0.5, stop=False), run("k3", -2.8, 0.6, 0.0, pace=0.5, stop=False)],
      shots=V(0.68, 5, 54), sfx=[["zt_lift_ding", 0.0, 0.6], ["zt_run", 0.2, 0.5], ["zt_clap", 0.8, 0.5]]),
    # 51 보미: 해솔아, 미안해. / 그래서, 말린 거구나.
    H({"bm": [0.0, 4.9, 0]}, HW, text="해솔아, 미안해.",
      do=[fc("bm", "teary"), ps("bm", PRAY)],
      shots=[solo(0, "bm", 0.54, 4, 0, amount=0.12)], sfx=[["zt_heart", 0.0, 0.45]]),
    H({"bm": [2.2, 3.8, 18], "hs": [-2.2, 4.4, 342]}, HW, [FULL(0.0, 4.0, 0.0, 7.6, 7.6)], text="그래서, 말린 거구나.",
      do=[fc("bm", "tearsmile"), ps("bm", HEARTH), fc("hs", "smile"), *ramp("hs", STILL, {"rarm.swing": 60, "rarm.raise": 50}, "w1", 0.0)],
      shots=V(0.68, 3, 52), sfx=[["zt_warm", 0.0, 0.5]]),
    # 52 누나: 해솔아. 그런데 너, / 오십칠 번은, / 진짜 몰라서 틀렸지?
    H({"nu": [0.0, 4.8, 0]}, HW, text="해솔아. 그런데 너,",
      do=[fc("nu", "suspicious"), hold("nu", "zt_hsheet0", 0), ps("nu", SHEET)],
      shots=[solo(0, "nu", 0.50, 4, 0, amount=0.12)], sfx=[["zt_think", 0.0, 0.5]]),
    C("zt_c_57", HW, text="오십칠 번은,", sfx=[["zt_star", 0.1, 0.5]]),
    H({"nu": [0.0, 5.0, 0]}, HW, text="진짜 몰라서 틀렸지?",
      do=[fc("nu", "smug"), ps("nu", {**ARMS_X, "torso.pitch": 4, "head.nod": 2})],
      shots=[solo(0, "nu", 0.56, -4, 0, amount=0.14)], sfx=[["zt_ask", 0.4, 0.5]]),
    # 53 들켰다.
    H({"hs": [0.0, 4.8, 0], "nu": [-3.0, 2.4, 345], "bm": [3.0, 2.4, 15]}, HW, [P("yr_sweat", 0.0, 4.8, 3.9, name="sw"), FULL(0.0, 3.8, 0.0, 8.6, 8.0)],
      do=[fc("hs", "shock"), fc("hs", "flustered", 0.9), fc("hs", "laugh", 2.2), ps("hs", STILL), *fcs("laugh", "nu", "bm"), ps("nu", TALKH), ps("bm", TALKH)],
      shots=V(0.68, 3), sfx=[["zt_boing", 0.0, 0.55], ["zt_end", 0.9, 0.55]]),
]
