# -*- coding: utf-8 -*-
# 37편 (측정기가 고장 난 줄 알았다) 장면 연출. build_clip.py 가 exec 로 읽음. 광장 zr_plaza, 성벽 zr_wall, 등대 방 zr_light, 절벽 zr_cliff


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


def close(prop, name="cl", w=6.0, h=6.0, z=0.0, size=0.56, el=2, **kw):
    """클로즈업 소품 하나와 카메라."""
    return dict(props=[P(prop, 0.0, 5.0, 0.0, name=name), mk("cv", 0.0, 5.0, z, w, h)], shots=[vshot(0, size=size, el=el, **kw)])


# 구경하는 학생들 (측정기 양옆)
CROWD = {"s1": [4.6, -0.6, 340], "s2": [6.2, 1.6, 330], "s3": [-4.6, -0.6, 20], "s4": [-6.2, 1.6, 30]}
CR = ("s1", "s2", "s3", "s4")
M = lambda k, y=-2.4, **kw: P("zr_m_" + k, 0.0, y, 0.0, name=kw.pop("name", "mt"), **kw)
HG = lambda k, y=-6.0, **kw: P("zr_hg_" + k, 0.0, y, 0.0, name=kw.pop("name", "hg"), **kw)
BIGF = FULL(0.0, -4.0, 0.0, 12.0, 12.5)

