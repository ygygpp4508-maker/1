# -*- coding: utf-8 -*-
# 36편 새 판(한 명이 가짜인 대피소) 장면 연출 (build_clip.py 가 exec 로 읽음). 큰방 fk_hall, 창고 fk_store(글씨벽 y -6, 승강기 문 x -4.2), 받치는 판 z 5.9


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
CV = mk("cv", 0.0, 5.2, -0.2, 6.4, 6.2)                                                    # 클로즈업 소품 틀


def br_at(x, y, z, name="bt", side=1, once=False, **kw):
    """입김: 볼 옆에서 작게 시작해 얼굴 바깥으로 흘러감 (눈과 입을 가리지 않게)."""
    s = 0.7 if z < 3.5 else 1.0                      # 보리는 몸이 작음
    kw["scale"] = 0.55 * (0.85 if s < 1 else 1.0)
    return P("fk_breath" + ("1" if once else "") + ("" if side > 0 else "_r"), x + 0.12 * s * side, y + 0.85 * s, z + 0.02 * s, name=name, **kw)


T8 = {"cp": [0.0, -0.8, 0], "dr": [3.2, -0.8, 0], "gr": [1.6, -0.8, 0], "cj": [-1.6, -0.8, 0], "pm": [-3.2, -0.8, 0]}


TT = {"cp": 0.82, "dr": 0.82, "pm": 0.82}
TH = {k: 1.08 for k in ("dc", "dj", "dp", "ds", "dd", "dg", "df")}      # 천장을 받칠 때 손이 닿게


def table(*who, **extra):
    """식탁 뒤쪽 자리에 앉은 사람들."""
    seats = dict(dr="t0", gr="t1", cp="t2", cj="t3", pm="t4", sg="e1", br="e0", dg="t1", dc="t2", dd="t0", dj="t3", dp="t4", ds="e1", db="e0")
    sit = [w for w in who if w in ("cp", "dr", "pm")]
    return [seat(w, seats[w]) for w in sit] + [pose(w, {"arms.swing": (62, 62), "arms.raise": (-6, -6)}, 0, keep=True) for w in sit]



SEVEN = ("cp", "dr", "gr", "cj", "pm", "sg", "br")
G8 = {"sb": [-2.1, 4.6, 0], "br": [1.5, 5.0, 0], "cp": [0.0, 2.5, 0], "gr": [4.2, 2.5, 0], "sg": [-4.2, 2.5, 0], "dr": [2.2, 0.4, 0], "cj": [-2.2, 0.4, 0], "pm": [4.4, -1.6, 0]}
G7 = {"br": [0.0, 5.0, 0], "cp": [2.1, 3.0, 0], "dr": [-2.1, 3.0, 0], "gr": [4.3, 1.0, 0], "sg": [-4.3, 1.0, 0], "cj": [0.0, 0.8, 0], "pm": [2.2, -1.2, 0]}
LAMP = {"rarm.swing": 80, "rarm.raise": 6, "larm.swing": 6, "head.nod": -2}               # 등불을 옆으로 들어 얼굴을 가리지 않게
STILL = {"arms.swing": (3, 3), "arms.raise": (5, 5)}
FEET = lambda x=0.0, y=5.2, w=3.6: mk("cv", x, y, -0.7, w, 3.4)


def still(*who):
    return [pose(w, STILL, 0, keep=True) for w in who]


