# -*- coding: utf-8 -*-
# 41편 (범인이 탐정을 고용했다) 장면 연출. build_clip.py 가 exec 로 읽음. 박물관 yr_museum, 사무실 yr_office, 광장 yr_square


def solo(at, who, size=0.47, az=4, el=0, fov=52, amount=0.08, **kw):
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


CZ = {}          # 클로즈업 소품별 카메라 높이 보정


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


# ---- 41편 자리와 자세
MU, OF, SQ = "yr_museum", "yr_office", "yr_square"
NI, DK, PR, DN, WM = "yr_museum_night", "yr_museum_dark", "yr_museum_pre", "yr_museum_dawn", "yr_museum_warm"
OM, OW = "yr_office_morn", "yr_office_warm"
SN, SE, SD, SM = "yr_square_night", "yr_square_eve", "yr_square_dawn", "yr_square_morn"
CHAIR = (0.0, 2.6)                                                                    # 안락의자 자리
ZOMBIE = {"arms.swing": (86, 86), "arms.raise": (0, 0), "head.nod": 6}                # 자면서 걷기
ZOMBIE2 = {"arms.swing": (80, 92), "arms.raise": (0, 0), "head.nod": 9, "head.tilt": 5}
GLASS = {"rarm.swing": 88, "rarm.raise": 26, "larm.swing": 8, "head.nod": 2}          # 돋보기를 얼굴 옆으로
GLASSF = {"rarm.swing": 88, "rarm.raise": 6, "larm.swing": 8, "head.nod": 0}            # 돋보기를 눈앞에
GLASSD = {"rarm.swing": 70, "rarm.raise": 6, "larm.swing": 10, "torso.pitch": 14, "head.nod": 14}
LAMPH = {"rarm.swing": 78, "rarm.raise": 14, "larm.swing": 6, "head.nod": 2}
WRISTS = {"arms.swing": (72, 72), "arms.raise": (-16, -16), "torso.pitch": 6, "head.nod": 4}   # 잡아가라고 두 손 내밀기
DOWNL = {**STILL, "head.nod": 12, "torso.pitch": 12}                                   # 아래 내려다보기
SITP = {"arms.swing": (34, 34), "arms.raise": (-6, -6), "head.nod": 4, "lleg.swing": 90, "rleg.swing": 90}
SWEEP1 = {"rarm.swing": 86, "rarm.raise": 2, "larm.swing": 66, "larm.raise": -20, "torso.twist": 9, "torso.pitch": 3, "head.nod": 12}
SWEEP2 = {**SWEEP1, "torso.twist": -9}
BUNNY = {"arms.swing": (20, 20), "arms.raise": (142, 142), "head.nod": -2}            # 손으로 토끼 귀
STRETCH = {"arms.swing": (10, 10), "arms.raise": (62, 62), "head.nod": -8, "torso.pitch": -4}
BIRDH = {"arms.swing": (84, 84), "arms.raise": (0, 0), "head.nod": 2}             # 새를 두 손으로
BIRDT = {"arms.swing": (72, 72), "arms.raise": (0, 0), "head.nod": 2, "head.turn": -18}
PATS1 = {"arms.swing": (80, 60), "arms.raise": (-10, -10), "torso.pitch": 8, "head.nod": 8}
PATS2 = {"arms.swing": (60, 80), "arms.raise": (-10, -10), "torso.pitch": 8, "head.nod": 8}


def M(place, look=NI, props=(), stand="yr_stand", shards=False, **kw):
    """박물관 장면: 받침대를 늘 함께, 깨진 뒤에는 유리 조각도."""
    base = ([P(stand, 0.0, -3.0, 0.0, name="stand")] if stand else []) + ([P("yr_shards", 0.0, -0.6, 0.0, name="shards")] if shards else [])
    return B(MU, place, look=look, props=[*base, *props], **kw)


def O(place, look=OM, props=(), **kw):
    return B(OF, place, look=look, props=list(props), **kw)


def S(place, look=SN, props=(), **kw):
    return B(SQ, place, look=look, props=list(props), **kw)


def C(prop, look=NI, set_=MU, extra=(), **kw):
    """클로즈업 장면."""
    sfx, text = kw.pop("sfx", ()), kw.pop("text", None)
    late = kw.pop("late", None)                              # 첫 모습으로 멈춰 있다가 late 초부터 움직임
    c = close(prop, **kw)
    if late:
        c["props"][0].update(delay=late, show=-1.0)
    return B(set_, {}, look=look, props=[*extra, *c["props"]], shots=c["shots"], sfx=sfx, **(dict(text=text) if text else {}))


def crowd(kind="yr_crowd", y=0.0, x=0.0, **kw):
    return P(kind, x, y, 0.0, name="cw", **kw)


def snow(y=-1.0):
    return P("yr_snow", 0.0, y, 0.0, name="sn")


