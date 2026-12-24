# -*- coding: utf-8 -*-
# 33편 장면 연출 (build_clip.py 가 exec 로 읽음). 물가 선은 y -6, 얼음 창고 문은 마당 (0, -8)


def solo(at, who, size=0.47, az=4, el=0, fov=52, amount=0.08, **kw):
    return sh(at, who, size, "chest", az, el=el, fov=fov, move="push", amount=amount, **{**W, **kw})


def duo(at, who, size=0.36, az=0, el=4, fov=52, amount=0.06, **kw):
    return sh(at, who, size, "chest", az, el=el, fov=fov, move="push", amount=amount, **{**W, **kw})


def lie(who, yaw=90, z=0.0, at=-1.0):
    return dict(who=who, do="lie", at=at, yaw=yaw, z=z)


def seat(who, on, at=-1.0):
    return dict(who=who, do="sit", on=on, at=at, sway=0.2, slow=3.0)


BIG = mk("cv", 0.0, 5.2, 0.7, 6.8, 6.6)                                                  # 클로즈업 소품 틀
PULL = {"rarm.swing": -34, "rarm.raise": 8, "larm.swing": 12, "torso.pitch": 6}            # 얼음 상자를 뒤로 끌기
HOLDB = {"rarm.swing": 78, "rarm.raise": -22, "larm.swing": 60, "larm.raise": -20, "head.nod": 8}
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