BEATS = [
    # 1 우리 대피소엔, 여덟 명이 산다. / 그중 한 명은, 가짜다.
    B(HL, dict(G8), look=EVE, text="우리 대피소엔, 여덟 명이 산다.",
      do=[*fcs("smile", "sb", "br", "cp", "gr", "sg", "dr", "cj", "pm"), *still("cp", "gr", "sg", "dr", "cj", "pm")],
      props=[FULL(0.0, 2.4, -1.8, 10.4, 9.4)],
      shots=[vshot(0, size=0.60, el=9, fov=54)],
      sfx=[["fk_wind", 0.0, 0.4], ["fk_stove", 0.0, 0.3]]),
    B(HL, dict(G8), look=REDL, text="그중 한 명은, 가짜다.",
      do=[*fcs("neutral", "sb", "br", "cp", "gr", "sg", "dr", "cj", "pm"), *still("sb", "br", "cp", "gr", "sg", "dr", "cj", "pm")],
      props=[FULL(0.4, 2.6, -1.2, 12.4, 8.6)],
      shots=[vshot(0, size=0.62, el=5, fov=52)],
      sfx=[["fk_stinger", 0.0, 0.5], ["fk_drone", 0.0, 0.5]]),
    # 2 누가 가짜인지는, 아무도 모른다.
    B(HL, {"cp": [0.0, 4.6, 0], "gr": [3.0, 2.8, 0], "pm": [-3.0, 2.8, 0]}, look=EVE,
      do=[*fcs("suspicious", "cp", "gr", "pm"), *still("cp", "gr", "pm"), look("gr", 30, 0, "w0"), look("pm", -30, 0, "w1"), look("cp", 24, 0, "w1"), look("cp", -24, 0, "w2+0.3")],
      shots=[duo(0, ["cp", "gr", "pm"], 0.40, 0, 2, fov=52, amount=0.1)],
      sfx=[["fk_drone", 0.0, 0.5], ["fk_low", "w2", 0.4]]),
    # 3 밖은, 백 일째 눈보라. / 나가면, 십 분도 못 버틴다.
    B(OU, {}, look=STORM, text="밖은, 백 일째 눈보라.",
      props=[FULL(0.0, -7.0, 0.0, 17.0, 15.0)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["fk_storm", 0.0, 0.55]]),
    B(HL, {"br": [1.6, 6.0, 0]}, look=EVE, text="나가면, 십 분도 못 버틴다.",
      do=[fc("br", "worried"), *wob("br", HUG, {**HUG, "torso.pitch": 4}, 0.0, 8, 0.24)],
      shots=[solo(0, "br", 0.50, 4, 3, fov=54)],
      sfx=[["fk_storm", 0.0, 0.3], ["fk_wind", 0.0, 0.35]]),
    # 4 나는 새봄. / 매일 통조림을 나눠 주는, 식량 당번이다.
    B(HL, {"sb": [0.0, 5.8, 0]}, look=DAY, text="나는 새봄.",
      do=[fc("sb", "smile"), pose("sb", TALKH, 0, keep=True)],
      shots=[solo(0, "sb", 0.54, -4, 0, amount=0.12)],
      sfx=[["fk_pop", 0.0, 0.35]]),
    B(HL, {"sb": [-2.35, 4.4, 336], "gr": [2.55, 4.4, 26]}, look=DAY, text="매일 통조림을 나눠 주는, 식량 당번이다.",
      do=[hold("sb", "fk_can", 0), pose("sb", {**OFFER, "rarm.swing": 66}, 0, keep=True), *fcs("smile", "sb", "gr"), pose("gr", {"arms.swing": (52, 52), "arms.raise": (-10, -10)}, 0, keep=True)],
      shots=[duo(0, ["sb", "gr"], 0.40, 0, 3)],
      sfx=[["fk_can", "w1", 0.5]]),
    # 5 하루에 한 사람, 한 개. / 여덟 명이니까, 여덟 개.
    B(HL, {"cp": [0, 0, 0], "dr": [0, 0, 0], "pm": [0, 0, 0], "gr": [4.2, -3.2, 0], "cj": [0.0, -3.2, 0], "sg": [-4.2, -3.2, 0], "br": [3.1, 3.7, 16], "sb": [-3.4, 3.4, 338]}, talls=TT, look=DAY + "+table", text="하루에 한 사람, 한 개.",
      do=[*table("dr", "gr", "cp", "cj", "pm", "br"), *fcs("smile", "dr", "gr", "cp", "cj", "pm", "sg", "br", "sb")],
      props=[P("fk_pots", 0.0, 1.0, 2.2, name="pt"), FULL(0.0, 0.4, 0.4, 14.0, 7.6)],
      shots=[vshot(0, size=0.50, el=9, fov=56)],
      sfx=[["fk_feast", 0.0, 0.4]]),
    B(HL, {}, look=DAY, text="여덟 명이니까, 여덟 개.",
      props=[P("fk_shelf8", 0.0, 5.0, 0.0, name="sf"), mk("cv", 0.0, 5.0, 0.0, 4.9, 6.4)],
      shots=[vshot(0, size=0.56, el=3)],
      sfx=[["fk_canrow", 0.0, 0.5]]),
    # 6 그런데 매일 밤, / 통조림이, 꼭 하나씩 남았다.
    B(HL, {"sb": [0.0, 5.8, 0]}, look=NIGHTL, text="그런데 매일 밤,",
      do=[fc("sb", "suspicious"), look("sb", 0, 12, 0.0), hold("sb", "fk_note", 0), pose("sb", NOTE, 0, keep=True)],
      shots=[solo(0, "sb", 0.46, 4, 0)],
      sfx=[["fk_stove", 0.0, 0.3], ["fk_low", "w1", 0.4]]),
    B(HL, {}, look=NIGHTL, text="통조림이, 꼭 하나씩 남았다.",
      props=[P("fk_left1", 0.0, 5.0, 0.0, name="sf"), mk("cv", 0.0, 5.0, 0.0, 4.9, 6.4)],
      shots=[vshot(0, size=0.56, el=3)],
      sfx=[["fk_canrow", 0.1, 0.55], ["fk_low", "w3", 0.45]]),
    # 7 누군가, 먹지 않고 있다.
    B(HL, {"sb": [0.0, 5.6, 0]}, look=NIGHTL,
      do=[hold("sb", "fk_can", 0), pose("sb", CANH, 0, keep=True), fc("sb", "suspicious"), look("sb", 28, 0, "w2")],
      shots=[solo(0, "sb", 0.60, -4, 0, fov=52, amount=0.14)],
      sfx=[["fk_drone", 0.0, 0.5], ["fk_heart", 0.0, 0.35]]),
    # 8 그날 밤, / 고장 났던 무전기가, 혼자 켜졌다.
    B(HL, {}, look=REDL, text="그날 밤,",
      props=[FULL(0.0, -2.0, 0.0, 11.0, 10.0)],
      shots=[vshot(0, size=0.62, el=3, fov=56)],
      sfx=[["fk_wind", 0.0, 0.45]]),
    B(HL, {}, look=REDL, text="고장 났던 무전기가, 혼자 켜졌다.",
      props=[P("fk_radio_off", 0.0, 5.0, 0.0, name="r0", hide="w3"), P("fk_radio_on", 0.0, 5.0, 0.0, name="r1", show="w3"), mk("cv", 0.0, 5.0, -0.8, 6.2, 6.4)],
      shots=[vshot(0, size=0.56, el=3)],
      sfx=[["fk_wind", 0.0, 0.35], ["fk_radio_click", "w3", 0.6], ["fk_static", "w3+0.3", 0.4]]),
    # 9 (무전기) 눈보라 속에, 사람을 흉내 내는 것이 있습니다.
    B(HL, {"sb": [1.7, 2.6, 24], "cp": [-2.7, 2.8, 336], "br": [3.2, 5.2, 24]}, look=REDL, text="눈보라 속에, 사람을 흉내 내는 것이",
      do=[*fcs("worried", "sb", "cp"), fc("br", "fear"), look("sb", 6, 12, 0.0), look("br", 10, 0, 0.0)],
      props=[P("fk_radio_s", -0.3, 5.6, 0.0, name="rs"), FULL(0.5, 4.0, 0.0, 11.6, 8.0)],
      shots=[vshot(0, size=0.62, el=3, fov=52)],
      sfx=[["fk_static", 0.0, 0.3]]),
    B(HL, {"sb": [0.0, 5.8, 0]}, look=REDL, text="있습니다.",
      do=[fc("sb", "fear"), pose("sb", SCARED, 0, keep=True)],
      shots=[solo(0, "sb", 0.62, 4, 0, amount=0.14)],
      sfx=[["fk_static", 0.0, 0.25], ["fk_heart", 0.0, 0.4]]),
    # 10 (무전기) 얼굴도, 목소리도, 기억까지, / 똑같습니다.
    B(OU, {"sb": [2.35, 4.6, 40], "s2": [-2.35, 4.6, 320]}, look=STORM, text="얼굴도, 목소리도,",
      do=[*fcs("neutral", "sb", "s2"), *still("sb", "s2")],
      shots=[duo(0, ["sb", "s2"], 0.40, 0, 2)],
      sfx=[["fk_storm", 0.0, 0.4], ["fk_static", 0.0, 0.25]]),
    B(OU, {"sb": [2.25, 5.0, 0], "s2": [-2.25, 5.0, 0]}, look=STORM, text="기억까지, 똑같습니다.",
      do=[*fcs("smile", "sb", "s2"), *still("sb", "s2"), *ramp("s2", STILL, {**STILL, "head.tilt": 14}, "w1", 0.0)],
      shots=[duo(0, ["sb", "s2"], 0.50, 0, 1, amount=0.12)],
      sfx=[["fk_storm", 0.0, 0.35], ["fk_stinger", "w1", 0.4]]),
    # 11 (무전기) 그리고 가장 무서운 건, / 가짜는, 자기가…
    B(HL, {}, look=REDL, text="그리고 가장 무서운 건,",
      props=[P("fk_radio_on", 0.0, 5.0, 0.0, name="r1"), mk("cv", 0.0, 5.0, -0.6, 5.6, 5.8)],
      shots=[vshot(0, size=0.62, el=2)],
      sfx=[["fk_static_s", 0.0, 0.35], ["fk_dread", 0.0, 0.5]]),
    B(HL, {"br": [1.6, 6.0, 0]}, look=REDL, text="가짜는, 자기가…",
      do=[fc("br", "fear"), pose("br", SCARED, 0, keep=True)],
      shots=[solo(0, "br", 0.60, -4, 2, fov=54, amount=0.14)],
      sfx=[["fk_static_s", 0.0, 0.4]]),
    # 12 치직. 거기서, 끊겼다.
    B(HL, {}, look=REDL,
      props=[P("fk_radio_on", 0.0, 5.0, 0.0, name="r1", hide="w1"), P("fk_radio_off", 0.0, 5.0, 0.0, name="r0", show="w1"), mk("cv", 0.0, 5.0, -0.8, 6.2, 6.4)],
      shots=[vshot(0, size=0.60, el=3)],
      sfx=[["fk_radio_cut", 0.0, 0.65], ["fk_wind", "w1", 0.4]]),
    # 13 문 옆엔, 첫날 적은 숫자가 있었다. / 들어온 사람, 일곱 명.
    B(HL, {"sb": [0.0, 5.8, 0]}, look=EVE, text="문 옆엔, 첫날 적은 숫자가 있었다.",
      do=[fc("sb", "suspicious"), look("sb", -26, -4, "w1"), hold("sb", "fk_lantern", 0), pose("sb", LAMP, 0, keep=True)],
      shots=[solo(0, "sb", 0.48, 4, 0, fov=54)],
      sfx=[["fk_wind", 0.0, 0.35], ["fk_low", "w3", 0.35]]),
    B(HL, {}, look=EVE, text="들어온 사람, 일곱 명.",
      props=[P("fk_tally", 0.0, 5.0, 0.0, name="ta"), mk("cv", 0.0, 5.0, -2.4, 6.4, 6.8)],
      shots=[vshot(0, size=0.58, el=2)],
      sfx=[["fk_chalk", 0.0, 0.45], ["fk_low", "w2", 0.5]]),
    # 14 지금은, 여덟 명이다.
    B(HL, dict(G8), look=EVE,
      do=[*fcs("neutral", "br", "cp", "gr", "sg", "dr", "cj", "pm"), fc("sb", "fear"), *still("cp", "gr", "sg", "dr", "cj", "pm", "br")],
      props=[FULL(0.0, 2.4, -1.8, 10.4, 9.4)],
      shots=[vshot(0, size=0.54, el=8, fov=52)],
      sfx=[["fk_stinger", "w1", 0.45], ["fk_drone", 0.0, 0.5]]),
    # 15 강 대장: 다들, 서로 눈을 떼지 마라.
    B(HL, {"cp": [0.0, 5.2, 0]}, look=EVE,
      do=[fc("cp", "determined"), pose("cp", ARMS_X, 0, keep=True), look("cp", -20, 0, "w1"), look("cp", 20, 0, "w3")],
      shots=[solo(0, "cp", 0.50, 0, -4, amount=0.12)],
      sfx=[["fk_drone", 0.0, 0.4]]),
    # 16 새벽 세 시. / 끼익. 누가, 문을 열었다.
    B(HL, {"cp": [2.45, 2.6, 0], "gr": [-2.45, 2.6, 0]}, look=REDL, text="새벽 세 시.",
      do=[lie("cp", 0, z=0.5), lie("gr", 0, z=0.5), *fcs("sleep", "cp", "gr")],
      props=[P("fk_mat", 2.45, 2.6, 0.0, name="m1"), P("fk_mat", -2.45, 2.6, 0.0, name="m2"), FULL(0.0, 2.8, 0.0, 7.5, 6.2)],
      shots=[vshot(0, size=0.60, el=24, fov=52)],
      sfx=[["fk_wind", 0.0, 0.4]]),
    B(HL, {}, look=REDL, text="끼익. 누가, 문을 열었다.",
      props=[P("fk_doorgap", 0.0, 5.0, 0.0, name="dg"), mk("cv", 0.0, 5.0, 0.0, 6.0, 8.0)],
      shots=[vshot(0, size=0.86, el=0)],
      sfx=[["fk_creak", 0.0, 0.65], ["fk_storm", 0.4, 0.4]]),
    # 17 바닥엔, 눈 묻은 발자국. / 이 추위에, 맨발이었다.
    B(HL, {}, look=REDL, text="바닥엔, 눈 묻은 발자국.",
      props=[P("fk_fstep", 0.0, 8.0, 0.0, name="fs"), mk("cv", 0.0, 4.0, 0.0, 6.0, 5.0)],
      shots=[vshot(0, size=0.52, el=26, fov=52)],
      sfx=[["fk_wetstep", 0.15 + 0.38 * k, 0.5] for k in range(5)] + [["fk_drone", 0.0, 0.4]]),
    B(HL, {}, look=REDL, text="이 추위에, 맨발이었다.",
      props=[P("fk_fstep_on", 0.0, 8.0, 0.0, name="fs"), mk("cv", 0.0, 6.8, -0.4, 2.8, 3.0)],
      shots=[vshot(0, size=0.56, el=48, fov=48)],
      sfx=[["fk_stinger", "w2", 0.45], ["fk_heart", 0.0, 0.4]]),
    # 18 발자국은, / 대장님을 지나, 할머니를 지나,
    B(HL, {"cp": [2.6, 2.6, 0]}, look=REDL, text="발자국은, 대장님을 지나,",
      do=[lie("cp", 0, z=0.5), fc("cp", "sleep")],
      props=[P("fk_mat", 2.6, 2.6, 0.0, name="m1"), P("fk_fstep_on", -1.2, 7.2, 0.0, name="fs"), FULL(0.8, 2.8, 0.0, 6.8, 6.0)],
      shots=[vshot(0, size=0.58, el=25, fov=52)],
      sfx=[["fk_wetstep", 0.2, 0.45], ["fk_wetstep", 0.75, 0.45], ["fk_wetstep", 1.3, 0.45]]),
    B(HL, {"gr": [-2.6, 2.6, 0]}, look=REDL, text="할머니를 지나,",
      do=[lie("gr", 0, z=0.5), fc("gr", "sleep")],
      props=[P("fk_mat", -2.6, 2.6, 0.0, name="m1"), P("fk_fstep_on", 1.2, 7.2, 0.0, name="fs"), FULL(-0.8, 2.8, 0.0, 6.8, 6.0)],
      shots=[vshot(0, size=0.58, el=25, fov=52)],
      sfx=[["fk_wetstep", 0.1, 0.45], ["fk_wetstep", 0.6, 0.45]]),
    # 19 내 침대 앞에서, 멈췄다.
    B(HL, {}, look=REDL,
      props=[P("fk_bed2", 0.0, -1.4, 0.0, name="bd"), P("fk_fstep_on", 0.0, 11.0, 0.0, name="fs"), FULL(0.0, 3.0, 0.0, 6.4, 6.4)],
      shots=[vshot(0, size=0.58, el=20, fov=54)],
      sfx=[["fk_wetstep", 0.0, 0.5], ["fk_stinger", "w2", 0.55]]),
    # 20 이 침대를 쓰는 건, / 나와, 동생 보리뿐이다.
    B(HL, {"sb": [0.0, 5.8, 0]}, look=REDL, text="이 침대를 쓰는 건, 나와,",
      do=[fc("sb", "shock"), look("sb", 0, 10, 0.0), pose("sb", SCARED, 0, keep=True)],
      shots=[solo(0, "sb", 0.60, 4, 0, amount=0.14)],
      sfx=[["fk_heart", 0.0, 0.45]]),
    B(HL, {"br": [1.6, 6.0, 0]}, look=REDL, text="동생 보리뿐이다.",
      do=[fc("br", "neutral"), *still("br")],
      shots=[solo(0, "br", 0.56, 0, 1, fov=54, amount=0.16)],
      sfx=[["fk_dread", 0.0, 0.5]]),
    # 21 그러고 보니 보리는, 며칠째, 내 손을 피했다.
    B(HL, {"sb": [1.9, 4.8, 22], "br": [-1.7, 5.2, 344]}, look=EVE,
      do=[fc("sb", "worried"), fc("br", "worried"), fc("br", "fear", "w4"), *ramp("sb", {}, {"rarm.swing": 66, "rarm.raise": 0, "head.nod": 8}, "w3", 0.0), *ramp("br", {}, {"arms.swing": (52, 52), "arms.raise": (-30, -30), "torso.pitch": -7}, "w5", 0.0), look("br", 24, 4, "w5")],
      props=[P("fk_radio_s_off", 2.0, 7.4, 0.0, name="rs")],
      shots=[duo(0, ["sb", "br"], 0.40, 0, 4)],
      sfx=[["fk_wind", 0.0, 0.35], ["fk_low", "w5", 0.45]]),
    # 22 새봄: 보리야. 혹시, 밖에 나갔었어?
    B(HL, {"sb": [0.0, 5.8, 0]}, look=EVE,
      do=[fc("sb", "suspicious"), look("sb", 0, 8, 0.0), pose("sb", TALKH, 0, keep=True)],
      shots=[solo(0, "sb", 0.70, -4, 0)],
      sfx=[["fk_wind", 0.0, 0.3]]),
    # 23 보리: 나 아니야. / 근데, 누군지 봤어.
    B(HL, {"br": [1.6, 6.0, 0]}, look=EVE, text="나 아니야.",
      do=[fc("br", "worried"), *wob("br", NOPE, NOPE2, 0.0, 4, 0.3)],
      shots=[solo(0, "br", 0.50, 4, 3, fov=54)],
      sfx=[["fk_wind", 0.0, 0.3]]),
    B(HL, {"br": [1.6, 6.0, 0]}, look=EVE, text="근데, 누군지 봤어.",
      do=[fc("br", "fear"), pose("br", SCARED, 0, keep=True), look("br", 0, -8, 0.0)],
      shots=[solo(0, "br", 0.62, -4, 2, fov=54, amount=0.16)],
      sfx=[["fk_heart", 0.0, 0.45], ["fk_drone", 0.0, 0.4]]),
    # 24 보리: 말하면 안 돼. / 지금, 듣고 있어.
    B(HL, {"br": [1.6, 6.0, 0]}, look=REDL, text="말하면 안 돼.",
      do=[fc("br", "fear"), pose("br", HUSH, 0, keep=True)],
      shots=[solo(0, "br", 0.58, 0, 2, fov=54, amount=0.12)],
      sfx=[["fk_drone", 0.0, 0.45]]),
    B(HL, {"br": [0.5, 6.6, 0], "sb": [-0.5, 3.2, 0]}, look=REDL, text="지금, 듣고 있어.",
      do=[fc("br", "teary"), pose("br", HUSH, 0, keep=True), fc("sb", "neutral"), *still("sb")],
      props=[FULL(0.0, 4.6, 0.9, 5.6, 5.6)],
      shots=[vshot(0, size=0.62, el=2, fov=50)],
      sfx=[["fk_stinger", "w1", 0.5], ["fk_dread", 0.0, 0.4]]),
    # 25 의사: 난로를 끕시다. / 가짜는, 입김이 안 나올 겁니다.
    B(HL, {"dr": [0.0, 5.4, 0]}, look=EVE, text="난로를 끕시다.",
      do=[fc("dr", "determined"), pose("dr", TALKH, 0, keep=True)],
      shots=[solo(0, "dr", 0.50, 4, 0)],
      sfx=[["fk_stove", 0.0, 0.35]]),
    B(HL, {"dr": [1.8, 4.6, 16], "cp": [-2.2, 3.8, 344]}, look=DARKL, text="가짜는, 입김이 안 나올 겁니다.",
      do=[fc("dr", "determined"), fc("cp", "worried"), pose("dr", {"rarm.swing": 62, "rarm.raise": 14}, 0, keep=True), look("cp", -14, 0, "w1")],
      props=[br_at(1.8, 4.6, 4.2, once=True)],
      shots=[duo(0, ["dr", "cp"], 0.42, 0, 2)],
      sfx=[["fk_off", 0.0, 0.6], ["fk_breath", "w1", 0.4], ["fk_wind", 0.3, 0.4]]),
    # 26 한 명씩, 등불 앞에 섰다. / 검사는, 내가 맡았다.
    B(HL, dict(G7), look=DARKL, text="한 명씩, 등불 앞에 섰다.",
      do=[*fcs("worried", *SEVEN), *still(*SEVEN)],
      props=[FULL(0.0, 2.6, -1.8, 10.2, 9.0)],
      shots=[vshot(0, size=0.60, el=8, fov=54)],
      sfx=[["fk_wind", 0.0, 0.35]]),
    B(HL, {"sx": [0.0, 5.8, 0]}, look=DARKL, text="검사는, 내가 맡았다.",
      do=[fc("sx", "determined"), hold("sx", "fk_lantern", 0), pose("sx", LAMP, 0, keep=True)],
      shots=[solo(0, "sx", 0.61, -12, 0, amount=0.04)],
      sfx=[["fk_wind", 0.0, 0.3]]),
    # 27 대장님, 하얀 입김. / 의사 선생님도, 할머니도.
    B(HL, {"cp": [0.0, 5.2, 0]}, look=DARKL, text="대장님, 하얀 입김.",
      do=[fc("cp", "worried"), *still("cp")],
      props=[br_at(0.0, 5.2, 4.2, once=True)],
      shots=[solo(0, "cp", 0.58, 0, 0)],
      sfx=[["fk_breath", 0.05, 0.55], ["fk_count", "w1", 0.4]]),
    B(HL, {"dr": [0.0, 5.4, 0]}, look=DARKL, text="의사 선생님도,",
      do=[fc("dr", "worried"), *still("dr")],
      props=[br_at(0.0, 5.4, 4.2, once=True)],
      shots=[solo(0, "dr", 0.58, 0, 0)],
      sfx=[["fk_breath", 0.0, 0.55], ["fk_count", "w1", 0.4]]),
    B(HL, {"gr": [0.0, 5.4, 0]}, look=DARKL, text="할머니도.",
      do=[fc("gr", "worried"), *still("gr")],
      props=[br_at(0.0, 5.4, 4.2, once=True)],
      shots=[solo(0, "gr", 0.58, 0, 0)],
      sfx=[["fk_breath", 0.0, 0.55], ["fk_count", 0.2, 0.4]]),
    # 28 목수 아저씨도, / 우편배달부도, / 가수 언니도, 진짜.
    B(HL, {"cj": [0.0, 5.3, 0]}, look=DARKL, text="목수 아저씨도,",
      do=[fc("cj", "worried"), *still("cj")],
      props=[br_at(0.0, 5.3, 4.2, once=True)],
      shots=[solo(0, "cj", 0.58, 0, 0)],
      sfx=[["fk_breath", 0.0, 0.55], ["fk_count", "w1", 0.4]]),
    B(HL, {"pm": [0.0, 5.3, 0]}, look=DARKL, text="우편배달부도,",
      do=[fc("pm", "worried"), *still("pm")],
      props=[br_at(0.0, 5.3, 4.2, once=True)],
      shots=[solo(0, "pm", 0.58, 0, 0)],
      sfx=[["fk_breath", 0.0, 0.55], ["fk_count", 0.2, 0.4]]),
    B(HL, {"sg": [0.0, 5.3, 0]}, look=DARKL, text="가수 언니도, 진짜.",
      do=[fc("sg", "worried"), *still("sg")],
      props=[br_at(0.0, 5.3, 4.2, once=True)],
      shots=[solo(0, "sg", 0.58, 0, 0)],
      sfx=[["fk_breath", 0.0, 0.55], ["fk_count", "w1", 0.4]]),
    # 29 남은 건, 보리. / 나는, 떨리는 손으로, 등불을 들었다.
    B(HL, {"br": [1.6, 6.0, 0]}, look=DARKL, text="남은 건, 보리.",
      do=[fc("br", "neutral"), *still("br")],
      shots=[solo(0, "br", 0.52, 0, 2, fov=54, amount=0.14)],
      sfx=[["fk_low", "w1", 0.45]]),
    B(HL, {"sx": [0.0, 5.8, 0]}, look=DARKL, text="나는, 떨리는 손으로, 등불을 들었다.",
      do=[fc("sx", "fear"), hold("sx", "fk_lantern", 0), pose("sx", LAMP, 0, keep=True), *wob("sx", LAMP, {**LAMP, "rarm.swing": 84, "rarm.raise": 4}, 0.0, 14, 0.18)],
      shots=[solo(0, "sx", 0.66, 4, 0, amount=0.12)],
      sfx=[["fk_wind", 0.0, 0.3]]),
    # 30 하아. 하얀 입김이, 났다.
    B(HL, {"br": [1.6, 6.0, 0]}, look=DARKL,
      do=[fc("br", "awe"), fc("br", "worried", "w1"), *still("br")],
      props=[br_at(1.6, 6.0, 2.9, once=True)],
      shots=[solo(0, "br", 0.60, 0, 2, fov=54, amount=0.08)],
      sfx=[["fk_breath", 0.0, 0.65], ["fk_glint", "w3", 0.35]]),
    # 31 일곱 명 모두, 진짜였다.
    B(HL, dict(G7), look=DARKL,
      do=[*fcs("smile", *SEVEN), *still(*SEVEN)],
      props=[br_at(0.0, 5.0, 2.9, name="b0"), br_at(2.1, 3.0, 4.2, name="b1"), br_at(-2.1, 3.0, 4.2, name="b2", side=-1), FULL(0.0, 2.6, -1.8, 10.2, 9.0)],
      shots=[vshot(0, size=0.60, el=8, fov=54)],
      sfx=[["fk_breath", 0.0, 0.4], ["fk_warm", 0.0, 0.35]]),
    # 32 새봄: 다행이다. 가짜는, 없었어!
    B(HL, {"sx": [0.0, 5.8, 0]}, look=DARKL,
      do=[fc("sx", "tearsmile"), fc("sx", "smile", "w1"), hold("sx", "fk_lantern", 0), pose("sx", LAMP, 0, keep=True)],
      shots=[solo(0, "sx", 0.66, -4, 0)],
      sfx=[["fk_warm", 0.0, 0.4]]),
    # 33 보리: 누나. / 누나는, 안 했잖아.
    B(HL, {"br": [1.6, 6.0, 0]}, look=DARKL, text="누나.",
      do=[fc("br", "neutral"), *still("br")],
      shots=[solo(0, "br", 0.50, 0, 2, fov=54, amount=0.1)],
      sfx=[["fk_wind", 0.0, 0.3]]),
    B(HL, {"br": [1.6, 6.0, 0]}, look=DARKL, text="누나는, 안 했잖아.",
      do=[fc("br", "neutral"), *still("br"), *ramp("br", STILL, {**STILL, "rarm.swing": 84, "rarm.raise": -4}, "w0", 0.0)],
      shots=[solo(0, "br", 0.56, 0, 2, fov=52, amount=0.16)],
      sfx=[["fk_dread", 0.0, 0.6]]),
    # 34 일곱 명이, 동시에, 나를 봤다.
    B(HL, dict(G7), look=DARKL,
      do=[*fcs("neutral", *SEVEN), *still(*SEVEN), *[look(w, 40 if G7[w][0] < 0 else -40, 0, 0.0) for w in SEVEN], *[look(w, 0, 0, "w1") for w in SEVEN]],
      props=[FULL(0.0, 2.8, -1.4, 10.8, 8.0)],
      shots=[vshot(0, size=0.5, el=3, fov=52)],
      sfx=[["fk_turn", "w1", 0.65], ["fk_stinger", "w2", 0.5]]),
    # 35 나는 웃으면서, / 숨을, 내쉬었다.
    B(HL, {"sx": [0.0, 5.8, 0]}, look=DARKL,
      do=[fc("sx", "smile"), hold("sx", "fk_lantern", 0), pose("sx", LAMP, 0, keep=True)],
      shots=[solo(0, "sx", 0.61, -12, 0, amount=0.04)],
      sfx=[["fk_heart", 0.0, 0.5]]),
    # 36 새봄: 하아.
    B(HL, {"sx": [0.0, 6.0, 0]}, look=DARKL, mute=True,
      do=[fc("sx", "awe"), hold("sx", "fk_lantern", 0), pose("sx", LAMP, 0, keep=True)],
      shots=[solo(0, "sx", 0.86, 0, 1, amount=0.05)],
      sfx=[["fk_exhale", 0.0, 0.7]]),
    # 37 아무것도, 안 나왔다.
    B(HL, {"sx": [0.0, 6.0, 0]}, look=DARKL,
      do=[fc("sx", "neutral"), fc("sx", "shock", "w1"), hold("sx", "fk_lantern", 0), pose("sx", LAMP, 0, keep=True)],
      shots=[solo(0, "sx", 0.94, 0, 1, amount=0.08)],
      sfx=[["fk_heart", "w1", 0.6], ["fk_dread", "w1", 0.5]]),
    # 38 그러고 보니 나는, / 배고픈 적이, 한 번도 없었다.
    B(HL, {"sx": [0.0, 5.8, 0]}, look=REDL,
      do=[fc("sx", "fear"), pose("sx", HANDS_LOOK, 0, keep=True)],
      shots=[solo(0, "sx", 0.80, 6, 0, amount=0.12)],
      sfx=[["fk_musicbox", 0.0, 0.4], ["fk_drone", 0.0, 0.4]]),
    # 39 매일 남던 통조림은, / 내 것이었다.
    B(HL, {}, look=REDL, text="매일 남던 통조림은,",
      props=[P("fk_left1", 0.0, 5.0, 0.0, name="sf"), mk("cv", 0.0, 5.0, 0.0, 4.9, 6.4)],
      shots=[vshot(0, size=0.56, el=3)],
      sfx=[["fk_canrow", 0.0, 0.5]]),
    B(HL, {"sx": [0.0, 5.8, 0]}, look=REDL, text="내 것이었다.",
      do=[fc("sx", "teary"), hold("sx", "fk_can", 0), pose("sx", CANH, 0, keep=True), look("sx", 14, 12, 0.0)],
      shots=[solo(0, "sx", 0.60, -4, 0)],
      sfx=[["fk_truth", 0.0, 0.5]]),
    # 40 내려다보니, / 나는, 맨발이었다.
    B(HL, {"sx": [0.0, 5.8, 0]}, look=REDL, text="내려다보니,",
      do=[fc("sx", "fear"), look("sx", 0, 18, "w0"), pose("sx", STILL, 0, keep=True)],
      shots=[solo(0, "sx", 0.80, 0, 2)],
      sfx=[["fk_heart", 0.0, 0.45]]),
    B(HL, {"sx": [0.0, 5.2, 0]}, look=REDL, text="나는, 맨발이었다.",
      do=[pose("sx", STILL, 0, keep=True), fc("sx", "fear")],
      props=[P("fk_fstep_on", 0.0, 12.6, 0.0, name="fs"), FEET()],
      shots=[vshot(0, size=0.50, el=16, fov=50)],
      sfx=[["fk_wetstep", 0.1, 0.5], ["fk_stinger", "w1", 0.55]]),
    # 41 그때, 무전기가, 다시 켜졌다.
    B(HL, {}, look=REDL,
      props=[P("fk_radio_off", 0.0, 5.0, 0.0, name="r0", hide="w2"), P("fk_radio_on", 0.0, 5.0, 0.0, name="r1", show="w2"), mk("cv", 0.0, 5.0, -0.8, 6.2, 6.4)],
      shots=[vshot(0, size=0.56, el=3)],
      sfx=[["fk_radio_click", "w2", 0.65], ["fk_static", "w2+0.3", 0.4]]),
    # 42 (무전기) 다시 알립니다. / 가짜는, 자기가 가짜인 걸, 모릅니다.
    B(HL, dict(G7), look=REDL, text="다시 알립니다.",
      do=[*fcs("fear", *SEVEN), *still(*SEVEN)],
      props=[FULL(0.0, 2.8, -1.4, 9.0, 8.0)],
      shots=[vshot(0, size=0.60, el=5, fov=52)],
      sfx=[["fk_static", 0.0, 0.35]]),
    B(HL, {"sx": [0.0, 5.8, 0]}, look=REDL, text="가짜는, 자기가 가짜인 걸, 모릅니다.",
      do=[fc("sx", "shock"), fc("sx", "teary", "w3"), pose("sx", STILL, 0, keep=True)],
      shots=[solo(0, "sx", 0.64, 0, 0, amount=0.2)],
      sfx=[["fk_static", 0.0, 0.25], ["fk_dread", 0.0, 0.5]]),
    # 43 (진짜 새봄) 보리야! 누나야. / 나, 구조대랑 있어!
    B(HL, {"br": [1.6, 6.0, 0]}, look=REDL, text="보리야. 누나야.",
      do=[fc("br", "shock"), fc("br", "teary", "w1"), pose("br", PRAY, 0, keep=True)],
      shots=[solo(0, "br", 0.58, 4, 2, fov=54)],
      sfx=[["fk_static", 0.0, 0.25]]),
    B(HL, {}, look=REDL, text="나, 구조대랑 있어.",
      props=[P("fk_radio_on", 0.0, 5.0, 0.0, name="r1"), mk("cv", 0.0, 5.0, -0.6, 5.6, 5.8)],
      shots=[vshot(0, size=0.60, el=2)],
      sfx=[["fk_static", 0.0, 0.3]]),
    # 44 내 목소리였다.
    B(HL, {"sx": [0.0, 6.0, 0]}, look=REDL,
      do=[fc("sx", "shock"), pose("sx", STILL, 0, keep=True)],
      shots=[solo(0, "sx", 0.84, 0, 1, amount=0.14)],
      sfx=[["fk_stinger", 0.0, 0.5], ["fk_heart", 0.2, 0.5]]),
    # 45 (진짜 새봄) 그런데, 거기 있는 나는, / 누구야?
    B(HL, {"br": [2.2, 5.6, 0], "cp": [3.7, 2.4, 16], "dr": [2.4, 1.8, 12], "gr": [0.2, 0.0, 0], "sx": [-2.6, 3.4, 350]}, look=REDL,
      do=[*fcs("fear", "br", "cp", "dr", "gr"), fc("sx", "cry"), *still("br", "cp", "dr", "gr", "sx"), *[look(w, 28, 0, 0.0) for w in ("br", "cp", "dr", "gr")], look("sx", 0, 14, 0.0)],
      props=[FULL(0.7, 3.6, -1.4, 12.0, 7.6)],
      shots=[vshot(0, size=0.62, el=4, fov=52)],
      sfx=[["fk_static", 0.0, 0.3], ["fk_dread", 0.2, 0.55]]),
    # 46 등불이 꺼졌다. / 나는, 눈보라 속으로, 걸어 나갔다.
    B(HL, {"sx": [0.0, 5.8, 0]}, look=REDL, text="등불이 꺼졌다.",
      do=[fc("sx", "calm_sad"), hold("sx", "fk_lantern", 0, until="w1", arm="down"), hold("sx", "fk_lantern_x", "w1", arm="down"), pose("sx", LAMP, 0, keep=True)],
      shots=[solo(0, "sx", 0.56, 0, 0, amount=0.05)],
      sfx=[["fk_off", "w1", 0.7]]),
    B(OU, {"sx": [0.0, 0.4, 0]}, look=STORM, text="나는, 눈보라 속으로, 걸어 나갔다.",
      do=[stroll("sx", 0.0, 5.2, pace=0.17, stride=0.8, at=-0.3), fc("sx", "neutral")],
      props=[FULL(0.0, 1.0, -2.0, 9.0, 9.0)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["fk_storm", 0.0, 0.6]]),
    # 47 하나도, 춥지 않았다.
    B(OU, {"sx": [0.0, 5.8, 0]}, look=STORM,
      do=[fc("sx", "calm_sad"), pose("sx", STILL, 0, keep=True)],
      shots=[solo(0, "sx", 0.56, 4, 0, amount=0.12)],
      sfx=[["fk_storm", 0.0, 0.4], ["fk_musicbox", "w1", 0.4]]),
    # 48 다음 날, 구조대가 왔다. / 일곱 명은, 모두 무사했다.
    B(OU, {"s2": [1.6, 5.0, 24], "br": [-1.4, 5.4, 334]}, look=DAWNL, text="다음 날, 구조대가 왔다.",
      do=[fc("s2", "tearsmile"), fc("br", "cry"), look("s2", 0, 12, 0.0), look("br", 0, -12, 0.0), pose("s2", {"arms.swing": (64, 64), "arms.raise": (4, 4)}, 0, keep=True), pose("br", {"arms.swing": (92, 92), "arms.raise": (6, 6)}, 0, keep=True)],
      props=[br_at(1.6, 5.0, 4.2, once=True)],
      shots=[duo(0, ["s2", "br"], 0.42, 0, 4)],
      sfx=[["fk_warm", 0.0, 0.45], ["fk_breath", 0.1, 0.35]]),
    B(OU, dict(G7), look=DAWNL, text="일곱 명은, 모두 무사했다.",
      do=[*fcs("smile", *SEVEN)],
      props=[br_at(0.0, 5.0, 2.9, name="b0"), br_at(2.1, 3.0, 4.2, name="b1"), br_at(-2.1, 3.0, 4.2, name="b2", side=-1), FULL(0.0, 2.6, -1.8, 10.2, 9.0)],
      shots=[vshot(0, size=0.60, el=8, fov=54)],
      sfx=[["fk_wind", 0.0, 0.25], ["fk_warm", 0.3, 0.4]]),
    # 49 나는 걷고, 또 걸었다. / 그리고, 잊어버렸다. / 내가, 가짜라는 걸.
    B(OU, {"sx": [0.0, -1.4, 0]}, look=FARL, text="나는 걷고, 또 걸었다.",
      do=[stroll("sx", 0.0, 5.2, pace=0.36, stride=0.8, at=-0.3), fc("sx", "neutral")],
      props=[FULL(0.0, 3.0, 0.0, 7.0, 7.4)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["fk_storm", 0.0, 0.5]]),
    B(OU, {"sx": [0.0, 5.8, 0]}, look=FARL, text="그리고, 잊어버렸다.",
      do=[fc("sx", "sleep"), pose("sx", STILL, 0, keep=True)],
      shots=[solo(0, "sx", 0.62, 0, 0, amount=0.1)],
      sfx=[["fk_storm", 0.0, 0.35], ["fk_musicbox", 0.0, 0.4]]),
    B(OU, {"sx": [0.0, 5.8, 0]}, look=FARL, text="내가, 가짜라는 걸.",
      do=[fc("sx", "sleep"), fc("sx", "smile", "w1"), pose("sx", STILL, 0, keep=True)],
      shots=[solo(0, "sx", 0.76, 0, 0, amount=0.14)],
      sfx=[["fk_storm", 0.0, 0.3], ["fk_stinger", "w1", 0.4]]),
    # 50 멀리, 불빛이 보였다. / 다른, 대피소였다.
    B(OU, {"sx": [2.2, 6.0, 176]}, look=FARL, text="멀리, 불빛이 보였다.",
      do=[pose("sx", STILL, 0, keep=True), fc("sx", "neutral")],
      props=[FULL(0.4, 4.0, 0.0, 7.4, 7.6)],
      shots=[vshot(0, size=0.62, el=4, fov=56)],
      sfx=[["fk_wind", 0.0, 0.45]]),
    B(OU, {}, look="fk_out_night", text="다른, 대피소였다.",
      props=[FULL(0.0, 0.5, 0.0, 8.4, 8.4)],
      shots=[vshot(0, size=0.62, el=2, fov=54)],
      sfx=[["fk_wind", 0.0, 0.4], ["fk_low", "w1", 0.45]]),
    # 51 아이: 언니! 왜 이제 와!
    B(DP, {"nk": [0.0, 6.0, 0]}, look=WARM,
      do=[fc("nk", "cheer"), pose("nk", OPENW, 0, keep=True)],
      shots=[solo(0, "nk", 0.52, -4, 3, fov=54)],
      sfx=[["fk_warm", 0.0, 0.45]]),
    # 52 나는 여기서, 식량 당번이 됐다. / 우리 대피소엔, 여덟 명이 산다.
    B(DP, {"sx": [-1.9, 4.6, 336], "nk": [1.8, 5.0, 26]}, look=WARM, text="나는 여기서, 식량 당번이 됐다.",
      do=[hold("sx", "fk_can", 0), pose("sx", {**OFFER, "rarm.swing": 56}, 0, keep=True), *fcs("smile", "sx", "nk"), look("sx", 0, 12, 0.0), pose("nk", {"arms.swing": (62, 62), "arms.raise": (-10, -10)}, 0, keep=True)],
      shots=[duo(0, ["sx", "nk"], 0.40, 0, 4)],
      sfx=[["fk_can", "w2", 0.5]]),
    B(DP, {"sx": [-2.1, 4.6, 0], "nk": [1.5, 5.0, 0], "n1": [0.0, 2.5, 0], "n2": [4.2, 2.5, 0], "n3": [-4.2, 2.5, 0], "n4": [2.2, 0.4, 0], "n5": [-2.2, 0.4, 0], "n6": [4.4, -1.6, 0]}, look=WARM, text="우리 대피소엔, 여덟 명이 산다.",
      do=[*fcs("smile", "sx", "nk", "n1", "n2", "n3", "n4", "n5", "n6"), *still("n1", "n2", "n3", "n4", "n5", "n6")],
      props=[FULL(0.0, 2.4, -1.8, 10.4, 9.4)],
      shots=[vshot(0, size=0.60, el=9, fov=54)],
      sfx=[["fk_warm", 0.0, 0.4], ["fk_musicbox", "w2", 0.35]]),
    # 53 그런데 이상하다. / 오늘도 통조림이, / 하나 남았다.
    B(DP, {"sx": [0.0, 5.8, 0]}, look=WARM, text="그런데 이상하다.",
      do=[fc("sx", "suspicious"), pose("sx", THINK, 0, keep=True)],
      shots=[solo(0, "sx", 0.52, 4, 0)],
      sfx=[["fk_low", 0.0, 0.45]]),
    B(DP, {}, look=WARM, text="오늘도 통조림이,",
      props=[P("fk_left1e", 0.0, 5.0, 0.0, name="sf"), mk("cv", 0.0, 5.0, 0.0, 4.9, 6.4)],
      shots=[vshot(0, size=0.56, el=3)],
      sfx=[["fk_canrow", 0.0, 0.5]]),
    B(DP, {"sx": [0.0, 5.8, 0]}, look=WARM, text="하나 남았다.",
      do=[fc("sx", "neutral"), fc("sx", "smile", "w1+0.7"), hold("sx", "fk_can", 0), pose("sx", CANH, 0, keep=True), *ramp("sx", CANH, {**CANH, "head.tilt": 12}, "w1", 0.7)],
      shots=[solo(0, "sx", 0.54, 0, 0, amount=0.14)],
      sfx=[["fk_musicbox", "w1", 0.5], ["fk_dread", "w1", 0.45]]),
]

# 소리의 세기 봉우리가 늦게 오는 효과음은 그만큼 먼저 틀어 화면 동작과 맞춤 (README 의 충격 시점)
SFX_LEAD = {"fk_breath": 0.2, "fk_rope": 0.2, "fk_bow": 0.14, "fk_turn": 0.3, "fk_lock": 0.24, "fk_truth": 0.45, "fk_rumble": 0.55, "fk_page": 0.42, "fk_tear": 0.3, "fk_blow": 0.25, "fk_whoosh": 0.22}
for _b in BEATS:
    for _s in _b["sfx"]:
        _d = SFX_LEAD.get(_s[0])
        if _d and isinstance(_s[1], str):
            _m = re.match(r"(w\d+)([+-][\d.]+)?$", _s[1])
            _s[1] = "%s%+.2f" % (_m.group(1), float(_m.group(2) or 0) - _d)