BEATS = [
    # 1 범인이, 탐정을 고용했다.
    O({"dr": [2.35, 2.9, 25], "hs": [-2.35, 4.2, 335]}, props=[FULL(0.0, 3.6, 0.0, 8.4, 8.6)],
      do=[fc("dr", "teary"), *ramp("dr", STILL, WRISTS, "w0", 0.0), fc("hs", "flustered"), ps("hs", NOPE2)],
      shots=[vshot(0, size=0.66, el=3, fov=52)],
      sfx=[["yr_clue", 0.0, 0.5], ["yr_fire", 0.0, 0.2]]),
    # 2 두루: 제가 범인입니다. / 제발, 증명해 주세요!
    O({"dr": [0.0, 4.2, 0]}, text="제가 범인입니다.",
      do=[fc("dr", "determined"), *ramp("dr", STILL, HEARTH, "w0", 0.0)],
      shots=[solo(0, "dr", 0.50, 4, 0, amount=0.14)],
      sfx=[["yr_ex", 0.0, 0.45]]),
    O({"dr": [0.0, 4.6, 0]}, text="제발, 증명해 주세요.",
      do=[fc("dr", "teary"), *shake("dr", PRAY, {**PRAY, "head.nod": 8, "torso.pitch": 7}, 0.0, 5, 0.36)],
      shots=[solo(0, "dr", 0.58, -4, 0)],
      sfx=[["yr_comic", 0.1, 0.4]]),
    # 3 나는 한설. / 눈 마을에, 하나뿐인 탐정이다.
    O({"hs": [0.0, 4.8, 0]}, props=[P("vt_flash", 0.0, -1.0, 0.0, name="fl", scale=0.8)], text="나는 한설.",
      do=[fc("hs", "proud"), ps("hs", ARMS_X)],
      shots=[solo(0, "hs", 0.48, 5, -3, amount=0.14)],
      sfx=[["yr_ask", 0.0, 0.4]]),
    S({"hs": [0.0, 4.4, 0]}, SM, [snow(), FULL(0.0, 4.0, 0.0, 6.6, 7.0)], text="눈 마을에, 하나뿐인 탐정이다.",
      do=[fc("hs", "smug"), hold("hs", "yr_hglass", 0), *ramp("hs", STILL, GLASSF, "w0", 0.0)],
      shots=[vshot(0, size=0.66, el=3, fov=53)],
      sfx=[["yr_wind", 0.0, 0.25], ["yr_clue", 0.3, 0.35]]),
    # 4 요즘은 자고 일어나면, / 발이 꽁꽁 언다.
    O({"hz": [0.0, 4.8, 0]}, text="요즘은 자고 일어나면,",
      do=[fc("hz", "sleep"), fc("hz", "dizzy", "w2"), *ramp("hz", STILL, STRETCH, "w0", 0.0)],
      shots=[solo(0, "hz", 0.46, -4, 0)],
      sfx=[["yr_sleep", 0.0, 0.4]]),
    C("yr_c_ice", OM, OF, text="발이 꽁꽁 언다.", sfx=[["yr_shiver", 0.1, 0.55], ["yr_shiver", 1.1, 0.4]]),
    # 5 그날도 잠옷 바람으로, / 발을 녹이고 있었다.
    O({"hs": [CHAIR[0], CHAIR[1], 0]}, props=[P("yr_chair", CHAIR[0], CHAIR[1], 0.0, name="ch"), P("yr_basin", CHAIR[0], CHAIR[1] + 2.7, 0.0, name="bs"), FULL(0.0, 3.4, 0.0, 6.6, 6.6)],
      do=[fc("hs", "flustered"), fc("hs", "relief", "w3"), ps("hs", SITP)],
      shots=[vshot(0, size=0.60, el=6, fov=52)],
      sfx=[["yr_fire", 0.0, 0.4], ["yr_shiver", 0.0, 0.3]]),
    # 6 의뢰인은 두루 아저씨. / 개미도, 피해서 걷는 사람이다.
    O({"dr": [0.0, 4.2, 0]}, text="의뢰인은 두루 아저씨.",
      do=[fc("dr", "shy"), ps("dr", {**STILL, "head.nod": 8})],
      shots=[solo(0, "dr", 0.50, 4, 0)],
      sfx=[["yr_ask", 0.0, 0.35]]),
    S({"dr": [2.0, 1.6, 20]}, SM, [FULL(0.8, 3.0, 0.0, 7.8, 8.0)], text="개미도, 피해서 걷는 사람이다.",
      do=[fc("dr", "worried"), *shake("dr", {**TIPTOE, "torso.roll": 3, "head.nod": 6}, {**TIPTOE, "torso.roll": -3, "head.nod": 6}, 0.0, 7, 0.34), stroll("dr", 0.4, 5.0, pace=0.5)],
      shots=[vshot(0, size=0.62, el=6, fov=53)],
      sfx=[["yr_steps_snow", 0.0, 0.45]]),
    # 7 어젯밤 박물관에서, / 마을의 보물인, 유리새가 깨졌다.
    M({}, NI, [FULL(0.0, -3.0, 0.0, 6.6, 8.6)], stand="yr_stand_bird", text="어젯밤 박물관에서,",
      shots=[vshot(0, size=0.66, el=4, fov=52)],
      sfx=[["yr_night", 0.0, 0.4]]),
    C("yr_c_fall", DK, text="마을의 보물인, 유리새가 깨졌다.", sfx=[["yr_whoosh", 0.0, 0.3], ["yr_break", 0.45, 0.6]]),
    # 8 황금 심장을 품고, / 해가 뜨면, 노래하는 새다.
    C("yr_c_bird", DN, text="황금 심장을 품고,", sfx=[["yr_heart", 0.0, 0.55]]),
    M({}, DN, [P("yr_note", 0.0, -2.6, 4.2, name="nt"), FULL(0.0, -3.0, 0.0, 6.6, 8.6)], stand="yr_stand_bird", text="해가 뜨면, 노래하는 새다.",
      shots=[vshot(0, size=0.66, el=3, fov=52)],
      sfx=[["yr_birdsong", 0.0, 0.5]]),
    # 9 두루: 제가 깼다는데, / 아무도, 안 믿어 줘요!
    O({"dr": [0.0, 4.4, 0]}, text="제가 깼다는데,",
      do=[fc("dr", "worried"), ps("dr", HANDS_LOOK)],
      shots=[solo(0, "dr", 0.52, 4, 0)],
      sfx=[["yr_huff", 0.0, 0.35]]),
    O({"dr": [0.0, 4.4, 0]}, props=[P("yr_sweat", 0.0, 4.4, 4.9, name="sw")], text="아무도, 안 믿어 줘요.",
      do=[fc("dr", "cry"), *ramp("dr", STILL, SHRUG_S, "w0", 0.0)],
      shots=[solo(0, "dr", 0.50, -4, 0, amount=0.14)],
      sfx=[["yr_comic", 0.0, 0.4]]),
    # 10 아주머니: 에이, 아저씨가요? / 말도 안 돼!
    S({"vl": [0.0, 4.8, 0]}, SM, text="에이, 아저씨가요?",
      do=[fc("vl", "laugh"), *ramp("vl", STILL, WAVEH2, "w0", 0.0)],
      shots=[solo(0, "vl", 0.50, 4, 0, amount=0.12)],
      sfx=[["yr_ask", 0.2, 0.4]]),
    S({"vl": [0.0, 4.6, 0], "v1": [2.7, 3.0, 20], "v2": [-2.7, 3.0, 340]}, SM, [FULL(0.0, 3.6, 0.0, 8.6, 8.4)], text="말도 안 돼.",
      do=[*fcs("laugh", "vl", "v1", "v2"), *[d for w in ("vl", "v1", "v2") for d in shake(w, NOPE, NOPE2, 0.0, 4, 0.36)]],
      shots=[vshot(0, size=0.70, el=3, fov=53)],
      sfx=[["yr_comic", 0.0, 0.35]]),
    # 11 그때 시장님이, / 높은 모자를 쓰고, 들이닥쳤다.
    O({}, props=[P("yr_door_in", 0.0, 0.0, 0.0, name="dr"), P("vt_dust", 0.0, 1.6, 0.0, name="du", delay=0.35), P("yr_snow", 0.0, 0.45, 0.2, name="sn", scale=0.27), P("yr_snow", 0.0, 0.45, 3.3, name="sn2", scale=0.25, delay=-0.7), mk("cv", 0.0, 0.0, 0.1, 3.9, 7.4)], text="그때 시장님이,",
      shots=[vshot(0, size=0.92, el=2, fov=50)],
      sfx=[["yr_door", 0.1, 0.65], ["yr_wind", 0.3, 0.35], ["yr_steps_wood", 0.5, 0.45]]),
    O({"mj": [1.0, 2.2, 10], "hs": [-2.3, 4.2, 325]}, props=[P("yr_door_in", 1.2, 0.0, 0.0, name="dr", delay=-1.5), FULL(-0.2, 3.4, 0.0, 8.8, 9.0)], text="높은 모자를 쓰고, 들이닥쳤다.",
      do=[fc("mj", "smug"), ps("mj", ARMS_X), fc("hs", "shock"), ps("hs", FLINCH)],
      shots=[vshot(0, size=0.70, el=2, fov=53)],
      sfx=[["yr_stomp", 0.0, 0.55], ["yr_huff", 0.4, 0.45]]),
    # 12 시장: 해 뜨기 전까지, / 무조건, 범인을 잡으시오!
    O({"mj": [0.0, 4.2, 0]}, text="해 뜨기 전까지,",
      do=[fc("mj", "angry"), ps("mj", ARMS_X)],
      shots=[solo(0, "mj", 0.46, 4, 0, amount=0.12)],
      sfx=[["yr_huff", 0.0, 0.5]]),
    O({"mj": [0.0, 4.2, 0]}, props=[P("vt_hit", 0.0, 1.0, 3.4, name="ht")], text="무조건, 범인을 잡으시오.",
      do=[fc("mj", "rage"), *ramp("mj", STILL, {**POINT, "rarm.raise": 20}, "w0", 0.0)],
      shots=[solo(0, "mj", 0.52, -4, -3, amount=0.14)],
      sfx=[["yr_stomp", 0.0, 0.55]]),
    # 13 한설: 왜 꼭, 해 뜨기 전이에요?
    O({"hs": [0.0, 4.8, 0]}, props=[P("vt_q", 0.0, 4.4, 6.2, name="q", delay=0.4)],
      do=[fc("hs", "suspicious"), *ramp("hs", STILL, THINK, "w0", 0.0)],
      shots=[solo(0, "hs", 0.48, 4, 0)],
      sfx=[["yr_ask", 0.4, 0.45]]),
    # 14 시장: 어허! / 그냥, 그렇게 하시오!
    O({"mj": [0.0, 4.2, 0]}, props=[P("yr_sweat", 0.0, 4.2, 4.3, name="sw")], text="어허.",
      do=[fc("mj", "flustered"), *ramp("mj", STILL, NOPE, "w0", 0.0)],
      shots=[solo(0, "mj", 0.50, 4, 0, amount=0.12)],
      sfx=[["yr_comic", 0.0, 0.45]]),
    C("yr_c_hat", OM, OF, text="그냥, 그렇게 하시오.", sfx=[["yr_hat", 0.1, 0.5], ["yr_hat", 0.9, 0.45]]),
    # 15 우리는, / 깜깜한 박물관으로 갔다.
    M({"hs": [-2.2, 4.2, 350], "dr": [2.2, 2.7, 10]}, DK, [FULL(0.0, 3.0, 0.0, 8.0, 8.8)],
      do=[fc("hs", "determined"), hold("hs", "yr_hlamp", 0), ps("hs", LAMPH), fc("dr", "worried"), ps("dr", {**PRAY, "head.nod": 4})],
      shots=[vshot(0, size=0.66, el=4, fov=53)],
      sfx=[["yr_steps_wood", 0.0, 0.5], ["yr_night", 0.0, 0.35]]),
    # 16 두루: 보세요. / 제 장갑에, 유리 가루가 있죠?
    M({"dr": [0.0, 4.2, 0]}, NI, shards=True, text="보세요.",
      do=[fc("dr", "excited"), *ramp("dr", STILL, HOLDB2, "w0", 0.0)],
      shots=[solo(0, "dr", 0.50, 4, 0)],
      sfx=[["yr_ask", 0.0, 0.35]]),
    C("yr_c_glove", NI, text="제 장갑에, 유리 가루가 있죠?", sfx=[["yr_glove", 0.0, 0.5], ["yr_tinkle", 0.45, 0.45]]),
    # 17 한설: 손바닥에만 있네요. / 깬 게 아니라, / 치운 거예요.
    M({"hs": [0.0, 4.8, 0]}, NI, shards=True, text="손바닥에만 있네요.",
      do=[fc("hs", "suspicious"), hold("hs", "yr_hglass", 0), ps("hs", {**GLASS, "rarm.raise": 12})],
      shots=[solo(0, "hs", 0.50, -4, 0)],
      sfx=[["yr_clue", 0.1, 0.5]]),
    M({"dr": [1.3, 1.6, 350]}, DK, [P("yr_shards", -1.7, 3.0, 0.0, name="shards"), FULL(0.0, 1.8, 0.0, 7.2, 8.0)], text="깬 게 아니라, 치운 거예요.",
      do=[fc("dr", "worried"), hold("dr", "yr_hbroom", 0), *shake("dr", SWEEP1, SWEEP2, 0.0, 6, 0.36)],
      shots=[vshot(0, size=0.62, el=7, fov=53)],
      sfx=[["yr_broom", 0.0, 0.5], ["yr_broom", 0.9, 0.5]]),
    # 18 두루: 그, 그럼, 이 발자국은요?
    M({"dr": [2.2, 2.6, 25], "hs": [-2.6, 2.8, 340]}, NI, [P("yr_track", 0.0, 1.6, 0.0, name="tr", yaw=180), FULL(0.0, 3.0, -0.4, 8.6, 8.8)], shards=True,
      do=[fc("dr", "flustered"), *ramp("dr", STILL, {**LOWOFFER, "head.nod": 12}, "w2", 0.0), fc("hs", "neutral"), ps("hs", {**STILL, "head.nod": 14})],
      shots=[vshot(0, size=0.70, el=12, fov=53)],
      sfx=[["yr_comic", 0.0, 0.35]]),
    # 19 발자국은, 누가 닦다 만 것처럼, / 반만 남아 있었다.
    M({}, NI, [P("yr_track", 0.0, 2.6, 0.0, name="tr", yaw=180), mk("cv", 0.0, 3.0, -0.4, 5.4, 3.6)], stand=None, 
      shots=[vshot(0, size=0.60, el=38, fov=50)],
      sfx=[["yr_steps_wood", 0.0, 0.3], ["yr_broom", 0.8, 0.4]]),
    # 20 아저씨 발보다 훨씬 작은, / 토끼 모양이었다.
    C("yr_c_print", NI, el=8, text="아저씨 발보다 훨씬 작은,", sfx=[["yr_stomp", 0.4, 0.45], ["yr_ask", 1.0, 0.35]]),
    C("yr_c_print1", NI, el=6, text="토끼 모양이었다.", sfx=[["yr_clue", 0.1, 0.55]]),
    # 22 두루: 토, 토끼가, / 들어왔나 봐요!
    M({"dr": [0.0, 4.2, 0]}, NI, [P("yr_sweat", 0.0, 4.2, 4.9, name="sw")], shards=True,
      do=[fc("dr", "flustered"), *ramp("dr", STILL, {**BUNNY, "arms.raise": (112, 112)}, "w1", -0.2)],
      shots=[solo(0, "dr", 0.44, 4, 0)],
      sfx=[["yr_comic", 0.4, 0.5]]),
    # 23 아저씨는, 범인이 아니었다. / 그런데 자꾸, 주먹을 감췄다.
    M({"hs": [0.0, 4.8, 0]}, DK, shards=True, text="아저씨는, 범인이 아니었다.",
      do=[fc("hs", "suspicious"), *ramp("hs", STILL, THINK, "w0", 0.0)],
      shots=[solo(0, "hs", 0.52, 4, 0, amount=0.14)],
      sfx=[["yr_clue", 0.2, 0.45]]),
    M({"dr": [2.0, 3.0, 15], "hs": [-2.4, 4.3, 320]}, DK, [FULL(0.0, 3.6, 0.0, 8.2, 8.6)], text="그런데 자꾸, 주먹을 감췄다.",
      do=[fc("dr", "shy"), *ramp("dr", STILL, BEHIND, "w1", 0.0), fc("hs", "suspicious"), ps("hs", CROSS)],
      shots=[vshot(0, size=0.62, el=3, fov=52)],
      sfx=[["yr_whoosh", 0.4, 0.4]]),
    # 25 한설: 그 손, 펴 보세요.
    M({"hs": [0.0, 4.8, 0]}, DK, shards=True,
      do=[fc("hs", "determined"), *ramp("hs", STILL, OFFER, "w0", 0.0)],
      shots=[solo(0, "hs", 0.54, -4, 0, amount=0.14)],
      sfx=[["yr_silence", 0.0, 0.4]]),
    # 26 두루: 안 돼요. / 이것만은, 안 돼요.
    M({"dr": [0.0, 4.4, 0]}, DK, shards=True,
      do=[fc("dr", "teary"), *shake("dr", {**HEARTH, "head.turn": 12}, {**HEARTH, "head.turn": -12}, 0.0, 6, 0.36)],
      shots=[solo(0, "dr", 0.56, 4, 0, amount=0.14)],
      sfx=[["yr_heart", 0.0, 0.5], ["yr_heart", 1.2, 0.45]]),
    # 27 손안에는, / 별 모양 단추가, 하나 있었다.
    C("yr_c_fist", DK, late=0.5, sfx=[["yr_fist", 0.3, 0.5], ["yr_button", 1.2, 0.55], ["yr_clue", 1.3, 0.4]]),
    # 28 한설: 아저씨. / 지금, 누구를, 감싸는 거예요?
    M({"hs": [0.0, 5.0, 0]}, DK, shards=True, text="아저씨.",
      do=[fc("hs", "worried"), *st("hs")],
      shots=[solo(0, "hs", 0.58, 4, 0)],
      sfx=[["yr_silence", 0.0, 0.35]]),
    M({"hs": [-2.2, 4.2, 335], "dr": [2.2, 3.0, 20]}, DK, [FULL(0.0, 3.6, 0.0, 8.0, 8.4)], shards=True, text="지금, 누구를, 감싸는 거예요?",
      do=[fc("hs", "worried"), ps("hs", CHAT), fc("dr", "calm_sad"), ps("dr", {**HEARTH, "head.nod": 8})],
      shots=[vshot(0, size=0.66, el=3, fov=52)],
      sfx=[["yr_silence", 0.0, 0.3]]),
    # 29 아저씨는 말없이, / 내 발을, 내려다봤다.
    M({"dr": [0.0, 4.2, 0]}, DK, shards=True, text="아저씨는 말없이,",
      do=[fc("dr", "calm_sad"), ps("dr", HEARTH)],
      shots=[solo(0, "dr", 0.58, -4, 0, amount=0.12)],
      sfx=[["yr_silence", 0.0, 0.45]]),
    M({"dr": [2.2, 3.0, 25], "hs": [-2.2, 4.2, 345]}, DK, [FULL(0.0, 3.6, 0.0, 8.0, 8.4)], shards=True, text="내 발을, 내려다봤다.",
      do=[fc("dr", "calm_sad"), *ramp("dr", STILL, DOWNL, "w0", 0.0), fc("hs", "neutral"), *st("hs")],
      shots=[vshot(0, size=0.66, el=3, fov=52)],
      sfx=[["yr_heart", 0.2, 0.5]]),
    # 30 나도 천천히, / 아래를 봤다.
    M({"hs": [0.0, 5.0, 0]}, DK, shards=True,
      do=[fc("hs", "neutral"), fc("hs", "worried", "w2"), *ramp("hs", STILL, {**STILL, "head.nod": 18}, "w1", 0.0, n=8, step=0.1)],
      shots=[solo(0, "hs", 0.56, 4, 0, amount=0.14)],
      sfx=[["yr_heart", 0.0, 0.5], ["yr_heart", 1.2, 0.55]]),
    # 31 내 슬리퍼가, 토끼였다.
    C("yr_c_feet", DK, el=8, sfx=[["yr_truth", 0.2, 0.6]]),
    # 32 내 잠옷에는, / 별 단추가, 하나 모자랐다.
    C("yr_c_button", DK, late=1.0, sfx=[["yr_fit", 1.55, 0.55], ["yr_heart", 0.2, 0.5]]),
    # 33 범인은, 나였다.
    M({"hs": [0.0, 5.0, 0]}, DK, [P("vt_flash", 0.0, -1.0, 0.0, name="fl", scale=0.8)], shards=True,
      do=[fc("hs", "shock"), ps("hs", STILL)],
      shots=[solo(0, "hs", 0.62, 0, 0, amount=0.18)],
      sfx=[["yr_truth", 0.0, 0.65]]),
    # 34 두루: 탐정님은 밤마다, / 자면서, 걸어 다니세요.
    M({"dr": [0.0, 4.4, 0]}, DK, shards=True, text="탐정님은 밤마다,",
      do=[fc("dr", "calm_sad"), ps("dr", HEARTH)],
      shots=[solo(0, "dr", 0.54, 4, 0)],
      sfx=[["yr_silence", 0.0, 0.3]]),
    S({"hz": [0.8, 0.6, 8]}, SN, [snow(), FULL(0.2, 2.6, 0.0, 7.2, 8.2)], text="자면서, 걸어 다니세요.",
      do=[fc("hz", "sleep"), *shake("hz", ZOMBIE, ZOMBIE2, 0.0, 7, 0.4), stroll("hz", 0.0, 6.4, pace=0.55)],
      shots=[vshot(0, size=0.62, el=4, fov=53)],
      sfx=[["yr_sleep", 0.0, 0.4], ["yr_steps_snow", 0.0, 0.45]]),
    # 35 그래서 아침마다, / 발이, 얼어 있던 거다.
    S({"hz": [0.0, 3.6, 180]}, SN, [snow(-2.0), FULL(0.0, 0.6, 0.0, 8.0, 8.6)], text="그래서 아침마다,",
      do=[fc("hz", "sleep"), *shake("hz", ZOMBIE, ZOMBIE2, 0.0, 6, 0.4), stroll("hz", 0.0, -3.0, pace=0.55)],
      shots=[vshot(0, size=0.70, el=6, fov=54)],
      sfx=[["yr_steps_snow", 0.0, 0.4], ["yr_wind", 0.0, 0.3]]),
    C("yr_c_ice", OM, OF, text="발이, 얼어 있던 거다.", sfx=[["yr_shiver", 0.0, 0.5]]),
    # 36 한설: 그런데 왜, / 대신 잡혀가려고 했어요?
    M({"hs": [0.0, 4.9, 0]}, DK, shards=True, text="그런데 왜,",
      do=[fc("hs", "teary"), *st("hs")],
      shots=[solo(0, "hs", 0.58, -4, 0)],
      sfx=[["yr_silence", 0.0, 0.3]]),
    M({"hs": [-2.2, 4.2, 335], "dr": [2.2, 3.0, 20]}, DK, [FULL(0.0, 3.6, 0.0, 8.0, 8.4)], shards=True, text="대신 잡혀가려고 했어요?",
      do=[fc("hs", "teary"), *ramp("hs", STILL, HEARTH, "w0", 0.0), fc("dr", "calm_sad"), fc("dr", "smile", "w2"), *st("dr")],
      shots=[vshot(0, size=0.66, el=3, fov=52)],
      sfx=[["yr_heart", 0.2, 0.4]]),
    # 37 두루: 십오 년 전, / 다들 나를, 도둑이라고 했어요.
    M({"dr": [0.0, 4.4, 0]}, WM, shards=True, text="십오 년 전,",
      do=[fc("dr", "calm_sad"), ps("dr", {**HEARTH, "head.nod": 2})],
      shots=[solo(0, "dr", 0.56, 4, 0, amount=0.14)],
      sfx=[["yr_warm", 0.0, 0.4]]),
    S({"dr0": [0.0, 4.4, 0], "v1": [3.0, 2.4, 40], "v2": [-3.0, 2.4, 320]}, SE, [crowd(y=-1.6), FULL(0.0, 3.2, 0.0, 9.0, 8.8)], text="다들 나를, 도둑이라고 했어요.", mute=True,
      do=[fc("dr0", "calm_sad"), ps("dr0", {**SAD, "head.nod": 16}), *fcs("angry", "v1", "v2"), *ramp("v1", STILL, POINT, "w0", 0.0), *ramp("v2", STILL, POINT, "w0", 0.2)],
      shots=[vshot(0, size=0.70, el=4, fov=54)],
      sfx=[["yr_gasp", 0.0, 0.5], ["yr_wind", 0.0, 0.3]]),
    # 38 두루: 그때 꼬마 하나가, / 내 앞을, 막아섰죠.
    S({"hk": [2.6, 1.4, 30]}, SE, [FULL(0.3, 3.0, 0.0, 7.6, 7.2)], text="그때 꼬마 하나가,",
      do=[fc("hk", "determined"), run("hk", -0.4, 4.6, -0.2, pace=0.9, stop=False)],
      shots=[vshot(0, size=0.58, el=4, fov=53)],
      sfx=[["yr_steps_snow", 0.0, 0.5]]),
    S({"dr0": [0.0, 2.2, 0], "hk": [0.0, 5.0, 0]}, SE, [snow(-2.0), FULL(0.0, 3.6, 0.0, 7.0, 7.6)], text="내 앞을, 막아섰죠.", mute=True,
      do=[fc("hk", "determined"), *ramp("hk", STILL, BLOCK, "w0", 0.0), fc("dr0", "awe"), *st("dr0")],
      shots=[vshot(0, size=0.62, el=3, fov=52)],
      sfx=[["yr_whoosh", 0.0, 0.45], ["yr_warm", 0.3, 0.4]]),
    # 39 꼬마 한설: 아저씨는 아니에요! / 제가, 증명할게요!
    S({"hk": [0.0, 5.0, 0]}, SE, text="아저씨는 아니에요.",
      do=[fc("hk", "angry"), ps("hk", BLOCK)],
      shots=[solo(0, "hk", 0.54, 4, 0, amount=0.14)],
      sfx=[["yr_ex", 0.0, 0.4]]),
    S({"hk": [0.0, 5.0, 0], "dr0": [2.3, 2.6, 20]}, SE, [snow(-2.0), FULL(0.8, 3.8, 0.0, 6.6, 7.4)], text="제가, 증명할게요.",
      do=[fc("hk", "determined"), *ramp("hk", STILL, THUMB, "w0", 0.0), fc("dr0", "teary"), ps("dr0", HEARTH)],
      shots=[vshot(0, size=0.60, el=2, fov=52)],
      sfx=[["yr_warm", 0.0, 0.5]]),
    # 40 그 꼬마가, 나였다. / 그래서 나는, 탐정이 됐다.
    M({"hs": [0.0, 5.0, 0]}, WM, shards=True, text="그 꼬마가, 나였다.",
      do=[fc("hs", "teary"), ps("hs", HEARTH)],
      shots=[solo(0, "hs", 0.60, -4, 0, amount=0.14)],
      sfx=[["yr_heart", 0.0, 0.45]]),
    M({"hs": [0.0, 4.6, 0]}, WM, shards=True, text="그래서 나는, 탐정이 됐다.",
      do=[fc("hs", "tearsmile"), hold("hs", "yr_hglass", 0), *ramp("hs", STILL, GLASS, "w0", 0.0)],
      shots=[solo(0, "hs", 0.46, 4, 0, amount=0.14)],
      sfx=[["yr_warm", 0.0, 0.45]]),
    # 41 두루: 이번에는, 제 차례예요.
    M({"dr": [0.0, 4.4, 0]}, WM, shards=True,
      do=[fc("dr", "tearsmile"), *ramp("dr", STILL, HEARTH, "w1", 0.0)],
      shots=[solo(0, "dr", 0.56, 4, 0, amount=0.16)],
      sfx=[["yr_warm", 0.0, 0.4]]),
    # 42 한설: 고마워요. / 그래도 탐정은, 거짓말을 못 해요.
    M({"hs": [-2.1, 4.4, 330], "dr": [2.1, 3.1, 25]}, WM, [FULL(0.0, 3.8, 0.0, 7.8, 8.2)], shards=True, text="고마워요.",
      do=[fc("hs", "tearsmile"), ps("hs", PRAY), fc("dr", "smile"), *st("dr")],
      shots=[vshot(0, size=0.66, el=3, fov=52)],
      sfx=[["yr_heart", 0.0, 0.4]]),
    M({"hs": [0.0, 4.9, 0]}, WM, shards=True, text="그래도 탐정은, 거짓말을 못 해요.",
      do=[fc("hs", "smile"), fc("hs", "determined", "w2"), *ramp("hs", STILL, FIST, "w2", 0.0)],
      shots=[solo(0, "hs", 0.52, -4, 0, amount=0.16)],
      sfx=[["yr_clue", 0.6, 0.35]]),
    # 44 한설: 유리새를 깬 사람은, / 저예요!
    M({"hs": [0.0, 4.6, 0]}, PR, [crowd(y=-0.6), FULL(0.0, 3.2, 0.0, 9.0, 8.8)], stand=None, text="유리새를 깬 사람은,",
      do=[fc("hs", "determined"), *st("hs")],
      shots=[vshot(0, size=0.66, el=4, fov=54)],
      sfx=[["yr_silence", 0.0, 0.35]]),
    M({"hs": [0.0, 4.9, 0]}, PR, [crowd("yr_crowd_gasp", -0.6)], stand=None, text="저예요.",
      do=[fc("hs", "determined"), *ramp("hs", STILL, HEARTH, "w0", 0.0)],
      shots=[solo(0, "hs", 0.52, 4, 0, amount=0.14)],
      sfx=[["yr_gasp", 0.2, 0.6], ["yr_ex", 0.2, 0.4]]),
    # 45 시장: 잘됐군! / 그럼, 사건 끝!
    M({"mj": [0.0, 4.2, 0]}, PR, [crowd(y=-0.8)], stand=None,
      do=[fc("mj", "cheer"), *ramp("mj", STILL, OPENW, "w0", 0.0)],
      shots=[solo(0, "mj", 0.46, 4, -2, amount=0.14)],
      sfx=[["yr_comic", 0.0, 0.4], ["yr_hat", 0.5, 0.35]]),
    # 46 한설: 아니요. / 깨진 새는, 가짜예요.
    M({"hs": [0.0, 4.8, 0]}, PR, [crowd(y=-0.6)], stand=None, text="아니요.",
      do=[fc("hs", "smug"), *ramp("hs", STILL, {**STOP, "rarm.raise": 44}, "w0", 0.0)],
      shots=[solo(0, "hs", 0.50, -4, 0)],
      sfx=[["yr_clue", 0.0, 0.5]]),
    M({"hs": [0.0, 4.8, 28]}, PR, [crowd("yr_crowd_gasp", -0.6)], stand=None, text="깨진 새는, 가짜예요.",
      do=[fc("hs", "determined"), hold("hs", "yr_hshbird", 0), ps("hs", BIRDT)],
      shots=[solo(0, "hs", 0.48, 4, 0, amount=0.14)],
      sfx=[["yr_truth", 0.0, 0.5]]),
    # 47 한설: 조각을 다 맞춰도, / 금빛 심장이, 없거든요.
    C("yr_c_puzzle", PR, sfx=[["yr_tinkle", 0.1, 0.5], ["yr_fit", 0.65, 0.5], ["yr_clue", 1.4, 0.4]]),
    # 48 잠든 나는, / 그걸 확인하러, 갔던 거다.
    M({"hz": [0.0, 4.6, 0]}, NI, [P("yr_zzz", 0.1, 5.5, 4.2, name="zz", scale=0.62)], text="잠든 나는,",
      do=[fc("hz", "sleep"), hold("hz", "yr_hglass", 0), ps("hz", GLASS)],
      shots=[solo(0, "hz", 0.46, 4, 0)],
      sfx=[["yr_sleep", 0.0, 0.45]]),
    M({"hz": [1.9, 1.8, 180]}, NI, [FULL(0.3, -0.8, 0.0, 7.4, 8.4)], stand="yr_stand_bird", text="그걸 확인하러, 갔던 거다.",
      do=[fc("hz", "sleep"), *shake("hz", ZOMBIE, ZOMBIE2, 0.0, 5, 0.4), stroll("hz", 1.6, -1.0, pace=0.45)],
      shots=[vshot(0, size=0.70, el=6, fov=53)],
      sfx=[["yr_steps_wood", 0.0, 0.4], ["yr_clue", 0.7, 0.4]]),
    # 49 시장: 그만! / 곧, 해가 뜬단 말이오!
    M({"mj": [0.0, 4.2, 0]}, PR, [crowd(y=-0.8)], stand=None, text="그만.",
      do=[fc("mj", "rage"), *ramp("mj", STILL, {"arms.swing": (16, 16), "arms.raise": (52, 52), "head.nod": -2}, "w0", 0.0)],
      shots=[solo(0, "mj", 0.50, -4, 0, amount=0.14)],
      sfx=[["yr_stomp", 0.0, 0.6]]),
    M({"mj": [0.0, 4.2, 0]}, PR, [crowd(y=-0.8), P("yr_sweat", 0.0, 4.2, 4.3, name="sw")], stand=None, text="곧, 해가 뜬단 말이오.",
      do=[fc("mj", "fear"), *shake("mj", SHOUT, {**SHOUT, "head.turn": 16}, 0.0, 6, 0.34)],
      shots=[solo(0, "mj", 0.46, 4, 0, amount=0.12)],
      sfx=[["yr_hat", 0.2, 0.5], ["yr_huff", 0.6, 0.4]]),
    # 50 한설: 맞아요. / 진짜 새는, 해가 뜨면, 노래하죠.
    M({"hs": [0.0, 4.9, 0]}, PR, [crowd(y=-0.6)], stand=None, text="맞아요.",
      do=[fc("hs", "smug"), ps("hs", CROSS)],
      shots=[solo(0, "hs", 0.54, -4, 0)],
      sfx=[["yr_clue", 0.0, 0.45]]),
    M({"hs": [-2.4, 4.6, 335], "mj": [2.3, 2.9, 15]}, PR, [crowd(y=-0.8), FULL(0.0, 3.6, 0.0, 8.6, 9.2)], stand=None, text="진짜 새는, 해가 뜨면, 노래하죠.",
      do=[fc("hs", "determined"), *ramp("hs", STILL, POINT, "w2", 0.0), fc("mj", "flustered"), ps("mj", NOPE)],
      shots=[vshot(0, size=0.66, el=2, fov=53)],
      sfx=[["yr_truth", 0.5, 0.5]]),
    # 51 창문으로, / 첫 햇살이, 들어왔다.
    M({}, DN, [mk("cv", 0.0, -8.0, 1.2, 6.4, 9.4)], stand=None, text="창문으로,",
      shots=[vshot(0, size=0.86, el=2, fov=50)],
      sfx=[["yr_sun", 0.0, 0.55]]),
    M({"hs": [2.3, 1.0, 180], "dr": [-2.4, 0.2, 180]}, DN, [FULL(0.0, -2.0, 0.0, 8.6, 9.8)], stand=None, text="첫 햇살이, 들어왔다.",
      do=[*st("hs", "dr")],
      shots=[vshot(0, size=0.56, el=5, fov=54)],
      sfx=[["yr_sun", 0.0, 0.5]]),
    # 52 그러자 시장님 모자가, / 노래를 불렀다.
    C("yr_c_hat", DN, text="그러자 시장님 모자가,", sfx=[["yr_hat", 0.0, 0.5], ["yr_hat", 0.7, 0.5]]),
    M({"mj": [0.0, 4.0, 0]}, DN, [crowd("yr_crowd_gasp", -0.8), P("yr_note", 0.0, 3.8, 7.0, name="nt"), FULL(0.0, 3.8, 0.0, 7.4, 9.2)], stand=None, text="노래를 불렀다.",
      do=[fc("mj", "shock"), ps("mj", STIFF)],
      shots=[vshot(0, size=0.70, el=2, fov=53)],
      sfx=[["yr_birdsong_in", 0.0, 0.7]]),
    # 53 시장: 이, 이건, / 내 배에서 나는 소리요!
    M({"mj": [0.0, 4.2, 0]}, DN, [crowd(y=-0.8), P("yr_note", -1.5, 3.4, 4.6, name="nt", scale=0.6), P("yr_sweat", 0.0, 4.2, 4.3, name="sw")], stand=None,
      do=[fc("mj", "flustered"), *ramp("mj", NOPE, BELLY0, "w2", 0.0)],
      shots=[solo(0, "mj", 0.44, 4, 0, amount=0.10)],
      sfx=[["yr_comic", 0.0, 0.45], ["yr_birdsong_in", 0.6, 0.45]]),
    # 54 진짜 범인은, / 그렇게 잡혔다.
    C("yr_c_hat_open", DN, text="진짜 범인은,", sfx=[["yr_pop", 0.35, 0.65], ["yr_birdsong", 0.55, 0.55]]),
    S({"mj2": [0.0, 4.4, 0], "dr": [3.5, 2.4, 15], "hs": [-3.7, 2.7, 25]}, SD, [crowd(y=-1.6), FULL(0.0, 3.4, 0.0, 12.0, 9.6)], text="그렇게 잡혔다.",
      do=[fc("mj2", "sulky"), ps("mj2", SAD), fc("dr", "smile"), ps("dr", {**STILL, "rarm.swing": 34, "rarm.raise": -20}), fc("hs", "proud"), hold("hs", "yr_hbird", 0), ps("hs", {**BIRDH, "arms.swing": (58, 58)})],
      shots=[vshot(0, size=0.56, el=3, fov=54)],
      sfx=[["yr_grab", 0.0, 0.55], ["yr_huff", 0.5, 0.4]]),
    # 55 그날부터는 자고 일어나도, / 발이 따뜻하다.
    O({"hz": [0.0, 4.8, 0]}, OW, text="그날부터는 자고 일어나도,",
      do=[fc("hz", "relief"), *ramp("hz", STILL, STRETCH, "w0", 0.2)],
      shots=[solo(0, "hz", 0.46, 4, 0)],
      sfx=[["yr_fire", 0.0, 0.35]]),
    C("yr_c_feet", OW, OF, el=8, text="발이 따뜻하다.", sfx=[["yr_warm", 0.0, 0.5]]),
    # 56 밤마다 누가, / 내가 걷는 길에, / 난로를 켜 두니까.
    S({"dr": [1.5, 3.4, 25]}, SN, [snow(-2.0), P("yr_stove", -1.5, 3.8, 0.0, name="s1"), FULL(0.1, 3.6, 0.0, 7.4, 8.0)], text="밤마다 누가,",
      do=[fc("dr", "smile"), ps("dr", {**LOWOFFER, "head.nod": 7, "torso.pitch": 10})],
      shots=[vshot(0, size=0.62, el=4, fov=53)],
      sfx=[["yr_stove", 0.1, 0.55]]),
    S({"hz": [0.0, 0.8, 0]}, SN, [snow(-2.0), *[P("yr_stove", x, y, 0.0, name="s%d" % k) for k, (x, y) in enumerate([(2.5, 4.4), (-2.5, 4.4), (2.7, -0.4), (-2.7, -0.4)])], FULL(0.0, 2.8, 0.0, 8.0, 8.4)], text="내가 걷는 길에, 난로를 켜 두니까.",
      do=[fc("hz", "sleep"), *shake("hz", ZOMBIE, ZOMBIE2, 0.0, 8, 0.4), stroll("hz", 0.0, 5.6, pace=0.55)],
      shots=[vshot(0, size=0.70, el=6, fov=54)],
      sfx=[["yr_steps_snow", 0.0, 0.4], ["yr_warm", 0.2, 0.45]]),
    # 57 두루: 탐정님. / 어젯밤엔, / 눈사람을 만들고 가셨어요.
    S({"dr": [0.0, 4.4, 0]}, SM, text="탐정님.",
      do=[fc("dr", "smile"), ps("dr", WAVEH2)],
      shots=[solo(0, "dr", 0.50, 4, 0)],
      sfx=[["yr_ask", 0.0, 0.35]]),
    S({"dr": [2.0, 3.2, 20]}, SM, [P("yr_snowman", -1.6, 3.2, 0.0, name="sm"), FULL(0.45, 3.4, 0.0, 8.2, 8.0)], text="어젯밤엔, 눈사람을 만들고",
      do=[fc("dr", "laugh"), *ramp("dr", STILL, {"rarm.swing": 40, "rarm.raise": 34, "larm.swing": 6, "head.nod": 2}, "w0", 0.0)],
      shots=[vshot(0, size=0.62, el=3, fov=52)],
      sfx=[["yr_snowpat", 0.1, 0.5], ["yr_comic", 0.7, 0.4]]),
    S({"hs": [1.7, 4.4, 10]}, SM, [P("yr_snowman", -1.7, 3.4, 0.0, name="sm"), FULL(0.3, 3.8, 0.0, 7.8, 7.6)], text="가셨어요.",
      do=[fc("hs", "shock"), fc("hs", "flustered", 0.6), fc("hs", "laugh", 1.6), ps("hs", {**STILL, "arms.swing": (50, 50), "arms.raise": (-10, -10)})],
      shots=[vshot(0, size=0.62, el=3, fov=52)],
      sfx=[["yr_pop", 0.0, 0.4], ["yr_end", 0.7, 0.55]]),
]