BEATS = [
    # 1a 우리 집 얼음 창고에는,
    B(YD, {}, look=YSUM, text="우리 집 얼음 창고에는,",
      props=[mk("cv", 0.0, -6.0, 0.0, 12.0, 13.0)],
      shots=[vshot(0, size=0.60, el=6, fov=56)],
      sfx=[["sv_birds", 0.0, 0.45], ["sv_cicada", 0.0, 0.2]]),
    # 1b 눈사람이 산다.
    B(IC, {"mg": [0.0, 4.5, 0]}, look=ICE, text="눈사람이 산다.",
      do=[fc("mg", "smile"), *ramp("mg", {}, WAVEH, "w0", 0.05), fc("mg", "laugh", "w1")],
      shots=[solo(0, "mg", 0.44, 4, 0)],
      sfx=[["sv_iceroom", 0.0, 0.35], ["sv_pop", "w0", 0.45]]),
    # 2a 이름은 뭉치.
    B(IC, {"mg": [0.0, 6.0, 0]}, look=ICE, text="이름은 뭉치.",
      do=[fc("mg", "proud"), *ramp("mg", {}, ARMS_X, "w1", -0.1)],
      shots=[solo(0, "mg", 0.50, -5, -2)],
      sfx=[["sv_iceroom", 0.0, 0.3], ["sv_comic", "w1", 0.35]]),
    # 2b 지난겨울에, 내가 만들었다.
    B(YD, {"ok": [0.0, 1.6, 0]}, look=YEV, text="지난겨울에, 내가 만들었다.",
      do=[hold("ok", "sv_snowpat", 0), *shake("ok", {"arms.swing": (78, 78), "arms.raise": (-14, -14), "head.nod": 8}, {"arms.swing": (62, 62), "arms.raise": (-14, -14), "head.nod": 14, "torso.pitch": 6}, -0.3, 7, 0.4), fc("ok", "smile")],
      props=[P("sv_snowball", 0.0, 4.6, 0.0, name="sb"), P("sv_snowfall", 0.0, -2.5, 0.0, name="sn"), mk("cv", 0.0, 3.6, 0.0, 6.6, 6.6)],
      shots=[vshot(0, size=0.56, el=6, fov=54)],
      sfx=[["sv_snowfall", 0.0, 0.4], ["sv_snowpat", 0.4, 0.5], ["sv_snowpat", 1.2, 0.45]]),
    # 3 그런데 한여름 아침, 뭉치가 말했다.
    B(IC, {"on": [2.3, 4.6, 20], "mg": [-2.2, 4.4, 345]}, look=ICE,
      do=[fc("on", "smile"), look("on", 30, 0, 0.0), fc("mg", "shy"), look("mg", -24, 0, 0.0), fc("mg", "determined", "w3"), *ramp("mg", {}, PRAY, "w3", 0.0)],
      shots=[duo(0, ["on", "mg"], 0.36)],
      sfx=[["sv_iceroom", 0.0, 0.3], ["sv_cicada", 0.0, 0.18]]),
    # 4a 뭉치: 나, 휴가 갈래.
    B(IC, {"mg": [0.0, 6.0, 0]}, look=ICE, text="나, 휴가 갈래.",
      do=[fc("mg", "excited"), *ramp("mg", {}, OPENW, "w1", -0.1)],
      shots=[solo(0, "mg", 0.48, 5, -2, amount=0.1)],
      sfx=[["sv_pop", "w1", 0.4]]),
    # 4b 딱 하루만, 바다가 보고 싶어.
    B(IC, {"mg": [0.0, 6.0, 0]}, look=ICE, text="딱 하루만, 바다가 보고 싶어.",
      do=[fc("mg", "shy"), pose("mg", PRAY, 0, keep=True), fc("mg", "awe", "w2"), look("mg", 16, -10, "w2")],
      shots=[solo(0, "mg", 0.50, -4, 1)],
      sfx=[["sv_iceroom", 0.0, 0.25], ["sv_warm", "w2", 0.35]]),
    # 5a 온이: 안 돼!
    B(IC, {"on": [0.0, 6.0, 0]}, look=ICE, text="안 돼.",
      do=[fc("on", "scream"), pose("on", {"arms.swing": (70, 70), "arms.raise": (30, 30), "torso.pitch": 4}, 0, keep=True)],
      shots=[solo(0, "on", 0.49, 4, 0, amount=0.12)],
      sfx=[["sv_sting", 0.0, 0.45]]),
    # 5b 밖은 지금, 삼십오 도야!
    B(YD, {}, look=YSUM, text="밖은 지금, 삼십오 도야.",
      props=[P("sv_thermo", 0.0, 5.0, 1.0, name="th"), BIG],
      shots=[vshot(0, size=0.50, el=2)],
      sfx=[["sv_heat", 0.1, 0.5], ["sv_cicada", 0.0, 0.45]]),
    # 6a 창고 밖에서, 뭉치가 녹지 않고 버틸 시간은,
    B(IC, {"mg": [0.0, 4.6, 180]}, look=IOPEN, text="창고 밖에서, 뭉치가 녹지 않고 버틸 시간은,",
      do=[pose("mg", {"arms.swing": (8, 8), "arms.raise": (20, 20)}, 0, keep=True), look("mg", 0, -6, 0.0)],
      props=[P("sv_drips", 0.0, 4.6, 0.6, name="dp", show="w2"), mk("cv", 0.0, 1.0, 0.0, 9.0, 9.4)],
      shots=[vshot(0, size=0.58, el=5, fov=56)],
      sfx=[["sv_creak", 0.0, 0.5], ["sv_cicada", 0.0, 0.4], ["sv_drip", "w2", 0.4]]),
    # 6b 딱 열 시간.
    B(IC, {}, look=IOPEN, text="딱 열 시간.",
      props=[P("sv_clock10", 0.0, 5.0, 1.0, name="ck"), BIG],
      shots=[vshot(0, size=0.50, el=2)],
      sfx=[["sv_tick", 0.0, 0.5]]),
    # 7 바다까지는, 버스를 타고, 여덟 시간.
    B(IC, {}, look=ICE,
      props=[P("sv_map", 0.0, 5.0, 0.8, name="mp"), BIG],
      shots=[vshot(0, size=0.50, el=4)],
      sfx=[["sv_bus", 0.0, 0.35], ["sv_tick", 0.0, 0.25]]),
    # 8 뭉치: 그럼, 두 시간이나 놀 수 있네!
    B(IC, {"mg": [0.0, 6.0, 0]}, look=ICE,
      do=[fc("mg", "smug"), fc("mg", "cheer", "w2"), *ramp("mg", {}, OPENW, "w1", 0.0), *ramp("mg", OPENW, SIDE_UP, "w3", -0.1)],
      shots=[solo(0, "mg", 0.44, 4, -2, fov=54)],
      sfx=[["sv_comic", "w2", 0.4]]),
    # 9a 나는 바다가 싫었다.
    B(IC, {"on": [0.0, 6.0, 0]}, look=ICE, text="나는 바다가 싫었다.",
      do=[fc("on", "calm_sad"), look("on", 20, 10, 0.0), *ramp("on", {}, SAD, "w1", 0.0)],
      shots=[solo(0, "on", 0.51, -5, 0, amount=0.1)],
      sfx=[["sv_truth", "w1", 0.3]]),
    # 9b 하지만 뭉치는, 벌써 선글라스를 쓰고 있었다.
    B(IC, {"mq": [0.0, 5.6, 0]}, look=ICE, text="하지만 뭉치는, 벌써 선글라스를 쓰고 있었다.",
      do=[fc("mq", "smug"), fc("mq", "proud", "w3"), *ramp("mq", {}, ARMS_X, "w3", -0.1)],
      props=[P("sv_spark", 0.0, 3.0, 1.0, name="sp")],
      shots=[solo(0, "mq", 0.44, 5, -3, fov=54)],
      sfx=[["sv_pop", "w3", 0.45], ["sv_comic", "w3+0.3", 0.35]]),
    # 10a 우리는 할머니가 준 얼음 상자를 끌고,
    B(YD, {"gm": [2.8, 2.6, 25], "on": [-2.6, 4.2, 340]}, look=YSUM, text="우리는 할머니가 준 얼음 상자를 끌고,",
      do=[fc("gm", "smile"), fc("on", "worried"), look("on", -30, 0, 0.0), *ramp("gm", {}, {"rarm.swing": 14, "rarm.raise": 96, "head.tilt": 5}, "w1", 0.0), fc("on", "smile", "w3")],
      props=[P("sv_icebox", 0.6, 6.4, 0.0, name="ib")],
      shots=[duo(0, ["gm", "on", "prop:ib"], 0.31, 0, 6, fov=54)],
      sfx=[["sv_birds", 0.0, 0.35], ["sv_cicada", 0.0, 0.25]]),
    # 10b 길을 나섰다.
    B(YD, {"on": [2.0, 1.0, 0], "mv": [-2.3, 0.6, 0]}, look=YSUM, text="길을 나섰다.",
      do=[stroll("on", 2.0, 9.0, 0.6, 0.65, at=-0.6), stroll("mv", -2.3, 8.6, 0.6, 0.6, at=-0.6), pose("on", {"larm.swing": -30, "larm.raise": 8}, -0.8, keep=True), fc("on", "smile"), fc("mv", "excited"), pose("mv", {"larm.swing": 14, "larm.raise": 92}, -0.8, keep=True)],
      shots=[sh(0, ["on", "mv"], 0.33, "chest", 0, el=4, fov=56, follow=True, **W)],
      sfx=[["sv_wheels", 0.0, 0.45], ["sv_birds", 0.0, 0.3]]),
    # 할머니: 녹지 말고, 잘 다녀오너라!
    B(YD, {"gm": [0.0, 5.0, 0]}, look=YSUM,
      do=[fc("gm", "laugh"), pose("gm", {"rarm.swing": 14, "rarm.raise": 100}, 0, keep=True), *shake("gm", {"rarm.swing": 14, "rarm.raise": 100}, {"rarm.swing": 14, "rarm.raise": 78}, 0.0, 7, 0.34)],
      shots=[solo(0, "gm", 0.44, 5, 1)],
      sfx=[["sv_birds", 0.0, 0.4]]),
    # 11 버스에서 뭉치는, 에어컨 앞에, 꼭 붙어 있었다.
    B(BS, {"mv": [0.0, 1.6, 0], "bs0": [2.6, -3.4, 0], "bs1": [-2.6, -3.4, 0]}, look=BDAY,
      do=[fc("mv", "smile"), fc("mv", "relief", "w2"), *ramp("mv", {}, SIDE_UP, "w2", -0.1), look("mv", 0, -10, "w2"), fc("bs0", "suspicious"), fc("bs1", "shock"), look("bs0", 20, 0, 0.0), look("bs1", -20, 0, 0.0)],
      props=[P("sv_aircon", 0.0, -0.4, 7.3, name="ac", scale=0.6), mk("cv", 0.0, 1.0, 0.0, 7.6, 8.2)],
      shots=[vshot(0, size=0.58, el=1, fov=58)],
      sfx=[["sv_bus", 0.0, 0.35], ["sv_aircon", 0.0, 0.5]]),
    # 12 뭉치: 온이야, 여름은, 정말 반짝반짝하다!
    B(BS, {"mv": [-2.0, 3.4, 335], "on": [2.0, 3.6, 25]}, look=BDAY,
      do=[fc("mv", "awe"), fc("mv", "excited", "w2"), *ramp("mv", {}, PRAY, "w0", 0.0), look("mv", -26, -4, "w1"), fc("on", "smile"), look("on", 26, 0, 0.0)],
      props=[P("sv_spark", 0.0, 0.0, 2.0, name="sp", show=0, hide="w2")],
      shots=[solo(0, "mv", 0.49, -6, 0), duo("w2", ["mv", "on"], 0.36, 0, 3)],
      sfx=[["sv_bus", 0.0, 0.3], ["sv_warm", "w2", 0.4]]),
    # 뭉치는 창밖에 보이는 모든 것에, 인사를 했다.
    B(BS, {"mv": [-1.5, 3.2, 300], "on": [2.1, 4.4, 20]}, look=BDAY,
      do=[fc("mv", "cheer"), *shake("mv", {"larm.swing": 14, "larm.raise": 104}, {"larm.swing": 14, "larm.raise": 80}, -0.4, 11, 0.34), fc("on", "flustered"), fc("on", "laugh", "w3"), look("on", 24, 0, 0.0)],
      props=[mk("cv", 0.0, 3.2, 0.0, 8.6, 8.6)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["sv_bus", 0.0, 0.35], ["sv_comic", "w2", 0.35]]),
    # 13a 쉬는 곳에서는, 토끼가,
    B(RD, {}, look=RREST, text="쉬는 곳에서는, 토끼가,",
      props=[P("sv_rabbit", 0.0, 5.0, 0.0, name="rb", scale=1.7), mk("cv", 0.0, 5.0, 0.0, 6.2, 5.8)],
      shots=[vshot(0, size=0.50, el=5)],
      sfx=[["sv_birds", 0.0, 0.35], ["sv_crunch", "w2", 0.55]]),
    # 13b 뭉치의 당근 코를 먹어 버렸다.
    B(RD, {"mb": [0.0, 5.6, 0]}, look=RREST, text="뭉치의 당근 코를 먹어 버렸다.",
      do=[fc("mb", "shock"), fc("mb", "cry", "w3"), pose("mb", {"arms.swing": (96, 96), "arms.raise": (30, 30)}, 0, keep=True)],
      props=[P("sv_rabbit", 2.7, 4.6, 0.0, name="rb", yaw=20)],
      shots=[solo(0, "mb", 0.42, 3, 1, fov=54)],
      sfx=[["sv_crunch", 0.2, 0.5], ["sv_comic", "w3", 0.4]]),
    # 14a 할 수 없이, 아이스크림콘을 꽂아 줬다.
    B(RD, {"on": [2.1, 5.0, 40], "mc": [-2.1, 4.8, 312]}, look=RREST, text="할 수 없이, 아이스크림콘을 꽂아 줬다.",
      do=[fc("on", "determined"), pose("on", {"rarm.swing": 30, "rarm.raise": 20}, 0, keep=True), *ramp("on", {"rarm.swing": 30, "rarm.raise": 20}, {"rarm.swing": 88, "rarm.raise": 4}, "w1", 0.0), *ramp("on", {"rarm.swing": 88, "rarm.raise": 4}, {"rarm.swing": 30, "rarm.raise": 20}, "w3", 0.2), look("on", 10, 0, 0.0), fc("mc", "worried"), fc("mc", "awe", "w3"), look("mc", -14, 0, 0.0)],
      shots=[duo(0, ["on", "mc"], 0.33, 0, 4)],
      sfx=[["sv_birds", 0.0, 0.3], ["sv_stick", "w3", 0.6]]),
    # 14b 꽤, 잘 어울렸다.
    B(RD, {"mc": [0.0, 6.0, 0]}, look=RREST, text="꽤, 잘 어울렸다.",
      do=[fc("mc", "wink"), fc("mc", "proud", "w1"), *ramp("mc", {}, {**ARMS_X, "head.nod": 6}, "w0", 0.0)],
      props=[P("sv_spark", 0.0, 3.0, 1.0, name="sp")],
      shots=[solo(0, "mc", 0.48, 5, 5, fov=54)],
      sfx=[["sv_pop", "w0", 0.4]]),
    # 15 그런데 다섯 시간째, 버스가 고장 나고 말았다.
    B(RD, {"bd": [1.2, 4.0, 10], "on": [-3.1, 5.0, 350]}, look=RNOON,
      do=[fc("bd", "flustered"), pose("bd", SHRUG_S, 0, keep=True), fc("on", "shock"), look("on", -24, 0, 0.0)],
      props=[P("sv_bus_out", 0.0, -6.0, 0.0, name="bs"), P("sv_bus_smoke", 5.0, -3.0, 2.6, name="sm")],
      shots=[duo(0, ["bd", "on"], 0.32, 0, 6, fov=56)],
      sfx=[["sv_breakdown", 0.0, 0.65], ["sv_cicada", 0.0, 0.35]]),
    # 16a 그늘 하나 없는 길.
    B(RD, {"on": [1.2, 4.6, 5], "mc": [-2.8, 4.6, 355]}, look=RNOON, text="그늘 하나 없는 길.",
      do=[fc("on", "worried"), fc("mc", "dizzy"), pose("on", {**WEARY, "head.nod": -2}, 0, keep=True), pose("mc", {**WEARY, "head.nod": -4}, 0, keep=True)],
      props=[mk("cv", -0.8, 3.4, 0.0, 9.0, 9.6)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["sv_cicada", 0.0, 0.6]]),
    # 16b 뭉치가, 뚝뚝 녹기 시작했다.
    B(RD, {"mc": [0.0, 5.4, 0]}, look=RNOON, text="뭉치가, 뚝뚝 녹기 시작했다.",
      do=[fc("mc", "dizzy"), pose("mc", {**WEARY, "head.nod": 2}, -0.4, keep=True), fc("mc", "pain", "w2")],
      props=[P("sv_drips", 0.0, 5.6, 0.2, name="dp"), P("sv_puddle", 0.0, 5.4, 0.0, name="pd")],
      shots=[solo(0, "mc", 0.42, 4, 5, fov=54)],
      sfx=[["sv_drips", 0.0, 0.6], ["sv_melt", "w1", 0.4]]),
    # 온이: 조금만 참아! 내가 그늘을 찾아볼게!
    B(RD, {"on": [0.0, 5.6, 0]}, look=RNOON,
      do=[fc("on", "worried"), pose("on", REACH, 0, keep=True), fc("on", "determined", "w2"), look("on", 34, 0, "w2"), look("on", -34, 0, "w4")],
      shots=[solo(0, "on", 0.49, -5, 1)],
      sfx=[["sv_cicada", 0.0, 0.3], ["sv_heart", 0.0, 0.3]]),
    # 17 그때, 더위에 쓰러진, 꼬마 아이가 보였다.
    B(RD, {"gi": [0.0, 5.2, 0]}, look=RNOON,
      do=[lie("gi", 90), fc("gi", "dizzy"), fc("gi", "sleep", "w2")],
      props=[mk("cv", 0.0, 4.6, -1.4, 5.8, 5.0)],
      shots=[vshot(0, size=0.54, el=24, fov=54)],
      sfx=[["sv_faint", 0.1, 0.55], ["sv_cicada", 0.0, 0.35], ["sv_sting", "w1", 0.35]]),
    # 18 온이: 뭉치야, 안 돼! 그러다 너까지 녹아!
    B(RD, {"on": [0.0, 5.6, 0]}, look=RNOON,
      do=[fc("on", "scream"), pose("on", REACH, 0, keep=True), fc("on", "worried", "w3")],
      shots=[solo(0, "on", 0.49, 5, 0, amount=0.12)],
      sfx=[["sv_sting", 0.0, 0.35], ["sv_heart", 0.0, 0.35]]),
    # 19a 뭉치: 괜찮아.
    B(RD, {"mc": [0.0, 6.0, 0]}, look=RNOON, text="괜찮아.",
      do=[fc("mc", "smile"), pose("mc", HEARTH, 0, keep=True)],
      props=[P("sv_drips", 0.0, 6.2, 0.2, name="dp")],
      shots=[solo(0, "mc", 0.52, -4, 1)],
      sfx=[["sv_drip", 0.3, 0.45]]),
    # 19b 시원한 건, 내가 제일 잘하잖아.
    B(RD, {"mc": [0.0, 6.0, 0]}, look=RNOON, text="시원한 건, 내가 제일 잘하잖아.",
      do=[fc("mc", "proud"), pose("mc", HEARTH, 0, keep=True), fc("mc", "wink", "w4"), *ramp("mc", HEARTH, OPENW, "w2", 0.0)],
      props=[P("sv_drips", 0.0, 6.2, 0.2, name="dp")],
      shots=[solo(0, "mc", 0.46, 4, 0)],
      sfx=[["sv_warm", "w1", 0.4]]),
    # 20a 뭉치는 제 몸의 눈을 떼어,
    B(RD, {"mc": [0.0, 5.6, 0]}, look=RNOON, text="뭉치는 제 몸의 눈을 떼어,",
      do=[fc("mc", "determined"), hold("mc", "sv_snowpat_m", "w3"), pose("mc", HEARTH, 0, keep=True), *ramp("mc", HEARTH, {"rarm.swing": 58, "rarm.raise": -4, "larm.swing": 20, "larm.raise": 10, "head.nod": 4}, "w3", 0.0)],
      props=[P("sv_drips", 0.0, 5.8, 0.2, name="dp")],
      shots=[solo(0, "mc", 0.47, -5, 2)],
      sfx=[["sv_snowpat", "w3", 0.6]]),
    # 20b 아이 이마에, 얹어 주었다.
    B(RD, {"gi": [0.0, 6.0, 0], "mc": [0.9, 3.0, 5]}, look=RNOON, text="아이 이마에, 얹어 주었다.",
      do=[lie("gi", 90), fc("gi", "sleep"), hold("mc", "sv_snowpat_m", 0, "w2"), pose("mc", {"rarm.swing": 34, "rarm.raise": 6, "torso.pitch": 6}, 0, keep=True), *ramp("mc", {"rarm.swing": 34, "rarm.raise": 6, "torso.pitch": 6}, {"rarm.swing": 56, "rarm.raise": 2, "torso.pitch": 10, "head.nod": 6}, "w1", 0.0), fc("mc", "calm_sad"), fc("mc", "smile", "w2"), fc("gi", "relief", "w2+0.3")],
      props=[P("sv_snowpat", 2.02, 6.0, 0.86, name="sq", show="w2", scale=0.55), mk("cv", 0.0, 4.4, 0.0, 7.4, 6.8)],
      shots=[vshot(0, size=0.56, el=18, fov=54)],
      sfx=[["sv_heal", "w2", 0.55]]),
    # 21a 아이는 눈을 떴다.
    B(RD, {"gi": [0.0, 5.2, 0]}, look=RNOON, text="아이는 눈을 떴다.",
      do=[lie("gi", 90), fc("gi", "relief"), fc("gi", "awe", "w1")],
      props=[P("sv_snowpat", 2.02, 5.2, 0.86, name="sq", scale=0.55), mk("cv", 0.75, 5.1, -0.5, 3.4, 2.9)],
      shots=[vshot(0, size=0.50, el=46, fov=50)],
      sfx=[["sv_warm", "w1", 0.45]]),
    # 21b 하지만 뭉치에게 남은 시간은,
    B(RD, {"ms": [0.0, 5.4, 0]}, look=RNOON, text="하지만 뭉치에게 남은 시간은,",
      do=[fc("ms", "dizzy"), pose("ms", {**WEARY, "head.nod": 2}, -0.4, keep=True), fc("ms", "smile", "w2")],
      props=[P("sv_puddle", 0.0, 5.4, 0.0, name="pd", delay=-2.0), P("sv_drips", 0.0, 5.6, 0.0, name="dp", scale=0.65)],
      shots=[solo(0, "ms", 0.38, -4, 8, fov=54)],
      sfx=[["sv_drips", 0.0, 0.5], ["sv_heart", 0.0, 0.35]]),
    # 21c 이제, 한 시간.
    B(RD, {}, look=RNOON, text="이제, 한 시간.",
      props=[P("sv_clock_drop", 0.0, 5.0, 1.0, name="ck", delay=0.05), BIG],
      shots=[vshot(0, size=0.50, el=2)],
      sfx=[["sv_tickdrop", 0.05, 0.6]]),
    # 온이: 뭉치야, 이제, 집에 가자. 응?
    B(RD, {"on": [1.0, 5.2, 25], "ms": [-3.0, 5.8, 330]}, look=RNOON,
      do=[fc("on", "teary"), look("on", 8, 14, 0.0), pose("on", {"arms.swing": (40, 40), "arms.raise": (-8, -8)}, 0, keep=True), fc("ms", "calm_sad"), look("ms", -8, -10, 0.0)],
      shots=[duo(0, ["on", "ms"], 0.33, 0, 5)],
      sfx=[["sv_heart", 0.0, 0.35], ["sv_drip", "w1", 0.4]]),
    # 뭉치: 싫어. 나 아직, 휴가 중이야.
    B(RD, {"ms": [0.0, 5.6, 0]}, look=RNOON,
      do=[fc("ms", "sulky"), fc("ms", "smile", "w1"), *ramp("ms", {}, {"arms.swing": (-12, -12), "arms.raise": (34, 34), "head.nod": -6}, "w1", 0.0)],
      props=[P("sv_drips", 0.0, 5.8, 0.0, name="dp", scale=0.65)],
      shots=[solo(0, "ms", 0.46, 4, 3)],
      sfx=[["sv_drip", 0.2, 0.4], ["sv_warm", "w1", 0.35]]),
    # 22a 기사: 우리 딸을 살렸구나!
    B(RD, {"dr": [1.3, 5.2, 5], "gi": [-3.1, 6.0, 340]}, look=RNOON, text="우리 딸을 살렸구나.",
      do=[fc("dr", "tearsmile"), pose("dr", {"larm.swing": 20, "larm.raise": 20}, 0, keep=True), fc("gi", "cheer"), look("dr", 16, 6, 0.0)],
      shots=[duo(0, ["dr", "gi"], 0.32, 0, 4)],
      sfx=[["sv_truckhorn", 0.0, 0.45], ["sv_warm", "w1", 0.3]]),
    # 22b 어서 타라, 아이스크림 트럭이다!
    B(RD, {"dr": [-1.5, 5.0, 350]}, look=RNOON, text="어서 타라, 아이스크림 트럭이다.",
      do=[fc("dr", "excited"), pose("dr", {"larm.swing": 20, "larm.raise": 84}, 0, keep=True)],
      props=[P("sv_truck_out", 1.6, -6.0, 0.0, name="tr"), mk("cv", 0.0, 2.0, 0.0, 9.6, 10.0)],
      shots=[vshot(0, size=0.58, el=5, fov=58)],
      sfx=[["sv_truckbell", 0.0, 0.5]]),
    # 23a 꽁꽁 언 트럭 안에서,
    B(TK, {"on": [2.1, 3.4, 15], "ms": [-2.1, 4.2, 345]}, look=TIN, text="꽁꽁 언 트럭 안에서,",
      do=[fc("on", "relief"), fc("ms", "relief"), look("on", 14, 4, 0.0), pose("on", PRAY, 0, keep=True)],
      props=[mk("cv", 0.0, 3.0, 0.0, 7.6, 7.6)],
      shots=[vshot(0, size=0.58, el=6, fov=56)],
      sfx=[["sv_truckrun", 0.0, 0.45]]),
    # 23b 뭉치의 시간은, 잠시 멈췄다.
    B(TK, {"ms": [0.0, 5.4, 0]}, look=TIN, text="뭉치의 시간은, 잠시 멈췄다.",
      do=[fc("ms", "smile"), look("ms", 14, -8, 0.0), fc("ms", "relief", "w2")],
      props=[P("sv_spark", 0.0, 3.0, 1.0, name="sp")],
      shots=[solo(0, "ms", 0.44, 5, 3)],
      sfx=[["sv_truckrun", 0.0, 0.35], ["sv_heal", "w2", 0.4]]),
    # 24 해가 질 무렵, 트럭 문이 열렸다.
    B(BC, {}, look=BSUN,
      props=[P("sv_truck_back", 0.0, 0.0, 0.0, name="tb", delay="w3"), mk("cv", 0.0, 0.6, 0.0, 9.6, 10.4)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["sv_waves", 0.0, 0.4], ["sv_truckdoor", "w3", 0.55]]),
    # 25a 뭉치: 우와!
    B(BC, {"ms": [0.0, 5.6, 0]}, look=BSUN, text="우와.",
      do=[fc("ms", "awe"), *ramp("ms", {}, OPENW, "w0", 0.0)],
      shots=[solo(0, "ms", 0.46, 4, 1, amount=0.12)],
      sfx=[["sv_gull", 0.2, 0.45], ["sv_waves", 0.0, 0.4]]),
    # 25b 온이야, 바다야!
    B(BC, {"on": [2.1, 4.0, 180], "ms": [-1.9, 4.0, 180]}, look=BSUN, text="온이야, 바다야.",
      do=[*ramp("ms", {}, SIDE_UP, "w1", -0.15), look("on", 0, 0, 0.0)],
      props=[P("sv_gulls", 0.0, -14.0, 9.5, name="gl"), mk("cv", 0.0, 0.0, 0.0, 11.0, 12.0)],
      shots=[vshot(0, size=0.60, el=5, fov=58)],
      sfx=[["sv_waves", 0.0, 0.55], ["sv_gull", "w1", 0.4], ["sv_warm", "w1", 0.45]]),
    # 26a 그런데 뭉치는, 바다는 안 보고,
    B(BC, {"on": [2.1, 5.0, 20], "ms": [-2.1, 5.2, 320]}, look=BSUN, text="그런데 뭉치는, 바다는 안 보고,",
      do=[fc("on", "awe"), look("on", 14, 0, 0.0), fc("ms", "smile"), look("ms", -20, -12, 0.0)],
      shots=[duo(0, ["on", "ms"], 0.33, 0, 3)],
      sfx=[["sv_waves", 0.0, 0.4]]),
    # 26b 내 얼굴만 보고 있었다.
    B(BC, {"ms": [0.0, 5.6, 344]}, look=BSUN, text="내 얼굴만 보고 있었다.",
      do=[fc("ms", "smile"), look("ms", -10, -12, 0.0), fc("ms", "calm_sad", "w2")],
      shots=[solo(0, "ms", 0.50, -4, 1, amount=0.12)],
      sfx=[["sv_waves", 0.0, 0.35], ["sv_truth", "w1", 0.35]]),
    # 27 온이: 왜 그래? 바다, 보고 싶다며.
    B(BC, {"on": [0.0, 5.8, 0]}, look=BSUN,
      do=[fc("on", "flustered"), look("on", -14, 10, 0.0), *ramp("on", {}, SHRUG_S, "w2", 0.0), fc("on", "worried", "w3")],
      shots=[solo(0, "on", 0.49, 5, 0)],
      sfx=[["sv_waves", 0.0, 0.35]]),
    # 28 뭉치: 보고 싶었던 건, 너잖아.
    B(BC, {"ms": [0.0, 5.8, 0]}, look=BSUN,
      do=[fc("ms", "calm_sad"), fc("ms", "smile", "w3"), pose("ms", HEARTH, 0, keep=True), *ramp("ms", HEARTH, GIVEB, "w3", -0.1)],
      shots=[solo(0, "ms", 0.52, -4, 1, amount=0.1)],
      sfx=[["sv_waves", 0.0, 0.3], ["sv_heart", "w3", 0.4]]),
    # 29a 그 순간, 뭉치의 가슴에서,
    B(BC, {"ms": [-2.1, 5.0, 335], "on": [2.1, 5.0, 25]}, look=BSUN, text="그 순간, 뭉치의 가슴에서,",
      do=[fc("on", "shock"), look("on", 6, 12, 0.0), fc("ms", "relief"), pose("ms", HEARTH, 0, keep=True)],
      shots=[duo(0, ["on", "ms"], 0.33, 0, 3)],
      sfx=[["sv_waves", 0.0, 0.3], ["sv_melt", "w2", 0.4]]),
    # 29b 조개껍데기 하나가 나왔다.
    B(BC, {}, look=BSUN, text="조개껍데기 하나가 나왔다.",
      props=[P("sv_shell_out", 0.0, 5.0, 1.0, name="so"), BIG],
      shots=[vshot(0, size=0.52, el=1)],
      sfx=[["sv_shell", "w0", 0.55], ["sv_melt", 0.0, 0.35]]),
    # 30a 아빠가 준 조개였다.
    B(BC, {"da": [2.5, 4.6, 20], "ok2": [-2.4, 5.2, 330]}, look=BDAYL, text="아빠가 준 조개였다.",
      do=[hold("da", "sv_shell", 0), pose("da", GIVEB, 0, keep=True), fc("da", "smile"), look("da", 16, 10, 0.0), fc("ok2", "excited"), pose("ok2", {"arms.swing": (60, 60), "arms.raise": (-10, -10)}, 0, keep=True), look("ok2", -14, -12, 0.0)],
      shots=[duo(0, ["da", "ok2"], 0.32, 0, 4)],
      sfx=[["sv_flash", 0.0, 0.45], ["sv_gull", 0.5, 0.35], ["sv_waves", 0.0, 0.3]]),
    # 30b 뭉치를 만들던 날, 심장 자리에, 넣어 둔 것.
    B(YD, {"ok": [-1.4, 4.0, 335]}, look=YEV, text="뭉치를 만들던 날, 심장 자리에, 넣어 둔 것.",
      do=[hold("ok", "sv_shell", 0), pose("ok", HOLDB, 0, keep=True), *ramp("ok", HOLDB, {"rarm.swing": 78, "rarm.raise": 6, "head.nod": 8, "torso.pitch": 4}, "w3", 0.0), fc("ok", "calm_sad"), look("ok", 16, 4, 0.0)],
      props=[P("sv_snowball", 1.9, 4.2, 0.0, name="sb"), P("sv_snowfall", 0.0, -2.5, 0.0, name="sn"), mk("cv", 0.0, 4.0, 0.0, 8.0, 7.4)],
      shots=[vshot(0, size=0.56, el=5, fov=54)],
      sfx=[["sv_snowfall", 0.0, 0.4], ["sv_snowpat", "w4", 0.5], ["sv_heart", "w3", 0.35]]),
    # 31 온이: 아빠랑 바다, 같이 가기로 했는데.  (회상 속 온이)
    B(YD, {"ok": [0.0, 5.8, 0]}, look=YEV,
      do=[fc("ok", "calm_sad"), fc("ok", "teary", "w2"), pose("ok", PRAY, 0, keep=True), look("ok", 0, 8, 0.0)],
      props=[P("sv_snowfall", 0.0, 2.0, 0.0, name="sn")],
      shots=[solo(0, "ok", 0.51, 4, 2, amount=0.1)],
      sfx=[["sv_snowfall", 0.0, 0.4], ["sv_tear", "w3", 0.4]]),
    # 32a 배를 타고 떠난 아빠는, 돌아오지 못했다.
    B(BC, {"ok2": [0.0, 1.5, 180]}, look=BDUSK, text="배를 타고 떠난 아빠는, 돌아오지 못했다.",
      props=[P("sv_boat", -2.4, -22.0, 0.0, name="bt"), mk("cv", 0.0, -2.0, 0.0, 10.0, 11.0)],
      do=[pose("ok2", {"head.nod": 4}, 0, keep=True)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["sv_ship", 0.1, 0.5], ["sv_waves", 0.0, 0.4]]),
    # 32b 그래서 나는, 바다가 싫다고만 했다.
    B(BC, {"on": [0.0, 5.8, 0]}, look=BDUSK, text="그래서 나는, 바다가 싫다고만 했다.",
      do=[hold("on", "sv_shell", 0), pose("on", HOLDB, 0, keep=True), fc("on", "calm_sad"), fc("on", "teary", "w3"), look("on", 0, 10, 0.0)],
      shots=[solo(0, "on", 0.49, -5, 1, amount=0.1)],
      sfx=[["sv_waves", 0.0, 0.35]]),
    # 33a 뭉치: 내 심장이, 매일 말했어.
    B(BC, {"me": [0.0, 5.8, 0]}, look=BDUSK, text="내 심장이, 매일 말했어.",
      do=[fc("me", "smile"), pose("me", HEARTH, 0, keep=True)],
      shots=[solo(0, "me", 0.51, 4, 1)],
      sfx=[["sv_heart", 0.0, 0.45], ["sv_waves", 0.0, 0.25]]),
    # 33b 온이를, 바다에 데려가 달라고.
    B(BC, {"on": [2.1, 5.0, 25], "me": [-2.1, 5.2, 335]}, look=BDUSK, text="온이를, 바다에 데려가 달라고.",
      do=[hold("on", "sv_shell", 0), pose("on", HOLDB, 0, keep=True), fc("on", "teary"), look("on", 8, 10, 0.0), fc("me", "tearsmile"), look("me", -10, -10, 0.0)],
      shots=[duo(0, ["on", "me"], 0.33, 0, 3)],
      sfx=[["sv_waves", 0.0, 0.35], ["sv_warm", "w1", 0.35]]),
    # 34a 나는 처음으로, 엉엉 울었다.
    B(BC, {"on": [0.0, 6.0, 0]}, look=BDUSK, text="나는 처음으로, 엉엉 울었다.",
      do=[hold("on", "sv_shell", 0), pose("on", PRAY, 0, keep=True), fc("on", "teary"), fc("on", "cry", "w2"), look("on", 0, -4, "w2")],
      shots=[solo(0, "on", 0.54, 4, 0, amount=0.12)],
      sfx=[["sv_tear", "w1", 0.45], ["sv_waves", 0.0, 0.3]]),
    # 34b 파도 소리가, 아빠 목소리 같았다.
    B(BC, {"on": [2.1, 2.0, 180], "me": [-1.9, 2.0, 180]}, look=BDUSK, text="파도 소리가, 아빠 목소리 같았다.",
      do=[pose("on", {"head.nod": 2}, 0, keep=True)],
      props=[mk("cv", 0.0, -2.0, 0.0, 11.0, 12.0)],
      shots=[vshot(0, size=0.60, el=5, fov=58)],
      sfx=[["sv_waves", 0.0, 0.65]]),
    # 35 온이: 가지 마, 뭉치야. 너까지, 사라지지 마.
    B(BC, {"on": [0.0, 6.0, 0]}, look=BDUSK,
      do=[fc("on", "cry"), pose("on", {"arms.swing": (40, 40), "arms.raise": (-6, -6), "head.nod": 2}, 0, keep=True), *ramp("on", {"arms.swing": (40, 40), "arms.raise": (-6, -6), "head.nod": 2}, {**REACH, "head.nod": 4}, "w3", 0.0), look("on", -6, 8, 0.0)],
      shots=[solo(0, "on", 0.52, -4, 0, amount=0.1)],
      sfx=[["sv_waves", 0.0, 0.3], ["sv_tear", "w3", 0.4]]),
    # 36a 뭉치: 안 사라져.
    B(BC, {"me": [0.0, 5.8, 0]}, look=BDUSK, text="안 사라져.",
      do=[fc("me", "smile"), pose("me", {"head.tilt": 6}, 0, keep=True)],
      shots=[solo(0, "me", 0.52, 4, 1)],
      sfx=[["sv_waves", 0.0, 0.3]]),
    # 36b 나는 바다가 되고, 구름이 되고, 다시 눈이 될 거야.
    B(BC, {}, look=BDUSK, text="나는 바다가 되고, 구름이 되고, 다시 눈이 될 거야.",
      props=[P("sv_cycle", 0.0, 5.0, 0.8, name="cy"), BIG],
      shots=[vshot(0, size=0.52, el=4)],
      sfx=[["sv_drip", "w1", 0.4], ["sv_heal", "w3", 0.4], ["sv_snowfall", "w5", 0.45], ["sv_warm", "w6", 0.35]]),
    # 온이: 정말이지? 꼭, 약속이야.
    B(BC, {"on": [0.0, 5.8, 0]}, look=BDUSK,
      do=[fc("on", "teary"), pose("on", PRAY, 0, keep=True), fc("on", "tearsmile", "w2"), look("on", -6, 6, 0.0)],
      shots=[solo(0, "on", 0.52, 5, 0)],
      sfx=[["sv_waves", 0.0, 0.3]]),
    # 뭉치: 응. 눈사람은, 약속을 안 녹여.
    B(BC, {"on": [2.1, 5.0, 25], "me": [-2.1, 5.2, 346]}, look=BDUSK,
      do=[fc("on", "tearsmile"), look("on", 8, 10, 0.0), fc("me", "smile"), fc("me", "wink", "w3"), look("me", -2, -6, 0.0), pose("me", HEARTH, 0, keep=True)],
      shots=[solo(0, "me", 0.52, -4, 1), duo("w2", ["on", "me"], 0.33, 0, 3)],
      sfx=[["sv_waves", 0.0, 0.3], ["sv_warm", "w1", 0.4]]),
    # 37a 뭉치: 최고의 휴가였어.
    B(BC, {"me": [0.0, 5.6, 0]}, look=BDUSK, text="최고의 휴가였어.",
      do=[fc("me", "tearsmile"), *ramp("me", {}, OPENW, "w0", 0.0)],
      shots=[solo(0, "me", 0.49, -4, 1)],
      sfx=[["sv_warm", 0.0, 0.45]]),
    # 37b 겨울에 보자!
    B(BC, {"me": [0.0, -2.0, 0]}, look=BDUSK, text="겨울에 보자.",
      do=[fc("me", "laugh"), pose("me", WAVEH, -0.4, keep=True), *shake("me", WAVEH, WAVEH2, -0.3, 8, 0.33)],
      props=[mk("cv", 0.0, -2.0, 0.0, 5.6, 5.8)],
      shots=[vshot(0, size=0.54, el=4, fov=54)],
      sfx=[["sv_wavebig", 0.2, 0.5]]),
    # 38a 파도가 지나간 자리에,
    B(BC, {}, look=BDUSK, text="파도가 지나간 자리에,",
      props=[mk("cv", 0.0, -4.6, -1.2, 5.6, 6.0)],
      shots=[vshot(0, size=0.58, el=16, fov=52)],
      sfx=[["sv_wavebig", 0.0, 0.6]]),
    # 38b 선글라스와, 조개만 남았다.
    B(BC, {}, look=BDUSK, text="선글라스와, 조개만 남았다.",
      props=[P("sv_end", 0.0, 5.0, 0.0, name="ed"), mk("cv", 0.0, 5.0, 0.0, 6.0, 3.4)],
      shots=[vshot(0, size=0.50, el=30)],
      sfx=[["sv_waves", 0.0, 0.4], ["sv_shell", "w1", 0.45]]),
    # 39a 그리고 겨울.
    B(YD, {}, look=YSNOW, text="그리고 겨울.",
      props=[P("sv_snowfall", 0.0, 0.0, 0.0, name="sn"), mk("cv", 0.0, -6.0, 0.0, 12.0, 13.0)],
      shots=[vshot(0, size=0.60, el=6, fov=56)],
      sfx=[["sv_snowfall", 0.0, 0.5]]),
    # 39b 그해 첫눈은, 조금 짰다.
    B(YD, {"ow": [0.0, 5.8, 0]}, look=YSNOW, text="그해 첫눈은, 조금 짰다.",
      do=[fc("ow", "relief"), look("ow", 0, -16, 0.0), pose("ow", {"arms.swing": (46, 46), "arms.raise": (18, 18)}, 0, keep=True), fc("ow", "shock", "w3"), look("ow", 0, 0, "w3")],
      props=[P("sv_snowfall", 0.0, -2.5, 0.0, name="sn")],
      shots=[solo(0, "ow", 0.49, 4, 0)],
      sfx=[["sv_snowfall", 0.0, 0.35], ["sv_truth", "w3", 0.45]]),
    # 40a 나는 조개를 넣고,
    B(YD, {}, look=YSNOW, text="나는 조개를 넣고,",
      props=[P("sv_shell_big", 0.0, 5.0, 1.0, name="sh"), P("sv_snowfall", 0.0, 0.0, 0.0, name="sn"), BIG],
      shots=[vshot(0, size=0.50, el=3)],
      sfx=[["sv_shell", "w1", 0.5]]),
    # 40b 다시, 눈사람을 만들었다.
    B(YD, {"ow": [2.7, 4.6, 25], "mn": [-2.7, 4.6, 350]}, look=YSNOW, text="다시, 눈사람을 만들었다.",
      do=[fc("ow", "worried"), look("ow", 14, 0, 0.0), pose("ow", PRAY, 0, keep=True), fc("mn", "sleep")],
      props=[P("sv_snowfall", 0.0, 2.0, 0.0, name="sn")],
      shots=[duo(0, ["ow", "mn"], 0.32, 0, 4)],
      sfx=[["sv_snowpat", "w1", 0.5], ["sv_heart", "w2", 0.35]]),
    # 41a 뭉치: 나 왔어!
    B(YD, {"mn": [0.0, 5.8, 0]}, look=YSNOW, text="나 왔어.",
      do=[fc("mn", "cheer"), *ramp("mn", {}, SIDE_UP, "w0", -0.2)],
      props=[P("sv_spark", 0.0, 3.0, 1.0, name="sp")],
      shots=[solo(0, "mn", 0.45, 4, -1, fov=54, amount=0.12)],
      sfx=[["sv_wake", 0.0, 0.55], ["sv_pop", "w1", 0.4]]),
    # 41b 온이야, 다음엔, 사막 가자!
    B(YD, {"ow": [2.7, 5.0, 15], "mn": [-2.7, 5.0, 340]}, look=YSNOW, text="온이야, 다음엔, 사막 가자.",
      do=[fc("ow", "tearsmile"), fc("mn", "excited"), pose("mn", OPENW, 0, keep=True), fc("ow", "shock", "w2"), look("ow", 12, 0, 0.0), look("mn", -14, 0, 0.0)],
      shots=[duo(0, ["ow", "mn"], 0.32, 0, 3)],
      sfx=[["sv_comic", "w2", 0.45]]),
    # 42 온이: 안 돼!
    B(YD, {"ow": [0.0, 5.8, 0]}, look=YSNOW,
      do=[fc("ow", "scream"), pose("ow", {"arms.swing": (62, 62), "arms.raise": (34, 34), "torso.pitch": 4}, 0, keep=True), fc("ow", "laugh", "w1+0.55")],
      shots=[solo(0, "ow", 0.47, -4, 0, fov=54, amount=0.1)],
      sfx=[["sv_sting", 0.0, 0.45], ["sv_warm", "w1+0.6", 0.4]]),
]

# 소리의 세기 봉우리가 늦게 오는 효과음은 그만큼 먼저 틀어 화면 동작과 맞춤 (README 의 충격 시점)
SFX_LEAD = {"sv_stick": 0.14, "sv_truckdoor": 0.99, "sv_truth": 0.45, "sv_whoosh": 0.24, "sv_flash": 0.45, "sv_wake": 0.5}
for _b in BEATS:
    for _s in _b["sfx"]:
        _d = SFX_LEAD.get(_s[0])
        if _d and isinstance(_s[1], str):
            _m = re.match(r"(w\d+)([+-][\d.]+)?$", _s[1])
            _s[1] = "%s%+.2f" % (_m.group(1), float(_m.group(2) or 0) - _d)
