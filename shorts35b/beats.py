# -*- coding: utf-8 -*-
# 35편 장면 연출 (build_clip.py 가 exec 로 읽음). 


def solo(at, who, size=0.47, az=4, el=0, fov=52, amount=0.08, **kw):
    return sh(at, who, size * 1.12, "chest", az, el=el, fov=fov, move="push", amount=amount, **{**W, **kw})      # 휴대폰에서 얼굴이 잘 보이게


def duo(at, who, size=0.36, az=0, el=4, fov=52, amount=0.06, **kw):
    return sh(at, who, size * 1.08, "chest", az, el=el, fov=fov, move="push", amount=amount, **{**W, **kw})


def lie(who, yaw=90, z=0.0, at=-1.0):
    return dict(who=who, do="lie", at=at, yaw=yaw, z=z)


def seat(who, on, at=-1.0):
    return dict(who=who, do="sit", on=on, at=at, sway=0.2, slow=3.0)


BIG = mk("cv", 0.0, 5.2, 0.7, 6.8, 6.6)                                                  # 클로즈업 소품 틀
LOCK = mk("cv", 0.0, 6.0, 1.35, 4.6, 5.2)                                                # 문판 위 자물쇠: 문판 옆이 안 보이게 가까이
PULL = {"rarm.swing": -34, "rarm.raise": 8, "larm.swing": 12, "torso.pitch": 6}            # 얼음 상자를 뒤로 끌기
HOLDB = {"rarm.swing": 74, "rarm.raise": -38, "larm.swing": 60, "larm.raise": -34, "head.nod": 8}
GIVEB = {"rarm.swing": 72, "rarm.raise": -4, "larm.swing": 14, "head.nod": 8}
OPENW = {"arms.swing": (14, 14), "arms.raise": (58, 58), "head.nod": -6}                  # 두 팔 활짝 (허리 높이)
PRAY = {"arms.swing": (60, 60), "arms.raise": (-28, -28), "head.nod": 4}
REACH = {"arms.swing": (74, 74), "arms.raise": (4, 4), "torso.pitch": 4}
BENDH = {"torso.pitch": 14, "head.nod": 12, "rarm.swing": 62, "rarm.raise": -10}
HEARTH = {"rarm.swing": 68, "rarm.raise": -34, "head.nod": 8}                             # 가슴에 손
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
BELLY0 = {"rarm.swing": 46, "rarm.raise": -46, "larm.swing": 46, "larm.raise": -46, "head.nod": 4, "torso.pitch": 4}
BELLY1 = {"rarm.swing": 50, "rarm.raise": -48, "larm.swing": 50, "larm.raise": -48, "head.nod": 6, "torso.pitch": 7}
EAT = {"rarm.swing": 92, "rarm.raise": -42, "larm.swing": 62, "larm.raise": -34, "head.nod": 6}
SNEAKP = {"arms.swing": (56, 56), "arms.raise": (-10, -10), "torso.pitch": 10, "head.nod": 2}
FULL = lambda x=0.0, y=-3.0, z=0.0, w=9.0, h=10.0: mk("cv", x, y, z, w, h)

HAND0 = {"rarm.swing": 30, "rarm.raise": 0}
PUSH = {"rarm.swing": 90, "rarm.raise": 2, "torso.pitch": 5}
TAKEOFF = {"arms.swing": (150, 150), "arms.raise": (-10, -10), "head.nod": 6}
RPS_A = {"rarm.swing": 112, "rarm.raise": 6, "larm.swing": 10}
RPS_B = {"rarm.swing": 76, "rarm.raise": 2, "larm.swing": 10, "torso.pitch": 4}
TUG0 = {"rarm.swing": 40, "rarm.raise": 30}
TUG1 = {"rarm.swing": 34, "rarm.raise": 44}
ARMSUP = {"arms.swing": (14, 14), "arms.raise": (104, 104), "head.nod": -4}
DRINK = {"rarm.swing": 96, "rarm.raise": -20, "larm.swing": 12, "head.nod": -4}
SIGN = lambda: P("rs_sign", 0.0, -2.75, 6.75, name="gs", scale=1.0)          # 간판 자리는 세트A README 에 맞춤
SIGNN = lambda: P("rs_sign_new", 0.0, -2.75, 6.75, name="gs", scale=1.0)
BIGB = mk("cv", 0.0, 5.0, 1.0, 5.6, 4.6)
ROBO = {"arms.swing": (90, 0), "arms.raise": (4, 4)}                                        # 로봇인 척: 한 팔 앞으로 직각
ROBO2 = {"arms.swing": (0, 90), "arms.raise": (4, 4)}
HEADH = {"arms.swing": (150, 150), "arms.raise": (-10, -10), "head.nod": 4}                  # 로봇 머리를 두 손으로 잡기
HEADDN = {"rarm.swing": 80, "rarm.raise": 6, "larm.swing": 12}                             # 벗은 머리를 옆에 들기
FROZEN = {"arms.swing": (18, 18), "arms.raise": (12, 12)}
SQUIRM1 = {"torso.roll": 2, "arms.swing": (34, 34), "arms.raise": (-14, -14), "lleg.raise": -4, "rleg.raise": -4}
SQUIRM2 = {"torso.roll": -2, "arms.swing": (34, 34), "arms.raise": (-14, -14), "lleg.raise": -4, "rleg.raise": -4}
HANDUP = {"rarm.swing": 14, "rarm.raise": 150}
ITEM = {"ec": "rs_hbox", "nn": "rs_hnn", "pr": "rs_hpr", "c0": "rs_h0", "c1": "rs_h1", "c2": "rs_h2", "c3": "rs_h3", "c4": "rs_h4", "c5": "rs_h5"}


def takeoff(a, b, at, f="smile", d=0.0):
    """로봇 머리 벗기: a(머리 씀)가 두 손으로 잡고, at 에 같은 자리의 b(벗음)로 바뀌며 머리를 옆으로 내려 듦."""
    return [dict(who=b, do="hide", at=-1.0), pose(a, HEADH, 0, keep=True), hold(b, ITEM[a], 0), pose(b, HEADH, 0, keep=True), fc(b, f),
            dict(who=a, do="hide", at="%s%+.2f" % (at, d)), dict(who=b, do="show", at="%s%+.2f" % (at, d)), *ramp(b, HEADH, HEADDN, at, d + 0.05, n=7)]


def off(who, a, f):
    """벌써 벗은 상태: 머리를 옆에 들고 있음."""
    return [hold(who, ITEM[a], 0), pose(who, HEADDN, 0, keep=True), fc(who, f)]


