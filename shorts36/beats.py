# -*- coding: utf-8 -*-
# 36편 장면 연출 (build_clip.py 가 exec 로 읽음). 큰방 fk_hall, 창고 fk_store(글씨벽 y -6, 승강기 문 x -4.2), 받치는 판 z 5.9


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
    return P("fk_breath" + ("1" if once else "") + ("" if side > 0 else "_r"), x + 0.5 * s * side, y + 0.62 * s, z - 0.2 * s, name=name, **kw)


T8 = {"cp": [0.0, -0.8, 0], "dr": [3.2, -0.8, 0], "gr": [1.6, -0.8, 0], "cj": [-1.6, -0.8, 0], "pm": [-3.2, -0.8, 0]}


TT = {"cp": 0.82, "dr": 0.82, "pm": 0.82}
TH = {k: 1.08 for k in ("dc", "dj", "dp", "ds", "dd", "dg", "df")}      # 천장을 받칠 때 손이 닿게


def table(*who, **extra):
    """식탁 뒤쪽 자리에 앉은 사람들."""
    seats = dict(dr="t0", gr="t1", cp="t2", cj="t3", pm="t4", sg="e1", br="e0", dg="t1", dc="t2", dd="t0", dj="t3", dp="t4", ds="e1", db="e0")
    sit = [w for w in who if w in ("cp", "dr", "pm")]
    return [seat(w, seats[w]) for w in sit] + [pose(w, {"arms.swing": (62, 62), "arms.raise": (-6, -6)}, 0, keep=True) for w in sit]


