# -*- coding: utf-8 -*-
# 38편 (죽은 척만 하는 최강 헌터) 장면 연출. build_clip.py 가 exec 로 읽음. 추모관 jj_hall, 들판 jj_field, 협회장 방 jj_office, 회상 무대 jj_trick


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


CZ = {"jj_c_stop": -1.2, "jj_c_beat": -1.2, "jj_c_ear": 0.6, "jj_c_pud1": -2.8, "jj_c_label": -1.9, "jj_c_onion": -2.6, "jj_c_shoes": -3.2, "jj_c_shoeL": -3.2, "jj_c_shoeR": -3.2, "jj_c_tear": 0.6}      # 자막 위로 올림


def close(prop, name="cl", w=6.9, h=6.0, z=0.0, size=0.56, el=2, delay=None, **kw):
    """클로즈업 소품 하나와 카메라."""
    z = CZ.get(prop, z)
    if prop.startswith("jj_c_shoe"):
        size = 0.45                # 빨간 구두 앞코가 화면 밖으로 나가지 않게
    return dict(props=[P(prop, 0.0, 5.0, 0.0, name=name, **({} if delay is None else {"delay": delay})), mk("cv", 0.0, 5.0, z, w, h)], shots=[vshot(0, size=size, el=el, **kw)])



# ---- 38편 자세와 자리
DEADP = {"arms.swing": (62, 62), "arms.raise": (-48, -48)}
LIEP = {"arms.swing": (45, 45), "arms.raise": (-32, -32)}                                 # 두 손을 가슴에 모음
LEANIN = {"torso.pitch": 12, "head.nod": 12, "arms.swing": (16, 16), "arms.raise": (8, 8)}  # 관을 들여다봄
FLOWER = {"rarm.swing": 70, "rarm.raise": -12, "larm.swing": 8, "head.nod": 8}
DODGEL = {"torso.roll": 16, "arms.swing": (36, 36), "arms.raise": (34, 34), "lleg.swing": 16, "rleg.swing": -12}
DODGER = {"torso.roll": -16, "arms.swing": (36, 36), "arms.raise": (34, 34), "lleg.swing": -12, "rleg.swing": 16}
CASTL = {"rarm.swing": 96, "rarm.raise": 10, "larm.swing": 30, "larm.raise": 20, "torso.pitch": 4}
EMPTY = {"arms.swing": (34, 34), "arms.raise": (26, 26), "head.nod": 8}
COFLIE = (0.2, 0.0, 1.72, 90.0)         # 관에 눕는 자리 x, y, z, yaw (관 창 README)
COFSIT = (0.9, 0.0, 0, -0.1)             # 관에서 일어나 앉은 자리 x, y, yaw, 내려가는 깊이
COF = lambda k="", **kw: P("jj_cof" + k, 0.0, kw.pop("y", 0.0), 0.0, name=kw.pop("name", "cof"), **kw)
G3 = {"mr": [2.9, 5.2, 0], "gs": [0.0, 3.6, 0], "tr": [-2.6, 5.6, 0]}
G3B = {"mr": [4.4, -3.0, 0], "gs": [0.0, -4.0, 0], "tr": [-3.4, -2.8, 0, -1.6]}               # 관 뒤에 선 세 사람 (토리는 발판 위)
WIDE = FULL(0.0, -1.0, -3.4, 10.6, 11.0)
CIN = P("jj_cof_in", 0.0, 3.9, 0.0, name="ci")


def lying(who="dj", f="sleep", p=LIEP):
    x, y, z, yaw = COFLIE
    return [dict(who=who, do="lie", x=x, y=y, z=z, yaw=yaw, at=-1.0), fc(who, f), pose(who, p, 0, keep=True)]


def inside(f="sleep", size=0.60, az=0, amount=0.08, who="dj", **kw):
    """위에서 내려다본 관 속: 세운 배경판 앞에 두 손을 모으고 섬."""
    return dict(place={who: [0.0, 5.2, 0, -1.3]}, do=[fc(who, f), pose(who, DEADP, 0, keep=True)] + kw.pop("do", []),
                props=[CIN] + kw.pop("props", []), shots=[solo(0, who, size, az, 0, amount=amount)])


def peek(who, f, p=LEANIN, up=-1.9, **kw):
    """관 속에서 올려다본 손님."""
    return dict(place={who: [0.0, 4.2, 0, up]}, do=[fc(who, f), pose(who, p, 0, keep=True)] + kw.pop("do", []),
                props=[P("jj_cof_rim", 0.0, 6.6, 1.1, name="rim")] + kw.pop("props", []) + [FULL(0.0, 6.2, -0.7, 6.6, 10.8)],
                shots=[vshot(0, size=0.92, el=0, fov=50)])


def BB(set_, d, **kw):
    d = dict(d)
    pl = d.pop("place", {})
    return B(set_, pl, **{**d, **kw})