SEATARM = {"arms.swing": (62, 62), "arms.raise": (-30, -30)}                                 # 식탁에서 팔을 몸 앞으로 모음


BEATS = [
    # 1 우리 학교 학생은 전부 로봇이다. / 나만 빼고.
    B(CL, {"c0": [5.5, 0.8, 50], "c1": [-5.5, 0.8, 310], "c2": [5.0, -3.6, 50], "c3": [-5.0, -3.6, 310], "nn": [0.0, 1.0, 0]}, look=CLD, text="우리 학교 학생은 전부 로봇이다.",
      do=[seat("c0", "s1"), seat("c1", "s4"), seat("c2", "s0"), seat("c3", "s3"), *ramp("nn", {}, HANDUP, "w2", 0.0)],
      props=[FULL(0.0, 0.0, 0.0, 13.4, 11.4)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["rs_bell", 0.0, 0.3], ["rs_step", 0.0, 0.3]]),
    B(CL, {"ec": [0.0, 5.8, 0]}, look=CLD, text="나만 빼고.",
      do=[fc("ec", "flustered"), look("ec", 16, 0, 0.0), look("ec", -16, 0, "w1")],
      shots=[solo(0, "ec", 0.52, 4, 0, amount=0.14)],
      sfx=[["rs_comic", 0.0, 0.4]]),
    # 2 내 이름은 은찬. / 나는 인간이다.
    B(HM, {"eu": [0.0, 5.8, 0]}, look=HME, text="내 이름은 은찬.",
      do=[fc("eu", "smile"), *ramp("eu", {}, WAVEH2, "w1", 0.0)],
      shots=[solo(0, "eu", 0.47, -4, 0)],
      sfx=[["rs_pop", "w2", 0.4]]),
    B(HM, {"eu": [0.0, 5.8, 0]}, look=HME, text="나는 인간이다.",
      do=[fc("eu", "proud"), pose("eu", HEARTH, 0, keep=True)],
      shots=[solo(0, "eu", 0.55, 4, 0)],
      sfx=[["rs_heart", 0.0, 0.3]]),
    # 3 우리 도시에는 학교가 하나뿐인데, / 로봇만 다닐 수 있다.
    B(GT, {"c0": [1.0, -0.6, 180], "c1": [-1.0, 3.6, 180]}, look=GTE, text="우리 도시에는 학교가 하나뿐인데,",
      do=[stroll("c0", 1.0, -10.2, 0.6, 0.6, at=-0.5), stroll("c1", -1.0, -6.0, 0.6, 0.6, at=-0.5)],
      props=[SIGN(), FULL(0.0, -3.0, 0.0, 12.0, 13.0)],
      shots=[vshot(0, size=0.60, el=0, fov=58)],
      sfx=[["rs_city", 0.0, 0.4]]),
    B(GT, {}, look=GTE, text="로봇만 다닐 수 있다.",
      props=[SIGN(), mk("cv", 0.0, -2.7, 3.4, 8.8, 7.4)],
      shots=[vshot(0, size=0.56, el=0)],
      sfx=[["rs_sting", 0.0, 0.35]]),
    # 4 나는 친구가 갖고 싶었다. / 그래서 상자로 / 로봇 옷을 만들었다.
    B(HM, {"eu": [0.0, 5.8, 0]}, look=HME, text="나는 친구가 갖고 싶었다.",
      do=[fc("eu", "calm_sad"), look("eu", 18, 6, 0.0), fc("eu", "determined", "w3")],
      shots=[solo(0, "eu", 0.50, 5, 0)],
      sfx=[["rs_warm", 0.0, 0.3]]),
    B(HM, {}, look=HME, text="그래서 상자로",
      props=[P("rs_boxkit", 0.0, 5.0, 2.6, name="bk"), mk("cv", 0.0, 5.0, 0.8, 5.4, 5.0)],
      shots=[vshot(0, size=0.58, el=6)],
      sfx=[["rs_tape", 0.0, 0.55]]),
    B(HM, {"ec": [0.0, 5.4, 0]}, look=HME, text="로봇 옷을 만들었다.",
      do=[fc("ec", "proud"), pose("ec", ARMS_X, 0, keep=True), fc("ec", "wink", "w2")],
      props=[FULL(0.0, 5.0, 0.0, 6.4, 6.8)],
      shots=[vshot(0, size=0.60, el=2, fov=54)],
      sfx=[["rs_win", 0.0, 0.4]]),
    # 5 교장: 인간은 들어올 수 없다. / 들키면 바로 쫓겨난다.
    B(GT, {"pr": [0.0, 5.4, 0]}, look=GTE, text="인간은 들어올 수 없다.",
      do=[pose("pr", STOP, 0, keep=True)],
      props=[SIGN()],
      shots=[solo(0, "pr", 0.42, 4, -3, amount=0.12)],
      sfx=[["rs_glare", 0.0, 0.4]]),
    B(GT, {}, look=GTE, text="들키면 바로 쫓겨난다.",
      props=[P("rs_noti", 0.0, 5.0, 3.6, name="nt", scale=0.74), SIGN(), BIGB],
      shots=[vshot(0, size=0.56, el=0)],
      sfx=[["rs_sting", 0.0, 0.4]]),
    # 6 교문 앞에서, 교장 선생님이 나를 노려봤다.
    B(GT, {"ec": [2.5, 4.2, 35], "pr": [-2.3, 4.0, 320]}, look=GTE,
      do=[fc("ec", "fear"), look("ec", 10, -16, 0.0), look("pr", -14, 16, 0.0), pose("pr", {"torso.pitch": 12, **ARMS_X}, 0, keep=True)],
      props=[SIGN(), FULL(0.0, 3.6, 0.0, 10.6, 10.3)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["rs_city", 0.0, 0.25], ["rs_glare", "w4", 0.4]]),
    # 7 교장: 너, 로봇이 맞나?
    B(GT, {"pr": [0.0, 5.4, 0]}, look=GTE,
      do=[pose("pr", {"torso.pitch": 8, "head.nod": 6}, 0, keep=True)],
      props=[SIGN()],
      shots=[solo(0, "pr", 0.50, -4, -2, amount=0.16)],
      sfx=[["rs_sus", 0.0, 0.3]]),
    # 8 은찬: 네! 저는 로봇입니다. 삐빅.
    B(GT, {"ec": [0.0, 5.6, 0]}, look=GTE,
      do=[fc("ec", "fear"), fc("ec", "flustered", "w1"), pose("ec", ROBO, 0, keep=True), *ramp("ec", ROBO, ROBO2, "w2", 0.0)],
      props=[SIGN()],
      shots=[solo(0, "ec", 0.44, 4, 0)],
      sfx=[["rs_beep", "w3", 0.5]]),
    # 9 통과했다. / 그런데 문제는, 점심시간이었다.
    B(GT, {}, look=GTE, text="통과했다.",
      props=[P("rs_ok", 0.0, 5.0, 3.7, name="ok", scale=0.9), SIGN(), BIGB],
      shots=[vshot(0, size=0.56, el=0)],
      sfx=[["rs_ok", 0.0, 0.5]]),
    B(CF, {"ec": [0.0, 4.4, 0], "c0": [5.55, -0.6, 0], "c1": [-5.55, -0.6, 0], "c4": [1.85, -5.6, 0], "c5": [-1.85, -5.6, 0]}, look=CFD, text="그런데 문제는, 점심시간이었다.",
      do=[fc("ec", "worried"), look("ec", 20, 0, 0.0), look("ec", -20, 0, "w2"), seat("c0", "t0"), seat("c1", "t3"), seat("c4", "t5"), seat("c5", "t6"), hold("c0", "rs_cup", 0), hold("c1", "rs_cup", 0), pose("c4", SEATARM, 0, keep=True), pose("c5", SEATARM, 0, keep=True), pose("c0", DRINK, 0, keep=True), pose("c1", DRINK, 0, keep=True)],
      props=[FULL(0.0, 2.0, 0.0, 9.0, 9.0)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["rs_bell", 0.0, 0.35], ["rs_room", 0.0, 0.3]]),
    # 10 로봇은 밥 대신 기름을 마신다. / 나는 마시는 척만 했다.
    B(CF, {}, look=CFD, text="로봇은 밥 대신 기름을 마신다.",
      props=[P("rs_oil", 0.0, 1.1, 2.69, name="ol"), mk("cv", 0.0, 1.1, 1.7, 5.2, 4.8)],
      shots=[vshot(0, size=0.56, el=8)],
      sfx=[["rs_oil", 0.3, 0.5], ["rs_oil", 1.1, 0.4]]),
    B(CF, {"ec": [0.0, 5.6, 0]}, look=CFD, text="나는 마시는 척만 했다.",
      do=[fc("ec", "disgust"), hold("ec", "rs_cup", 0), pose("ec", {"rarm.swing": 62, "rarm.raise": 26, "larm.swing": 12}, 0, keep=True), look("ec", -14, 0, 0.0), fc("ec", "flustered", "w2")],
      shots=[solo(0, "ec", 0.44, 4, 0)],
      sfx=[["rs_comic", "w2", 0.35]]),
    # 11 그때 내 배에서, / 꼬르륵 소리가 났다.
    B(CF, {"ec": [0.0, 5.6, 0]}, look=CFD, text="그때 내 배에서,",
      do=[fc("ec", "worried"), pose("ec", BELLY0, 0, keep=True), look("ec", 0, 16, 0.0)],
      shots=[solo(0, "ec", 0.45, -4, 0, amount=0.14)],
      sfx=[["rs_sus", 0.0, 0.3]]),
    B(CF, {"ec": [0.0, 3.2, 0]}, look=CFD, text="꼬르륵 소리가 났다.",
      do=[fc("ec", "shock"), *shake("ec", BELLY0, BELLY1, 0.0, 6)],
      props=[P("rs_growl", 0.0, 3.8, 6.5, name="gr", scale=0.9), FULL(0.0, 3.0, 0.0, 6.8, 7.8)],
      shots=[vshot(0, size=0.60, el=2, fov=54)],
      sfx=[["rs_growl", 0.0, 0.6]]),
    # 12 교장: 방금, 무슨 소리지?
    B(CF, {"pr": [0.0, 5.4, 0]}, look=CFD,
      do=[look("pr", 22, 0, 0.0), look("pr", -10, 6, "w1")],
      shots=[solo(0, "pr", 0.47, 4, -2, amount=0.14)],
      sfx=[["rs_glare", 0.0, 0.35]]),
    # 13 은찬: 엔진 소리입니다! 삐빅.
    B(CF, {"ec": [0.0, 5.6, 0]}, look=CFD,
      do=[fc("ec", "scream"), fc("ec", "flustered", "w1"), pose("ec", ROBO2, 0, keep=True), *ramp("ec", ROBO2, ROBO, "w1", 0.0)],
      shots=[solo(0, "ec", 0.45, -4, 0)],
      sfx=[["rs_beep", "w2", 0.5]]),
    # 14 바로 그때, 짝꿍 소라가, 손을 번쩍 들었다.
    B(CF, {"ec": [2.4, 4.0, 15], "nn": [-2.3, 4.4, 355]}, look=CFD,
      do=[fc("ec", "awe"), look("ec", 26, 0, 0.0), *ramp("nn", {}, HANDUP, "w4", 0.0)],
      props=[FULL(0.0, 3.6, 0.0, 9.0, 8.8)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["rs_whoosh", "w4", 0.4]]),
    # 15 소라: 제 엔진도, 가끔 그럽니다. 삐빅.
    B(CF, {"nn": [0.0, 5.6, 0]}, look=CFD,
      do=[pose("nn", {**HANDUP, "head.tilt": 6}, 0, keep=True), *ramp("nn", HANDUP, ROBO, "w2", 0.0)],
      shots=[solo(0, "nn", 0.42, 4, 1)],
      sfx=[["rs_beep", "w4", 0.5]]),
    # 16 다음은 체육 시간. / 로봇은 땀이 안 나는데, / 나는 땀이 뻘뻘 났다.
    B(GY, {"c0": [3.6, -2.2, 0], "ec": [0.0, -6.0, 0], "c1": [-3.6, -2.2, 0]}, look=GYD, text="다음은 체육 시간.",
      do=[run("c0", 4.3, 1.8, at=-0.6), run("ec", 0.0, 4.4, at=-0.6), run("c1", -4.3, 1.8, at=-0.6), fc("ec", "grit")],
      props=[FULL(0.0, 2.6, 0.0, 11.0, 10.4)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["rs_run", 0.0, 0.45], ["rs_ball", 0.2, 0.3]]),
    B(GY, {"c2": [2.5, 4.0, 10], "c3": [-2.5, 4.0, 350]}, look=GYD, text="로봇은 땀이 안 나는데,",
      do=[pose("c2", ROBO2, 0, keep=True), pose("c3", ROBO, 0, keep=True), look("c2", 14, 0, "w1"), look("c3", -14, 0, "w1")],
      props=[FULL(0.0, 3.4, 0.0, 10.6, 9.8)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["rs_ting", 0.2, 0.4]]),
    B(GY, {"ec": [0.0, 5.0, 0]}, look=GYD, text="나는 땀이 뻘뻘 났다.",
      do=[fc("ec", "dizzy"), *shake("ec", {"torso.pitch": 3, "head.nod": -5, "arms.swing": (12, 12)}, {"torso.pitch": 6, "head.nod": -2, "arms.swing": (18, 18)}, -0.3, 7)],
      props=[P("rs_sweat", 0.0, 6.4, 4.5, name="sw", scale=1.15), FULL(0.0, 4.6, 0.6, 6.0, 6.0)],
      shots=[vshot(0, size=0.60, el=1, fov=54)],
      sfx=[["rs_drip", 0.1, 0.45], ["rs_drip", 0.7, 0.45]]),
    # 17 교장: 너, 왜 젖었지?
    B(GY, {"pr": [0.0, 5.4, 0]}, look=GYD,
      do=[pose("pr", {"rarm.swing": 86, "rarm.raise": 6, "head.nod": 6}, 0, keep=True)],
      shots=[solo(0, "pr", 0.47, -4, -2, amount=0.16)],
      sfx=[["rs_glare", 0.0, 0.35]]),
    # 18 은찬: 냉각수가 새고 있습니다! 삐빅.
    B(GY, {"ec": [0.0, 5.0, 0]}, look=GYD,
      do=[fc("ec", "scream"), fc("ec", "flustered", "w1"), pose("ec", ROBO, 0, keep=True), *ramp("ec", ROBO, ROBO2, "w1", 0.0)],
      props=[P("rs_sweat", 0.0, 6.4, 4.5, name="sw", scale=1.15), FULL(0.0, 4.6, 0.6, 6.0, 6.0)],
      shots=[vshot(0, size=0.60, el=1, fov=54)],
      sfx=[["rs_beep", "w3", 0.5]]),
    # 19 이번에도 소라가, / 수건을 던져 줬다.
    B(GY, {"nn": [0.0, 5.6, 0]}, look=GYD, text="이번에도 소라가,",
      do=[hold("nn", "rs_towel", 0), pose("nn", {"rarm.swing": 60, "rarm.raise": 20}, 0, keep=True)],
      shots=[solo(0, "nn", 0.42, 4, 1)],
      sfx=[["rs_ting", 0.0, 0.4]]),
    B(GY, {"ec": [2.4, 4.2, 15], "nn": [-2.3, 4.4, 345]}, look=GYD, text="수건을 던져 줬다.",
      do=[fc("ec", "relief"), hold("ec", "rs_towel", 0), pose("ec", {"rarm.swing": 88, "rarm.raise": -16}, 0, keep=True), look("ec", 20, 0, 0.0), pose("nn", {"rarm.swing": 70, "rarm.raise": 0}, 0, keep=True)],
      props=[FULL(0.0, 3.6, 0.0, 9.0, 8.8)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["rs_towel", 0.0, 0.5]]),
    # 20 그런데 이 학교, / 어딘가 좀 이상했다.
    B(HL, {"ec": [0.0, -2.4, 0]}, look=HLD, text="그런데 이 학교,",
      do=[stroll("ec", 0.0, 5.0, 0.6, 0.6, at=-0.4), fc("ec", "neutral")],
      props=[FULL(0.0, 2.6, 0.0, 7.2, 7.8)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["rs_step", 0.0, 0.35]]),
    B(HL, {"ec": [0.0, 5.6, 0]}, look=HLD, text="어딘가 좀 이상했다.",
      do=[fc("ec", "suspicious"), pose("ec", {"arms.swing": (24, 24)}, 0, keep=True), look("ec", 20, 0, 0.0), look("ec", -20, 0, "w1")],
      shots=[solo(0, "ec", 0.50, 4, 0)],
      sfx=[["rs_sus", 0.0, 0.4]]),
    # 21 로봇만 다니는데, / 화장실 줄이 너무 길었다.
    B(HL, {"c5": [0.0, 5.4, 0]}, look=HLD, text="로봇만 다니는데,",
      do=[*shake("c5", SQUIRM1, SQUIRM2, -0.5, 10)],
      shots=[solo(0, "c5", 0.42, -4, 1)],
      sfx=[["rs_comic", 0.0, 0.35]]),
    B(HL, {"c0": [-1.2, 0.4, 62], "c1": [2.1, 0.4, 62], "c2": [5.4, 0.4, 62], "c3": [8.7, 0.4, 62]}, look=HLD, text="화장실 줄이 너무 길었다.",
      do=[*shake("c0", SQUIRM1, SQUIRM2, -0.5, 14), *shake("c1", SQUIRM2, SQUIRM1, -0.4, 14), *shake("c2", SQUIRM1, SQUIRM2, -0.6, 14)],
      props=[FULL(2.4, 0.4, 0.0, 14.6, 10.4)],
      shots=[vshot(0, size=0.60, el=4, fov=72)],
      sfx=[["rs_step", 0.0, 0.35], ["rs_comic", "w2", 0.35]]),
    # 22 책상 서랍에서는, / 빵 부스러기가 나왔다.
    B(CL, {"ec": [0.0, 5.6, 0]}, look=CLD, text="책상 서랍에서는,",
      do=[fc("ec", "suspicious"), pose("ec", PEER, 0, keep=True), look("ec", 0, 2, 0.0)],
      shots=[solo(0, "ec", 0.47, 4, 3)],
      sfx=[["rs_crumb", 0.2, 0.45]]),
    B(CL, {}, look=CLD, text="빵 부스러기가 나왔다.",
      props=[P("rs_crumb", 0.0, 5.0, 1.9, name="cr"), mk("cv", 0.0, 5.0, 0.6, 5.4, 4.8)],
      shots=[vshot(0, size=0.58, el=30)],
      sfx=[["rs_crumb", 0.0, 0.5], ["rs_sting", "w1", 0.3]]),
    # 23 그러던 어느 날, / 무서운 방송이 나왔다.
    B(CL, {"ec": [0.0, 3.0, 0], "c0": [5.5, 0.8, 50], "c1": [-5.5, 0.8, 310]}, look=CLR, text="그러던 어느 날,",
      do=[fc("ec", "shock"), look("ec", 0, -20, 0.0), seat("c0", "s1"), seat("c1", "s4")],
      props=[FULL(0.0, 1.6, 0.0, 13.0, 11.0)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["rs_mic", 0.0, 0.45]]),
    B(CL, {}, look=CLR, text="무서운 방송이 나왔다.",
      props=[P("rs_speaker", 0.0, 5.0, 3.0, name="sk"), BIGB],
      shots=[vshot(0, size=0.58, el=0)],
      sfx=[["rs_alarm", 0.0, 0.45]]),
    # 24 교장: 우리 학교에, 인간이 숨어 있다. / 지금 당장 검사하겠다.
    B(AU, {"pr": [0.0, 5.4, 0]}, look=AUC, text="우리 학교에, 인간이 숨어 있다.",
      do=[pose("pr", FIST, 0, keep=True)],
      shots=[solo(0, "pr", 0.42, 4, -3, amount=0.14)],
      sfx=[["rs_glare", 0.0, 0.4]]),
    B(CL, {"ec": [5.0, 9.6, 0]}, look=CLR, text="지금 당장 검사하겠다.",
      do=[fc("ec", "fear"), pose("ec", SCARED, 0, keep=True)],
      shots=[solo(0, "ec", 0.44, 4, 0, amount=0.12)],
      sfx=[["rs_alarm", 0.0, 0.3]]),
    # 25 검사는 간단했다. / 기계 위에 서서, / 심장 소리가 나면 인간이다.
    B(AU, {"pr": [-2.8, 1.6, 345]}, look=AUC, text="검사는 간단했다.",
      do=[pose("pr", {"rarm.swing": 40, "rarm.raise": 40}, 0, keep=True)],
      props=[P("rs_scan", 0.6, -1.0, 0.0, name="sc"), FULL(-0.8, 0.0, 0.0, 10.0, 10.0)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["rs_scan", 0.0, 0.4]]),
    B(AU, {}, look=AUC, text="기계 위에 서서,",
      props=[P("rs_scan", 0.0, 1.0, 0.0, name="sc"), mk("cv", 0.0, 1.0, 0.0, 6.0, 6.8)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["rs_scan", 0.0, 0.45]]),
    B(AU, {}, look=AUC, text="심장 소리가 나면 인간이다.",
      props=[P("rs_scan_red", 0.0, 1.0, 0.0, name="sc"), mk("cv", 0.0, 1.0, 1.6, 4.6, 5.6)],
      shots=[vshot(0, size=0.60, el=0, fov=54)],
      sfx=[["rs_heart", 0.0, 0.5]]),
    # 26 내 심장은, / 벌써 쿵쿵 뛰고 있었다.
    B(AU, {"ec": [0.0, 5.6, 0]}, look=AUC, text="내 심장은,",
      do=[fc("ec", "fear"), pose("ec", HEARTH, 0, keep=True)],
      shots=[solo(0, "ec", 0.50, 4, 0, amount=0.14)],
      sfx=[["rs_heart_fast", 0.0, 0.45]]),
    B(AU, {}, look=AUC, text="벌써 쿵쿵 뛰고 있었다.",
      props=[P("rs_beat", 0.0, 5.0, 4.1, name="bt", scale=0.92), BIGB],
      shots=[vshot(0, size=0.56, el=0)],
      sfx=[["rs_heart_fast", 0.0, 0.5]]),
    # 27 맨 앞은, 내 짝꿍 소라였다.
    B(AU, {"nn": [2.0, 3.4, 30], "ec": [-2.6, 4.2, 320]}, look=AUC,
      do=[fc("ec", "worried"), look("ec", -14, 0, 0.0), look("nn", 0, 8, 0.0)],
      props=[P("rs_scan", 0.4, -2.0, 0.0, name="sc"), FULL(-0.3, 2.6, 0.0, 10.8, 9.4)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["rs_scan", 0.0, 0.35], ["rs_sting", "w2", 0.35]]),
    # 28 그런데 소라가, / 내 손을 꼭 잡았다.
    B(AU, {"nn": [0.0, 5.6, 0]}, look=AUC, text="그런데 소라가,",
      do=[look("nn", 16, 8, 0.0), pose("nn", {"arms.swing": (30, 30), "arms.raise": (-10, -10)}, 0, keep=True)],
      shots=[solo(0, "nn", 0.46, -4, 1, amount=0.12)],
      sfx=[["rs_hush", 0.0, 0.3]]),
    B(AU, {"nn": [2.25, 4.6, 12], "ec": [-2.25, 4.6, 348]}, look=AUC, text="내 손을 꼭 잡았다.",
      do=[fc("ec", "awe"), look("ec", -20, 10, 0.0), look("nn", 16, 8, 0.0), pose("nn", {"larm.swing": 22, "larm.raise": 20}, 0, keep=True), pose("ec", {"rarm.swing": 22, "rarm.raise": 20}, 0, keep=True)],
      props=[FULL(0.0, 4.2, 0.0, 10.4, 9.8)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["rs_hand", 0.1, 0.5]]),
    # 29 소라의 손은, 따뜻했다. / 그리고, 덜덜 떨고 있었다.
    B(AU, {"ec": [0.0, 5.6, 0]}, look=AUC, text="소라의 손은, 따뜻했다.",
      do=[fc("ec", "awe"), look("ec", -16, 8, 0.0)],
      shots=[solo(0, "ec", 0.54, 4, 0, amount=0.12)],
      sfx=[["rs_warm", "w2", 0.35]]),
    B(AU, {"nn": [0.0, 5.6, 0]}, look=AUC, text="그리고, 덜덜 떨고 있었다.",
      do=[*shake("nn", {"arms.swing": (52, 52), "arms.raise": (-26, -26), "torso.roll": 1.2, "head.nod": 10}, {"arms.swing": (54, 54), "arms.raise": (-28, -28), "torso.roll": -1.2, "head.nod": 10}, -0.4, 18, 0.14)],
      shots=[solo(0, "nn", 0.46, -4, 1)],
      sfx=[["rs_heart", 0.0, 0.4]]),
    # 30 그제야 알았다. / 소라도, 인간이었다.
    B(AU, {"ec": [0.0, 5.6, 0]}, look=AUC, text="그제야 알았다.",
      do=[fc("ec", "shock")],
      shots=[solo(0, "ec", 0.58, -4, 0, amount=0.18)],
      sfx=[["rs_truth", 0.0, 0.5]]),
    B(AU, {"nn": [0.0, 4.6, 0]}, look=AUC, text="소라도, 인간이었다.",
      do=[look("nn", 0, 10, 0.0), pose("nn", {"arms.swing": (52, 52), "arms.raise": (-26, -26)}, 0, keep=True)],
      props=[P("rs_beat", 0.0, 2.6, 6.7, name="bt", scale=0.7), FULL(0.0, 4.0, 0.0, 6.4, 8.0)],
      shots=[vshot(0, size=0.60, el=2, fov=54)],
      sfx=[["rs_heart", 0.0, 0.5]]),
    # 31 소라가 들키면, / 이 학교에서 쫓겨난다.
    B(AU, {"pr": [2.4, 3.4, 30], "nn": [-2.4, 4.4, 330]}, look=AUC, text="소라가 들키면,",
      do=[pose("pr", {"larm.swing": 80, "larm.raise": 4, "torso.pitch": 8}, 0, keep=True), look("nn", -10, 10, 0.0), pose("nn", {"arms.swing": (52, 52), "arms.raise": (-26, -26)}, 0, keep=True)],
      props=[FULL(0.0, 3.2, 0.0, 10.6, 10.3)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["rs_glare", 0.0, 0.4]]),
    B(GT, {"nn": [0.0, -4.4, 0]}, look=GTE, text="이 학교에서 쫓겨난다.",
      do=[stroll("nn", 0.0, 3.6, 0.45, 0.45, at=-0.5), look("nn", 0, 18, 0.0)],
      props=[SIGN(), FULL(0.0, 0.4, 0.0, 9.0, 9.4)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["rs_city", 0.0, 0.3], ["rs_step", 0.0, 0.25]]),
    # 32 나는, 앞으로 뛰어나갔다.
    B(AU, {"ec": [0.0, -5.0, 0], "c0": [3.9, 0.2, 20], "c1": [-3.9, 0.2, 340]}, look=AUC,
      do=[run("ec", 0.0, 5.4, at=-0.5), fc("ec", "determined"), look("c0", 20, 0, 0.3), look("c1", -20, 0, 0.3)],
      props=[FULL(0.0, 2.6, 0.0, 10.4, 9.0)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["rs_run", 0.0, 0.5], ["rs_whoosh", 0.0, 0.4]]),
    # 33 은찬: 잠깐만요! / 인간은, 저예요!
    B(AU, {"ec": [0.0, 5.6, 0]}, look=AUC, text="잠깐만요.",
      do=[fc("ec", "scream"), pose("ec", {"arms.swing": (24, 24), "arms.raise": (72, 72)}, 0, keep=True)],
      shots=[solo(0, "ec", 0.42, 4, 0, amount=0.14)],
      sfx=[["rs_sting", 0.0, 0.4]]),
    B(AU, {"ec": [0.0, 5.6, 0]}, look=AUC, text="인간은, 저예요.",
      do=[fc("ec", "determined"), pose("ec", HEARTH, 0, keep=True), fc("ec", "scream", "w1")],
      shots=[solo(0, "ec", 0.52, -4, 0, amount=0.16)],
      sfx=[["rs_heart", 0.0, 0.35]]),
    # 34 나는 로봇 머리를 벗었다. / 강당이 조용해졌다.
    B(AU, {"ec": [0.0, 5.4, 0], "ex": [0.0, 5.4, 0]}, look=AUC, text="나는 로봇 머리를 벗었다.",
      do=[fc("ec", "determined"), *takeoff("ec", "ex", "w2", "calm_sad", 0.2)],
      props=[FULL(0.0, 5.0, 0.0, 6.4, 7.0)],
      shots=[vshot(0, size=0.60, el=2, fov=54)],
      sfx=[["rs_off", "w2+0.2", 0.55]]),
    B(AU, {"c0": [4.3, 1.6, 10], "c1": [-4.3, 1.6, 350], "c2": [2.3, -1.6, 0], "c3": [-2.3, -1.6, 0], "nn": [0.0, 3.0, 0]}, look=AUC, text="강당이 조용해졌다.",
      do=[pose(w, FROZEN, 0, keep=True) for w in ("c0", "c1", "c2", "c3", "nn")],
      props=[FULL(0.0, 2.0, 0.0, 12.0, 10.8)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["rs_hush", 0.0, 0.45]]),
    # 35 이제 끝이구나. / 그때, 소라가 내 옆에 섰다.
    B(AU, {"ex": [0.0, 5.6, 0]}, look=AUC, text="이제 끝이구나.",
      do=[*off("ex", "ec", "teary"), look("ex", 0, 12, 0.0)],
      shots=[solo(0, "ex", 0.43, 4, 1, amount=0.12)],
      sfx=[["rs_hush", 0.0, 0.3]]),
    B(AU, {"ex": [1.5, 4.4, 10], "nn": [-6.8, 3.2, 270]}, look=AUC, text="그때, 소라가 내 옆에 섰다.",
      do=[*off("ex", "ec", "teary"), fc("ex", "shock", "w3"), look("ex", 30, 0, "w1"), {**stroll("nn", -2.8, 4.4, 0.6, 0.6, at=-0.2), "stop": True}],
      props=[FULL(-0.1, 3.8, 0.0, 11.0, 10.2)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["rs_step", 0.0, 0.4]]),
    # 36 소라: 저도, 인간이에요.
    B(AU, {"nn": [0.0, 5.4, 0], "nx": [0.0, 5.4, 0]}, look=AUC,
      do=[*takeoff("nn", "nx", "w0", "tearsmile", 0.35)],
      props=[FULL(0.0, 5.0, 0.0, 7.0, 7.4)],
      shots=[vshot(0, size=0.62, el=2, fov=54)],
      sfx=[["rs_off", 0.35, 0.55], ["rs_warm", "w1", 0.35]]),
    # 37 친구: 어? 나도 인간인데?
    B(AU, {"c0": [0.0, 5.4, 0], "x0": [0.0, 5.4, 0]}, look=AUC,
      do=[*takeoff("c0", "x0", "w1", "awe", 0.0)],
      props=[FULL(0.0, 5.0, 0.0, 7.0, 7.4)],
      shots=[vshot(0, size=0.62, el=2, fov=54)],
      sfx=[["rs_off", "w1", 0.55], ["rs_comic", "w1", 0.35]]),
    # 38 한 명, 두 명, 세 명. / 모두 로봇 머리를 벗기 시작했다.
    B(AU, {"c1": [4.3, 2.4, 10], "x1": [4.3, 2.4, 10], "c2": [-0.1, 4.2, 0], "x2": [-0.1, 4.2, 0], "c3": [-4.5, 2.4, 350], "x3": [-4.5, 2.4, 350]}, look=AUC, text="한 명, 두 명, 세 명.",
      do=[*takeoff("c1", "x1", "w0", "smile", 0.1), *takeoff("c2", "x2", "w2", "laugh", 0.1), *takeoff("c3", "x3", "w4", "relief", 0.1)],
      props=[FULL(0.7, 3.4, 0.0, 13.6, 12.4)],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["rs_off", 0.1, 0.5], ["rs_off", "w2+0.1", 0.5], ["rs_off", "w4+0.1", 0.5]]),
    B(AU, {"x0": [5.0, 0.4, 10], "x1": [-5.0, 0.4, 350], "c4": [2.4, 3.6, 0], "x4": [2.4, 3.6, 0], "c5": [-2.4, 3.6, 0], "x5": [-2.4, 3.6, 0]}, look=AUW, text="모두 로봇 머리를 벗기 시작했다.",
      do=[fc("x0", "laugh"), fc("x1", "awe"), pose("x0", SIDE_UP, 0, keep=True), *takeoff("c4", "x4", "w1", "cheer", 0.0), *takeoff("c5", "x5", "w3", "smile", 0.0)],
      props=[FULL(0.3, 2.8, 0.0, 13.2, 12.0)],
      shots=[vshot(0, size=0.60, el=4, fov=62)],
      sfx=[["rs_offs", 0.0, 0.5]]),
    # 39 우리 반은, 전부 인간이었다!
    B(AU, {"ex": [2.3, 4.6, 0], "nx": [-2.3, 4.6, 0], "x0": [5.2, 1.2, 10], "x1": [-5.2, 1.2, 350], "x2": [2.4, -2.0, 0], "x3": [-2.4, -2.0, 0]}, look=AUW,
      do=[*fcs("cheer", "ex", "x0", "x2"), *fcs("laugh", "nx", "x1", "x3"), pose("x0", SIDE_UP, 0, keep=True), pose("x3", SIDE_UP, 0, keep=True), pose("x2", SIDE_UP, 0, keep=True)],
      props=[P("rs_confetti", 0.0, 1.0, 0.0, name="cf"), FULL(0.0, 2.6, 0.0, 12.6, 11.0)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["rs_win", 0.0, 0.5]]),
    # 40 다들 자기만 인간인 줄 알고, / 숨어 있었던 거다.
    B(AU, {"x4": [2.6, 4.4, 25], "x5": [-2.6, 4.4, 335]}, look=AUW, text="다들 자기만 인간인 줄 알고,",
      do=[fc("x4", "flustered"), fc("x5", "awe"), look("x4", 16, 0, 0.0), look("x5", -16, 0, 0.0), pose("x4", SHRUG_S, 0, keep=True), fc("x5", "laugh", "w3")],
      shots=[duo(0, ["x4", "x5"], 0.33, 0, 3)],
      sfx=[["rs_comic", 0.0, 0.35]]),
    B(AU, {"ex": [2.2, 4.4, 25], "nx": [-2.2, 4.4, 335]}, look=AUW, text="숨어 있었던 거다.",
      do=[fc("ex", "laugh"), fc("nx", "laugh"), look("ex", 14, 0, 0.0), look("nx", -14, 0, 0.0)],
      shots=[duo(0, ["ex", "nx"], 0.33, 0, 3)],
      sfx=[["rs_warm", 0.0, 0.4]]),
    # 41 은찬: 교장 선생님, 이제 우리 다 쫓겨나요?
    B(AU, {"ex": [0.0, 5.6, 0]}, look=AUW,
      do=[fc("ex", "worried"), look("ex", 0, -10, 0.0)],
      shots=[solo(0, "ex", 0.52, 4, 0, amount=0.12)],
      sfx=[["rs_hush", 0.0, 0.25]]),
    # 42 교장 선생님은 한참 말이 없더니, / 자기 머리를 잡았다.
    B(AU, {"pr": [0.0, 5.0, 0]}, look=AUC, text="교장 선생님은 한참 말이 없더니,",
      do=[look("pr", 0, 10, 0.0)],
      shots=[solo(0, "pr", 0.42, -4, 0, amount=0.12)],
      sfx=[["rs_hush", 0.0, 0.35]]),
    B(AU, {"pr": [0.0, 5.0, 0]}, look=AUC, text="자기 머리를 잡았다.",
      do=[pose("pr", {"arms.swing": (30, 30)}, 0, keep=True), *ramp("pr", {"arms.swing": (30, 30)}, HEADH, "w0", 0.0, n=8)],
      props=[FULL(0.0, 4.6, 0.0, 7.0, 7.6)],
      shots=[vshot(0, size=0.60, el=1, fov=54)],
      sfx=[["rs_sus", 0.0, 0.35]]),
    # 43 교장: 사실은, 나도 인간이란다. / 들킬까 봐, 더 무섭게 굴었지.
    B(AU, {"pr": [0.0, 5.0, 0], "px": [0.0, 5.0, 0]}, look=AUW, text="사실은, 나도 인간이란다.",
      do=[*takeoff("pr", "px", "w0", "smile", 0.35)],
      props=[FULL(0.0, 4.6, 0.0, 7.0, 7.6)],
      shots=[vshot(0, size=0.60, el=1, fov=54)],
      sfx=[["rs_off", 0.35, 0.55], ["rs_truth", "w1", 0.3]]),
    B(AU, {"px": [0.0, 5.4, 0]}, look=AUW, text="들킬까 봐, 더 무섭게 굴었지.",
      do=[*off("px", "pr", "flustered"), fc("px", "tearsmile", "w2")],
      shots=[solo(0, "px", 0.41, -4, 0)],
      sfx=[["rs_warm", 0.0, 0.35]]),
    # 44 은찬: 네? 그럼 진짜 로봇은, 누구예요?
    B(AU, {"ex": [2.2, 4.4, 10], "nx": [-2.2, 4.4, 350]}, look=AUW,
      do=[fc("ex", "shock"), fc("nx", "awe"), pose("ex", SHRUG_S, "w1", keep=True), look("ex", -22, 0, "w1"), look("nx", 22, 0, "w1")],
      shots=[duo(0, ["ex", "nx"], 0.30, 0, 3, amount=0.05)],
      sfx=[["rs_comic", 0.0, 0.4]]),
    # 45 그때 구석에서, / 청소하던 로봇이 손을 들었다.
    B(AU, {}, look=AUW, text="그때 구석에서,",
      props=[P("rs_clean_go", 0.0, 4.0, 0.0, name="cg", scale=1.5), mk("cv", 0.0, 4.0, 0.0, 6.4, 6.6)],
      shots=[vshot(0, size=0.60, el=5, fov=54)],
      sfx=[["rs_clean", 0.0, 0.5]]),
    B(AU, {}, look=AUW, text="청소하던 로봇이 손을 들었다.",
      props=[P("rs_clean_up", 0.0, 4.6, 0.0, name="cu", scale=1.7, delay="w2"), mk("cv", 0.0, 4.6, 0.0, 5.6, 6.0)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["rs_pop", "w3", 0.45]]),
    # 46 청소 로봇: 저 하나뿐입니다. 삐빅.
    B(AU, {}, look=AUW,
      props=[P("rs_clean", 0.0, 5.0, 0.4, name="cl", scale=1.7), mk("cv", 0.0, 5.0, 0.0, 5.0, 5.2)],
      shots=[vshot(0, size=0.60, el=2, fov=54)],
      sfx=[["rs_beep", "w2", 0.55]]),
    # 47 그날 우리는, 학교 규칙을 바꿨다. / 누구나 올 수 있는 학교로.
    B(GT, {"eu": [2.1, 4.0, 10], "nu": [-2.1, 4.0, 350], "x0": [5.0, 0.4, 10], "x3": [-5.0, 0.4, 350]}, look=GTD, text="그날 우리는, 학교 규칙을 바꿨다.",
      do=[fc("eu", "cheer"), fc("nu", "laugh"), *fcs("smile", "x0", "x3"), *ramp("eu", {}, WAVEH2, "w1", 0.0), pose("nu", {"larm.swing": 14, "larm.raise": 84}, 0, keep=True)],
      props=[SIGNN(), FULL(0.0, 0.0, 0.0, 12.6, 12.0)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["rs_morning", 0.0, 0.35], ["rs_bell", 0.0, 0.3]]),
    B(GT, {}, look=GTD, text="누구나 올 수 있는 학교로.",
      props=[SIGNN(), mk("cv", 0.0, -2.7, 3.4, 8.8, 7.4)],
      shots=[vshot(0, size=0.56, el=0)],
      sfx=[["rs_win", 0.0, 0.4]]),
    # 48 이제는 다 같이, / 진짜 밥을 먹는다.
    B(CF, {"eu": [2.75, -0.6, 0], "nu": [-2.75, -0.6, 0], "x2": [0.0, -2.3, 0], "x1": [5.2, -2.3, 0], "x5": [-5.2, -2.3, 0]}, look=CFR, text="이제는 다 같이,",
      do=[seat("eu", "t1", -4.0), seat("nu", "t2", -4.0), fc("eu", "laugh"), fc("nu", "smile"), *fcs("cheer", "x1", "x2", "x5"), hold("eu", "rs_spoon", 0), pose("eu", {"rarm.swing": 78, "rarm.raise": 6, "larm.swing": 26, "larm.raise": 2}, 0, keep=True),
          pose("nu", {"arms.swing": (26, 26), "arms.raise": (2, 6)}, 0, keep=True)],
      props=[P("rs_lunch", 1.75, 1.25, 2.69, name="l1", scale=0.62), P("rs_lunch", -1.75, 1.25, 2.69, name="l2", scale=0.62), FULL(0.0, 0.6, 1.3, 10.6, 7.2)],
      shots=[vshot(0, size=0.60, el=13, fov=56)],
      sfx=[["rs_lunch", 0.0, 0.45]]),
    B(CF, {}, look=CFR, text="진짜 밥을 먹는다.",
      props=[P("rs_lunch", 0.0, 1.1, 2.69, name="ln"), mk("cv", 0.0, 1.1, 1.2, 5.6, 4.8)],
      shots=[vshot(0, size=0.58, el=16)],
      sfx=[["rs_lunch", 0.0, 0.5]]),
    # 49 그리고 오늘, / 새 친구가 우리 반에 왔다.
    B(CL, {"eu": [2.1, 7.6, 20], "nu": [-2.1, 7.6, 340]}, look=CLD, text="그리고 오늘,",
      do=[fc("eu", "excited"), fc("nu", "excited"), look("eu", 10, 0, 0.0), look("nu", -10, 0, 0.0)],
      shots=[duo(0, ["eu", "nu"], 0.33, 0, 3)],
      sfx=[["rs_bell", 0.0, 0.4]]),
    B(CL, {}, look=CLD, text="새 친구가 우리 반에 왔다.",
      props=[P("rs_clean_hum", 0.0, 1.0, 0.0, name="ch", scale=1.5), mk("cv", 0.0, 1.0, 0.0, 7.0, 7.2)],
      shots=[vshot(0, size=0.60, el=5, fov=54)],
      sfx=[["rs_step", 0.0, 0.35], ["rs_ting", "w3", 0.4]]),
    # 50 청소 로봇: 안녕하세요. 저는 인간입니다. / 에취.
    B(CL, {}, look=CLD, text="안녕하세요. 저는 인간입니다.",
      props=[P("rs_clean_hum", 0.0, 5.0, 0.4, name="ch", scale=1.6), mk("cv", 0.0, 5.0, 0.0, 5.0, 5.4)],
      shots=[vshot(0, size=0.60, el=2, fov=54)],
      sfx=[["rs_comic", "w1", 0.35]]),
    B(CL, {}, look=CLD, text="에취.",
      props=[P("rs_clean_achoo", 0.0, 5.0, 0.4, name="ch", scale=1.6), mk("cv", 0.0, 5.0, 0.0, 5.0, 5.4)],
      shots=[vshot(0, size=0.60, el=2, fov=54)],
      sfx=[["rs_achoo", 0.1, 0.5]]),
    # 51 은찬: 괜찮아. / 여기서는, 로봇이어도 돼!
    B(CL, {"eu": [0.0, 5.6, 0]}, look=CLD, text="괜찮아.",
      do=[fc("eu", "laugh")],
      shots=[solo(0, "eu", 0.52, 4, 0, amount=0.12)],
      sfx=[["rs_warm", 0.0, 0.35]]),
    B(CL, {"eu": [2.9, 7.4, 15], "nu": [-2.9, 7.4, 345], "x2": [2.5, 1.6, 10], "x4": [-2.5, 1.6, 350]}, look=CLD, text="여기서는, 로봇이어도 돼.",
      do=[fc("eu", "cheer"), fc("nu", "laugh"), *fcs("smile", "x2", "x4"), *ramp("eu", {}, SIDE_UP, "w1", 0.0), *ramp("nu", {}, SIDE_UP, "w1", 0.1), pose("x2", SIDE_UP, 0, keep=True), pose("x4", SIDE_UP, 0, keep=True)],
      props=[P("rs_clean_hum", 0.0, 7.2, 0.0, name="ch", scale=1.2), P("rs_confetti", 0.0, 4.0, 0.0, name="cf"), FULL(0.0, 6.4, 0.0, 11.4, 10.0)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["rs_win", 0.0, 0.5], ["rs_bell", 0.4, 0.3]]),
]