BEATS = [
    # 1 우리 대피소에선, 밤마다 한 명이, 가짜로 바뀐다.
    B(HL, {"cp": [2.0, 3.8, 0], "gr": [4.2, 1.8, 0], "pm": [-0.2, 1.8, 0], "dr": [6.3, -0.2, 0], "sg": [-2.3, -0.2, 0]}, look=EVE, text="우리 대피소에선, 밤마다 한 명이,",
      do=[*[pose(w, STIFF, 0, keep=True) for w in ("cp", "dr", "sg", "gr", "pm")], *fcs("neutral", "cp", "dr", "sg", "gr", "pm")],
      props=[FULL(2.0, 2.0, 0.0, 10.0, 9.0)],
      shots=[vshot(0, size=0.60, el=6, fov=54)],
      sfx=[["fk_drone", 0.0, 0.5], ["fk_wind", 0.0, 0.3]]),
    B(HL, {"dc": [0.0, 5.4, 0]}, look=EVE, text="가짜로 바뀐다.",
      do=[fc("dc", "neutral"), pose("dc", STIFF, 0, keep=True), *ramp("dc", STIFF, {**STIFF, "head.tilt": 14}, "w0", 0.1)],
      shots=[solo(0, "dc", 0.46, 0, 0, amount=0.14)],
      sfx=[["fk_sting", "w0", 0.5]]),
    # 2 그런데 아침마다, 사람 수는, 그대로 여덟 명.
    B(HL, {"sb": [-2.1, 4.6, 0], "br": [1.5, 5.0, 0], "cp": [0.0, 2.5, 0], "gr": [4.2, 2.5, 0], "sg": [-4.2, 2.5, 0], "dr": [2.2, 0.4, 0], "cj": [-2.2, 0.4, 0], "pm": [4.4, -1.6, 0]}, look=DAY,
      do=[*fcs("neutral", "cp", "cj", "pm", "gr"), *fcs("smile", "dr", "sg", "br"), fc("sb", "suspicious"), look("sb", 26, 0, "w3")],
      props=[FULL(0.0, 2.4, 0.0, 10.4, 9.4)],
      shots=[vshot(0, size=0.60, el=11, fov=54)],
      sfx=[["fk_wind", 0.0, 0.35], ["fk_chime", "w4", 0.4]]),
    # 3 줄어드는 건, 식량뿐이다.
    B(HL, {}, look=DAY,
      props=[P("fk_shelf_go", 0.0, 5.0, 0.0, name="sf"), mk("cv", 0.0, 5.0, 0.0, 4.9, 6.4)],
      shots=[vshot(0, size=0.56, el=3)],
      sfx=[["fk_canrow", 0.0, 0.6], ["fk_low", "w2", 0.4]]),
    # 4 밖은, 백 일째 눈보라. / 나가면, 십 분도 못 버틴다.
    B(OU, {}, look=STORM, text="밖은, 백 일째 눈보라.",
      props=[FULL(0.0, -7.0, 0.0, 17.0, 15.0)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["fk_storm", 0.0, 0.55]]),
    B(HL, {"sb": [0.0, 5.8, 0]}, look=DAY, text="나가면, 십 분도 못 버틴다.",
      do=[fc("sb", "worried"), *wob("sb", {"arms.swing": (56, 56), "arms.raise": (-34, -34), "torso.pitch": 5}, {"arms.swing": (62, 62), "arms.raise": (-36, -36), "torso.pitch": 7}, 0.0, 8, 0.24)],
      props=[br_at(0.0, 5.8, 4.2, once=True)],
      shots=[solo(0, "sb", 0.48, 4, 0)],
      sfx=[["fk_wind", 0.0, 0.4], ["fk_breath", "w1", 0.4]]),
    # 5 나는 새봄. / 매일 통조림을 세는, 식량 당번이다.
    B(HL, {"sb": [0.0, 5.8, 0]}, look=DAY, text="나는 새봄.",
      do=[fc("sb", "smile"), pose("sb", TALKH, 0, keep=True)],
      shots=[solo(0, "sb", 0.52, -4, 0, amount=0.12)],
      sfx=[["fk_pop", 0.0, 0.4]]),
    B(HL, {"sb": [0.0, 5.6, 0]}, look=DAY, text="매일 통조림을 세는, 식량 당번이다.",
      do=[hold("sb", "fk_can", 0), pose("sb", CANH, 0, keep=True), fc("sb", "proud")],
      shots=[solo(0, "sb", 0.45, 4, 0, fov=54)],
      sfx=[["fk_can", "w1", 0.5], ["fk_glint", "w4", 0.35]]),
    # 6 일주일 전, 창고 벽에서, 이상한 글씨를 봤다.
    B(ST, {"sb": [1.5, 2.6, 188]}, look=FULLS,
      do=[look("sb", 0, -14, 0.0), pose("sb", {"arms.swing": (12, 12), "arms.raise": (8, 8)}, 0, keep=True)],
      props=[FULL(0.0, -3.4, 0.4, 8.4, 9.0)],
      shots=[vshot(0, size=0.62, el=2, fov=54)],
      sfx=[["fk_page", 0.0, 0.4], ["fk_low", "w3", 0.45]]),
    # 7 (벽) 밤마다 한 명이, 가짜로 바뀐다.
    B(ST, {}, look=FULLS,
      props=[mk("cv", 0.0, -6.0, 4.4, 6.8, 5.0)],
      shots=[vshot(0, size=0.37, el=0)],
      sfx=[["fk_chalk", 0.0, 0.45], ["fk_drone", 0.0, 0.4]]),
    # 8 대장: 하하! 누가 장난친 거야. 걱정 마!
    B(ST, {"cp": [0.0, 5.2, 0]}, look=FULLS,
      do=[fc("cp", "laugh"), fc("cp", "wink", "w4"), pose("cp", ARMS_X, 0, keep=True)],
      props=[br_at(0.0, 5.2, 4.25)],
      shots=[solo(0, "cp", 0.43, 4, 0, fov=54)],
      sfx=[["fk_comic", 0.0, 0.4], ["fk_breath", 0.2, 0.3]]),
    # 9 그런데 다음 날. / 여덟 명이 먹었는데, 아홉 개가 사라졌다.
    B(HL, {"cp": [0, 0, 0], "dr": [0, 0, 0], "pm": [0, 0, 0], "gr": [4.2, -3.2, 0], "cj": [0.0, -3.2, 0], "sg": [-4.2, -3.2, 0], "br": [3.1, 3.7, 16], "sb": [-4.3, 3.2, 338]}, talls=TT, look=DAY + "+table", text="그런데 다음 날. 여덟 명이 먹었는데,",
      do=[*table("dr", "gr", "cp", "cj", "pm", "br"), *fcs("smile", "dr", "gr", "cp", "cj", "pm", "sg", "br", "sb")],
      props=[P("fk_pots", 0.0, 1.0, 2.2, name="pt"), FULL(0.0, 0.4, 0.4, 11.8, 7.6)],
      shots=[vshot(0, size=0.50, el=9, fov=56)],
      sfx=[["fk_page", 0.0, 0.4], ["fk_feast", "w3", 0.4]]),
    B(ST, {"sb": [0.0, 5.8, 0]}, look=FULLS, text="아홉 개가 사라졌다.",
      do=[fc("sb", "suspicious"), fc("sb", "shock", "w1"), hold("sb", "fk_note", 0), pose("sb", NOTE, 0, keep=True)],
      shots=[solo(0, "sb", 0.48, -4, 0, amount=0.12)],
      sfx=[["fk_low", "w1", 0.5]]),
    # 10 그다음 날은, 열 개. 또 그다음 날은, 열한 개.
    B(ST, {}, look=FULLS,
      props=[P("fk_paper", 0.0, 5.0, 0.0, name="pp"), mk("cv", 0.0, 5.0, -0.8, 5.8, 7.5)],
      shots=[vshot(0, size=0.62, el=2)],
      sfx=[["fk_chalk", "w2", 0.45], ["fk_chalk", "w6", 0.45], ["fk_low", "w6", 0.4]]),
    # 12 그날 아침, 나는, 더 무서운 걸 봤다.
    B(HL, {"sb": [0.0, 5.8, 0]}, look=DAY,
      do=[fc("sb", "worried"), fc("sb", "shock", "w4")],
      shots=[solo(0, "sb", 0.54, -4, 0, amount=0.14)],
      sfx=[["fk_heart", 0.0, 0.5], ["fk_drone", 0.0, 0.35]]),
    # 13 여기는 너무 추워서, / 말할 때마다, 하얀 입김이 난다.
    B(HL, {"sb": [1.7, 4.6, 12], "br": [-1.6, 5.4, 348]}, look=DAY, text="여기는 추워서,",
      do=[*wob("sb", HUG, {**HUG, "torso.pitch": 4}, 0.0, 6, 0.24), *wob("br", HUG, {**HUG, "torso.pitch": 4}, 0.1, 6, 0.24), fc("sb", "worried"), fc("br", "worried")],
      props=[br_at(1.7, 4.6, 4.2), br_at(-1.6, 5.4, 2.9, name="b2", scale=0.8)],
      shots=[duo(0, ["sb", "br"], 0.37, 0, 4)],
      sfx=[["fk_wind", 0.0, 0.45]]),
    B(HL, {"br": [1.7, 6.0, 0]}, look=DAY, text="말할 때마다, 하얀 입김이 난다.",
      do=[fc("br", "awe"), fc("br", "smile", "w2")],
      props=[br_at(1.7, 6.0, 2.9, scale=1.1, once=True)],
      shots=[solo(0, "br", 0.50, 5, 2, fov=54)],
      sfx=[["fk_breath", 0.1, 0.55], ["fk_breath", "w2", 0.45]]),
    # 14 대장 인형: 다들, 잘 잤나?
    B(HL, {"cp": [0.0, 5.2, 0]}, look=DAY,
      do=[fc("cp", "smile"), pose("cp", STIFF, 0, keep=True)],
      shots=[solo(0, "cp", 0.46, 0, 0, amount=0.1)],
      sfx=[["fk_drone", 0.0, 0.4]]),
    # 15 대장님 입에서는, 입김이, 안 나왔다.
    B(HL, {"cp": [0.0, 5.4, 0]}, look=DAY, text="대장님 입에서는, 입김이,",
      do=[fc("cp", "smile"), pose("cp", STIFF, 0, keep=True)],
      shots=[solo(0, "cp", 0.58, 0, 0, amount=0.16)],
      sfx=[["fk_heart", 0.0, 0.45]]),
    B(HL, {"sb": [0.0, 5.8, 0]}, look=DAY, text="안 나왔다.",
      do=[fc("sb", "fear"), pose("sb", SCARED, 0, keep=True)],
      props=[br_at(0.0, 5.8, 4.2)],
      shots=[solo(0, "sb", 0.52, 4, 0, amount=0.14)],
      sfx=[["fk_sting", 0.0, 0.5]]),
    # 16 둘러보니, 입김 없는 사람이, 벌써, 세 명.
    B(HL, {"cp": [0.0, 4.4, 0], "pm": [3.0, 2.4, 0], "sg": [-3.0, 2.4, 0]}, look=DAY,
      do=[*fcs("smile", "cp", "pm", "sg"), *[pose(w, STIFF, 0, keep=True) for w in ("cp", "pm", "sg")], look("pm", 0, 0, 0.0)],
      shots=[duo(0, ["cp", "pm", "sg"], 0.34, 0, 2, fov=54, amount=0.1)],
      sfx=[["fk_count", "w1", 0.5], ["fk_count", "w3", 0.5], ["fk_sting", "w4", 0.45]]),
    # 17 그리고 하룻밤에 한 명씩, 더 늘어났다.
    B(HL, {"cp": [0.0, 4.6, 0], "pm": [2.2, 2.6, 0], "sg": [-2.2, 2.6, 0], "dr": [4.3, 0.6, 0], "cj": [0.0, 0.4, 0], "gr": [-4.3, 0.6, 0]}, look=EVE,
      do=[*fcs("smile", "cp", "pm", "sg", "dr", "cj", "gr"), *[pose(w, STIFF, 0, keep=True) for w in ("cp", "pm", "sg", "dr", "cj", "gr")],
          dict(who="dr", do="hide", at=-1.0), dict(who="cj", do="hide", at=-1.0), dict(who="gr", do="hide", at=-1.0),
          dict(who="dr", do="show", at="w2"), dict(who="cj", do="show", at="w3"), dict(who="gr", do="show", at="w4")],
      props=[FULL(0.0, 2.6, 0.0, 10.0, 9.0)],
      shots=[vshot(0, size=0.60, el=12, fov=54)],
      sfx=[["fk_drone", 0.0, 0.5], ["fk_low", "w2", 0.4], ["fk_low", "w3", 0.4], ["fk_low", "w4", 0.45]]),
    # 18 새봄: 보리야. 누나 손, 절대 놓지 마.
    B(HL, {"sb": [1.5, 4.6, 16], "br": [-2.0, 5.2, 344]}, look=NIGHTL,
      do=[fc("sb", "worried"), look("sb", 16, 12, 0.0), fc("br", "calm_sad"), look("br", -14, -14, 0.0), pose("sb", {"larm.swing": 12, "rarm.swing": 34, "rarm.raise": 22, "head.nod": 8}, 0, keep=True), pose("br", {"larm.swing": 40, "larm.raise": 30}, 0, keep=True)],
      props=[br_at(1.5, 4.6, 4.2, side=-1, once=True)],
      shots=[duo(0, ["sb", "br"], 0.36, 0, 4)],
      sfx=[["fk_stove", 0.0, 0.35], ["fk_heart", 0.0, 0.3]]),
    # 19 나는 동생 보리와, 손목을 끈으로 묶고, 잠들었다.
    B(HL, {}, look=NIGHTL, text="나는 동생 보리와, 손목을 끈으로 묶고,",
      props=[P("fk_wrist", 0.0, 5.0, 0.0, name="wr"), mk("cv", 0.0, 5.0, 1.7, 5.0, 5.4)],
      shots=[vshot(0, size=0.50, el=3)],
      sfx=[["fk_rope", "w3", 0.55], ["fk_stove", 0.0, 0.3]]),
    B(HL, {"sb": [1.4, 5.2, 0], "br": [-2.0, 5.8, 0]}, look=NIGHTL, text="잠들었다.",
      do=[fc("sb", "sleep"), fc("br", "sleep"), pose("sb", {"head.tilt": -12, "head.nod": 12}, 0, keep=True), pose("br", {"head.tilt": 12, "head.nod": 10}, 0, keep=True)],
      shots=[duo(0, ["sb", "br"], 0.42, 0, 4)],
      sfx=[["fk_stove", 0.0, 0.35]]),
    # 20 아침에 보니, 끈은, / 더 예쁘게 묶여 있었다.
    B(HL, {"sb": [0.0, 5.8, 0]}, look=DAY, text="아침에 보니, 끈은,",
      do=[fc("sb", "awe"), look("sb", 0, 16, 0.0), pose("sb", {"larm.swing": 74, "larm.raise": -10}, 0, keep=True)],
      shots=[solo(0, "sb", 0.48, 4, 1)],
      sfx=[["fk_page", 0.0, 0.4], ["fk_wind", 0.0, 0.3]]),
    B(HL, {}, look=DAY, text="더 예쁘게 묶여 있었다.",
      props=[P("fk_wrist_bow", 0.0, 5.0, 0.0, name="wr"), mk("cv", 0.0, 5.0, 1.7, 5.0, 5.4)],
      shots=[vshot(0, size=0.52, el=3)],
      sfx=[["fk_bow", 0.0, 0.5], ["fk_drone", "w1", 0.45]]),
    # 21 보리 인형: 누나, 잘 잤어?
    B(HL, {"br": [1.7, 6.0, 0]}, look=DAY,
      do=[fc("br", "smile"), pose("br", {**STIFF, "head.tilt": 10}, 0, keep=True)],
      shots=[solo(0, "br", 0.48, 0, 2, fov=54, amount=0.12)],
      sfx=[["fk_drone", 0.0, 0.4]]),
    # 22 입김이, 없었다.
    B(HL, {"sb": [0.0, 5.8, 0]}, look=DAY,
      do=[fc("sb", "fear"), fc("sb", "teary", "w1")],
      props=[br_at(0.0, 5.8, 4.2)],
      shots=[solo(0, "sb", 0.56, -4, 0, amount=0.16)],
      sfx=[["fk_sting", 0.0, 0.5], ["fk_heart", 0.3, 0.45]]),
    # 23 이제 진짜는, 나 하나뿐이다.
    B(HL, {"sb": [1.9, 4.8, 0], "cp": [4.3, 0.2, 0], "pm": [-0.5, 0.2, 0], "dr": [6.2, 2.0, 0], "sg": [-2.4, 2.0, 0]}, look=EVE,
      do=[fc("sb", "fear"), pose("sb", {"arms.swing": (40, 40), "arms.raise": (-24, -24)}, 0, keep=True), *fcs("neutral", "cp", "pm", "dr", "sg"), *[pose(w, STIFF, 0, keep=True) for w in ("cp", "pm", "dr", "sg")]],
      props=[br_at(1.9, 4.8, 4.2, once=True), FULL(1.9, 2.8, 0.0, 8.6, 8.6)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["fk_heart", 0.0, 0.5], ["fk_drone", 0.0, 0.4]]),
    # 24 그날 저녁, 밥을 먹던 일곱 명이, / 동시에, 나를 봤다.
    B(HL, {"cp": [0, 0, 0], "dr": [0, 0, 0], "pm": [0, 0, 0], "gr": [4.2, -3.2, 0], "cj": [0.0, -3.2, 0], "sg": [-4.2, -3.2, 0], "br": [3.1, 3.7, 16]}, talls=TT, look=EVE + "+table", text="그날 저녁, 밥을 먹던 일곱 명이,",
      do=[*table("dr", "gr", "cp", "cj", "pm", "br", "sg"), *fcs("neutral", "dr", "gr", "cp", "cj", "pm", "br", "sg"), *[look(w, 0, 20, 0.0) for w in ("dr", "gr", "cp", "cj", "pm", "br", "sg")]],
      props=[P("fk_pots", 0.0, 1.0, 2.2, name="pt"), FULL(0.0, 0.4, 0.4, 11.8, 7.6)],
      shots=[vshot(0, size=0.50, el=6, fov=56)],
      sfx=[["fk_feast", 0.0, 0.4], ["fk_wind", 0.0, 0.3]]),
    B(HL, {"cp": [0, 0, 0], "dr": [0, 0, 0], "pm": [0, 0, 0], "gr": [4.2, -3.2, 0], "cj": [0.0, -3.2, 0], "sg": [-4.2, -3.2, 0]}, talls=TT, look=EVE + "+table", text="동시에, 나를 봤다.",
      do=[*table("dr", "gr", "cp", "cj", "pm", "sg"), *fcs("neutral", "dr", "gr", "cp", "cj", "pm", "sg"), *[look(w, 0, 20, 0.0) for w in ("dr", "gr", "cp", "cj", "pm", "sg")], *[look(w, 0, -2, "w0") for w in ("dr", "gr", "cp", "cj", "pm", "sg")]],
      props=[P("fk_pots", 0.0, 1.0, 2.2, name="pt"), FULL(0.0, 0.2, 0.6, 11.0, 6.4)],
      shots=[vshot(0, size=0.52, el=3, fov=54)],
      sfx=[["fk_turn", 0.0, 0.6], ["fk_sting", "w1", 0.45]]),
    # 25 대장 인형: 새봄아. 오늘 밤은, 네 차례야.
    B(HL, {"cp": [0.0, 5.2, 0]}, look=EVE, text="오늘 밤은,",
      do=[fc("cp", "neutral"), pose("cp", STIFF, 0, keep=True)],
      shots=[solo(0, "cp", 0.48, 0, -3, amount=0.12)],
      sfx=[["fk_drone", 0.0, 0.5]]),
    B(HL, {"cp": [0.0, 5.2, 0]}, look=EVE, text="새봄이, 네 차례야.",
      do=[fc("cp", "smile"), pose("cp", {**STIFF, "head.tilt": 10}, 0, keep=True), *ramp("cp", {**STIFF, "head.tilt": 10}, {**OFFER, "head.tilt": 10}, "w0", 0.0)],
      shots=[solo(0, "cp", 0.52, 0, -3, amount=0.14)],
      sfx=[["fk_sting", 0.0, 0.45]]),
    # 26 나는 창고로 뛰어가, / 문을 잠갔다.
    B(HL, {"sb": [1.6, 0.0, 330]}, look=EVE, text="나는 창고로 뛰어가,",
      do=[run("sb", -4.6, 11.5, at=-0.3), fc("sb", "scream")],
      props=[FULL(0.0, 3.0, 0.0, 7.4, 7.8)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["fk_run", 0.0, 0.6]]),
    B(ST, {"sb": [2.6, 3.4, 62]}, look=LOWD, text="문을 잠갔다.",
      do=[pose("sb", PRESSD, 0, keep=True), fc("sb", "grit")],
      props=[FULL(2.8, 3.2, 0.0, 5.0, 5.6)],
      shots=[sh(0, "prop:cv", 0.56, "chest", 30, el=2, fov=50, move="push", amount=0.01, world_az=True, drift=0.05)],
      sfx=[["fk_lock", "w1", 0.65], ["fk_heart", 0.0, 0.4]]),
    # 27 보리 인형: 누나, 문 열어 줘. / 시간이, 없어.
    B(ST, {"sb": [0.0, 5.8, 0]}, look=LOWD, text="누나, 문 열어 줘.",
      do=[fc("sb", "fear"), pose("sb", SCARED, 0, keep=True), look("sb", 40, 0, "w1")],
      props=[br_at(0.0, 5.8, 4.2, side=-1)],
      shots=[solo(0, "sb", 0.50, 4, 0)],
      sfx=[["fk_knock", 0.0, 0.6]]),
    B(HL, {"br": [1.7, 5.8, 0]}, look=EVE, text="시간이, 없어.",
      do=[fc("br", "worried"), pose("br", {"rarm.swing": 96, "rarm.raise": 6}, 0, keep=True)],
      shots=[solo(0, "br", 0.50, 0, 3, fov=54, amount=0.14)],
      sfx=[["fk_knock", 0.0, 0.45], ["fk_drone", 0.0, 0.35]]),
    # 28 그런데 상자가 줄어든 자리에, 글씨가, 더 있었다.
    B(ST, {"sb": [1.9, 2.6, 188]}, look=LOW,
      do=[look("sb", 0, -8, 0.0), pose("sb", {"arms.swing": (14, 14), "arms.raise": (16, 16)}, 0, keep=True)],
      props=[FULL(0.0, -3.4, -1.4, 8.4, 9.0)],
      shots=[vshot(0, size=0.62, el=2, fov=54)],
      sfx=[["fk_truth", "w3", 0.45], ["fk_wind", 0.0, 0.3]]),
    # 29 (벽) 무서워 말고, 따라가라. / 진짜는, 아래에 있다.
    B(ST, {}, look=LOW, text="무서워 말고, 따라가라.",
      props=[mk("cv", 0.0, -6.0, 0.8, 7.3, 2.7)],
      shots=[vshot(0, size=0.20, el=0)],
      sfx=[["fk_chalk", 0.0, 0.4], ["fk_warm", 0.0, 0.35]]),
    B(ST, {}, look=LOW, text="진짜는, 아래에 있다.",
      props=[mk("cv", 0.0, -6.0, 0.3, 7.3, 2.7)],
      shots=[vshot(0, size=0.22, el=0)],
      sfx=[["fk_truth", "w1", 0.5]]),
    # 31 나는, 통조림을, 다시 세어 봤다.
    B(ST, {"sb": [0.0, 5.6, 0]}, look=LOW,
      do=[hold("sb", "fk_note", 0), pose("sb", NOTE, 0, keep=True), fc("sb", "determined"), look("sb", 0, 12, 0.0)],
      shots=[solo(0, "sb", 0.46, -4, 1, fov=54)],
      sfx=[["fk_count", "w1", 0.45], ["fk_count", "w2", 0.45], ["fk_count", "w3", 0.45]]),
    # 32 오늘 사라진 건, 열다섯 개. / 여기서 먹은 건, 여덟 개.
    B(ST, {}, look=LOW, text="오늘 사라진 건, 열다섯 개.",
      props=[P("fk_count15", 0.0, 5.0, 0.0, name="ct", delay=9.0), mk("cv", 0.0, 5.0, -1.3, 6.3, 9.1)],
      shots=[vshot(0, size=0.70, el=3)],
      sfx=[["fk_canrow", 0.0, 0.5]]),
    B(HL, {"cp": [0, 0, 0], "dr": [0, 0, 0], "pm": [0, 0, 0], "gr": [4.2, -3.2, 0], "cj": [0.0, -3.2, 0], "sg": [-4.2, -3.2, 0], "br": [3.1, 3.7, 16]}, talls=TT, look=EVE + "+table", text="여기서 먹은 건, 여덟 개.",
      do=[*table("dr", "gr", "cp", "cj", "pm", "br", "sg"), *fcs("smile", "dr", "gr", "cp", "cj", "pm", "br", "sg")],
      props=[P("fk_pots", 0.0, 1.0, 2.2, name="pt"), FULL(0.0, 0.4, 0.4, 11.8, 7.6)],
      shots=[vshot(0, size=0.52, el=9, fov=56)],
      sfx=[["fk_feast", 0.0, 0.4], ["fk_count", "w3", 0.5]]),
    # 33 남는 건, 일곱 개. / 바뀐 사람도, 일곱 명!
    B(ST, {}, look=LOW, text="남는 건, 일곱 개.",
      props=[P("fk_count15", 0.0, 5.0, 0.0, name="ct"), mk("cv", 0.0, 5.0, -1.3, 6.3, 9.1)],
      shots=[vshot(0, size=0.70, el=3)],
      sfx=[["fk_canrow", "w1", 0.5], ["fk_glint", "w2", 0.4]]),
    B(ST, {"sb": [0.0, 5.8, 0]}, look=LOW, text="바뀐 사람도, 일곱 명.",
      do=[fc("sb", "awe"), fc("sb", "excited", "w2"), *ramp("sb", {}, FIST, "w2", -0.1)],
      shots=[solo(0, "sb", 0.50, 4, 0, amount=0.14)],
      sfx=[["fk_truth", "w2", 0.55]]),
    # 34 새봄: 다들, 살아 있어. / 어디선가, 먹고 있는 거야!
    B(ST, {"sb": [0.0, 5.8, 0]}, look=LOW, text="다들, 살아 있어.",
      do=[fc("sb", "tearsmile"), pose("sb", PRAY, 0, keep=True)],
      props=[br_at(0.0, 5.8, 4.2)],
      shots=[solo(0, "sb", 0.54, -4, 0, amount=0.1)],
      sfx=[["fk_warm", 0.0, 0.45]]),
    B(ST, {"sb": [0.0, 5.6, 0]}, look=LOW, text="어디선가, 먹고 있는 거야.",
      do=[fc("sb", "excited"), hold("sb", "fk_can", 0), pose("sb", CANH, 0, keep=True)],
      shots=[solo(0, "sb", 0.46, 4, 0, fov=54)],
      sfx=[["fk_glint", "w1", 0.45]]),
    # 35 그 순간, 천장이, 쩍 갈라졌다.
    B(ST, {}, look=LOWD,
      props=[P("fk_crack", 0.0, 5.0, 0.0, name="ck", delay="w2"), mk("cv", 0.0, 5.0, 0.0, 6.4, 8.0)],
      shots=[vshot(0, size=0.84, el=0)],
      sfx=[["fk_crack", "w2", 0.7], ["fk_dust", "w2+0.3", 0.45]]),
    # 36 그리고 어둠 속에서, / 나와 똑같은 얼굴이, 걸어 나왔다.
    B(ST, {"sb": [2.0, 4.6, 200]}, look=LOWD + "+lift", text="그리고 어둠 속에서,",
      do=[pose("sb", {"arms.swing": (30, 30), "arms.raise": (14, 14)}, 0, keep=True)],
      props=[P("fk_dust", 0.0, 0.0, 0.0, name="du"), FULL(-1.0, -1.0, 0.0, 8.2, 8.8)],
      shots=[vshot(0, size=0.60, el=3, fov=56)],
      sfx=[["fk_door", 0.0, 0.6], ["fk_steps", "w1", 0.5]]),
    B(ST, {"df": [-3.4, -1.6, 0]}, look=LOWD + "+lift", text="나와 똑같은 얼굴이, 나왔다.",
      do=[stroll("df", -2.2, 4.6, 0.6, 0.6, at=-0.3), fc("df", "neutral"), pose("df", STIFF, -0.6, keep=True)],
      props=[mk("cv", -2.6, 3.0, 0.4, 5.2, 5.4)],
      shots=[vshot(0, size=0.56, el=2, fov=54)],
      sfx=[["fk_steps", 0.0, 0.5], ["fk_drone", 0.0, 0.4], ["fk_sting", "w2", 0.35]]),
    # 37 새봄 인형: 놀라지 마. / 우린, 사람을 살리는, 흙인형이야.
    B(ST, {"sb": [2.2, 4.6, 22], "df": [-2.1, 4.6, 338]}, look=LOWL, text="놀라지 마.",
      do=[fc("sb", "shock"), look("sb", 14, 0, 0.0), pose("sb", SCARED, 0, keep=True), fc("df", "smile"), look("df", -12, 0, 0.0), pose("df", {"arms.swing": (44, 44), "arms.raise": (8, 8)}, 0, keep=True)],
      props=[br_at(2.2, 4.6, 4.2, side=-1)],
      shots=[duo(0, ["sb", "df"], 0.35, 0, 3)],
      sfx=[["fk_heart", 0.0, 0.35]]),
    B(ST, {"df": [0.0, 5.8, 0]}, look=LOWL, text="우린, 사람을 살리는, 흙인형이야.",
      do=[fc("df", "smile"), pose("df", HEARTH, 0, keep=True)],
      shots=[solo(0, "df", 0.52, 4, 0, amount=0.12)],
      sfx=[["fk_warm", "w1", 0.5]]),
    # 38 새봄 인형: 곧 여기가 무너져. / 승강기는, 하룻밤에 한 명만, 탈 수 있어.
    B(ST, {"df": [0.0, 5.8, 0]}, look=LOWL, text="곧 여기가 무너져.",
      do=[fc("df", "worried"), look("df", 0, -16, "w1")],
      props=[P("fk_dust", 0.0, 1.5, 0.0, name="du")],
      shots=[solo(0, "df", 0.48, -4, 0)],
      sfx=[["fk_dust", 0.0, 0.5], ["fk_rumble", 0.0, 0.35]]),
    B(ST, {"df": [0.5, 1.6, 0]}, look=LOWL, text="승강기는, 하룻밤에, 한 명뿐이야.",
      do=[fc("df", "determined"), pose("df", {"rarm.swing": 30, "rarm.raise": 76}, 0, keep=True)],
      props=[FULL(-1.0, -1.0, 0.0, 7.8, 8.4)],
      shots=[vshot(0, size=0.60, el=3, fov=56)],
      sfx=[["fk_ding", "w0", 0.45], ["fk_glint", "w3", 0.3]]),
    # 39 새봄: 그럼, 왜 말 안 했어?
    B(ST, {"sb": [0.0, 5.8, 0]}, look=LOWL,
      do=[fc("sb", "teary"), pose("sb", {"arms.swing": (34, 34), "arms.raise": (-4, -4)}, 0, keep=True)],
      props=[br_at(0.0, 5.8, 4.2)],
      shots=[solo(0, "sb", 0.52, 4, 0)],
      sfx=[["fk_tear", "w1", 0.4]]),
    # 40 새봄 인형: 말하면, 다들 무서워서, / 눈보라 속으로 도망가거든.
    B(ST, {"df": [0.0, 5.8, 0]}, look=LOWL, text="말하면, 다들 무서워서,",
      do=[fc("df", "calm_sad"), pose("df", {"head.tilt": 6}, 0, keep=True)],
      shots=[solo(0, "df", 0.52, -4, 0)],
      sfx=[["fk_low", "w1", 0.3]]),
    B(OU, {}, look=STORM, text="눈보라 속으로 도망가거든.",
      props=[FULL(0.0, -7.0, 0.0, 15.0, 13.0)],
      shots=[vshot(0, size=0.62, el=4, fov=56)],
      sfx=[["fk_storm", 0.0, 0.5]]),
    # 41 새봄: 그럼 우리 통조림은, 왜 먹었어?
    B(ST, {"sb": [0.0, 5.6, 0]}, look=LOWL,
      do=[fc("sb", "suspicious"), hold("sb", "fk_can", 0), pose("sb", CANH, 0, keep=True)],
      shots=[solo(0, "sb", 0.48, 4, 0)],
      sfx=[["fk_can", "w2", 0.45]]),
    # 42 보리 인형: 그건, 맛있어서.
    B(ST, {"db": [0.0, 6.0, 0]}, look=LOWL,
      do=[hold("db", "fk_can_open", 0), pose("db", {"rarm.swing": 64, "rarm.raise": -22, "head.tilt": 7}, 0, keep=True), fc("db", "shy"), fc("db", "smile", "w1")],
      shots=[solo(0, "db", 0.50, -4, 2, fov=54)],
      sfx=[["fk_comic", "w1", 0.5]]),
    # 43 쿵! 천장이 내려앉자, / 인형들이, 두 팔로 받쳤다.
    B(ST, {"sb": [0.0, 5.0, 0]}, look=LOWL, text="쿵. 천장이 내려앉자,",
      do=[fc("sb", "scream"), pose("sb", {"torso.pitch": 14, "arms.swing": (120, 120), "arms.raise": (30, 30)}, 0, keep=True)],
      props=[P("fk_slab", 0.0, -1.0, 0.0, name="sl"), P("fk_dust", 0.0, 2.0, 0.0, name="du"), FULL(0.0, 2.4, 0.0, 7.6, 8.0)],
      shots=[vshot(0, size=0.60, el=2, fov=54)],
      sfx=[["fk_slab", 0.0, 0.7], ["fk_dust", 0.3, 0.45]]),
    B(ST, {"dc": [0.0, 1.0, 0], "dj": [3.0, -0.7, 0], "dp": [-3.0, -0.7, 0]}, talls=TH, look=BROK, text="인형들이, 두 팔로 받쳤다.",
      do=[*fcs("grit", "dc", "dj", "dp"), *[pose(w, HOLDUP, 0, keep=True) for w in ("dc", "dj", "dp")]],
      props=[P("fk_dust", 0.0, 2.6, 0.0, name="du"), FULL(0.0, 0.8, -1.4, 8.4, 7.8)],
      shots=[vshot(0, size=0.60, el=-1, fov=54)],
      sfx=[["fk_slab", 0.0, 0.45], ["fk_truth", "w1", 0.4]]),
    # 44 새봄: 너희도, 같이 가!
    B(LF, {"sb": [0.0, 5.6, 0]}, look=LIFTL,
      do=[fc("sb", "cry"), *ramp("sb", {}, {**OFFER, "torso.pitch": 8}, "w0", 0.0)],
      shots=[solo(0, "sb", 0.48, 4, 0, amount=0.14)],
      sfx=[["fk_rumble", 0.0, 0.4], ["fk_tear", "w1", 0.35]]),
    # 45 새봄 인형: 괜찮아. / 우린, 숨을 안 쉬잖아. 어서 가.
    B(ST, {"df": [0.0, 2.2, 0], "dc": [3.0, 0.0, 0], "dp": [-3.0, 0.0, 0]}, talls={"dc": 1.08, "dp": 1.08}, look=BROK, text="괜찮아.",
      do=[*[pose(w, HOLDUP, 0, keep=True) for w in ("dc", "dp")], *fcs("grit", "dc", "dp"), fc("df", "smile"), pose("df", STIFF, 0, keep=True)],
      props=[FULL(0.0, 1.6, -1.4, 8.0, 7.6)],
      shots=[vshot(0, size=0.60, el=1, fov=54)],
      sfx=[["fk_dust", 0.0, 0.4]]),
    B(ST, {"df": [0.0, 5.8, 0]}, look=LOWL, text="우린, 숨을 안 쉬잖아. 어서 가.",
      do=[fc("df", "smile"), fc("df", "tearsmile", "w3"), pose("df", {"head.tilt": 5}, 0, keep=True)],
      shots=[solo(0, "df", 0.54, 4, 0, amount=0.12)],
      sfx=[["fk_warm", 0.0, 0.45], ["fk_rumble", 0.0, 0.3]]),
    # 47 승강기 문이 닫히고, / 위에서, 무너지는 소리가 들렸다.
    B(LF, {"sb": [0.0, 5.6, 0]}, look=LIFTL, text="승강기 문이 닫히고,",
      do=[fc("sb", "teary"), pose("sb", {"arms.swing": (70, 70), "arms.raise": (6, 6)}, 0, keep=True)],
      shots=[solo(0, "sb", 0.46, -4, 0, fov=54)],
      sfx=[["fk_door", 0.0, 0.5], ["fk_lift", "w1", 0.45]]),
    B(LF, {"sb": [0.0, 5.8, 0]}, look=LIFTL, text="위에서, 무너지는 소리가 들렸다.",
      do=[fc("sb", "fear"), look("sb", 0, -20, 0.0), fc("sb", "cry", "w2"), look("sb", 0, 8, "w3")],
      shots=[solo(0, "sb", 0.54, 4, 0, amount=0.12)],
      sfx=[["fk_rumble", 0.0, 0.65], ["fk_lift", 0.0, 0.35]]),
    # 48 문이 열리자, / 따뜻한 빛 속에, 모두가 있었다.
    B(DP, {"sb": [0.0, 4.8, 0]}, look=WARMO, text="문이 열리자,",
      do=[fc("sb", "teary"), fc("sb", "awe", "w1"), pose("sb", {"arms.swing": (20, 20), "arms.raise": (12, 12)}, 0, keep=True)],
      props=[FULL(0.0, 1.0, 0.0, 7.6, 8.2)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["fk_ding", 0.0, 0.6], ["fk_door", 0.1, 0.35]]),
    B(DP, {"br": [0.0, 5.2, 0], "cp": [-2.2, 3.0, 0], "gr": [2.2, 3.0, 0], "dr": [4.3, 0.8, 0], "sg": [-4.3, 0.8, 0], "cj": [0.0, 0.8, 0], "pm": [2.2, -1.2, 0]}, look=WARM, text="따뜻한 불빛 속에, 모두가 있었다.",
      do=[*fcs("smile", "cj", "pm", "gr"), *fcs("laugh", "cp", "dr", "sg"), fc("br", "cheer"), *ramp("br", {}, {"arms.swing": (14, 14), "arms.raise": (112, 112)}, "w1", 0.0), pose("cp", {"rarm.swing": 14, "rarm.raise": 104}, 0, keep=True)],
      props=[FULL(0.0, 2.2, 0.0, 10.4, 9.2)],
      shots=[vshot(0, size=0.60, el=11, fov=54)],
      sfx=[["fk_warm", 0.0, 0.55], ["fk_truth", "w2", 0.3]]),
    # 49 보리: 누나! 왜 이렇게, 늦게 왔어!
    B(DP, {"br": [0.0, 6.0, 0]}, look=WARM,
      do=[fc("br", "cry"), fc("br", "tearsmile", "w2"), pose("br", OPENW, 0, keep=True)],
      shots=[solo(0, "br", 0.48, -4, 3, fov=54)],
      sfx=[["fk_pop", 0.0, 0.35]]),
    # 50 보리가 내 언 손에, 호, 하고 입김을 불었다. / 진짜였다.
    B(DP, {"sb": [1.7, 4.4, 24], "br": [-1.8, 5.2, 334]}, look=WARM, text="보리가, 꽁꽁 언 내 손에, 입김을 불었다.",
      do=[fc("sb", "teary"), look("sb", 14, 14, 0.0), pose("sb", {"rarm.swing": 62, "rarm.raise": -4, "larm.swing": 50, "larm.raise": -26, "torso.pitch": 8}, 0, keep=True), fc("br", "whisper"), look("br", -14, -6, 0.0), pose("br", {"arms.swing": (76, 76), "arms.raise": (-10, -10)}, 0, keep=True)],
      props=[br_at(-1.5, 5.0, 2.9, name="b2", scale=0.9)],
      shots=[duo(0, ["sb", "br"], 0.40, 0, 4)],
      sfx=[["fk_blow", "w4", 0.6], ["fk_warm", "w5", 0.35]]),
    B(DP, {"sb": [0.0, 5.8, 0]}, look=WARM, text="진짜였다.",
      do=[fc("sb", "tearsmile"), pose("sb", PRAY, 0, keep=True)],
      shots=[solo(0, "sb", 0.56, 4, 0, amount=0.12)],
      sfx=[["fk_warm", 0.0, 0.5], ["fk_tear", 0.1, 0.35]]),
    # 51 그리고 봄이 왔다. / 우리는 올라가서, 무너진 눈을 파냈다.
    B(VL, {}, look=VDAY, text="봄이 왔다.",
      props=[P("fk_petals", 0.0, 1.0, 0.0, name="pe"), FULL(0.0, -6.0, 0.0, 12.0, 12.0)],
      shots=[vshot(0, size=0.60, el=6, fov=56)],
      sfx=[["fk_spring", 0.0, 0.5], ["fk_page", 0.0, 0.35]]),
    B(DG, {"ss": [0.0, 5.0, 0], "cp": [3.0, 3.2, 345], "cj": [-3.0, 3.2, 15]}, look=DIG, text="우리는, 무너진 눈을 파냈다.",
      do=[*[hold(w, "fk_shovel", 0) for w in ("ss", "cp", "cj")], *fcs("determined", "ss", "cp", "cj"),
          *wob("ss", {"rarm.swing": 50, "larm.swing": 50, "torso.pitch": 14}, {"rarm.swing": 72, "larm.swing": 66, "torso.pitch": 4}, 0.0, 8, 0.36),
          *wob("cp", {"rarm.swing": 72, "larm.swing": 66, "torso.pitch": 4}, {"rarm.swing": 50, "larm.swing": 50, "torso.pitch": 14}, 0.1, 8, 0.38),
          *wob("cj", {"rarm.swing": 50, "larm.swing": 50, "torso.pitch": 14}, {"rarm.swing": 72, "larm.swing": 66, "torso.pitch": 4}, 0.15, 8, 0.36)],
      shots=[duo(0, ["ss", "cp", "cj"], 0.38, 0, 4, fov=54)],
      sfx=[["fk_dig", 0.0, 0.5], ["fk_dig", 1.4, 0.45], ["fk_spring", 0.0, 0.3]]),
    # 52 인형들은, 그때까지, 두 팔을 들고 있었다.
    B(DG, {"df": [-2.4, 0.8, 0], "db": [1.6, 0.9, 0], "dc": [0.0, -0.9, 0], "dg": [4.7, -1.0, 0], "dj": [-4.9, -1.0, 0]}, talls=TH, look=DIG,
      do=[*fcs("sleep", "dc", "dj", "df", "dg", "db"), *[pose(w, HOLDUP, 0, keep=True) for w in ("dc", "dj", "df", "dg", "db")], *[fc(w, "smile", "w3") for w in ("df", "db", "dc")]],
      props=[FULL(0.0, -0.4, 0.0, 10.8, 8.4)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["fk_truth", 0.0, 0.4], ["fk_warm", "w2", 0.5]]),
    # 53 하나, 둘, 셋. 여덟. / 사람 수는, 그대로였다.
    B(DG, {"df": [-2.1, 4.8, 0], "db": [1.5, 5.0, 0], "dc": [0.0, 2.8, 0], "dg": [4.2, 2.8, 0], "dj": [-4.2, 2.8, 0], "dp": [2.2, 0.8, 0], "ds": [-2.2, 0.8, 0], "dd": [4.4, -1.2, 0]}, look=DIG, text="하나, 둘, 셋. 여덟.",
      do=[*fcs("smile", "df", "db", "dg", "dc", "dj", "dp", "ds", "dd")],
      props=[FULL(0.0, 2.0, 0.0, 10.4, 8.8)],
      shots=[vshot(0, size=0.62, el=9, fov=54)],
      sfx=[["fk_chime", "w0", 0.5], ["fk_chime", "w1", 0.5], ["fk_chime", "w2", 0.5], ["fk_chime", "w3", 0.6]]),
    B(DG, {"ss": [0.0, 5.8, 0]}, look=DIG, text="사람 수는, 그대로였다.",
      do=[fc("ss", "tearsmile"), pose("ss", HEARTH, 0, keep=True)],
      shots=[solo(0, "ss", 0.52, 4, 0, amount=0.12)],
      sfx=[["fk_warm", 0.0, 0.5], ["fk_spring", 0.0, 0.25]]),
    # 54 보리 인형: 누나. 통조림, 남았어?
    B(DG, {"db": [0.0, 6.0, 0]}, look=DIG,
      do=[fc("db", "shy"), pose("db", {**PRAY, "head.tilt": 7}, 0, keep=True)],
      shots=[solo(0, "db", 0.50, -4, 3, fov=54)],
      sfx=[["fk_comic", "w1", 0.4], ["fk_spring", 0.0, 0.25]]),
    # 55 새봄: 응. 네 거, 남겨 뒀어.
    B(DG, {"ss": [2.0, 4.4, 24], "db": [-1.7, 5.2, 336]}, look=DIG,
      do=[fc("ss", "tearsmile"), look("ss", 14, 14, 0.0), hold("ss", "fk_can", 0), pose("ss", {"rarm.swing": 62, "rarm.raise": -10, "torso.pitch": 6}, 0, keep=True), fc("db", "awe"), fc("db", "joy", "w2"), look("db", -14, -12, 0.0), pose("db", OPENW, 0, keep=True)],
      shots=[duo(0, ["ss", "db"], 0.37, 0, 4)],
      sfx=[["fk_warm", 0.0, 0.45], ["fk_glint", "w1", 0.4]]),
    # 56 지금 우리 마을엔, 열여섯 명이 산다.
    B(VL, {"bs": [-1.5, 6.4, 0], "db": [1.5, 6.4, 0], "ss": [-2.1, 4.4, 0], "df": [2.1, 4.4, 0], "cp": [-4.3, 2.4, 0], "dc": [4.3, 2.4, 0], "dr": [0.0, 2.2, 0], "dd": [2.2, 0.2, 0]}, look=VDAY,
      do=[*fcs("smile", "ss", "df", "cp", "dc", "dr", "dd"), *fcs("cheer", "bs", "db"), pose("bs", {"rarm.swing": 14, "rarm.raise": 104}, 0, keep=True), pose("db", {"larm.swing": 14, "larm.raise": 104}, 0, keep=True)],
      props=[P("fk_petals", 0.0, 0.0, 0.0, name="pe"), FULL(0.0, 4.4, 0.0, 10.0, 8.6)],
      shots=[vshot(0, size=0.60, el=10, fov=54)],
      sfx=[["fk_spring", 0.0, 0.4], ["fk_warm", "w3", 0.4]]),
    # 57 식량은, 두 배로 빨리 줄어든다.
    B(VL, {"cp": [0, 0, 0], "dc": [0.0, -4.2, 0], "gr": [4.2, -4.2, 0], "dg": [-4.2, -4.2, 0], "bs": [0, 0, 0], "db": [0, 0, 0]}, talls={"cp": 0.82}, look=VDAY,
      do=[seat("bs", "v1"), seat("db", "v5"), seat("cp", "v3"), *[pose(w, {"arms.swing": (62, 62), "arms.raise": (-6, -6)}, 0, keep=True) for w in ("bs", "db", "cp")], *fcs("laugh", "cp", "dc"), *fcs("joy", "bs", "db"), *fcs("smile", "gr", "dg")],
      props=[P("fk_feast", 0.0, 0.0, 2.2, name="fe"), FULL(0.0, -0.6, 0.4, 11.4, 7.6)],
      shots=[vshot(0, size=0.52, el=8, fov=56)],
      sfx=[["fk_feast", 0.0, 0.5], ["fk_canrow", "w1", 0.4], ["fk_spring", 0.0, 0.25]]),
    # 58 그런데 이제는, 아무도, 세지 않는다.
    B(VL, {"ss": [0.0, 5.6, 0]}, look=VDAY,
      do=[fc("ss", "smile"), hold("ss", "fk_can_open", 0), pose("ss", CANH, 0, keep=True), fc("ss", "wink", "w3")],
      props=[P("fk_petals", 0.0, -1.0, 0.0, name="pe")],
      shots=[solo(0, "ss", 0.46, 4, 0, fov=54)],
      sfx=[["fk_glint", "w3", 0.4], ["fk_spring", 0.0, 0.3]]),
    # 59 누가 가짜냐고? / 그런 사람은, 여기 없다.
    B(VL, {"ss": [2.15, 5.2, 8], "df": [-2.15, 5.2, 352]}, look=VMORN, text="누가 가짜냐고?",
      do=[fc("ss", "smile"), fc("df", "smile"), hold("ss", "fk_bowl", 0), hold("df", "fk_bowl", 0), pose("ss", CANH, 0, keep=True), pose("df", CANH, 0, keep=True), look("ss", 14, 0, "w1"), look("df", -14, 0, "w1")],
      props=[br_at(2.15, 5.2, 4.2, side=-1), br_at(-2.15, 5.2, 4.2, name="b2")],
      shots=[duo(0, ["ss", "df"], 0.44, 0, 2)],
      sfx=[["fk_spring", 0.0, 0.35], ["fk_breath", 0.1, 0.35]]),
    B(VL, {"bs": [1.5, 6.4, 4], "db": [-1.5, 6.4, 356], "ss": [2.1, 4.4, 6], "df": [-2.1, 4.4, 354], "cp": [4.2, 2.4, 0], "dc": [-4.2, 2.4, 0]}, look=VMORN, text="그런 사람은, 여기 없다.",
      do=[*fcs("laugh", "ss", "df", "cp", "dc"), *fcs("joy", "bs", "db")],
      props=[P("fk_petals", 0.0, -1.0, 0.0, name="pe"), FULL(0.0, 4.4, 0.0, 10.0, 8.4)],
      shots=[vshot(0, size=0.60, el=8, fov=54)],
      sfx=[["fk_warm", 0.0, 0.5], ["fk_spring", 0.0, 0.35], ["fk_glint", "w2", 0.4]]),
]

# 소리의 세기 봉우리가 늦게 오는 효과음은 그만큼 먼저 틀어 화면 동작과 맞춤 (README 의 충격 시점)
SFX_LEAD = {"fk_breath": 0.2, "fk_rope": 0.2, "fk_bow": 0.14, "fk_turn": 0.3, "fk_lock": 0.24, "fk_truth": 0.45, "fk_rumble": 0.55, "fk_page": 0.42, "fk_tear": 0.3, "fk_blow": 0.25, "fk_whoosh": 0.22}
for _b in BEATS:
    for _s in _b["sfx"]:
        _d = SFX_LEAD.get(_s[0])
        if _d and isinstance(_s[1], str):
            _m = re.match(r"(w\d+)([+-][\d.]+)?$", _s[1])
            _s[1] = "%s%+.2f" % (_m.group(1), float(_m.group(2) or 0) - _d)