BEATS = [
    # 1 나는 지금, / 내 장례식에, 누워 있다.
    BB(HA, inside(size=0.52), look=DAY, text="나는 지금,",
       sfx=[["jj_bell", 0.0, 0.5], ["jj_hush", 0.0, 0.3]]),
    B(HA, {"dj": [0, 0, 0], "g1": [4.3, -3.2, 0], "g2": [1.5, -3.8, 0], "g4": [-1.5, -3.8, 0], "g3": [-4.3, -3.2, 0]}, look=DAY, text="내 장례식에, 누워 있다.",
      do=[*lying(), *fcs("calm_sad", "g1", "g2", "g3", "g4"), *[pose(w, SAD, 0, keep=True) for w in ("g1", "g2", "g3", "g4")]],
      props=[COF(), P("jj_petals", 0.0, -6.0, 0.0, name="pt"), WIDE],
      shots=[vshot(0, size=0.72, el=14, fov=56)],
      sfx=[["jj_hush", 0.0, 0.4]]),
    # 2 벌써, / 마흔일곱 번째다.
    B(HA, {}, look=DAY, **close("jj_c_47"), sfx=[["jj_comic", "w1", 0.4], ["jj_page", 0.0, 0.5]]),
    # 3 헌터는 누구나, / 능력이 하나씩 있다. / 누구는 불, / 누구는 번개.
    B(FI, {"mr": [2.6, 3.0, 12], "gs": [0.0, 1.2, 0], "tr": [-2.6, 3.6, 350], "g3": [4.4, 0.0, 8], "g2": [-4.4, 0.0, 352]}, look=FDAY, text="헌터는 누구나, 능력이 하나씩 있다.",
      do=[*fcs("excited", "tr", "g2"), *fcs("proud", "mr", "gs", "g3"), pose("mr", ARMS_X, 0, keep=True), pose("gs", ARMS_X, 0, keep=True), *still("tr", "g3", "g2")],
      props=[FULL(0.0, 0.0, 0.0, 11.0, 11.5)],
      shots=[vshot(0, size=0.62, el=4, fov=56)],
      sfx=[["jj_fanfare", 0.0, 0.5], ["jj_wind", 0.0, 0.3]]),
    B(FI, {"g3": [1.5, 4.2, 330]}, look=FDAY, text="누구는 불,",
      do=[fc("g3", "determined"), pose("g3", CASTL, 0, keep=True)],
      props=[P("jj_fire", -0.45, 5.6, 2.8, name="fi", scale=0.6), FULL(0.0, 4.6, 0.6, 6.6, 6.0)],
      shots=[vshot(0, size=0.62, el=1, fov=52)],
      sfx=[["jj_fire", 0.0, 0.6]]),
    B(FI, {"mr": [1.6, 4.0, 340]}, look=FDAY, text="누구는 번개.",
      do=[fc("mr", "smug"), pose("mr", {"rarm.swing": 20, "rarm.raise": 60, "larm.swing": 6}, 0, keep=True)],
      props=[P("jj_bolt", -2.0, 1.0, 0.0, name="bo"), P("jj_bolt", -2.6, 0.4, 0.0, name="bo2", delay=0.6), FULL(0.0, 3.4, 0.0, 8.0, 7.6)],
      shots=[vshot(0, size=0.62, el=1, fov=54)],
      sfx=[["jj_bolt", 0.0, 0.6]]),
    # 4 내 이름은 단잠. / 내 능력은, / 완벽하게, 죽은 척하기.
    B(FI, {"dj": [0.0, 5.4, 0]}, look=FDAY, text="내 이름은 단잠.",
      do=[fc("dj", "smile"), pose("dj", TALKH, 0, keep=True)],
      shots=[solo(0, "dj", 0.54, -4, 0, amount=0.12)],
      sfx=[["jj_pop", 0.0, 0.4], ["jj_birds", 0.0, 0.25]]),
    B(FI, {"dj": [0.0, 5.2, 0]}, look=FDAY, text="내 능력은,",
      do=[fc("dj", "determined"), *ramp("dj", TALKH, FIST, "w0", 0.0)],
      props=[P("jj_flash", 0.0, -1.0, 2.6, name="fl")],
      shots=[solo(0, "dj", 0.46, 4, -3, amount=0.14)],
      sfx=[["jj_rise", 0.0, 0.45]]),
    BB(HA, inside(size=0.62), look=DAY, text="완벽하게, 죽은 척하기.",
       sfx=[["jj_flop", 0.0, 0.6], ["jj_comic", "w1", 0.45]]),
    # 5 숨도, 심장도, 딱 멈춘다. / 대신, 귀는 열려 있다.
    B(TR, {}, look=TBLUE, text="숨도, 심장도, 딱 멈춘다.", **close("jj_c_stop"),
      sfx=[["jj_heart", 0.0, 0.5], ["jj_stop", 0.6, 0.6]]),
    B(TR, {}, look=TBLUE, text="대신, 귀는 열려 있다.", **close("jj_c_ear"),
      sfx=[["jj_ding", 0.0, 0.45], ["jj_pop", "w1", 0.4]]),
    # 6 사람들은, 죽은 사람 앞에서, / 꼭 비밀을 말한다.
    B(HA, {"dj": [0, 0, 0], "g1": [-2.6, 3.6, 184]}, look=DAY, text="사람들은, 죽은 사람 앞에서,",
      do=[*lying(), pose("g1", LEANIN, 0, keep=True)],
      props=[COF(), FULL(0.0, 0.6, 0.0, 8.8, 8.0)],
      shots=[vshot(0, size=0.62, el=16, fov=54)],
      sfx=[["jj_hush", 0.0, 0.4]]),
    BB(HA, peek("g1", "whisper", {**LEANIN, "rarm.swing": 118, "rarm.raise": -34}), look=DAY, text="꼭 비밀을 말한다.",
       sfx=[["jj_low", 0.0, 0.4]]),
    # 7 그렇게 관 속에서, / 범인을, 마흔여섯 명이나 잡았다.
    B(HA, {"dj": [*COFSIT], "g2": [3.6, 3.6, 150], "g4": [-3.6, 3.6, 210]}, look=DAY, text="그렇게 관 속에서,",
      do=[fc("dj", "smug"), pose("dj", {**POINT, "head.nod": 0, "rarm.raise": 26}, 0, keep=True), *[pose(w, SPREAD, 0, keep=True) for w in ("g2", "g4")]],
      props=[COF("_sit"), P("jj_flash", 0.0, -3.0, 0.0, name="fl"), FULL(0.0, 0.8, 0.0, 9.4, 8.6)],
      shots=[vshot(0, size=0.62, el=7, fov=54)],
      sfx=[["jj_boom", 0.0, 0.5], ["jj_comic", 0.3, 0.4]]),
    B(TR, {}, look=TBLUE, text="범인을, 마흔여섯 명이나 잡았다.",
      props=[P("jj_wall46", 0.0, 5.0, 0.0, name="wl"), mk("cv", 0.0, 5.0, -2.6, 7.2, 9.6)],
      shots=[vshot(0, size=0.66, el=0)],
      sfx=[["jj_stamps", 0.0, 0.6], ["jj_ding", "w3", 0.4]]),
    # 8 단, 깨어나는 방법은, 딱 하나. / 누군가, 진심으로, / 울어 줘야 한다.
    BB(HA, inside(size=0.56), look=DAY, text="단, 깨어나는 방법은, 딱 하나.",
       sfx=[["jj_low", 0.0, 0.4], ["jj_ding", "w3", 0.4]]),
    BB(HA, peek("hj", "teary", {**LEANIN, "rarm.swing": 60, "rarm.raise": -36}), look=DAY, text="누군가, 진심으로,",
       sfx=[["jj_warm", 0.0, 0.4]]),
    B(TR, {}, look=TBLUE, text="울어 줘야 한다.", **close("jj_c_tear"),
      sfx=[["jj_tear", 0.5, 0.65]]),
    # 9 그건 늘, / 협회장님이, 해 주셨다.
    B(HA, {"dj": [*COFSIT], "hj": [-3.0, 3.5, 330]}, look=DAWN,
      do=[fc("dj", "smile"), pose("dj", OFFER, 0, keep=True), fc("hj", "tearsmile"), hold("hj", "jj_hkerchief", 0), pose("hj", {"rarm.swing": 70, "rarm.raise": -30, "larm.swing": 10, "head.nod": 6}, 0, keep=True)],
      props=[COF("_sit"), FULL(-0.8, 1.2, 0.0, 8.0, 7.4)],
      shots=[vshot(0, size=0.62, el=6, fov=52)],
      sfx=[["jj_warm", 0.0, 0.5], ["jj_birds", 0.0, 0.2]]),
    # 10 협회장: 단잠아. / 이번 범인은, 능력 도둑이란다.
    B(OF, {"hj": [2.1, 3.8, 14], "dj": [-2.3, 4.6, 340]}, look=OEVE,
      do=[fc("hj", "determined"), fc("dj", "suspicious"), pose("hj", OFFER, 0, keep=True), *still("dj")],
      shots=[duo(0, ["hj", "dj"], 0.40, 0, 3)],
      sfx=[["jj_low", "w2", 0.45]]),
    # 11 협회장: 심장이 멈춘 헌터에게, / 죄를 말하면, / 능력을 훔칠 수 있지.
    B(TR, {}, look=TRED, text="심장이 멈춘 헌터에게,", **close("jj_c_stop"),
      sfx=[["jj_stop", 0.5, 0.55], ["jj_drone", 0.0, 0.35]]),
    B(OF, {"hj": [0.0, 5.2, 0]}, look=OEVE, text="죄를 말하면,",
      do=[fc("hj", "whisper"), pose("hj", HUSH, 0, keep=True)],
      shots=[solo(0, "hj", 0.62, -4, 0)],
      sfx=[["jj_low", 0.0, 0.45]]),
    B(TR, {}, look=TRED, text="능력을 훔칠 수 있지.",
      props=[P("jj_orb", 0.0, 5.0, 3.2, name="ob", scale=3.2), mk("cv", 0.0, 5.0, 0.4, 5.6, 5.6)],
      shots=[vshot(0, size=0.60, el=1)],
      sfx=[["jj_steal", 0.0, 0.5], ["jj_orb", 0.0, 0.4]]),
    # 12 단잠: 그럼, / 제 장례식에, 꼭 오겠네요.
    B(OF, {"dj": [0.0, 5.4, 0]}, look=OEVE,
      do=[fc("dj", "awe"), fc("dj", "smug", "w1"), *ramp("dj", STILL, {"rarm.swing": 40, "rarm.raise": 30, "larm.swing": 6, "head.tilt": 6}, "w1", 0.0)],
      shots=[solo(0, "dj", 0.54, 4, 0, amount=0.14)],
      sfx=[["jj_ding", 0.0, 0.4]]),
    # 13 첫 번째 손님. / 번개 검객, 마루.
    B(HA, {"mr": [0.0, 1.0, 0]}, look=DAY, text="첫 번째 손님.",
      do=[stroll("mr", 0.0, 4.6, pace=0.7), hold("mr", "jj_hflower", 0), fc("mr", "neutral")],
      props=[FULL(0.0, 1.0, 0.0, 9.0, 10.0)],
      shots=[vshot(0, size=0.62, el=3, fov=54)],
      sfx=[["jj_bell", 0.0, 0.45]]),
    B(HA, {"mr": [0.0, 5.0, 0]}, look=DAY, text="번개 검객, 마루.",
      do=[fc("mr", "determined"), hold("mr", "jj_hflower", 0), pose("mr", FLOWER, 0, keep=True)],
      shots=[solo(0, "mr", 0.52, -4, -2, amount=0.14)],
      sfx=[["jj_bolt", 0.0, 0.3]]),
    # 14 마루: 단잠아. / 네 푸딩, 내가 먹었다.
    BB(HA, peek("mr", "calm_sad", {**LEANIN, "arms.swing": (60, 60), "arms.raise": (-28, -28)}, do=[fc("mr", "teary", "w1")]), look=DAY,
       sfx=[["jj_hush", 0.0, 0.35], ["jj_comic", "w3", 0.5]]),
    # 15 두 번째. / 요리사 헌터, 곰솥.
    B(HA, {"gs": [0.0, 4.6, 0]}, look=DAY,
      do=[fc("gs", "calm_sad"), hold("gs", "jj_hladle", 0), pose("gs", {"rarm.swing": 62, "rarm.raise": 14, "larm.swing": 8, "head.nod": 6}, 0, keep=True)],
      shots=[solo(0, "gs", 0.48, 4, 0)],
      sfx=[["jj_bell", 0.0, 0.45]]),
    # 16 곰솥: 그 푸딩, 사실, / 내가 먼저, 한입 먹었어.
    BB(HA, peek("gs", "flustered", up=-1.0), look=DAY, text="그 푸딩, 사실,",
       sfx=[["jj_low", 0.0, 0.35]]),
    B(TR, {}, look=TBLUE, text="내가 먼저, 한입 먹었어.", **close("jj_c_pud1"),
      sfx=[["jj_eat", 0.0, 0.55], ["jj_pud", 0.4, 0.5], ["jj_comic", "w3", 0.35]]),
    # 17 세 번째. / 꼬마 기록원, 토리.
    B(HA, {"tr": [0.0, 5.8, 0]}, look=DAY,
      do=[fc("tr", "calm_sad"), hold("tr", "jj_hbook", 0), pose("tr", NOTE, 0, keep=True)],
      shots=[solo(0, "tr", 0.50, -4, 2, fov=54)],
      sfx=[["jj_bell", 0.0, 0.45], ["jj_page", "w1", 0.4]]),
    # 18 토리: 그 푸딩, / 유통기한, 지난 거였어요.
    BB(HA, peek("tr", "worried", up=-3.2), look=DAY, text="그 푸딩,",
       sfx=[["jj_low", 0.0, 0.35]]),
    B(TR, {}, look=TBLUE, text="유통기한, 지난 거였어요.", **close("jj_c_label"),
      sfx=[["jj_stinger", 0.0, 0.4], ["jj_comic", "w1", 0.45]]),
    # 19 범인은, 없었다. / 푸딩 도둑만, 있었다.
    BB(HA, inside(f="sulky", size=0.62), look=DAY, text="범인은, 없었다.",
       sfx=[["jj_fail", 0.0, 0.5]]),
    B(HA, {**G3B, "dj": [0, 0, 0]}, look=DAY, text="푸딩 도둑만, 있었다.",
      do=[*lying(), fc("mr", "sulky"), fc("gs", "dizzy"), fc("tr", "flustered"), pose("gs", BELLY0, 0, keep=True), pose("mr", BELLY0, 0, keep=True), *still("tr")],
      props=[COF(), FULL(0.0, -1.0, 0.0, 10.0, 9.0)],
      shots=[vshot(0, size=0.62, el=14, fov=54)],
      sfx=[["jj_comic", 0.0, 0.5]]),
    # 20 그날 밤. / 또각, 또각. / 발소리가, 다가왔다.
    B(HA, {"dj": [0, 0, 0]}, look=NIGHT, text="그날 밤.",
      do=[*lying()], props=[COF(), WIDE],
      shots=[vshot(0, size=0.72, el=14, fov=56)],
      sfx=[["jj_night", 0.0, 0.4]]),
    B(HA, {}, look=NIGHT, text="또각, 또각.", **close("jj_c_shoes"),
      sfx=[["jj_stepl", 0.42, 0.65], ["jj_stepr", 1.42, 0.65]]),
    BB(HA, inside(size=0.66, do=[fc("dj", "sleep")]), look=NIGHT, text="발소리가, 다가왔다.",
       sfx=[["jj_step2", 0.0, 0.55], ["jj_drone", 0.0, 0.35]]),
    # 21 협회장님이다. / 드디어, 울어 주러, 오셨구나.
    B(HA, {"hj": [0.0, 4.8, 0]}, look=NIGHT, text="협회장님이다.",
      do=[fc("hj", "neutral"), *still("hj")],
      shots=[solo(0, "hj", 0.46, 4, -2, amount=0.12)],
      sfx=[["jj_low", 0.0, 0.4]]),
    BB(HA, inside(f="relief", size=0.60), look=NIGHT, text="드디어, 울어 주러, 오셨구나.",
       sfx=[["jj_warm", 0.0, 0.45]]),
    # 22 협회장: 단잠아. / 다, 듣고 있지?
    BB(HA, peek("hj", "smile", do=[fc("hj", "neutral", "w1"), look("hj", 0, 6, "w1")]), look=NIGHT,
       sfx=[["jj_hush", 0.0, 0.35], ["jj_stinger", "w1", 0.5]]),
    # 23 협회장: 능력 도둑은, / 나란다.
    BB(HA, peek("hj", "smug", LEANIN), look=NIGHT, text="능력 도둑은,",
       sfx=[["jj_drone", 0.0, 0.5]]),
    B(HA, {"hj": [0.0, 4.6, 0]}, look=NIGHT, text="나란다.",
      do=[fc("hj", "smug"), pose("hj", {"arms.swing": (20, 20), "arms.raise": (62, 62), "head.nod": -4}, 0, keep=True)],
      props=[P("jj_orbs", 0.0, 4.6, 1.2, name="os"), FULL(0.0, 4.6, 0.6, 7.6, 7.0)],
      shots=[vshot(0, size=0.62, el=-2, fov=52)],
      sfx=[["jj_boom", 0.0, 0.6], ["jj_stinger", 0.1, 0.5]]),
    # 24 소름이 돋았다. / 죽은 척이라, / 돋을 수는, 없었지만.
    BB(HA, inside(f="shock", size=0.84, amount=0.14), look=NIGHT, text="소름이 돋았다.",
       sfx=[["jj_stinger", 0.0, 0.5]]),
    BB(HA, inside(f="sleep", size=0.66), look=NIGHT, text="죽은 척이라, 돋을 수는, 없었지만.",
       sfx=[["jj_comic", "w1", 0.45]]),
    # 25 협회장: 이번엔, 안 울 거야. / 푹, 자렴.
    BB(HA, peek("hj", "neutral"), look=NIGHT, text="이번엔, 안 울 거야.",
       sfx=[["jj_drone", 0.0, 0.45]]),
    B(HA, {"dj": [0, 0, 0], "hj": [-3.0, -2.8, 0]}, look=NIGHT, text="푹, 자렴.",
      do=[*lying(p={"arms.swing": (10, 10), "arms.raise": (0, 0)}), fc("hj", "smile"), pose("hj", OFFER, 0, keep=True)],
      props=[COF(), P("jj_cof_lid", 0.0, 0.0, 0.0, name="lid"), FULL(0.0, -0.4, 0.0, 9.4, 8.4)],
      shots=[vshot(0, size=0.62, el=12, fov=54)],
      sfx=[["jj_lid", 0.0, 0.65]]),
    # 26 협회장님이 안 울면, / 나는, 영원히, 못 일어난다.
    B(HA, {}, look=NIGHT, text="협회장님이 안 울면,",
      props=[COF("_shut"), WIDE],
      shots=[vshot(0, size=0.72, el=14, fov=56)],
      sfx=[["jj_hush", 0.0, 0.4]]),
    BB(HA, inside(f="calm_sad", size=0.72, amount=0.16), look=NIGHT, text="나는, 영원히, 못 일어난다.",
       sfx=[["jj_low", 0.0, 0.5], ["jj_drone", 0.0, 0.4]]),
    # 27 협회장: 이제 그 능력도, / 내 거란다.
    B(HA, {"hj": [0.0, 4.6, 0]}, look=NIGHT,
      do=[fc("hj", "determined"), fc("hj", "smug", "w3"), *ramp("hj", STILL, {"rarm.swing": 96, "rarm.raise": 6, "larm.swing": 10, "head.nod": -4}, "w1", 0.0)],
      shots=[solo(0, "hj", 0.54, -4, -3, amount=0.14)],
      sfx=[["jj_rise", 0.0, 0.5]]),
    # 28 내 능력이, 빠져나갔다. / 그런데, 그 순간.
    BB(HA, inside(size=0.50, props=[P("jj_orb_out", -1.35, 6.4, 3.3, name="oo", scale=0.72)]), look=NIGHT, text="내 능력이, 빠져나갔다.",
       sfx=[["jj_steal", 0.0, 0.65]]),
    B(TR, {}, look=TRED, text="그런데, 그 순간.", **close("jj_c_stop", delay=-1.5),
      sfx=[["jj_hush", 0.0, 0.4]]),
    # 29 쿵. / 심장이, 뛰었다.
    B(TR, {}, look=TBLUE, text="쿵. 심장이, 뛰었다.", **close("jj_c_beat"),
      sfx=[["jj_beat", 0.2, 0.75], ["jj_heart", 1.1, 0.5]]),
    # 30 능력을 뺏겼으니까. / 이제 나는, / 죽은 척을, 못 한다.
    BB(HA, inside(f="awe", size=0.70, amount=0.14), look=NIGHT, text="능력을 뺏겼으니까.",
       sfx=[["jj_truth", 0.0, 0.5]]),
    BB(HA, inside(f="determined", size=0.84, amount=0.16), look=NIGHT, text="이제 나는, 죽은 척을, 못 한다.",
       sfx=[["jj_rise", 0.0, 0.55]]),
    # 31 단잠: 협회장님. / 다, 들었어요.
    B(HA, {"dj": [*COFSIT], "hj": [-3.3, 3.6, 215]}, look=FIGHT, text="협회장님.",
      do=[fc("dj", "determined"), pose("dj", {**POINT, "head.nod": 0, "rarm.raise": 30}, 0, keep=True), pose("hj", SPREAD, 0, keep=True)],
      props=[COF("_sit"), P("jj_flash", 0.0, -3.0, 0.0, name="fl"), FULL(-0.9, 0.8, -0.2, 9.8, 9.3)],
      shots=[vshot(0, size=0.62, el=5, fov=54)],
      sfx=[["jj_boom", 0.0, 0.7]]),
    B(HA, {"dj": [*COFSIT]}, look=FIGHT, text="다, 들었어요.",
      do=[fc("dj", "smug"), pose("dj", {"rarm.swing": 128, "rarm.raise": 16, "larm.swing": 20}, 0, keep=True)],
      props=[COF("_sit")],
      shots=[solo(0, "dj", 0.54, 4, 0, amount=0.14)],
      sfx=[["jj_ding", 0.0, 0.5]]),
    # 32 협회장: 아차.
    B(HA, {"hj": [0.0, 5.2, 0]}, look=FIGHT,
      do=[fc("hj", "shock"), pose("hj", SCARED, 0, keep=True)],
      shots=[solo(0, "hj", 0.66, -4, 0, amount=0.06)],
      sfx=[["jj_comic", 0.0, 0.6]]),
    # 33 협회장님은, 훔친 능력을, 한꺼번에 꺼냈다. / 불, / 그리고, 번개.
    B(HA, {"hj": [0.0, 2.6, 0]}, look=FIGHT, text="협회장님은, 훔친 능력을, 한꺼번에 꺼냈다.",
      do=[fc("hj", "angry"), *ramp("hj", STILL, {"arms.swing": (16, 16), "arms.raise": (74, 74), "head.nod": -4}, "w1", 0.0)],
      props=[P("jj_orbs", 0.0, 2.6, 1.2, name="os"), FULL(0.0, 2.6, 0.0, 8.8, 8.4)],
      shots=[vshot(0, size=0.62, el=-1, fov=54)],
      sfx=[["jj_rise", 0.0, 0.55], ["jj_orb", 0.2, 0.45]]),
    B(HA, {"hj": [0.0, -2.0, 0]}, look=FIGHT, text="불, 그리고, 번개.",
      do=[fc("hj", "angry"), pose("hj", SPREAD, 0, keep=True)],
      props=[P("jj_firewave", 2.3, -0.6, 0.0, name="fw"), P("jj_fire", 3.0, -2.2, 0.0, name="f1"), P("jj_boltwave", -2.3, -0.6, 0.0, name="bw", delay="w1"), P("jj_bolt", -3.0, -2.2, 0.0, name="b1", delay="w1+0.45"), FULL(0.0, 0.0, 0.0, 9.4, 9.0)],
      shots=[vshot(0, size=0.62, el=5, fov=56)],
      sfx=[["jj_firewave", 0.0, 0.65], ["jj_bolt", "w1", 0.65]]),
    # 34 나는, 눈을 감았다. / 관 속에서, 늘 하던 대로.
    B(HA, {"dj": [0.0, 5.4, 0]}, look=FIGHT, text="나는, 눈을 감았다.",
      do=[fc("dj", "determined"), fc("dj", "sleep", "w1"), *still("dj")],
      shots=[solo(0, "dj", 0.70, 4, 0, amount=0.12)],
      sfx=[["jj_hush", 0.0, 0.5]]),
    BB(HA, inside(size=0.56), look=NIGHT, text="관 속에서, 늘 하던 대로.",
       sfx=[["jj_heart", 0.0, 0.4]]),
    # 35 또각. / 왼발이면, 불. / 또각. / 오른발이면, 번개.
    B(HA, {}, look=FIGHT, text="또각.", **close("jj_c_shoeL"), sfx=[["jj_stepl", 0.31, 0.75]]),
    B(HA, {"dj": [1.0, 5.0, 0]}, look=FIGHT, text="왼발이면, 불.",
      do=[fc("dj", "sleep"), *ramp("dj", STILL, DODGEL, "w0", 0.05)],
      props=[P("jj_firewave", -1.9, -2.6, 0.0, name="fw", delay=0.1), P("jj_firewave", -2.4, -2.6, 0.0, name="fw2", delay=0.75), FULL(0.0, 3.2, 0.0, 8.2, 7.6)],
      shots=[vshot(0, size=0.62, el=4, fov=54)],
      sfx=[["jj_firewave", 0.1, 0.6], ["jj_dodge", 0.15, 0.55]]),
    B(HA, {}, look=FIGHT, text="또각.", **close("jj_c_shoeR"), sfx=[["jj_stepr", 0.31, 0.75]]),
    B(HA, {"dj": [-0.8, 5.0, 0]}, look=FIGHT, text="오른발이면, 번개.",
      do=[fc("dj", "sleep"), *ramp("dj", STILL, DODGER, "w0", 0.05)],
      props=[P("jj_bolt", 2.0, 3.4, 0.0, name="bo", delay=0.25), P("jj_hit", 2.0, 3.6, 0.1, name="ht", delay=0.38), FULL(0.0, 3.6, 0.0, 8.2, 7.6)],
      shots=[vshot(0, size=0.62, el=4, fov=54)],
      sfx=[["jj_bolt", 0.25, 0.6], ["jj_dodge", 0.1, 0.55], ["jj_hit", 0.55, 0.5]]),
    # 36 마흔일곱 번, 들어 온 발소리다. / 틀릴 리가, 없다.
    B(HA, {"dj": [0.0, 3.6, 0]}, look=FIGHT, text="마흔일곱 번, 들어 온 발소리다.",
      do=[fc("dj", "sleep"), run("dj", 0.0, 7.0, at=-0.2, stop=False, pace=0.9)],
      props=[P("jj_ripple", 0.0, 4.6, 0.0, name="rp"), P("jj_speed", 0.0, 3.6, 2.0, name="sp"), FULL(0.0, 5.0, 0.0, 8.0, 8.0)],
      shots=[vshot(0, size=0.62, el=4, fov=54)],
      sfx=[["jj_dodge", 0.0, 0.5], ["jj_dodge", 0.8, 0.5], ["jj_whoosh", 1.4, 0.4]]),
    B(HA, {"dj": [0.0, 5.4, 0]}, look=FIGHT, text="틀릴 리가, 없다.",
      do=[fc("dj", "proud"), *still("dj")],
      shots=[solo(0, "dj", 0.70, -4, -2, amount=0.12)],
      sfx=[["jj_rise", 0.0, 0.45]]),
    # 37 단잠: 마지막은, 왼발.
    B(HA, {"dj": [2.6, 5.0, 200], "hj": [-1.2, 0.4, 340]}, look=FIGHT,
      do=[fc("hj", "shock"), pose("dj", {"rarm.swing": 98, "rarm.raise": 4, "larm.swing": -10}, 0, keep=True), pose("hj", {"arms.swing": (30, 30), "arms.raise": (60, 60), "torso.pitch": -8}, 0, keep=True)],
      props=[P("jj_hit", -1.2, 1.4, 0.2, name="ht", delay=0.4), FULL(0.4, 2.0, 0.0, 8.6, 7.8)],
      shots=[vshot(0, size=0.62, el=3, fov=54)],
      sfx=[["jj_stepl", 0.0, 0.7], ["jj_hit", 0.4, 0.6]]),
    # 38 그러자 협회장님은, / 훔친 내 능력을, 썼다.
    B(HA, {"hj": [0.0, 5.0, 0]}, look=NIGHT, text="그러자 협회장님은,",
      do=[fc("hj", "grit"), pose("hj", KNEEL_UP | {"torso.pitch": 14}, 0, keep=True)],
      shots=[solo(0, "hj", 0.56, 4, 0)],
      sfx=[["jj_low", 0.0, 0.4]]),
    B(HA, {"hj": [0.0, 5.0, 0]}, look=NIGHT, text="훔친 내 능력을, 썼다.",
      do=[fc("hj", "smug"), pose("hj", {"rarm.swing": 70, "rarm.raise": 24, "larm.swing": 8, "head.nod": 4}, 0, keep=True)],
      props=[P("jj_orb", 1.75, 6.4, 3.5, name="ob")],
      shots=[solo(0, "hj", 0.50, -4, 0)],
      sfx=[["jj_orb", 0.0, 0.55], ["jj_steal", 0.2, 0.35]]),
    # 39 털썩. / 완벽한, 죽은 척이었다.
    B(HA, {"mr": [2.6, 4.4, 0], "gs": [0.0, 2.6, 0], "tr": [-2.6, 5.0, 0]}, look=NIGHT, text="털썩.",
      do=[*fcs("shock", "mr", "gs", "tr"), *[pose(w, SPREAD, 0, keep=True) for w in ("mr", "gs", "tr")]],
      shots=[duo(0, ["mr", "gs", "tr"], 0.40, 0, 3)],
      sfx=[["jj_flop", 0.0, 0.7]]),
    BB(HA, inside(who="hj", size=0.58), look=DAWN, text="완벽한, 죽은 척이었다.",
       sfx=[["jj_bell", 0.0, 0.5]]),
    # 40 누가 울어 주면, / 깨어나서, 도망칠 생각이었다.
    BB(HA, inside(who="hj", size=0.70, f="smug"), look=DAWN,
       sfx=[["jj_low", 0.0, 0.4], ["jj_comic", "w3", 0.35]]),
    # 41 그런데, 사흘이 지나도, / 아무도, 울지 않았다.
    B(HA, {"hj": [0, 0, 0], **G3B}, look=DAY, text="그런데, 사흘이 지나도,",
      do=[*lying("hj"), *fcs("neutral", "mr", "gs", "tr"), pose("mr", ARMS_X, 0, keep=True), *still("gs", "tr")],
      props=[COF(), P("jj_petals", 0.0, -6.0, 0.0, name="pt"), FULL(0.0, -1.0, 0.0, 10.0, 9.0)],
      shots=[vshot(0, size=0.62, el=14, fov=54)],
      sfx=[["jj_bell", 0.0, 0.45]]),
    B(HA, dict(G3), look=DAY, text="아무도, 울지 않았다.",
      do=[fc("mr", "neutral"), fc("gs", "sulky"), fc("tr", "suspicious"), *still("mr", "gs", "tr")],
      shots=[duo(0, ["mr", "gs", "tr"], 0.42, 0, 3)],
      sfx=[["jj_fail", "w1", 0.45]]),
    # 42 곰솥: 양파를 썰어도, / 안 되네.
    B(HA, {}, look=DAY, text="양파를 썰어도,", **close("jj_c_onion"), sfx=[["jj_chop", 0.0, 0.6]]),
    B(HA, {"gs": [0.0, 4.6, 0]}, look=DAY, text="안 되네.",
      do=[fc("gs", "sulky"), hold("gs", "jj_honion", 0), pose("gs", {"rarm.swing": 74, "rarm.raise": 6, "larm.swing": 20, "larm.raise": 16}, 0, keep=True)],
      shots=[solo(0, "gs", 0.52, 4, 0)],
      sfx=[["jj_fail", 0.0, 0.5]]),
    # 43 나는, 관 앞에, 앉았다.
    B(HA, {"hj": [0, 0, 0], "dj": [-2.6, 3.9, 160]}, look=NIGHT,
      do=[*lying("hj"), sitf("dj")],
      props=[COF(), FULL(0.0, 0.8, 0.0, 8.8, 8.0)],
      shots=[vshot(0, size=0.62, el=14, fov=54)],
      sfx=[["jj_night", 0.0, 0.4]]),
    # 44 단잠: 협회장님. / 저를 위해, 마흔여섯 번, 우셨죠.
    B(HA, {"dj": [0.0, 5.4, 0]}, look=NIGHT, text="협회장님.",
      do=[fc("dj", "calm_sad"), pose("dj", SAD, 0, keep=True)],
      shots=[solo(0, "dj", 0.56, 4, 0)],
      sfx=[["jj_hush", 0.0, 0.35]]),
    BB(HA, peek("hj", "cry", {**LEANIN, "arms.swing": (60, 60), "arms.raise": (-30, -30)}), look=DAWN, text="저를 위해, 마흔여섯 번, 우셨죠.",
       sfx=[["jj_warm", 0.0, 0.45]]),
    # 45 단잠: 진심이 아니면, / 저는, 못 깨어났어요.
    B(HA, {"dj": [0.0, 5.4, 0]}, look=NIGHT,
      do=[fc("dj", "teary"), pose("dj", HEARTH, 0, keep=True)],
      shots=[solo(0, "dj", 0.66, -4, 0, amount=0.14)],
      sfx=[["jj_heart", 0.0, 0.35]]),
    # 46 그러니까 그 눈물은, / 전부, 진짜였다.
    BB(HA, inside(who="hj", size=0.62), look=NIGHT, text="그러니까 그 눈물은,",
       sfx=[["jj_low", 0.0, 0.35]]),
    B(HA, {"dj": [0.0, 5.4, 0]}, look=NIGHT, text="전부, 진짜였다.",
      do=[fc("dj", "cry"), pose("dj", SAD, 0, keep=True)],
      shots=[solo(0, "dj", 0.76, 4, 0, amount=0.14)],
      sfx=[["jj_truth", 0.0, 0.5]]),
    # 47 툭. / 내 눈물이, 떨어졌다.
    B(HA, {}, look=NIGHT, **close("jj_c_tear"), sfx=[["jj_tear", 0.5, 0.7], ["jj_warm", 0.8, 0.35]]),
    # 48 협회장: 바보같이. / 왜, 울어 줬니.
    BB(HA, inside(who="hj", size=0.66, f="teary"), look=DAWN, text="바보같이.",
       sfx=[["jj_beat", 0.0, 0.5]]),
    B(HA, {"hj": [*COFSIT], "dj": [-3.0, 3.6, 330]}, look=DAWN, text="왜, 울어 줬니.",
      do=[fc("hj", "cry"), pose("hj", PRAY, 0, keep=True), fc("dj", "tearsmile"), pose("dj", OFFER, 0, keep=True)],
      props=[COF("_sit"), FULL(-0.8, 1.2, 0.0, 8.0, 7.4)],
      shots=[vshot(0, size=0.62, el=6, fov=52)],
      sfx=[["jj_warm", 0.0, 0.5]]),
    # 49 협회장: 떠난 아이들의 능력이, / 사라지는 게, 싫었단다.
    B(HA, {"hj": [0.0, 5.0, 0]}, look=DAWN, text="떠난 아이들의 능력이,",
      do=[fc("hj", "teary"), pose("hj", {"arms.swing": (66, 66), "arms.raise": (-4, -4), "head.nod": 8}, 0, keep=True)],
      props=[P("jj_orb", 0.0, 6.7, 3.0, name="ob")],
      shots=[solo(0, "hj", 0.48, 4, 0)],
      sfx=[["jj_orb", 0.0, 0.45]]),
    B(HA, {"hj": [0.0, 5.2, 0]}, look=DAWN, text="사라지는 게, 싫었단다.",
      do=[fc("hj", "cry"), pose("hj", HEARTH, 0, keep=True)],
      shots=[solo(0, "hj", 0.64, -4, 0, amount=0.12)],
      sfx=[["jj_warm", 0.0, 0.4]]),
    # 50 훔친 능력들은, 별이 되어, / 하늘로 돌아갔다.
    B(HA, {"dj": [1.5, 1.8, 180], "hj": [-1.5, 1.8, 180]}, look=STAR,
      do=[*still("dj", "hj"), look("dj", 0, -20, 0.0), look("hj", 0, -20, 0.0)],
      props=[P("jj_stars", 0.0, -2.0, 0.0, name="ss"), FULL(0.0, -1.0, 0.0, 11.0, 13.5)],
      shots=[vshot(0, size=0.64, el=-2, fov=58)],
      sfx=[["jj_stars", 0.0, 0.6]]),
    # 51 그리고 오늘. / 내, 마흔여덟 번째 장례식.
    B(HA, {}, look=DAY, text="그리고 오늘.",
      props=[COF("_shut"), WIDE],
      shots=[vshot(0, size=0.72, el=14, fov=56)],
      sfx=[["jj_bell", 0.0, 0.5], ["jj_birds", 0.0, 0.25]]),
    B(HA, {}, look=DAY, text="내, 마흔여덟 번째 장례식.", **close("jj_c_48"), sfx=[["jj_page", 0.0, 0.55], ["jj_ding", 0.4, 0.4]]),
    # 52 마루: 단잠아. 엉엉. / 죽지 마.
    BB(HA, peek("mr", "cry", {**LEANIN, "arms.swing": (60, 60), "arms.raise": (-28, -28)}), look=DAY, text="단잠아. 엉엉.",
       sfx=[["jj_comic", 0.0, 0.4]]),
    B(HA, {"dj": [0, 0, 0], **G3B}, look=DAY, text="죽지 마.",
      do=[*lying(), *fcs("cry", "mr", "gs", "tr"), *wob("mr", PRAY, {**PRAY, "torso.pitch": 10}, 0.0, 6, 0.2), pose("gs", PRAY, 0, keep=True), pose("tr", PRAY, 0, keep=True)],
      props=[COF(), FULL(0.0, -1.0, 0.0, 10.0, 9.0)],
      shots=[vshot(0, size=0.62, el=14, fov=54)],
      sfx=[["jj_tear", 0.1, 0.5], ["jj_tear", 0.4, 0.5]]),
    # 53 단잠: 야. / 아직, 범인도 안 왔어.
    B(HA, {"dj": [*COFSIT]}, look=DAY,
      do=[fc("dj", "sulky"), pose("dj", SHRUG_S, 0, keep=True)],
      props=[COF("_sit")],
      shots=[solo(0, "dj", 0.54, 4, 0)],
      sfx=[["jj_beat", 0.0, 0.5], ["jj_comic", 0.3, 0.45]]),
    # 54 큰일이다. / 이제, 울어 줄 사람이, / 너무 많다.
    B(HA, {"dj": [*COFSIT], "mr": [4.0, -2.6, 0], "gs": [1.2, -3.8, 0], "hj": [-1.6, -3.4, 0], "tr": [-3.9, -2.4, 0, -1.6]}, look=DAY, text="큰일이다. 이제, 울어 줄 사람이,",
      do=[fc("dj", "flustered"), pose("dj", STILL, 0, keep=True), *fcs("tearsmile", "mr", "gs", "hj", "tr"), *still("mr", "gs", "hj", "tr")],
      props=[COF("_sit"), P("jj_petals", 0.0, -6.0, 0.0, name="pt"), FULL(0.0, -0.6, 0.0, 10.0, 9.0)],
      shots=[vshot(0, size=0.62, el=8, fov=54)],
      sfx=[["jj_warm", 0.0, 0.5]]),
    BB(HA, inside(f="smile", size=0.52, amount=0.04), look=DAY, text="너무 많다.",
       sfx=[["jj_bell", 0.0, 0.5]]),
]
