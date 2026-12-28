# -*- coding: utf-8 -*-
# 38편 (사기꾼 사부의 진짜 제자) 장면 연출. build_clip.py 가 exec 로 읽음. 마당 kk_yard, 방 kk_room, 결투장 kk_arena, 장터 길 kk_road, 절벽 kk_cliff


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


CZ = {"kk_c_rumor": -2.2, "kk_c_shoes": -1.5, "kk_c_oldshoe": -2.2, "kk_c_bowl": -2.4, "kk_c_legs": -2.0}          # 클로즈업 소품별 카메라 높이 보정


def close(prop, name="cl", w=6.9, h=6.0, z=0.0, size=0.56, el=2, delay=None, **kw):
    """클로즈업 소품 하나와 카메라."""
    z = CZ.get(prop, z)
    return dict(props=[P(prop, 0.0, 5.0, 0.0, name=name, **({} if delay is None else {"delay": delay})), mk("cv", 0.0, 5.0, z, w, h)], shots=[vshot(0, size=size, el=el, **kw)])


# ---- 38편 자세와 자리
BEARD = {"rarm.swing": 96, "rarm.raise": -40, "larm.swing": -24, "larm.raise": 10, "head.nod": -8}   # 수염 쓰다듬기
BEARD2 = {**BEARD, "rarm.swing": 84}
BEHIND = {"arms.swing": (-30, -30), "arms.raise": (-6, -6), "head.nod": -8, "torso.pitch": -4}      # 뒷짐
BOWD = {"torso.pitch": 34, "head.nod": 18, "arms.swing": (30, 30), "arms.raise": (-22, -22)}
CLOTH = {"arms.swing": (74, 74), "arms.raise": (-6, -6), "head.nod": 4}                             # 빨래 두 손
SPINUP = {"rarm.swing": 180, "rarm.raise": 0, "larm.swing": 20, "larm.raise": 30, "head.nod": -4}    # 머리 위로 돌리기
AXEUP = {"rarm.swing": 160, "rarm.raise": 6, "larm.swing": 60, "larm.raise": 10, "torso.pitch": -6}
AXEDN = {"rarm.swing": 52, "rarm.raise": -6, "larm.swing": 40, "torso.pitch": 20, "head.nod": 10}
SCRUB = {"arms.swing": (62, 62), "arms.raise": (-20, -20), "torso.pitch": 18, "head.nod": 0}
SCRUB2 = {"arms.swing": (44, 80), "arms.raise": (-20, -20), "torso.pitch": 20, "head.nod": 0}
SOB = {"arms.swing": (118, 118), "arms.raise": (-34, -34), "head.nod": 14, "torso.pitch": 10}
KNEE1 = {"arms.swing": (10, 10), "arms.raise": (4, 4), "torso.roll": 3}
KNEE2 = {"arms.swing": (14, 14), "arms.raise": (7, 7), "torso.roll": -3}
BLOCKH = {"rarm.swing": 96, "rarm.raise": 4, "larm.swing": -10, "larm.raise": 8, "torso.pitch": 4, "lleg.swing": 14, "rleg.swing": -12}
JARD = 1.2                                              # 장독 속에서 내려간 깊이
JAR = P("kk_jar", 0.0, 4.0, 0.0, name="jar")
YA, RO, AR, RD, CL = "kk_yard", "kk_room", "kk_arena", "kk_road", "kk_cliff"
DAY, EVE, NIG, GOLD, MORN = "kk_yard_day", "kk_yard_eve", "kk_yard_night", "kk_yard_gold", "kk_yard_morn"
RW, RN, AD, AK, AG = "kk_room_warm", "kk_room_night", "kk_arena_day", "kk_arena_dark", "kk_arena_gold"
RDD, CE, CS = "kk_road_day", "kk_cliff_eve", "kk_cliff_sky"
CLS = lambda *a, **kw: close(*a, **kw)


def st(*w):
    return still(*w)


def ps(who, p):
    return pose(who, p, 0, keep=True)