BEATS = [
    # 1 마력, 영. / 이 왕국에서, 나 하나뿐이다.
    B(PZ, {"yo": [0.0, 3.2, 0], **CROWD}, look=DAY, text="마력, 영.",
      do=[fc("yo", "flustered"), *fcs("shock", "s1", "s3"), *fcs("laugh", "s2", "s4"), *still("yo", *CR), look("yo", 0, 4, 0.0)],
      props=[M("0000"), FULL(0.0, 0.6, 0.0, 8.0, 7.6)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["zr_tok", 0.0, 0.6], ["zr_fail", 0.35, 0.5]]),
    B(PZ, {"yo": [0.0, 5.6, 0]}, look=DAY, text="이 왕국에서, 나 하나뿐이다.",
      do=[fc("yo", "calm_sad"), pose("yo", STILL, 0, keep=True), look("yo", 14, 6, "w1")],
      shots=[solo(0, "yo", 0.52, 4, 0, amount=0.14)],
      sfx=[["zr_crowd", 0.0, 0.3]]),
    # 2 내 이름은 영. / 이름도 영, 마력도 영이다.
    B(PZ, {"yo": [0.0, 5.6, 0]}, look=DAY, text="내 이름은 영.",
      do=[fc("yo", "smile"), pose("yo", TALKH, 0, keep=True)],
      shots=[solo(0, "yo", 0.60, -4, 0)],
      sfx=[["zr_comic", "w2", 0.35]]),
    B(PZ, {"yo": [0.0, 5.4, 0]}, look=DAY, text="이름도 영, 마력도 영이다.",
      do=[fc("yo", "flustered"), *ramp("yo", STILL, SHRUG_S, "w1", 0.0)],
      shots=[solo(0, "yo", 0.46, 4, 0)],
      sfx=[["zr_tok", "w1", 0.45], ["zr_tok", "w3", 0.45]]),
    # 3 마법 학교 입학식. / 측정기에 손을 얹으면, / 네 칸에 숫자가 뜬다.
    B(PZ, {"s1": [3.6, 1.4, 160], "s2": [1.3, 3.0, 175], "s3": [-3.6, 1.4, 200], "s4": [-1.3, 3.0, 185]}, look=DAY, text="마법 학교 입학식.",
      do=[*still(*CR)],
      props=[M("blank"), P("zr_confetti", 0.0, 2.0, 0.0, name="cf"), FULL(0.0, -4.0, 0.0, 14.0, 13.0)],
      shots=[vshot(0, size=0.62, el=7, fov=56)],
      sfx=[["zr_fanfare", 0.0, 0.5], ["zr_birds", 0.0, 0.25]]),
    B(PZ, {"pr": [-3.6, 2.4, 338]}, look=DAY, text="측정기에 손을 얹으면,",
      do=[fc("pr", "proud"), pose("pr", {"larm.swing": 60, "larm.raise": 34, "rarm.swing": 10}, 0, keep=True)],
      props=[M("blank", 0.0), FULL(-0.9, 0.8, 0.0, 7.4, 7.0)],
      shots=[vshot(0, size=0.60, el=3, fov=52)],
      sfx=[["zr_wow", 0.0, 0.35]]),
    B(PZ, {}, look=DAY, text="네 칸에 숫자가 뜬다.", **close("zr_c_9000"),
      sfx=[["zr_tokrow", 0.0, 0.4], ["zr_ding", "w2", 0.45]]),
    # 4 루카는, 구천. / 역대 최고 기록이었다.
    B(PZ, {"lk": [3.0, 1.0, 14], "s3": [-4.4, -0.4, 20], "s4": [-5.8, 1.6, 30]}, look=DAY, text="루카는, 구천.",
      do=[fc("lk", "smug"), *fcs("awe", "s3", "s4"), pose("lk", ARMS_X, 0, keep=True), *still("s3", "s4")],
      props=[M("9000"), FULL(0.0, 0.0, 0.0, 8.6, 7.6)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["zr_ding", "w1", 0.55], ["zr_wow", "w1", 0.45]]),
    B(PZ, {"s1": [2.1, 4.6, 0], "s2": [-2.1, 4.6, 0], "s3": [0.0, 2.6, 0]}, look=DAY, text="역대 최고 기록이었다.",
      do=[*fcs("excited", "s1", "s2", "s3"), *wob("s1", CLAP, CLAP2, 0.0, 8, 0.2), *wob("s2", CLAP2, CLAP, 0.0, 8, 0.2), *wob("s3", CLAP, CLAP2, 0.05, 8, 0.2)],
      shots=[duo(0, ["s1", "s2", "s3"], 0.42, 0, 3)],
      sfx=[["zr_crowd", 0.0, 0.5], ["zr_fanfare", 0.0, 0.35]]),
    # 5 루카: 봤지? 천재는, 나야.
    B(PZ, {"lk": [0.0, 5.4, 0]}, look=DAY,
      do=[fc("lk", "smug"), fc("lk", "proud", "w1"), pose("lk", ARMS_X, 0, keep=True), *ramp("lk", ARMS_X, {"rarm.swing": 62, "rarm.raise": -36, "larm.swing": -12, "larm.raise": 34, "head.nod": -10}, "w1", 0.0)],
      shots=[solo(0, "lk", 0.54, -4, -3, amount=0.14)],
      sfx=[["zr_wow", "w1", 0.35]]),
    # 6 그리고 내 차례. / 영, 영, 영, 영.
    B(PZ, {"yo": [0.0, 5.4, 0]}, look=DAY, text="그리고 내 차례.",
      do=[fc("yo", "worried"), pose("yo", STILL, 0, keep=True), *ramp("yo", STILL, PALM, "w1", 0.0)],
      shots=[solo(0, "yo", 0.50, 4, 0)],
      sfx=[["zr_birds", 0.0, 0.2]]),
    B(PZ, {}, look=DAY, text="영, 영, 영, 영.", **close("zr_c_0000"),
      sfx=[["zr_tok", 0.05, 0.6], ["zr_tok", 0.32, 0.6], ["zr_tok", 0.58, 0.6], ["zr_tok", 0.84, 0.6], ["zr_fail", "w3", 0.5]]),
    # 7 교장: 허허. 고장인가? / 작은 마법이라도, 써 보게.
    B(PZ, {"pr": [0.0, 5.2, 0]}, look=DAY, text="허허. 고장인가?",
      do=[fc("pr", "suspicious"), pose("pr", THINK, 0, keep=True)],
      shots=[solo(0, "pr", 0.50, 4, 0)],
      sfx=[["zr_comic", "w1", 0.35]]),
    B(PZ, {"pr": [2.5, 3.6, 16], "yo": [-2.3, 4.2, 340]}, look=DAY, text="작은 마법이라도, 써 보게.",
      do=[fc("pr", "smile"), fc("yo", "worried"), pose("pr", OFFER, 0, keep=True), pose("yo", STILL, 0, keep=True)],
      shots=[duo(0, ["pr", "yo"], 0.40, 0, 3)],
      sfx=[["zr_birds", 0.0, 0.2]]),
    # 8 나는 촛불을, 딱 하나 켰다. / 그러자 숫자가, 구천구백구십구로 바뀌었다.
    B(PZ, {"yo": [0.0, 5.4, 0]}, look=DAY, text="나는 촛불을, 딱 하나 켰다.",
      do=[fc("yo", "determined"), fc("yo", "smile", "w3"), hold("yo", "zr_hcandle", 0), pose("yo", CANDLE, 0, keep=True)],
      shots=[solo(0, "yo", 0.50, -4, 0)],
      sfx=[["zr_light", "w2", 0.55]]),
    B(PZ, {}, look=DAY, text="그러자 숫자가, 구천구백구십구로 바뀌었다.", **close("zr_c_9999"),
      sfx=[["zr_roll", 0.0, 0.6], ["zr_ding", "w2", 0.55]]),
    # 9 루카: 푸하하. / 완전히 고장 났네.
    B(PZ, {"lk": [0.0, 5.2, 0]}, look=DAY, text="푸하하.",
      do=[fc("lk", "laugh"), *wob("lk", LAUGH, {**LAUGH, "torso.pitch": -5}, 0.0, 5, 0.2)],
      shots=[solo(0, "lk", 0.56, 4, -2)],
      sfx=[["zr_comic", 0.0, 0.4]]),
    B(PZ, {"lk": [2.2, 4.2, 12], "s2": [-2.2, 4.2, 348], "s1": [4.2, 1.8, 10], "s4": [-4.2, 1.8, 350]}, look=DAY, text="완전히 고장 났네.",
      do=[*fcs("laugh", "lk", "s2", "s1", "s4"), *wob("lk", LAUGH, {**LAUGH, "torso.pitch": -5}, 0.0, 7, 0.2), *wob("s2", {**LAUGH, "torso.pitch": -5}, LAUGH, 0.0, 7, 0.2), *still("s1", "s4")],
      props=[M("9999"), FULL(0.0, 1.0, 0.0, 9.4, 7.8)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["zr_crowd", 0.0, 0.5]]),
    # 10 측정기를 바꿔도, / 또 바꿔도, / 결과는 똑같이, 영.
    B(PZ, {"yo": [-3.2, 2.6, 338]}, look=DAY, text="측정기를 바꿔도,",
      do=[fc("yo", "worried"), pose("yo", STILL, 0, keep=True)],
      props=[M("0000", 0.0), FULL(-0.7, 0.8, 0.0, 7.4, 7.0)],
      shots=[vshot(0, size=0.60, el=3, fov=52)],
      sfx=[["zr_tok", "w1", 0.55]]),
    B(PZ, {"yo": [3.2, 2.6, 22]}, look=DAY, text="또 바꿔도,",
      do=[fc("yo", "flustered"), pose("yo", STILL, 0, keep=True)],
      props=[M("0000", 0.0), FULL(0.7, 0.8, 0.0, 7.4, 7.0)],
      shots=[vshot(0, size=0.60, el=3, fov=52)],
      sfx=[["zr_tok", "w1", 0.55]]),
    B(PZ, {"yo": [0.0, 4.6, 0]}, look=DAY, text="결과는 똑같이, 영.",
      do=[fc("yo", "calm_sad"), pose("yo", SAD, 0, keep=True)],
      props=[P("zr_m_0000", 4.9, -1.6, 0.0, name="m1", yaw=-14), P("zr_m_0000", -4.9, -1.6, 0.0, name="m2", yaw=14), P("zr_m_0000", 0.0, -3.4, 0.0, name="m3"), FULL(0.0, 0.0, 0.0, 11.0, 8.0)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["zr_fail", "w2", 0.55]]),
    # 11 교장: 미안하네. / 마력이 없으면, 입학할 수 없어.
    B(PZ, {"pr": [0.0, 5.2, 0]}, look=DAY,
      do=[fc("pr", "calm_sad"), pose("pr", {"arms.swing": (44, 44), "arms.raise": (-18, -18), "head.nod": 10}, 0, keep=True)],
      shots=[solo(0, "pr", 0.56, -4, 0, amount=0.12)],
      sfx=[["zr_fail", 0.0, 0.3]]),
    # 12 그렇게 쫓겨났다. / 고장 난 측정기를, 선물로 받고.
    B(PZ, {"yo": [0.0, -1.0, 180]}, look=DAY, text="그렇게 쫓겨났다.",
      do=[stroll("yo", 0.0, -6.0, pace=0.75), pose("yo", SAD, 0, keep=True)],
      props=[FULL(0.0, -3.0, 0.0, 9.0, 9.0)],
      shots=[vshot(0, size=0.60, el=6, fov=54)],
      sfx=[["zr_fail", 0.0, 0.45]]),
    B(PZ, {"yo": [0.0, 5.4, 0]}, look=DAY, text="고장 난 측정기를, 선물로 받고.",
      do=[fc("yo", "tearsmile"), hold("yo", "zr_hmini", 0), pose("yo", CARRYM, 0, keep=True)],
      shots=[solo(0, "yo", 0.46, 4, 0)],
      sfx=[["zr_comic", "w3", 0.4]]),
    # 13 내가 간 곳은, 성벽 바깥, / 아무도 안 사는 등대였다.
    B(CL, {"yo": [1.2, 5.6, 200]}, look=EVE, text="내가 간 곳은, 성벽 바깥,",
      do=[stroll("yo", 0.2, 0.8, pace=0.7), hold("yo", "zr_hmini", 0), pose("yo", CARRYM, 0, keep=True)],
      props=[FULL(0.0, -1.0, 0.0, 11.0, 12.0)],
      shots=[vshot(0, size=0.62, el=4, fov=56)],
      sfx=[["zr_sea", 0.0, 0.5]]),
    B(CL, {}, look=EVE, text="아무도 안 사는 등대였다.",
      props=[FULL(-3.2, -8.0, 0.0, 9.0, 13.5)],
      shots=[vshot(0, size=0.66, el=1, fov=52)],
      sfx=[["zr_sea", 0.0, 0.5], ["zr_warm", 0.3, 0.3]]),
    # 14 촛불 하나를 켜면, / 구천구백구십구. / 하나 더 켜면, / 구천구백구십팔.
    B(LI, {"yo": [2.4, 2.6, 18]}, look=NIGHT + "+table", text="촛불 하나를 켜면,",
      do=[fc("yo", "smile"), pose("yo", {"rarm.swing": 58, "rarm.raise": -16, "larm.swing": 8, "head.nod": 6}, 0, keep=True)],
      props=[P("zr_candle", 0.5, 1.2, 2.2, name="c1"), P("zr_mini_0000", -1.1, 1.0, 2.2, name="mm"), FULL(0.5, 1.6, 0.0, 6.8, 6.4)],
      shots=[vshot(0, size=0.60, el=4, fov=52)],
      sfx=[["zr_light", 0.1, 0.55], ["zr_night", 0.0, 0.3]]),
    B(LI, {}, look=NIGHT, text="구천구백구십구.", **close("zr_c_9999"),
      sfx=[["zr_roll", 0.0, 0.5], ["zr_ding", 0.4, 0.4]]),
    B(LI, {"yo": [2.4, 2.6, 18]}, look=NIGHT + "+table", text="하나 더 켜면,",
      do=[fc("yo", "suspicious"), pose("yo", {"rarm.swing": 58, "rarm.raise": -16, "larm.swing": 8, "head.nod": 6}, 0, keep=True)],
      props=[P("zr_candles2", 0.5, 1.2, 2.2, name="c1"), P("zr_mini_9999", -1.1, 1.0, 2.2, name="mm"), FULL(0.5, 1.6, 0.0, 6.4, 6.0)],
      shots=[vshot(0, size=0.60, el=4, fov=52)],
      sfx=[["zr_light", 0.1, 0.55], ["zr_night", 0.0, 0.3]]),
    B(LI, {}, look=NIGHT, text="구천구백구십팔.", **close("zr_c_9998"),
      sfx=[["zr_tok", 0.25, 0.6], ["zr_ding", 0.4, 0.4]]),
    # 15 영: 거꾸로 세네. / 역시, 고장이야.
    B(LI, {"yo": [0.0, 5.4, 0]}, look=NIGHT, text="거꾸로 세네.",
      do=[fc("yo", "suspicious"), pose("yo", THINK, 0, keep=True)],
      shots=[solo(0, "yo", 0.54, 4, 0)],
      sfx=[["zr_night", 0.0, 0.3]]),
    B(LI, {"yo": [0.0, 5.4, 0]}, look=NIGHT, text="역시, 고장이야.",
      do=[fc("yo", "smile"), hold("yo", "zr_hmini", 0), pose("yo", CARRYM, 0, keep=True), look("yo", 0, 10, 0.0)],
      shots=[solo(0, "yo", 0.48, -4, 0)],
      sfx=[["zr_comic", "w1", 0.4], ["zr_night", 0.0, 0.3]]),
    # 16 너무 추운 밤엔, / 있는 힘껏, 불을 피워 봤다.
    B(LI, {"yo": [0.0, 5.4, 0]}, look=NIGHT, text="너무 추운 밤엔,",
      do=[fc("yo", "cold"), *wob("yo", HUG, {**HUG, "torso.pitch": 4}, 0.0, 7, 0.22)],
      shots=[solo(0, "yo", 0.50, 4, 0)],
      sfx=[["zr_night", 0.0, 0.35]]),
    B(LI, {"yo": [0.0, 2.6, 0]}, look=NIGHT, text="있는 힘껏, 불을 피워 봤다.",
      do=[fc("yo", "grit"), *wob("yo", EFFORT, EFFORT2, 0.0, 10, 0.18)],
      props=[P("zr_blaze", 0.0, 4.6, 0.0, name="bz"), FULL(0.0, 2.8, 0.0, 7.4, 7.6)],
      shots=[vshot(0, size=0.60, el=3, fov=52)],
      sfx=[["zr_blaze", 0.0, 0.6]]),
    # 17 숫자가 미친 듯이 돌더니, / 창밖이, 환해졌다.
    B(LI, {}, look=NIGHT, text="숫자가 미친 듯이 돌더니,", **close("zr_c_spin"),
      sfx=[["zr_spin", 0.0, 0.6]]),
    B(LI, {"yo": [0.0, 3.2, 0]}, look=FLASH, text="창밖이, 환해졌다.",
      do=[fc("yo", "shock"), *still("yo")],
      props=[FULL(0.0, -1.0, 0.0, 9.4, 9.4)],
      shots=[vshot(0, size=0.62, el=3, fov=56)],
      sfx=[["zr_flash", 0.0, 0.65]]),
    # 18 영: 어? / 벌써, 아침이네.
    B(LI, {"yo": [0.0, 5.4, 0]}, look=FLASH,
      do=[fc("yo", "awe"), fc("yo", "smile", "w1"), look("yo", 20, -4, 0.0), look("yo", 0, 0, "w1"), *still("yo")],
      shots=[solo(0, "yo", 0.54, 4, 0)],
      sfx=[["zr_birds", 0.0, 0.35]]),
    # 19 밤 열두 시였다.
    B(LI, {}, look=NIGHT, **close("zr_clock", w=5.6, h=6.2),
      sfx=[["zr_owl", 0.1, 0.6], ["zr_tok", 0.5, 0.4]]),
    # 20 안개가 답답해서, / 후, 불었더니, / 구름이 전부 날아갔다.
    B(CL, {"yo": [0.0, 5.0, 0]}, look=FOG, text="안개가 답답해서,",
      do=[fc("yo", "sulky"), pose("yo", ARMS_X, 0, keep=True)],
      shots=[solo(0, "yo", 0.44, 4, 0)],
      sfx=[["zr_sea", 0.0, 0.4]]),
    B(CL, {"yo": [0.0, 5.4, 0]}, look=FOG, text="후, 불었더니,",
      do=[fc("yo", "whisper"), pose("yo", {"torso.pitch": 8, "head.nod": -4, "arms.swing": (-14, -14)}, 0, keep=True)],
      props=[P("zr_puff", 0.0, 6.4, 4.0, name="pf")],
      shots=[solo(0, "yo", 0.56, 14, 0)],
      sfx=[["zr_blow", 0.0, 0.6]]),
    B(CL, {"yo": [0.6, 4.4, 180]}, look=CLEAR, text="구름이 전부 날아갔다.",
      do=[pose("yo", STILL, 0, keep=True)],
      props=[P("zr_clouds_go", 0.0, -8.0, 0.0, name="cg"), FULL(0.0, -2.0, 0.0, 11.0, 12.5)],
      shots=[vshot(0, size=0.62, el=3, fov=56)],
      sfx=[["zr_whoosh", 0.0, 0.65]]),
    # 21 영: 오늘은, 날씨가 좋네.
    B(CL, {"yo": [0.0, 5.2, 0]}, look=CLEAR,
      do=[fc("yo", "relief"), fc("yo", "smile", "w1"), pose("yo", {"arms.swing": (10, 10), "arms.raise": (24, 24), "head.nod": -6}, 0, keep=True)],
      shots=[solo(0, "yo", 0.50, -4, 0)],
      sfx=[["zr_birds", 0.0, 0.4], ["zr_sea", 0.0, 0.3]]),
    # 22 그때, 성에서, / 종이 울렸다.
    B(CL, {"yo": [0.0, 5.0, 0]}, look=DARKC, text="그때, 성에서,",
      do=[fc("yo", "shock"), look("yo", 24, 0, 0.0), *still("yo")],
      shots=[solo(0, "yo", 0.48, 4, 0)],
      sfx=[["zr_bell", 0.0, 0.5]]),
    B(CL, {}, look=DARKC, text="종이 울렸다.", **close("zr_bell", w=5.6, h=6.2, size=0.60),
      sfx=[["zr_bell", 0.0, 0.65]]),
    # 23 병사: 허기다. / 허기가 나타났다.
    B(PZ, {"sd": [0.0, 5.2, 0]}, look=DARK, text="허기다.",
      do=[fc("sd", "scream"), pose("sd", SHOUT, 0, keep=True)],
      shots=[solo(0, "sd", 0.56, 4, -2)],
      sfx=[["zr_bell", 0.0, 0.35]]),
    B(PZ, {"sd": [2.8, 4.0, 200]}, look=DARK, text="허기가 나타났다.",
      do=[pose("sd", {"rarm.swing": 110, "rarm.raise": 6, "torso.pitch": -6}, 0, keep=True)],
      props=[HG("roar"), FULL(0.4, -3.0, 0.0, 12.0, 12.0)],
      shots=[vshot(0, size=0.62, el=0, fov=58)],
      sfx=[["zr_step", 0.0, 0.65], ["zr_growl", 0.3, 0.6]]),
    # 24 천 년을 굶은 괴물, 허기. / 녀석은, 마력을 먹는다.
    B(PZ, {}, look=DARK, text="천 년을 굶은 괴물, 허기.",
      props=[HG("idle"), FULL(0.0, -5.0, 0.0, 11.0, 11.6)],
      shots=[vshot(0, size=0.64, el=-1, fov=54)],
      sfx=[["zr_growl", 0.0, 0.6]]),
    B(PZ, {}, look=DARK, text="녀석은, 마력을 먹는다.",
      props=[HG("roar"), FULL(0.0, -4.0, 3.4, 8.2, 7.4)],
      shots=[vshot(0, size=0.64, el=0, fov=52)],
      sfx=[["zr_step", 0.0, 0.5], ["zr_growl", "w1", 0.5]]),
    # 25 불을 쏘면, 불을 먹고. / 번개를 쏘면, 번개를 먹었다.
    B(PZ, {"s1": [3.4, 4.6, 190], "sd": [-3.4, 4.6, 170]}, look=DARK, text="불을 쏘면, 불을 먹고.",
      do=[pose("s1", CASTW, 0, keep=True), pose("sd", CASTW, 0, keep=True)],
      props=[HG("gulp"), P("zr_fire", 3.0, 3.4, 4.0, name="f1", hide=0.62, path=[[0.0, 3.0, 3.4, 0, 4.0], [0.6, 0.3, -1.6, 0, 6.6]]), P("zr_fire", -3.0, 3.4, 4.0, name="f2", hide=0.76, path=[[0.0, -3.0, 3.4, 0, 4.0], [0.16, -3.0, 3.4, 0, 4.0], [0.74, -0.3, -1.6, 0, 6.6]]), BIGF],
      shots=[vshot(0, size=0.62, el=1, fov=58)],
      sfx=[["zr_fire", 0.0, 0.6], ["zr_fire", 0.15, 0.5], ["zr_gulp", 0.7, 0.65]]),
    B(PZ, {"s2": [3.4, 4.6, 190], "s4": [-3.4, 4.6, 170]}, look=DARK, text="번개를 쏘면, 번개를 먹었다.",
      do=[pose("s2", CASTW, 0, keep=True), pose("s4", CASTW, 0, keep=True)],
      props=[HG("gulp", scale=1.12), P("zr_bolt", 0.0, 1.0, 5.4, name="bo", hide=0.55), BIGF],
      shots=[vshot(0, size=0.62, el=1, fov=58)],
      sfx=[["zr_bolt", 0.0, 0.6], ["zr_gulp", 0.6, 0.65], ["zr_step", "w2", 0.5]]),
    # 26 루카: 내 마력 구천을, / 전부 받아라.
    B(PZ, {"lk": [0.0, 5.2, 0]}, look=DARK, text="내 마력 구천을,",
      do=[fc("lk", "determined"), hold("lk", "zr_wand", 0), pose("lk", {"rarm.swing": 70, "rarm.raise": 26, "larm.swing": 10}, 0, keep=True)],
      shots=[solo(0, "lk", 0.50, -4, -3, amount=0.14)],
      sfx=[["zr_rise", 0.0, 0.45]]),
    B(PZ, {"lk": [0.0, 6.4, 180]}, look=DARK, text="전부 받아라.",
      do=[hold("lk", "zr_wand", 0), pose("lk", CASTW, 0, keep=True)],
      props=[HG("roar"), P("zr_beam9", 0.0, 4.6, 4.2, name="bm"), FULL(0.0, -2.0, 0.0, 11.4, 12.0)],
      shots=[vshot(0, size=0.62, el=3, fov=58)],
      sfx=[["zr_beam", 0.0, 0.7]]),
    # 27 꿀꺽. / 한입이었다. / 루카의 숫자가, 영이 됐다.
    B(PZ, {}, look=DARK, text="꿀꺽. 한입이었다.",
      props=[HG("gulp"), FULL(0.0, -4.4, 1.0, 9.6, 10.0)],
      shots=[vshot(0, size=0.64, el=0, fov=52)],
      sfx=[["zr_gulp", 0.1, 0.75]]),
    B(PZ, {}, look=DARK, text="루카의 숫자가,", **close("zr_c_9to0"),
      sfx=[["zr_roll", 0.0, 0.6], ["zr_fail", 0.6, 0.45]]),
    B(PZ, {"lk": [0.0, 5.2, 0]}, look=DARK, text="영이 됐다.",
      do=[fc("lk", "fear"), pose("lk", HANDS_LOOK, 0, keep=True)],
      shots=[solo(0, "lk", 0.58, 4, 0)],
      sfx=[["zr_fail", 0.0, 0.45]]),
    # 28 허기: 모자라. / 아직도, 배고파.
    B(PZ, {}, look=DARK,
      props=[HG("talk"), FULL(0.0, -4.6, 1.4, 9.4, 9.6)],
      shots=[vshot(0, size=0.66, el=-1, fov=52)],
      sfx=[["zr_growl", 0.0, 0.45]]),
    # 29 나는 측정기를 안고, / 성으로 달렸다.
    B(CL, {"yo": [2.6, 1.0, 20]}, look=DARKC, text="나는 측정기를 안고,",
      do=[fc("yo", "determined"), hold("yo", "zr_hmini", 0), pose("yo", CARRYM, 0, keep=True)],
      shots=[solo(0, "yo", 0.48, 4, 0)],
      sfx=[["zr_run", 0.3, 0.45]]),
    B(CL, {"yo": [1.6, -3.0, 8]}, look=DARKC, text="성으로 달렸다.",
      do=[dict(who="yo", do="run", to=[-0.6, 9.0], at=0.0, stop=False), fc("yo", "determined")],
      props=[P("zr_speed", 0.0, -2.0, 0.0, name="sp"), FULL(0.4, 0.8, 0.0, 8.6, 8.6)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["zr_run", 0.0, 0.6]]),
    # 30 루카: 오지 마. / 넌, 마력이 영이잖아.
    B(PZ, {"lk": [0.0, 5.2, 0]}, look=DARK, text="오지 마.",
      do=[fc("lk", "scream"), pose("lk", STOP, 0, keep=True)],
      shots=[solo(0, "lk", 0.54, 4, 0)],
      sfx=[["zr_step", 0.0, 0.4]]),
    B(PZ, {"lk": [2.6, 3.4, 12], "yo": [-2.4, 4.6, 346]}, look=DARK, text="넌, 마력이 영이잖아.",
      do=[fc("lk", "worried"), fc("yo", "neutral"), pose("lk", STOP, 0, keep=True), hold("yo", "zr_hmini", 0), pose("yo", CARRYM, 0, keep=True)],
      shots=[duo(0, ["lk", "yo"], 0.40, 0, 3)],
      sfx=[["zr_growl", 0.0, 0.3]]),
    # 31 맞다. / 영이니까, 뺏길 것도 없다.
    B(PZ, {"yo": [0.0, 5.4, 0]}, look=DARK,
      do=[fc("yo", "neutral"), fc("yo", "smile", "w1"), hold("yo", "zr_hmini", 0), pose("yo", CARRYM, 0, keep=True)],
      shots=[solo(0, "yo", 0.54, -4, -2, amount=0.16)],
      sfx=[["zr_comic", "w1", 0.35]]),
    # 32 그런데 가까이서 보니, / 허기는, 울고 있었다.
    B(PZ, {"yo": [0.0, 3.2, 180]}, look=DARK, text="그런데 가까이서 보니,",
      do=[pose("yo", {**STILL, "head.nod": -16}, 0, keep=True)],
      props=[HG("idle", -7.0), FULL(0.0, -3.0, 0.0, 11.4, 12.0)],
      shots=[vshot(0, size=0.64, el=2, fov=56)],
      sfx=[["zr_step", 0.0, 0.35]]),
    B(PZ, {}, look=DARK, text="허기는, 울고 있었다.",
      props=[HG("cry"), FULL(0.0, -4.2, 4.0, 7.6, 6.8)],
      shots=[vshot(0, size=0.64, el=0, fov=50)],
      sfx=[["zr_tear", 0.2, 0.6], ["zr_tear", 1.2, 0.5]]),
    # 33 허기: 한 번도, 배부른 적이, 없어.
    B(PZ, {}, look=DARK,
      props=[HG("talk"), FULL(0.0, -4.4, 2.6, 8.6, 8.2)],
      shots=[vshot(0, size=0.66, el=0, fov=50)],
      sfx=[["zr_growl", 0.0, 0.35], ["zr_tear", "w3", 0.45]]),
    # 34 영: 그럼, 내 거라도, 먹을래? / 조금밖에, 없지만.
    B(PZ, {"yo": [0.0, 5.4, 0]}, look=DARK, text="그럼, 내 거라도, 먹을래?",
      do=[fc("yo", "smile"), *ramp("yo", STILL, {"rarm.swing": 76, "rarm.raise": 22, "larm.swing": 6, "head.nod": -6}, "w1", 0.0)],
      shots=[solo(0, "yo", 0.50, 4, -3)],
      sfx=[["zr_warm", 0.0, 0.4]]),
    B(PZ, {"yo": [0.0, 5.4, 0]}, look=DARK, text="조금밖에, 없지만.",
      do=[fc("yo", "shy"), pose("yo", {"rarm.swing": 76, "rarm.raise": 22, "larm.swing": 6, "head.nod": -4, "head.tilt": 8}, 0, keep=True)],
      shots=[solo(0, "yo", 0.60, -4, -2)],
      sfx=[["zr_comic", "w1", 0.3]]),
    # 35 허기가, 내 손에, 입을 댔다. / 측정기가, 돌기 시작했다.
    B(PZ, {"yo": [0.0, 4.2, 180]}, look=DARK, text="허기가, 내 손에, 입을 댔다.",
      do=[pose("yo", GIVEH, 0, keep=True)],
      props=[HG("sip"), FULL(0.0, -2.0, 0.0, 10.6, 11.0)],
      shots=[vshot(0, size=0.64, el=5, fov=56)],
      sfx=[["zr_pour", "w1", 0.5]]),
    B(PZ, {}, look=DARK, text="측정기가, 돌기 시작했다.", **close("zr_c_9999"),
      sfx=[["zr_roll", 0.0, 0.6], ["zr_pour", 0.0, 0.35]]),
    # 36 구천구백구십구. 오천. 영. / 그리고, 다시 구천구백구십구.
    B(PZ, {}, look=DARK, **close("zr_c_feed"),
      sfx=[["zr_roll", 0.0, 0.5], ["zr_roll", "w1-0.3", 0.5], ["zr_roll", "w2-0.3", 0.5], ["zr_ding", "w4", 0.5]]),
    # 37 한 바퀴, 열 바퀴, 만 바퀴. / 숫자는, 멈추지 않았다.
    B(PZ, {"yo": [0.0, 4.2, 180]}, look=DARK, text="한 바퀴, 열 바퀴, 만 바퀴.",
      do=[pose("yo", GIVEH, 0, keep=True)],
      props=[HG("sip", scale=1.1), P("zr_mini_spin", 2.6, 4.6, 0.0, name="ms", scale=1.5), P("zr_spark", 0.0, 0.0, 1.0, name="sk"), FULL(0.0, -2.0, 0.0, 11.4, 11.6)],
      shots=[vshot(0, size=0.64, el=5, fov=56)],
      sfx=[["zr_spin", 0.0, 0.5], ["zr_rise", 0.0, 0.5]]),
    B(PZ, {}, look=DARK, text="숫자는, 멈추지 않았다.", **close("zr_c_spin"),
      sfx=[["zr_spin", 0.0, 0.6], ["zr_rise", 0.0, 0.4]]),
    # 38 교장: 잠깐. / 영 다음에, 어떻게 구천구백구십구가 나오지?
    B(PZ, {"pr": [0.0, 5.0, 0]}, look=DARK, text="잠깐.",
      do=[fc("pr", "shock"), pose("pr", STOP, 0, keep=True)],
      shots=[solo(0, "pr", 0.60, 4, 0)],
      sfx=[["zr_realize", 0.0, 0.5]]),
    B(PZ, {}, look=DARK, text="영 다음에, 어떻게 구천구백구십구가 나오지?", **close("zr_c_zero9"),
      sfx=[["zr_roll", 0.5, 0.5], ["zr_ding", "w3", 0.4]]),
    # 39 교장: 앞에, 숫자가, 더 있는 거야.
    B(PZ, {"pr": [0.0, 5.0, 0]}, look=DARK,
      do=[fc("pr", "awe"), fc("pr", "excited", "w2"), *ramp("pr", STILL, SPREAD, "w1", 0.0)],
      shots=[solo(0, "pr", 0.50, -4, -2, amount=0.18)],
      sfx=[["zr_realize", 0.0, 0.6], ["zr_rise", 0.0, 0.4]]),
    # 40 쩍. 측정기가 갈라지고, / 숨어 있던 영이, 쏟아져 나왔다.
    B(PZ, {}, look=DARK, text="쩍. 측정기가 갈라지고,", **close("zr_c_crack"),
      sfx=[["zr_crack", 0.0, 0.75], ["zr_zeros", 0.7, 0.4]]),
    B(PZ, {"yo": [0.0, 1.6, 0], "lk": [4.6, 0.4, 14], "pr": [-4.6, 0.4, 346]}, look=GOLD, text="숨어 있던 영이, 쏟아져 나왔다.",
      do=[*fcs("shock", "yo", "lk", "pr"), *[pose(w, SPREAD, 0, keep=True) for w in ("yo", "lk", "pr")]],
      props=[P("zr_zeros_burst", 0.0, -2.6, 0.0, name="zb"), FULL(0.0, -0.6, 0.0, 12.0, 11.0)],
      shots=[vshot(0, size=0.62, el=5, fov=58)],
      sfx=[["zr_burst", 0.0, 0.7], ["zr_boom", 0.1, 0.55]]),
    # 41 영은 광장을 덮고, / 성벽을 넘어, / 등대까지 이어졌다.
    B(PZ, {}, look=GOLD, text="영은 광장을 덮고,",
      props=[P("zr_zeros_flow", 0.0, 0.0, 0.0, name="zf"), FULL(0.0, -2.0, 0.0, 11.0, 11.0)],
      shots=[vshot(0, size=0.62, el=14, fov=58)],
      sfx=[["zr_zeros", 0.0, 0.6]]),
    B(PZ, {"s1": [3.4, 5.0, 10], "s2": [1.2, 5.6, 4], "s3": [-3.4, 5.0, 350], "s4": [-1.2, 5.6, 356]}, look=GOLD, text="성벽을 넘어,",
      do=[*fcs("awe", *CR), *still(*CR), *[look(w, 0, -14, 0.0) for w in CR]],
      props=[P("zr_zeros_pile", 0.0, -1.4, 0.0, name="zp"), FULL(0.0, 1.6, 0.0, 9.6, 8.4)],
      shots=[vshot(0, size=0.62, el=4, fov=54)],
      sfx=[["zr_zeros", 0.0, 0.55]]),
    B(CL, {}, look=CLEAR, text="등대까지 이어졌다.",
      props=[P("zr_zeros_line", 0.0, 0.0, 0.0, name="zl"), FULL(-0.6, -4.0, 0.0, 12.5, 13.5)],
      shots=[vshot(0, size=0.64, el=8, fov=58)],
      sfx=[["zr_zeros", 0.0, 0.4], ["zr_boom", 0.0, 0.4]]),
    # 42 고장이 아니었다. / 칸이, 모자랐던 거다.
    B(PZ, {"yo": [0.0, 5.4, 0]}, look=GOLD, text="고장이 아니었다.",
      do=[fc("yo", "awe"), pose("yo", STILL, 0, keep=True)],
      props=[P("zr_zeros_pile", 0.0, -2.0, 0.0, name="zp")],
      shots=[solo(0, "yo", 0.48, 4, 0, amount=0.14)],
      sfx=[["zr_warm", 0.0, 0.45]]),
    B(PZ, {"yo": [0.0, 5.4, 0]}, look=GOLD, text="칸이, 모자랐던 거다.",
      do=[fc("yo", "neutral"), fc("yo", "proud", "w1"), pose("yo", STILL, 0, keep=True)],
      props=[P("zr_zeros_pile", 0.0, -2.0, 0.0, name="zp")],
      shots=[solo(0, "yo", 0.62, -4, 0, amount=0.14)],
      sfx=[["zr_boom", "w1", 0.5]]),
    # 43 허기: 끄윽.
    B(PZ, {}, look=GOLD,
      props=[HG("burp"), FULL(0.0, -4.6, 0.6, 10.4, 10.6)],
      shots=[vshot(0, size=0.64, el=0, fov=52)],
      sfx=[["zr_burp", 0.05, 0.7]]),
    # 44 천 년 만의, 첫 트림이었다.
    B(PZ, {"yo": [2.6, 3.0, 20], "lk": [-2.6, 3.0, 340]}, look=GOLD,
      do=[*fcs("laugh", "yo"), fc("lk", "shock"), *still("yo", "lk")],
      props=[HG("full", -7.0), FULL(0.0, -2.8, 0.0, 11.0, 11.4)],
      shots=[vshot(0, size=0.64, el=2, fov=56)],
      sfx=[["zr_comic", "w3", 0.4], ["zr_warm", 0.0, 0.35]]),
    # 45 배부른 허기는, / 먹은 마력을 돌려주고, / 강아지만 해졌다.
    B(PZ, {"s1": [4.0, 4.0, 10], "s3": [-4.0, 4.0, 350]}, look=GOLD, text="배부른 허기는, 먹은 마력을 돌려주고,",
      do=[*fcs("cheer", "s1", "s3"), *[pose(w, SPREAD, 0, keep=True) for w in ("s1", "s3")]],
      props=[HG("shrink", -5.0), P("zr_return", 0.0, 0.0, 0.0, name="rt"), FULL(0.0, -2.0, 0.0, 11.6, 11.4)],
      shots=[vshot(0, size=0.62, el=3, fov=56)],
      sfx=[["zr_shrink", 0.1, 0.6], ["zr_wow", 0.4, 0.45]]),
    B(PZ, {}, look=GOLD, text="강아지만 해졌다.",
      props=[P("zr_pup", 0.0, 5.0, 0.0, name="pp"), mk("cv", 0.0, 5.0, -0.5, 3.0, 2.9)],
      shots=[vshot(0, size=0.54, el=8, fov=48)],
      sfx=[["zr_pup", 0.0, 0.6], ["zr_pup", 0.7, 0.45]]),
    # 46 루카: 미안해. / 내가, 천재인 줄 알았어.
    B(PZ, {"lk": [0.0, 5.2, 0]}, look=GOLD,
      do=[fc("lk", "calm_sad"), fc("lk", "shy", "w1"), pose("lk", {"rarm.swing": 24, "rarm.raise": 10, "larm.swing": 6, "head.nod": 12}, 0, keep=True)],
      shots=[solo(0, "lk", 0.54, 4, 0)],
      sfx=[["zr_warm", 0.0, 0.35]]),
    # 47 영: 괜찮아. / 나도, 고장인 줄 알았어.
    B(PZ, {"yo": [2.2, 4.6, 14], "lk": [-2.3, 4.4, 346]}, look=GOLD,
      do=[fc("yo", "smile"), fc("lk", "tearsmile"), hold("yo", "zr_hpup", 0), pose("yo", CARRYM, 0, keep=True), pose("lk", STILL, 0, keep=True)],
      shots=[duo(0, ["yo", "lk"], 0.42, 0, 3)],
      sfx=[["zr_pup", "w2", 0.45]]),
    # 48 학교는, 성벽을 통째로, 새 측정기로 만들었다. / 칸이, 만 개.
    B(WL, {}, look=WOFF, text="학교는, 성벽을 통째로, 새 측정기로 만들었다.",
      props=[FULL(0.0, -5.0, 0.0, 15.0, 14.0)],
      shots=[vshot(0, size=0.64, el=2, fov=58)],
      sfx=[["zr_fanfare", 0.0, 0.5], ["zr_boom", "w2", 0.4]]),
    B(WL, {"yo": [1.4, 3.4, 170], "lk": [-1.4, 3.4, 190], "s1": [4.2, 2.0, 165], "s3": [-4.2, 2.0, 195]}, look=WOFF, text="칸이, 만 개.",
      do=[*[pose(w, {**STILL, "head.nod": -18}, 0, keep=True) for w in ("yo", "lk", "s1", "s3")]],
      props=[FULL(0.0, -1.0, 0.0, 11.4, 11.0)],
      shots=[vshot(0, size=0.62, el=4, fov=56)],
      sfx=[["zr_wow", 0.0, 0.5]]),
    # 49 교장: 자. 이제, 진짜 숫자를 보세.
    B(WL, {"pr": [0.0, 5.2, 0]}, look=WOFF,
      do=[fc("pr", "excited"), *ramp("pr", STILL, SPREAD, "w1", 0.0)],
      shots=[solo(0, "pr", 0.50, 4, -2)],
      sfx=[["zr_fanfare", 0.0, 0.35]]),
    # 50 나는, 손을 얹었다. / 영, 영, 영, 영, 영.
    B(WL, {"ys": [0.0, 5.2, 0]}, look=WOFF, text="나는, 손을 얹었다.",
      do=[fc("ys", "determined"), *ramp("ys", STILL, PALM, "w1", 0.0)],
      shots=[solo(0, "ys", 0.48, -4, 0)],
      sfx=[["zr_rise", 0.0, 0.5]]),
    B(WL, {}, look=WZERO, text="영, 영, 영, 영, 영.",
      props=[FULL(0.0, -6.0, 3.4, 8.0, 8.0)],
      shots=[vshot(0, size=0.66, el=0, fov=50)],
      sfx=[["zr_tokrow", 0.0, 0.6]]),
    # 51 만 칸이, 전부, 영이었다.
    B(WL, {"ys": [0.0, 1.0, 180], "pr": [3.6, 2.6, 170], "lk": [-3.6, 2.6, 190]}, look=WZERO,
      do=[*[pose(w, {**STILL, "head.nod": -16}, 0, keep=True) for w in ("ys", "pr", "lk")]],
      props=[FULL(0.0, -2.6, 0.0, 13.6, 13.0)],
      shots=[vshot(0, size=0.64, el=3, fov=58)],
      sfx=[["zr_boom", 0.0, 0.5], ["zr_fail", "w2", 0.45]]),
    # 52 루카: 이거, 또 고장이야?
    B(WL, {"lk": [0.0, 5.2, 0]}, look=WZERO,
      do=[fc("lk", "suspicious"), pose("lk", SHRUG_S, 0, keep=True)],
      shots=[solo(0, "lk", 0.52, 4, 0)],
      sfx=[["zr_comic", "w1", 0.45]]),
    # 53 아니. 칸이, 또 모자란다.
    B(WL, {"ys": [0.0, 5.4, 0]}, look=WZERO,
      do=[fc("ys", "smile"), fc("ys", "wink", "w2"), pose("ys", TALKH, 0, keep=True)],
      shots=[solo(0, "ys", 0.58, -4, 0)],
      sfx=[["zr_ding", "w2", 0.45]]),
    # 54 그래서 내 공식 기록은, 아직도. / 마력, 영.
    B(WL, {"ys": [0.0, 5.0, 0], "lk": [2.9, 3.4, 10], "pr": [-3.0, 3.2, 350]}, look=WZERO, text="그래서 내 공식 기록은, 아직도.",
      do=[*fcs("smile", "ys", "lk", "pr"), hold("ys", "zr_hpup", 0), pose("ys", CARRYM, 0, keep=True), *still("lk", "pr")],
      props=[P("zr_confetti", 0.0, 1.0, 0.0, name="cf"), FULL(0.0, 2.4, 0.0, 8.8, 8.0)],
      shots=[vshot(0, size=0.62, el=3, fov=54)],
      sfx=[["zr_warm", 0.0, 0.45]]),
    B(WL, {"ys": [0.0, 3.2, 0]}, look=WZERO, text="마력, 영.",
      do=[fc("ys", "laugh"), pose("ys", SHRUG_S, 0, keep=True)],
      props=[P("zr_m_0000", 0.0, -2.4, 0.0, name="mt"), FULL(0.0, 0.6, 0.0, 8.0, 7.6)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["zr_tok", "w1", 0.6], ["zr_ding", "w1+0.2", 0.4]]),
]