BEATS = [
    # 1 나는, 천하제일 고수다.
    B(YA, {"hp": [0.0, 4.4, 0]}, look=DAY,
      do=[fc("hp", "proud"), ps("hp", ARMS_X)],
      props=[P("kk_flash", 0.0, -1.0, 0.0, name="fl")],
      shots=[solo(0, "hp", 0.46, 5, -4, amount=0.14)],
      sfx=[["kk_gong", 0.0, 0.5], ["kk_wind", 0.0, 0.3]]),
    # 2 라고, 속이고 다니는, / 사기꾼이다.
    B(YA, {"hp": [0.0, 4.8, 0]}, look=DAY, text="라고, 속이고 다니는,",
      do=[fc("hp", "whisper"), ps("hp", HUSH)],
      shots=[solo(0, "hp", 0.60, -4, 0)],
      sfx=[["kk_pop", 0.0, 0.4]]),
    B(YA, {"hp": [0.0, 4.8, 0]}, look=DAY, text="사기꾼이다.",
      do=[fc("hp", "wink"), ps("hp", SHRUG_S)],
      shots=[solo(0, "hp", 0.52, 4, 0)],
      sfx=[["kk_comic", 0.0, 0.5]]),
    # 3 무공은, 하나도 모른다.
    B(YA, {"hp": [0.0, 4.4, 0]}, look=DAY,
      do=[fc("hp", "flustered"), *wob("hp", NOPE, NOPE2, 0.0, 6, 0.24)],
      shots=[solo(0, "hp", 0.44, 0, 0)],
      sfx=[["kk_fail", 0.2, 0.45]]),
    # 4 발차기를 하면, / 내가 넘어진다.
    B(YA, {"hp": [0.6, 3.0, 40]}, look=DAY, text="발차기를 하면,",
      do=[fc("hp", "determined"), *ramp("hp", READY, KICK, "w0", 0.25)],
      props=[FULL(0.0, 3.0, 0.0, 8.4, 7.4)],
      shots=[vshot(0, size=0.62, el=2, fov=52)],
      sfx=[["kk_kick", 0.35, 0.6]]),
    B(YA, {"hp": [0.0, 3.4, 28]}, look=DAY, text="내가 넘어진다.",
      do=[sitf("hp", "dizzy"), ps("hp", {"arms.swing": (-22, -22), "arms.raise": (24, 24), "torso.pitch": -10, "head.tilt": 12})],
      props=[P("kk_dust", 0.0, 2.2, 0.0, name="du"), FULL(0.0, 3.4, -1.4, 6.6, 6.0)],
      shots=[vshot(0, size=0.64, el=17, fov=52)],
      sfx=[["kk_fall", 0.0, 0.65]]),
    # 5 다들, 내 수염만 보고, 속는다.
    B(RD, {"hp": [0.0, 3.8, 0], "g1": [3.3, 1.6, 25], "g2": [-3.2, 1.6, 335], "g3": [1.5, -0.8, 10], "g4": [-1.9, 0.2, 345]}, look=RDD,
      do=[fc("hp", "smug"), *shake("hp", BEARD, BEARD2, 0.0, 5, 0.42), *fcs("awe", "g1", "g2", "g3", "g4"), *[ps(w, PRAY) for w in ("g1", "g2", "g3", "g4")]],
      props=[FULL(0.0, 2.0, 0.0, 9.6, 8.6)],
      shots=[vshot(0, size=0.62, el=4, fov=54)],
      sfx=[["kk_crowd", 0.0, 0.35], ["kk_ding", "w3", 0.4]]),
    # 6 그런데 어느 날, / 한 아이가, 찾아왔다.
    B(YA, {"sl": [0.0, -1.0, 0]}, look=DAY, text="그런데 어느 날,",
      do=[stroll("sl", 0.0, 3.4, pace=0.7), fc("sl", "excited")],
      props=[FULL(0.0, 1.4, -0.9, 7.6, 7.4)],
      shots=[vshot(0, size=0.62, el=5, fov=54)],
      sfx=[["kk_birds", 0.0, 0.35], ["kk_wind", 0.0, 0.2]]),
    B(YA, {"hp": [2.0, 3.0, 20], "sl": [-1.7, 3.6, 330]}, look=DAY, text="한 아이가, 찾아왔다.",
      do=[fc("hp", "suspicious"), ps("hp", BEHIND), fc("sl", "awe"), ps("sl", STILL)],
      props=[FULL(0.4, 3.2, 0.0, 8.0, 8.5)],
      shots=[vshot(0, size=0.64, el=3, fov=52)],
      sfx=[["kk_pop", 0.0, 0.4]]),
    # 7 바우: 사부님! / 무공을, 가르쳐 주세요!
    B(YA, {"sl": [0.0, 5.0, 0]}, look=DAY,
      do=[fc("sl", "excited"), *ramp("sl", BOWD, FIST, "w1", -0.2)],
      shots=[solo(0, "sl", 0.47, -4, 0, amount=0.12)],
      sfx=[["kk_ding", 0.0, 0.35]]),
    # 8 아이가 내민 건, 동전 세 닢. / 전 재산이었다.
    B(YA, {}, look=DAY, text="아이가 내민 건, 동전 세 닢.", **close("kk_c_coins"),
      sfx=[["kk_coin", 0.1, 0.5], ["kk_coin", 0.35, 0.5], ["kk_coin", 0.6, 0.5]]),
    B(YA, {"hp": [2.0, 3.0, 20], "sl": [-1.7, 3.6, 330]}, look=DAY, text="전 재산이었다.",
      do=[fc("hp", "flustered"), ps("hp", STILL), fc("sl", "smile"), hold("sl", "kk_hcoins", 0), ps("sl", OFFER)],
      props=[FULL(0.4, 3.2, 0.0, 8.0, 8.5)],
      shots=[vshot(0, size=0.64, el=3, fov=52)],
      sfx=[["kk_comic", 0.0, 0.35]]),
    # 9 나는 딱 사흘만, 속이기로 했다.
    B(YA, {"hp": [0.0, 4.8, 0]}, look=DAY,
      do=[fc("hp", "suspicious"), fc("hp", "smug", "w3"), ps("hp", THINK)],
      shots=[solo(0, "hp", 0.54, 4, 0, amount=0.12)],
      sfx=[["kk_pop", 0.0, 0.35], ["kk_ding", "w3", 0.4]]),
    # 10 사부: 흠. / 먼저, 빨래부터 해라.
    B(YA, {"hp": [2.3, 3.4, 15], "sl": [-2.9, 4.0, 340]}, look=DAY,
      do=[fc("hp", "proud"), ps("hp", BEHIND), pose("hp", {"rarm.swing": 70, "rarm.raise": 24, "larm.swing": -24, "head.nod": -6}, "w1", keep=True), fc("sl", "awe"), ps("sl", STILL)],
      props=[P("kk_tub_big", -0.4, 0.8, 0.0, name="tb"), FULL(-0.3, 2.6, -0.4, 8.6, 9.6)],
      shots=[vshot(0, size=0.59, el=4, fov=52)],
      sfx=[["kk_gong", 0.0, 0.3]]),
    # 11 바우: 이것도, 무공인가요?
    B(YA, {"sl": [0.0, 5.0, 0]}, look=DAY,
      do=[fc("sl", "awe"), hold("sl", "kk_hcloth", 0), ps("sl", {**CLOTH, "head.tilt": 10})],
      shots=[solo(0, "sl", 0.52, 4, 0)],
      sfx=[["kk_pop", 0.0, 0.4]]),
    # 12 사부: 그럼. 빨래 신공이다.
    B(YA, {"hp": [0.0, 4.6, 0]}, look=DAY,
      do=[fc("hp", "proud"), *ramp("hp", BEHIND, {"rarm.swing": 60, "rarm.raise": 62, "larm.swing": -20, "head.nod": -8}, "w1", 0.0)],
      props=[P("kk_flash", 0.0, -1.0, 0.0, name="fl")],
      shots=[solo(0, "hp", 0.48, -5, -4, amount=0.14)],
      sfx=[["kk_gong", "w1", 0.5]]),
    # 13 사실은 그냥, / 빨래가 밀렸다.
    B(YA, {"hp": [0.0, 4.8, 0]}, look=DAY, text="사실은 그냥,",
      do=[fc("hp", "flustered"), ps("hp", SHRUG_S)],
      shots=[solo(0, "hp", 0.58, 4, 0)],
      sfx=[["kk_pop", 0.0, 0.4]]),
    B(YA, {"sl": [-2.3, 4.4, 14]}, look=DAY, text="빨래가 밀렸다.",
      do=[fc("sl", "excited"), ps("sl", CHEER)],
      props=[P("kk_tub_big", 1.3, 2.0, 0.0, name="tb", scale=1.45), FULL(0.0, 2.6, -0.4, 7.8, 9.0)],
      shots=[vshot(0, size=0.64, el=3, fov=52)],
      sfx=[["kk_comic", 0.0, 0.5]]),
    # 14 다음 날은 장작 패기. / 그다음 날은, 물 긷기.
    B(YA, {"sl": [-0.4, 2.2, 0]}, look=DAY, text="다음 날은 장작 패기.",
      do=[fc("sl", "determined"), hold("sl", "kk_haxe", 0), *ramp("sl", AXEUP, AXEDN, "w0", 0.5, n=4, step=0.05), ],
      props=[P("kk_stump", 0.85, 4.5, 0.0, name="sp"), P("kk_wood", -3.4, 0.6, 0.0, name="wd"), FULL(0.0, 3.2, 0.0, 7.4, 6.8)],
      shots=[vshot(0, size=0.64, el=4, fov=52)],
      sfx=[["kk_chop", 0.7, 0.6]]),
    B(YA, {}, look=DAY, text="그다음 날은, 물 긷기.", **close("kk_c_well"),
      sfx=[["kk_well", 0.0, 0.5], ["kk_drip", 1.1, 0.4]]),
    # 15 아이는, 한 번도 의심하지 않았다.
    B(YA, {"sl": [0.0, 3.0, 0]}, look=DAY,
      do=[fc("sl", "smile"), *shake("sl", SCRUB, SCRUB2, 0.0, 8, 0.3)],
      props=[P("kk_tub", 0.0, 4.5, 0.0, name="tb"), P("kk_line", 0.0, -1.0, 0.0, name="ln"), P("kk_bub", 0.0, 1.6, 1.6, name="bb"), FULL(0.0, 3.0, 0.0, 6.8, 6.2)],
      shots=[vshot(0, size=0.64, el=6, fov=52)],
      sfx=[["kk_wash", 0.0, 0.5], ["kk_bub", 0.6, 0.35]]),
    # 16 바우: 사부님! / 빨래에, 깊은 뜻이 있네요!
    B(YA, {"sl": [0.0, 4.8, 0]}, look=DAY,
      do=[fc("sl", "excited"), hold("sl", "kk_hcloth", 0), ps("sl", CLOTH)],
      props=[P("kk_line", 0.0, -1.0, 0.0, name="ln")],
      shots=[solo(0, "sl", 0.52, -4, 0, amount=0.12)],
      sfx=[["kk_ding", 0.0, 0.4]]),
    # 17 사부: 어, 그, 그렇지.
    B(YA, {"hp": [0.0, 4.8, 0]}, look=DAY,
      do=[fc("hp", "flustered"), *shake("hp", BEARD, BEARD2, 0.0, 6, 0.2)],
      shots=[solo(0, "hp", 0.56, 4, 0)],
      sfx=[["kk_comic", 0.0, 0.4]]),
    # 18 바우는 그걸, / 매일, / 천 번씩 했다.
    B(YA, {}, look=DAY, text="바우는 그걸,", **close("kk_c_wash"), sfx=[["kk_wash", 0.0, 0.55]]),
    B(YA, {}, look=EVE, text="매일,", **close("kk_c_chop"), sfx=[["kk_chop", 0.45, 0.6]]),
    B(YA, {"sl": [0.0, 3.6, 0]}, look=NIG, text="천 번씩 했다.",
      do=[fc("sl", "determined"), hold("sl", "kk_haxe", 0), *ramp("sl", AXEUP, AXEDN, "w0", 0.1, n=4, step=0.05)],
      props=[P("kk_wood", 3.0, 0.4, 0.0, name="w1", scale=1.4), P("kk_wood", -3.0, 0.4, 0.0, name="w2", scale=1.4), FULL(0.0, 3.0, 0.0, 7.4, 6.8)],
      shots=[vshot(0, size=0.64, el=5, fov=52)],
      sfx=[["kk_chop", 0.3, 0.55], ["kk_night", 0.0, 0.3]]),
    # 19 사부: 바우야. 밥은, 먹었니?
    B(RO, {"hp": [-0.4, 5.0, 0]}, look=RW,
      do=[fc("hp", "smile"), hold("hp", "kk_hbowl", 0), ps("hp", OFFER)],
      shots=[solo(0, "hp", 0.46, -4, 0)],
      sfx=[["kk_warm", 0.0, 0.45]]),
    # 20 같이 밥을 먹다 보니, / 사흘이, / 삼 년이 됐다.
    B(RO, {"hp": [2.0, 1.8, 15, 0.8], "sl": [-1.9, 2.2, 345, -0.2]}, look=RW, text="같이 밥을 먹다 보니,",
      do=[fc("hp", "laugh"), fc("sl", "laugh"), ps("hp", {"arms.swing": (46, 46), "arms.raise": (-10, -10)}), ps("sl", {"arms.swing": (46, 46), "arms.raise": (-10, -10)})],
      props=[P("kk_table", 0.0, 5.4, 0.0, name="tb", scale=1.35), FULL(0.1, 3.4, -1.6, 7.8, 7.8)],
      shots=[vshot(0, size=0.64, el=8, fov=52)],
      sfx=[["kk_eat", 0.0, 0.5], ["kk_eat", 0.9, 0.4]]),
    B(YA, {"hp": [2.0, 3.6, 10], "sl": [-1.75, 4.0, 350]}, look=DAY, text="사흘이,",
      do=[fc("hp", "smile"), fc("sl", "smile"), *st("hp", "sl")],
      props=[P("kk_line", 0.0, -1.0, 0.0, name="ln"), FULL(0.4, 3.6, 0.0, 8.0, 8.5)],
      shots=[vshot(0, size=0.64, el=3, fov=52)],
      sfx=[["kk_whoosh", 0.4, 0.4]]),
    B(YA, {"hp": [2.0, 3.6, 10], "sl3": [-1.85, 4.0, 350]}, look=GOLD, text="삼 년이 됐다.",
      do=[fc("hp", "laugh"), fc("sl3", "laugh"), *st("hp", "sl3")],
      props=[P("kk_line", 0.0, -1.0, 0.0, name="ln"), FULL(0.4, 3.6, 0.0, 8.0, 8.5)],
      shots=[vshot(0, size=0.64, el=3, fov=52)],
      sfx=[["kk_ding", 0.0, 0.45], ["kk_warm", 0.0, 0.3]]),
    # 21 그러던 어느 날, / 산적 떼가 쳐들어왔다.
    B(YA, {"hp": [2.0, 4.2, 10], "sl3": [-1.85, 4.6, 350]}, look=EVE, text="그러던 어느 날,",
      do=[fc("hp", "smile"), fc("hp", "shock", 0.5), fc("sl3", "smile"), fc("sl3", "awe", 0.5), *st("hp", "sl3")],
      shots=[duo(0, ["hp", "sl3"], 0.38, 0, 2)],
      sfx=[["kk_gate", 0.45, 0.65]]),
    B(YA, {"sj": [0.0, -2.0, 0], "s1": [3.0, -3.8, 0], "s2": [-3.0, -3.8, 0], "s3": [1.6, -5.4, 0]}, look=EVE, text="산적 떼가 쳐들어왔다.",
      do=[*[dict(who=w, do="run", to=[x, y], at=-0.3, pace=1.0, stop=False) for w, x, y in (("sj", 0.0, 5.6), ("s1", 3.0, 3.8), ("s2", -3.0, 3.8), ("s3", 1.6, 2.0))], *fcs("rage", "sj", "s1"), *fcs("laugh", "s2", "s3"),
          *[hold(w, "kk_hclub", 0) for w in ("sj", "s1", "s2")]],
      props=[P("kk_speed", 0.0, -3.0, 0.0, name="sp"), FULL(0.0, 0.0, 0.0, 10.6, 9.4)],
      shots=[vshot(0, size=0.54, el=5, fov=56)],
      sfx=[["kk_steps", 0.0, 0.6], ["kk_drum", 0.0, 0.5]]),
    # 22 산적: 천하제일 고수! / 당장 나와라!
    B(YA, {"sj": [0.0, 4.4, 0]}, look=EVE,
      do=[fc("sj", "rage"), hold("sj", "kk_hclub", 0), *ramp("sj", SHOUT, {"rarm.swing": 92, "rarm.raise": 24, "larm.swing": 20, "larm.raise": 20, "head.nod": -6}, "w2", -0.1)],
      shots=[solo(0, "sj", 0.50, -5, -3, amount=0.14)],
      sfx=[["kk_drum", 0.0, 0.5], ["kk_stinger", "w2", 0.35]]),
    # 23 나는, 장독 안에 숨었다.
    B(YA, {"hp": [0.0, 4.0, 0, JARD]}, look=EVE,
      do=[fc("hp", "fear"), *st("hp")],
      props=[JAR, P("kk_jar", 3.9, 0.8, 0.0, name="j2", scale=0.6), P("kk_jar", -3.9, 0.8, 0.0, name="j3", scale=0.6), FULL(0.0, 4.0, -0.7, 7.6, 7.2)],
      shots=[vshot(0, size=0.64, el=6, fov=52)],
      sfx=[["kk_jar", 0.1, 0.6]]),
    # 24 사부: 나, 여기 없다.
    B(YA, {"hp": [0.0, 4.0, 0, JARD]}, look=EVE,
      do=[fc("hp", "whisper"), *st("hp")],
      props=[JAR, mk("cv", 0.0, 4.0, 0.9, 5.4, 4.6)],
      shots=[vshot(0, size=0.60, el=4, fov=50)],
      sfx=[["kk_comic", 0.2, 0.45]]),
    # 25 그때 바우가, / 젖은 빨래를 들었다.
    B(YA, {"sl3": [0.0, 4.6, 0]}, look=EVE, text="그때 바우가,",
      do=[fc("sl3", "determined"), *st("sl3")],
      shots=[solo(0, "sl3", 0.62, -4, 0, amount=0.14)],
      sfx=[["kk_wind", 0.0, 0.4], ["kk_rise", 0.0, 0.35]]),
    B(YA, {"sl3": [0.0, 4.4, 0]}, look=EVE, text="젖은 빨래를 들었다.",
      do=[fc("sl3", "determined"), hold("sl3", "kk_hcloth", 0), *ramp("sl3", {**CLOTH, "arms.swing": (64, 64)}, {**CLOTH, "arms.swing": (80, 80)}, "w0", 0.2)],
      shots=[solo(0, "sl3", 0.44, 4, -2, amount=0.12)],
      sfx=[["kk_drip", 0.2, 0.55], ["kk_drip", 0.7, 0.5]]),
    # 26 휙! / 빨래 한 번에, / 산적 열 명이, 날아갔다.
    B(YA, {"sl3": [0.0, 3.6, 0]}, look=EVE, text="휙. 빨래 한 번에,",
      do=[fc("sl3", "determined"), hold("sl3", "kk_hclothspin", 0), ps("sl3", SPINUP)],
      props=[P("kk_swirl", 0.0, 3.2, 0.0, name="sw"), FULL(0.0, 3.4, 0.0, 9.6, 9.0)],
      shots=[vshot(0, size=0.64, el=-4, fov=54)],
      sfx=[["kk_spin", 0.0, 0.65], ["kk_splash", 0.1, 0.5]]),
    B(YA, {"sl3": [0.0, 5.6, 180]}, look=EVE, text="산적 열 명이, 날아갔다.",
      do=[hold("sl3", "kk_hcloth", 0), ps("sl3", SPREAD)],
      props=[P("kk_flyers", 0.0, 0.0, 0.0, name="fy", scale=1.3), FULL(0.0, 2.0, 0.0, 11.0, 12.4)],
      shots=[vshot(0, size=0.64, el=-1, fov=58)],
      sfx=[["kk_wave", 0.0, 0.6], ["kk_fly", 0.2, 0.6]]),
    # 27 바우: 사부님! / 빨래 신공이, 진짜 돼요!
    B(YA, {"sl3": [0.0, 4.8, 0]}, look=EVE,
      do=[fc("sl3", "excited"), hold("sl3", "kk_hcloth", 0), *shake("sl3", CLOTH, {**CLOTH, "arms.swing": (90, 90)}, 0.0, 8, 0.3)],
      shots=[solo(0, "sl3", 0.52, -4, 0, amount=0.1)],
      sfx=[["kk_ding", 0.0, 0.45]]),
    # 28 어? / 그게, 왜 되지?
    B(YA, {"hp": [0.0, 4.0, 0, JARD - 0.5]}, look=EVE,
      do=[fc("hp", "shock"), *st("hp")],
      props=[JAR, mk("cv", 0.0, 4.0, 1.0, 5.6, 5.0)],
      shots=[vshot(0, size=0.60, el=3, fov=50)],
      sfx=[["kk_jar", 0.0, 0.5], ["kk_comic", 0.4, 0.5]]),
    # 29 이번엔 장작 패기. / 산이, 반으로 갈라졌다.
    B(CL, {"sl3": [0.0, 4.2, 0]}, look=CE, text="이번엔 장작 패기.",
      do=[fc("sl3", "determined"), hold("sl3", "kk_haxe", 0), *ramp("sl3", AXEUP, AXEDN, "w1", 0.3, n=4, step=0.05)],
      props=[P("kk_slash", 0.0, 1.8, 0.0, name="sh", delay="w1+0.4"), FULL(0.0, 4.0, 0.0, 7.4, 7.8)],
      shots=[vshot(0, size=0.64, el=1, fov=52)],
      sfx=[["kk_rise", 0.0, 0.35], ["kk_slash", "w1+0.35", 0.65]]),
    B(CL, {"sl3": [0.0, 6.4, 180]}, look=CE, text="산이, 반으로 갈라졌다.",
      do=[hold("sl3", "kk_haxe", 0), ps("sl3", {"rarm.swing": 40, "rarm.raise": 20, "larm.swing": 6})],
      props=[P("kk_mount", 0.0, -46.0, -7.0, name="mt", scale=1.5), FULL(0.0, 0.0, 0.0, 12.4, 14.0)],
      shots=[vshot(0, size=0.66, el=0, fov=58)],
      sfx=[["kk_crack", 0.0, 0.7], ["kk_rumble", 0.2, 0.5]]),
    # 30 산적: 으악! 도망쳐!
    B(YA, {"sj": [0.0, -3.0, 0], "s1": [2.8, -4.6, 0], "s2": [-2.8, -4.6, 0]}, look=EVE,
      do=[*[dict(who=w, do="run", to=[x, y], at=-0.3, pace=1.0, stop=False) for w, x, y in (("sj", 0.0, 5.6), ("s1", 2.8, 4.0), ("s2", -2.8, 4.0))], *fcs("scream", "sj", "s1", "s2")],
      props=[FULL(0.0, 2.0, 0.0, 9.0, 8.6)],
      shots=[vshot(0, size=0.62, el=4, fov=54)],
      sfx=[["kk_steps", 0.0, 0.6], ["kk_comic", 0.0, 0.35]]),
    # 31 그렇다. / 바우는, 천 년에 한 번 나오는, / 천재였다.
    B(YA, {"hp": [0.0, 4.8, 0]}, look=EVE, text="그렇다.",
      do=[fc("hp", "awe"), ps("hp", STILL)],
      shots=[solo(0, "hp", 0.60, 4, 0, amount=0.14)],
      sfx=[["kk_truth", 0.0, 0.5]]),
    B(YA, {"sl3": [0.0, 3.8, 0]}, look=EVE, text="바우는, 천 년에 한 번 나오는, 천재였다.",
      do=[fc("sl3", "smile"), *ramp("sl3", STILL, {**OPENW, "head.nod": -8}, "w1", 0.0)],
      props=[P("kk_flash", 0.0, -1.0, 0.8, name="fl"), P("kk_confetti", 0.0, 1.6, 0.0, name="cf"), FULL(0.0, 3.6, 0.0, 7.4, 7.4)],
      shots=[vshot(0, size=0.64, el=-1, fov=52)],
      sfx=[["kk_gong", 0.0, 0.45], ["kk_rise", 0.0, 0.4]]),
    # 32 나는 천재한테, / 빨래만 시킨 거다.
    B(YA, {"hp": [2.0, 3.6, 10], "sl3": [-1.8, 3.8, 350]}, look=EVE, text="나는 천재한테,",
      do=[fc("hp", "dizzy"), ps("hp", WEARY), fc("sl3", "smile"), hold("sl3", "kk_hcloth", 0), ps("sl3", CLOTH)],
      props=[FULL(0.0, 3.6, 0.0, 8.0, 8.5)],
      shots=[vshot(0, size=0.58, el=3, fov=52)],
      sfx=[["kk_fail", 0.0, 0.45]]),
    B(YA, {"hp": [0.0, 4.8, 0]}, look=EVE, text="빨래만 시킨 거다.",
      do=[fc("hp", "pain"), ps("hp", {"arms.swing": (138, 138), "arms.raise": (18, 18), "head.nod": 10})],
      shots=[solo(0, "hp", 0.50, -4, 0)],
      sfx=[["kk_comic", 0.0, 0.5]]),
    # 33 그날부터, / 이상한 소문이 퍼졌다.
    B(RD, {"g1": [1.95, 4.2, 40], "g2": [-1.95, 4.2, 320]}, look=RDD,
      do=[fc("g1", "whisper"), ps("g1", HUSH), fc("g2", "awe"), fc("g2", "shock", "w1"), ps("g2", STILL)],
      shots=[duo(0, ["g1", "g2"], 0.40, 0, 2)],
      sfx=[["kk_crowd", 0.0, 0.4], ["kk_pop", "w1", 0.4]]),
    # 34 제자가 저 정도면, / 사부는, 얼마나 셀까?
    B(RD, {"g3": [2.0, 3.6, 15], "g4": [-0.3, 5.0, 355], "g2": [-2.6, 2.8, 345]}, look=RDD, text="제자가 저 정도면,",
      do=[fc("g3", "excited"), ps("g3", {**POINT, "rarm.raise": 30}), fc("g4", "awe"), ps("g4", CHAT), *fcs("suspicious", "g2"), *st("g2")],
      props=[FULL(0.0, 3.0, -1.6, 8.6, 9.0)],
      shots=[vshot(0, size=0.64, el=4, fov=53)],
      sfx=[["kk_crowd", 0.0, 0.4]]),
    B(RD, {"g3": [1.9, 4.4, 25], "g2": [-1.9, 4.4, 335]}, look=RDD, text="사부는, 얼마나 셀까?",
      do=[fc("g3", "awe"), ps("g3", {**CHAT, "head.nod": -14}), fc("g2", "awe"), ps("g2", {**STILL, "head.nod": -14})],
      props=[P("kk_c_rumor", 0.0, 3.4, 4.9, name="cl"), FULL(0.0, 4.0, -2.0, 7.6, 11.6)],
      shots=[vshot(0, size=0.80, el=2, fov=52)],
      sfx=[["kk_pop", 0.1, 0.45], ["kk_pop", 0.6, 0.45], ["kk_pop", 1.1, 0.5]]),
    # 35 아주머니: 글쎄, 방귀로, 산을 날린대!
    B(RD, {"g1": [0.0, 4.8, 0]}, look=RDD,
      do=[fc("g1", "excited"), fc("g1", "shock", "w2"), *ramp("g1", CHAT, SPREAD, "w2", -0.1)],
      shots=[solo(0, "g1", 0.52, 4, 0, amount=0.12)],
      sfx=[["kk_comic", "w1", 0.5]]),
    # 36 며칠 뒤, / 진짜 천하제일, 호랑 대왕의 편지가 왔다.
    B(YA, {"hp": [2.0, 3.6, 15], "sl3": [-1.8, 4.0, 345]}, look=DAY, text="며칠 뒤, 편지가 왔다.",
      do=[fc("hp", "suspicious"), hold("hp", "kk_hletter", 0), ps("hp", {**READ_PAPER, "head.nod": 2, "torso.pitch": 2}), fc("sl3", "awe"), ps("sl3", STILL)],
      props=[FULL(0.5, 3.6, -0.4, 8.0, 9.8)],
      shots=[vshot(0, size=0.56, el=3, fov=52)],
      sfx=[["kk_letter", 0.0, 0.5]]),
    B(CL, {"hk": [0.0, 3.4, 0]}, look=CE, text="진짜 천하제일, 호랑 대왕.",
      do=[fc("hk", "cold"), ps("hk", CROSS)],
      props=[FULL(0.0, 3.4, 0.0, 8.2, 8.6)],
      shots=[vshot(0, size=0.64, el=-5, fov=54)],
      sfx=[["kk_drum", 0.0, 0.6], ["kk_wind", 0.0, 0.35]]),
    # 37 호랑 대왕: 허풍. / 내일, 결투다.
    B(CL, {"hk": [0.0, 4.4, 0]}, look=CE, text="허풍.",
      do=[fc("hk", "angry"), ps("hk", CROSS)],
      shots=[solo(0, "hk", 0.62, -4, -2, amount=0.14)],
      sfx=[["kk_stinger", 0.0, 0.45]]),
    B(YA, {}, look=EVE, text="내일, 결투다.", **close("kk_c_letter"),
      sfx=[["kk_letter", 0.0, 0.5], ["kk_stamp", 0.4, 0.55]]),
    # 38 큰일 났다. / 허풍은, 내 이름이다.
    B(YA, {"hp": [0.0, 4.8, 0]}, look=DAY, text="큰일 났다.",
      do=[fc("hp", "scream"), ps("hp", {"arms.swing": (138, 138), "arms.raise": (22, 22), "head.nod": -4})],
      shots=[solo(0, "hp", 0.56, 4, 0, amount=0.16)],
      sfx=[["kk_boom", 0.0, 0.5]]),
    B(YA, {"hp": [0.0, 4.8, 0]}, look=DAY, text="허풍은, 내 이름이다.",
      do=[fc("hp", "fear"), hold("hp", "kk_hletter", 0), ps("hp", {**READ_PAPER, "head.nod": 2, "torso.pitch": 2})],
      shots=[solo(0, "hp", 0.50, -4, 0)],
      sfx=[["kk_shake", 0.0, 0.35], ["kk_fail", "w1", 0.4]]),
    # 39 그날 밤, / 나는, 몰래 짐을 쌌다.
    B(RO, {"hp": [0.0, 3.6, 0]}, look=RN,
      do=[fc("hp", "worried"), *shake("hp", {**SCRUB, "torso.pitch": 12, "head.nod": 0}, {**SCRUB, "torso.pitch": 14, "head.nod": 2, "arms.swing": (48, 48)}, 0.0, 8, 0.42)],
      props=[P("kk_bags", 0.0, 5.2, 0.0, name="bg"), FULL(0.0, 4.0, 0.0, 6.8, 6.4)],
      shots=[vshot(0, size=0.64, el=5, fov=52)],
      sfx=[["kk_night", 0.0, 0.45], ["kk_letter", 0.8, 0.3]]),
    # 40 그런데 문 앞에, / 새 신발이 놓여 있었다.
    B(YA, {"hp": [0.0, 0.0, 0]}, look=NIG, text="그런데 문 앞에,",
      do=[fc("hp", "worried"), *ramp("hp", STILL, {**SNEAK, "head.nod": 14}, "w0", 0.3)],
      props=[P("kk_bagback", 0.0, 0.0, 0.0, name="bk", scale=1.05), FULL(0.0, 0.2, 0.0, 7.0, 6.6)],
      shots=[vshot(0, size=0.64, el=4, fov=52)],
      sfx=[["kk_night", 0.0, 0.4]]),
    B(YA, {}, look=NIG, text="새 신발이 놓여 있었다.", **close("kk_c_shoes"),
      sfx=[["kk_warm", 0.0, 0.5]]),
    # 41 바우(쪽지): 사부님. 내일 꼭, 이기세요.
    B(RO, {"sl3": [0.0, 4.8, 0]}, look=RW, mute=True,
      do=[fc("sl3", "smile"), hold("sl3", "kk_hletter", 0), ps("sl3", {**OFFER, "head.nod": 4})],
      shots=[solo(0, "sl3", 0.54, 4, 0)],
      sfx=[["kk_letter", 0.0, 0.4], ["kk_warm", 0.3, 0.35]]),
    # 42 내 신발에 구멍 난 걸, / 알고 있었다.
    B(YA, {}, look=NIG, **close("kk_c_oldshoe"), sfx=[["kk_night", 0.0, 0.35]]),
    # 43 나는, 도망칠 수가 없었다.
    B(YA, {"hp2": [0.0, 4.8, 0]}, look=NIG,
      do=[fc("hp2", "teary"), *ramp("hp2", STILL, {**HEARTH, "head.nod": 12}, "w0", 0.2)],
      shots=[solo(0, "hp2", 0.52, -4, 0, amount=0.14)],
      sfx=[["kk_tear", 0.5, 0.45], ["kk_night", 0.0, 0.3]]),
    # 44 결투 날. / 만 명이, 구경을 왔다.
    B(AR, {"hp2": [2.6, 5.4, 150], "hk": [-1.8, -1.0, 0]}, look=AD, text="결투 날.",
      do=[*st("hp2"), fc("hk", "cold"), ps("hk", CROSS)],
      props=[FULL(0.0, 1.0, 0.0, 10.4, 10.8)],
      shots=[vshot(0, size=0.64, el=5, fov=56)],
      sfx=[["kk_gong", 0.0, 0.6]]),
    B(AR, {"g1": [3.0, 4.0, 350], "g2": [1.0, 3.4, 0], "g3": [-1.2, 3.4, 0], "g4": [-3.0, 4.6, 10]}, look=AD + "+cheer", text="만 명이, 구경을 왔다.",
      do=[*fcs("excited", "g1", "g3", "g4"), fc("g2", "laugh"), *[ps(w, SIDE_UP) for w in ("g1", "g3")], *st("g2"), ps("g4", CHEER)],
      props=[P("kk_crowd", 0.0, -7.4, 0.0, name="cw"), FULL(0.0, 2.0, 0.0, 9.6, 9.4)],
      shots=[vshot(0, size=0.64, el=5, fov=55)],
      sfx=[["kk_cheer", 0.0, 0.5], ["kk_drum", 0.0, 0.45]]),
    # 45 내 다리가, 덜덜 떨렸다.
    B(AR, {}, look=AD, **close("kk_c_legs", size=0.68), sfx=[["kk_shake", 0.0, 0.6]]),
    # 46 호랑 대왕: 저 떨림은! / 땅을 흔드는, 전설의 무공!
    B(AR, {"hk": [0.0, 4.2, 0]}, look=AD, text="저 떨림은.",
      do=[fc("hk", "shock"), ps("hk", {**POINT, "rarm.raise": 30, "head.nod": 0})],
      shots=[solo(0, "hk", 0.54, 4, -2, amount=0.14)],
      sfx=[["kk_stinger", 0.0, 0.5]]),
    B(AR, {"hp2": [0.0, 3.6, 0]}, look=AK, text="땅을 흔드는, 전설의 무공.",
      do=[fc("hp2", "cold"), *shake("hp2", KNEE1, KNEE2, 0.0, 20, 0.12)],
      props=[P("kk_flash", 0.0, -1.0, 1.6, name="fl"), FULL(0.0, 3.6, 0.0, 7.8, 7.6)],
      shots=[vshot(0, size=0.64, el=2, fov=52)],
      sfx=[["kk_rumble", 0.0, 0.6], ["kk_gong", 0.2, 0.4]]),
    # 47 아니다. / 그냥, 무서운 거다.
    B(AR, {"hp2": [0.0, 4.8, 0]}, look=AD,
      do=[fc("hp2", "fear"), *shake("hp2", {**SCARED, "torso.roll": 2}, {**SCARED, "torso.roll": -2}, 0.0, 18, 0.12)],
      shots=[solo(0, "hp2", 0.56, -4, 0)],
      sfx=[["kk_fail", 0.0, 0.45], ["kk_shake", 0.3, 0.4]]),
    # 48 호랑 대왕: 덤벼라, 허풍!
    B(AR, {"hk": [0.0, 4.2, 0]}, look=AK,
      do=[fc("hk", "rage"), *ramp("hk", CROSS, FIST, "w0", 0.0)],
      shots=[solo(0, "hk", 0.54, -5, -4, amount=0.14)],
      sfx=[["kk_drum", 0.0, 0.6]]),
    # 49 호랑 대왕이, 주먹을 날렸다. / 나는, 눈을 감았다.
    B(AR, {"hk": [0.7, 3.4, 350]}, look=AK, text="호랑 대왕이, 주먹을 날렸다.",
      do=[fc("hk", "rage"), *ramp("hk", FIST, {"rarm.swing": -46, "rarm.raise": 16, "larm.swing": 46, "torso.twist": 24, "lleg.swing": 16, "rleg.swing": -14}, "w0", 0.0), *ramp("hk", {"rarm.swing": -46, "rarm.raise": 16, "larm.swing": 46, "torso.twist": 24, "lleg.swing": 16, "rleg.swing": -14}, PUNCH, "w2", -0.05, n=4, step=0.05)],
      props=[FULL(0.5, 3.4, 0.0, 8.0, 8.4)],
      shots=[vshot(0, size=0.64, el=0, fov=54)],
      sfx=[["kk_drum", 0.0, 0.4], ["kk_whoosh", "w2", 0.6]]),
    B(AR, {"hp2": [0.0, 4.8, 0]}, look=AK, text="나는, 눈을 감았다.",
      do=[fc("hp2", "fear"), fc("hp2", "pain", "w1"), ps("hp2", GUARD)],
      shots=[solo(0, "hp2", 0.58, 4, 0, amount=0.16)],
      sfx=[["kk_rise", 0.0, 0.45]]),
    # 50 콰앙! / 그런데, 안 아팠다.
    B(AR, {}, look=AK, text="콰앙. 그런데,", **close("kk_c_block"),
      sfx=[["kk_boom", 0.1, 0.7], ["kk_block", 0.2, 0.5]]),
    B(AR, {"hp2": [0.0, 4.8, 0]}, look=AD, text="안 아팠다.",
      do=[fc("hp2", "wink"), fc("hp2", "awe", 0.5), ps("hp2", GUARD)],
      shots=[solo(0, "hp2", 0.51, -4, 0)],
      sfx=[["kk_pop", 0.4, 0.45]]),
    # 51 바우: 우리 사부님은, / 제가 지켜요.
    B(AR, {"sl3": [-0.5, 5.2, 0], "hp2": [2.3, -0.4, 345]}, look=AD,
      do=[fc("sl3", "determined"), ps("sl3", BLOCKH), fc("hp2", "awe"), *st("hp2")],
      props=[FULL(0.4, 3.6, 0.2, 6.4, 6.6)],
      shots=[vshot(0, size=0.64, el=0, fov=52)],
      sfx=[["kk_warm", 0.0, 0.4], ["kk_wind", 0.0, 0.35]]),
    # 52 호랑 대왕: 꼬마가, 맨손으로, 막았다고?
    B(AR, {"hk": [0.0, 4.2, 0]}, look=AD,
      do=[fc("hk", "shock"), ps("hk", FLINCH)],
      shots=[solo(0, "hk", 0.56, 4, -2, amount=0.1)],
      sfx=[["kk_comic", "w2", 0.45]]),
    # 53 바우가, / 빨래처럼 돌리고, / 장작처럼 내리쳤다.
    B(AR, {"sl3": [0.0, 4.6, 0], "hk": [0.0, 2.0, 0, -3.4]}, look=AD, text="바우가, 빨래처럼 돌리고,",
      do=[fc("sl3", "determined"), ps("sl3", {"arms.swing": (168, 168), "arms.raise": (12, 12), "head.nod": -4}), fc("hk", "dizzy"), ps("hk", SPREAD),
          *[turn("hk", (k + 1) * 90, 0.15 * k) for k in range(16)]],
      props=[P("kk_swirl", 0.0, 2.4, 0.0, name="sw"), FULL(0.0, 3.4, -1.8, 10.0, 11.0)],
      shots=[vshot(0, size=0.66, el=1, fov=56)],
      sfx=[["kk_spin", 0.0, 0.65], ["kk_wave", 0.3, 0.4]]),
    B(AR, {"sl3": [0.0, 4.4, 0]}, look=AK, text="장작처럼 내리쳤다.",
      do=[fc("sl3", "rage"), *ramp("sl3", {"arms.swing": (165, 165), "arms.raise": (6, 6)}, {"arms.swing": (58, 58), "arms.raise": (-6, -6), "torso.pitch": 16}, "w0", 0.25, n=4, step=0.05)],
      props=[P("kk_slash", 0.0, 1.8, 0.0, name="sh", delay=0.3), P("kk_ring", 0.0, 4.4, 0.0, name="rg", delay=0.45), FULL(0.0, 4.2, 0.0, 7.6, 7.8)],
      shots=[vshot(0, size=0.64, el=0, fov=53)],
      sfx=[["kk_slash", 0.25, 0.65], ["kk_boom", 0.45, 0.65]]),
    # 54 호랑 대왕은, / 하늘의 별이 됐다.
    B(CL, {}, look=CS, text="호랑 대왕은,",
      props=[P("kk_flyhk", 0.0, -2.0, 0.0, name="fh"), FULL(0.0, -2.0, 0.0, 9.0, 11.0)],
      shots=[vshot(0, size=0.66, el=0, fov=56)],
      sfx=[["kk_fly", 0.0, 0.65]]),
    B(CL, {}, look=CS, text="하늘의 별이 됐다.",
      props=[P("kk_star", 0.0, -4.0, 11.0, name="sr", scale=1.8, delay=0.15), FULL(0.0, -2.0, 1.0, 8.0, 10.0)],
      shots=[vshot(0, size=0.66, el=0, fov=56)],
      sfx=[["kk_star", 0.2, 0.65]]),
    # 55 만 명이 외쳤다. 천하제일!
    B(AR, {"hp2": [1.8, 3.8, 10], "sl3": [-1.7, 4.2, 350]}, look=AG + "+cheer",
      do=[fc("hp2", "awe"), *st("hp2"), fc("sl3", "laugh"), *shake("sl3", SIDE_UP, {"arms.swing": (10, 10), "arms.raise": (128, 128), "head.nod": -4}, 0.0, 8, 0.32)],
      props=[P("kk_crowd", 0.0, -7.4, 0.0, name="cw"), P("kk_confetti", 0.0, 0.4, 0.0, name="cf"), FULL(0.4, 3.4, 0.0, 8.0, 8.5)],
      shots=[vshot(0, size=0.64, el=3, fov=54)],
      sfx=[["kk_cheer", 0.0, 0.6], ["kk_drum", 0.0, 0.45]]),
    # 56 더는, 속일 수가 없었다.
    B(YA, {"hp2": [0.0, 4.6, 0]}, look=GOLD,
      do=[fc("hp2", "calm_sad"), ps("hp2", SAD)],
      shots=[solo(0, "hp2", 0.46, 4, 0, amount=0.14)],
      sfx=[["kk_wind", 0.0, 0.3]]),
    # 57 사부: 바우야, 미안하다. / 나는, 사기꾼이야.
    B(YA, {"hp2": [2.4, 3.6, 35], "sl3": [-2.1, 3.8, 325]}, look=GOLD, text="바우야, 미안하다.",
      do=[fc("hp2", "calm_sad"), *ramp("hp2", STILL, BOWD, "w1", 0.0), fc("sl3", "neutral"), *st("sl3")],
      props=[FULL(0.4, 3.6, 0.0, 8.0, 8.5)],
      shots=[vshot(0, size=0.59, el=3, fov=52)],
      sfx=[["kk_wind", 0.0, 0.3]]),
    B(YA, {"hp2": [0.0, 5.0, 0]}, look=GOLD, text="나는, 사기꾼이야.",
      do=[fc("hp2", "teary"), ps("hp2", WEARY)],
      shots=[solo(0, "hp2", 0.60, -4, 0, amount=0.12)],
      sfx=[["kk_tear", 0.4, 0.4]]),
    # 58 바우: 알고 있었어요. / 첫날부터요.
    B(YA, {"sl3": [0.0, 5.0, 0]}, look=GOLD,
      do=[fc("sl3", "neutral"), fc("sl3", "smile", "w2"), ps("sl3", STILL)],
      shots=[solo(0, "sl3", 0.56, 4, 0, amount=0.14)],
      sfx=[["kk_truth", 0.0, 0.5]]),
    # 59 사부: 뭐? / 그런데 왜, 안 떠났니?
    B(YA, {"hp2": [0.0, 5.0, 0]}, look=GOLD,
      do=[fc("hp2", "shock"), fc("hp2", "worried", "w1"), ps("hp2", {**SHRUG_S, "head.tilt": 0})],
      shots=[solo(0, "hp2", 0.56, -4, 0)],
      sfx=[["kk_pop", 0.0, 0.35]]),
    # 60 바우: 저한테 밥 먹었냐고, / 물어봐 준 사람은, / 사부님뿐이에요.
    B(RO, {"hp": [1.3, 3.4, 22], "sl": [-2.3, 4.0, 335]}, look=RW, text="저한테 밥 먹었냐고,",
      do=[fc("hp", "smile"), hold("hp", "kk_hbowl", 0), ps("hp", OFFER), fc("sl", "awe"), *st("sl")],
      props=[FULL(0.3, 3.8, -0.6, 7.6, 7.6)],
      shots=[vshot(0, size=0.55, el=3, fov=52)],
      sfx=[["kk_warm", 0.0, 0.45]]),
    B(RO, {}, look=RW, text="물어봐 준 사람은,", **close("kk_c_bowl"), sfx=[["kk_eat", 0.0, 0.4]]),
    B(YA, {"sl3": [0.0, 5.0, 0]}, look=GOLD, text="사부님뿐이에요.",
      do=[fc("sl3", "tearsmile"), ps("sl3", HEARTH)],
      shots=[solo(0, "sl3", 0.60, 4, 0, amount=0.14)],
      sfx=[["kk_tear", 0.2, 0.5]]),
    # 61 내 말은 전부 거짓말이었지만, / 그 말은, 진심이었다.
    B(YA, {"hp2": [0.0, 4.8, 0]}, look=GOLD, text="내 말은 전부 거짓말이었지만,",
      do=[fc("hp2", "teary"), ps("hp2", HEARTH)],
      shots=[solo(0, "hp2", 0.52, -4, 0, amount=0.14)],
      sfx=[["kk_warm", 0.0, 0.35]]),
    B(YA, {"hp": [2.0, 3.8, 25], "sl": [-1.8, 4.2, 335]}, look=GOLD, text="그 말은, 진심이었다.",
      do=[fc("hp", "smile"), fc("sl", "smile"), ps("hp", {"rarm.swing": 50, "rarm.raise": 6, "larm.swing": 4}), *st("sl")],
      props=[P("kk_line", 0.0, -1.0, 0.0, name="ln"), FULL(0.4, 3.8, 0.0, 8.0, 8.5)],
      shots=[vshot(0, size=0.64, el=3, fov=52)],
      sfx=[["kk_ding", 0.0, 0.35]]),
    # 62 나는, / 엉엉 울었다.
    B(YA, {"hp2": [0.0, 5.0, 0]}, look=GOLD,
      do=[fc("hp2", "cry"), *shake("hp2", SAD, {**SAD, "torso.pitch": 14, "head.nod": 16}, 0.0, 8, 0.26)],
      shots=[solo(0, "hp2", 0.60, 4, 0)],
      sfx=[["kk_tear", 0.1, 0.5], ["kk_tear", 0.7, 0.5]]),
    # 63 사부: 바우야. 오늘은, 밥 먹었니?
    B(YA, {"hp2": [0.0, 5.0, 0]}, look=GOLD,
      do=[fc("hp2", "tearsmile"), ps("hp2", {**CHAT, "head.tilt": 4})],
      shots=[solo(0, "hp2", 0.56, -4, 0, amount=0.12)],
      sfx=[["kk_warm", 0.0, 0.45]]),
    # 64 바우: 아직이요. / 같이 먹어요.
    B(RO, {"hp2": [2.0, 1.8, 15, 0.8], "sl3": [-1.9, 2.2, 345, 0.2]}, look=RW,
      do=[fc("hp2", "tearsmile"), fc("sl3", "smile"), ps("hp2", {"arms.swing": (46, 46), "arms.raise": (-10, -10)}), ps("sl3", {"arms.swing": (46, 46), "arms.raise": (-10, -10)})],
      props=[P("kk_table", 0.0, 5.4, 0.0, name="tb", scale=1.35), FULL(0.1, 3.4, -1.6, 7.8, 7.8)],
      shots=[vshot(0, size=0.64, el=8, fov=52)],
      sfx=[["kk_eat", 0.0, 0.45]]),
    # 65 그날부터, / 우리는, 자리를 바꿨다.
    B(YA, {"sl3": [2.2, 3.4, 15], "hp2": [-1.7, 3.6, 348]}, look=MORN,
      do=[fc("sl3", "proud"), ps("sl3", BEHIND), fc("hp2", "flustered"), hold("hp2", "kk_hcloth", 0), ps("hp2", CLOTH)],
      props=[P("kk_tub_big", 0.0, -0.4, 0.0, name="tb"), FULL(0.0, 3.0, -0.4, 8.2, 9.4)],
      shots=[vshot(0, size=0.64, el=4, fov=52)],
      sfx=[["kk_morn", 0.0, 0.5], ["kk_birds", 0.0, 0.3]]),
    # 66 바우: 흠. / 먼저, 빨래부터 하세요.
    B(YA, {"sl3": [0.0, 4.8, 0]}, look=MORN,
      do=[fc("sl3", "proud"), *shake("sl3", BEARD, BEARD2, 0.0, 3, 0.36), pose("sl3", BEHIND, "w2", keep=True)],
      shots=[solo(0, "sl3", 0.54, 4, -2, amount=0.1)],
      sfx=[["kk_gong", 0.0, 0.4]]),
    # 67 사부: 이것도, 무공이지?
    B(YA, {"hp2": [0.0, 3.2, 0]}, look=MORN,
      do=[fc("hp2", "excited"), *shake("hp2", SCRUB, SCRUB2, 0.0, 8, 0.3)],
      props=[P("kk_tub", 0.0, 4.9, 0.0, name="tb"), P("kk_bub", 0.0, 1.6, 1.6, name="bb"), FULL(0.0, 3.4, 0.0, 6.6, 6.2)],
      shots=[vshot(0, size=0.64, el=5, fov=52)],
      sfx=[["kk_wash", 0.0, 0.5], ["kk_bub", 0.4, 0.35]]),
    # 68 바우: 아뇨. / 빨래가, 밀렸어요.
    B(YA, {"sl3": [0.0, 5.0, 0]}, look=MORN, text="아뇨.",
      do=[fc("sl3", "wink"), ps("sl3", STILL)],
      shots=[solo(0, "sl3", 0.60, -4, 0)],
      sfx=[["kk_pop", 0.0, 0.45]]),
    B(YA, {"sl3": [2.1, 4.0, 10], "hp2": [-1.9, 4.0, 350]}, look=MORN, text="빨래가, 밀렸어요.",
      do=[fc("sl3", "laugh"), ps("sl3", {"rarm.swing": 60, "rarm.raise": 40, "larm.swing": 6, "head.nod": -4}), fc("hp2", "laugh"), hold("hp2", "kk_hcloth", 0), ps("hp2", CLOTH)],
      props=[P("kk_tub_big", 0.0, 0.0, 0.0, name="tb", scale=1.5), P("kk_line", 0.0, -3.4, 0.0, name="ln"), FULL(-0.1, 3.0, -0.4, 8.2, 9.6)],
      shots=[vshot(0, size=0.64, el=4, fov=53)],
      sfx=[["kk_comic", 0.1, 0.5], ["kk_warm", 0.6, 0.4]]),
]
