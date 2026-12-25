# -*- coding: utf-8 -*-
# 35편 장면 연출 (build_clip.py 가 exec 로 읽음). 버튼은 lg_room 뒷벽 (0, -6), 가운데 높이 z 4.0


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

BTNZ = 4.0                                                                                # 벽 버튼 가운데 높이
HAND0 = {"rarm.swing": 30, "rarm.raise": 0}
PUSH = {"rarm.swing": 90, "rarm.raise": 2, "torso.pitch": 5}
TAKEOFF = {"arms.swing": (150, 150), "arms.raise": (-10, -10), "head.nod": 6}
RPS_A = {"rarm.swing": 112, "rarm.raise": 6, "larm.swing": 10}
RPS_B = {"rarm.swing": 76, "rarm.raise": 2, "larm.swing": 10, "torso.pitch": 4}
TUG0 = {"rarm.swing": 40, "rarm.raise": 30}
TUG1 = {"rarm.swing": 34, "rarm.raise": 44}
ARMSUP = {"arms.swing": (14, 14), "arms.raise": (104, 104), "head.nod": -4}
BTN = lambda p="lg_btn", **kw: P(p, 0.0, -5.86, BTNZ, name="bt", scale=1.5, **kw)
BWALL = lambda w=7.0, h=7.6, z=-0.1, x=0.6: FULL(x, -4.6, z, w, h)
BIGB = mk("cv", 0.0, 5.0, 1.0, 5.6, 4.6)
ZR = mk("cv", 0.0, 4.6, 1.4, 5.2, 4.8)

BEATS = [
    # 1a 게임을, 끄려고 했다.
    B(AL, {"hs": [0.0, 5.8, 0]}, look=AN, text="게임을, 그만하려고 했다.",
      do=[fc("hs", "relief"), fc("hs", "neutral", "w1"), *ramp("hs", {}, {"rarm.swing": 78, "rarm.raise": -4}, "w1", 0.0)],
      shots=[solo(0, "hs", 0.46, 4, 0, amount=0.12)],
      sfx=[["lg_city", 0.0, 0.4], ["lg_menu", "w2", 0.5]]),
    # 1b 그런데 로그아웃 버튼이, 없었다.
    B(AL, {}, look=AN, text="그런데 로그아웃 버튼이, 없었다.",
      props=[P("lg_menu", 0.0, 5.0, 2.9, name="mn", scale=0.92), mk("cv", 0.0, 5.0, 0.4, 5.8, 6.2)],
      shots=[vshot(0, size=0.60, el=0)],
      sfx=[["lg_city", 0.0, 0.3], ["lg_deny", "w3", 0.5]]),
    # 2a 헤드셋을 벗고 보니,
    B(RM, {"jh": [0.0, 5.8, 0]}, look=RN, text="헤드셋을 벗고 보니,",
      do=[pose("jh", {"arms.swing": (60, 60), "arms.raise": (-20, -20)}, 0, keep=True), *ramp("jh", {"arms.swing": (60, 60), "arms.raise": (-20, -20)}, {}, "w1", 0.0), fc("jh", "sleep"), fc("jh", "awe", "w2")],
      shots=[solo(0, "jh", 0.47, 5, 0, amount=0.12)],
      sfx=[["lg_off", 0.0, 0.55]]),
    # 2b 버튼은, 진짜 내 방 벽에, 있었다.
    B(RM, {"jh": [2.9, -2.4, 192]}, look=RN, text="버튼은, 진짜 내 방 벽에, 있었다.",
      do=[pose("jh", {"arms.swing": (12, 12), "arms.raise": (0, 0)}, 0, keep=True)],
      props=[BTN(), BWALL()],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["lg_ting", 0.1, 0.5], ["lg_sting", "w2", 0.4]]),
    # 3 지한: 어? 이게 왜, 여기 있어?
    B(RM, {"jh": [0.0, 5.8, 0]}, look=RN,
      do=[fc("jh", "shock"), pose("jh", SHRUG_S, 0, keep=True), fc("jh", "flustered", "w2")],
      shots=[solo(0, "jh", 0.51, -4, 0)],
      sfx=[["lg_comic", 0.0, 0.4]]),
    # 4 나는, 버튼을, 꾹 눌러 봤다.
    B(RM, {}, look=RN,
      props=[P("lg_btn_press", 0.0, 5.0, 3.4, name="bp", scale=0.72, delay="w2"), BIGB],
      shots=[vshot(0, size=0.58, el=0)],
      sfx=[["lg_press", "w2+0.2", 0.6], ["lg_hum", 0.0, 0.3]]),
    # 5a 제로: 접속을, 끊을 수 없습니다.
    B(RM, {"jh": [0.0, 5.8, 0]}, look=RN, text="접속을, 끊을 수 없습니다.",
      do=[fc("jh", "shock"), look("jh", 0, -8, 0.0), fc("jh", "worried", "w2")],
      shots=[solo(0, "jh", 0.53, 5, 0, amount=0.12)],
      sfx=[["lg_deny", 0.0, 0.5]]),
    # 5b 남은 퀘스트, 하나.
    B(RM, {}, look=RN, text="남은 퀘스트는, 하나.",
      props=[P("lg_quest", 0.0, 5.0, 3.7, name="qs", scale=0.78), BIGB],
      shots=[vshot(0, size=0.56, el=0)],
      sfx=[["lg_quest", 0.0, 0.5]]),
    # 6 지한: 무슨 소리야. 나, 벌써 게임 껐는데?
    B(RM, {"jh": [0.0, 5.8, 0]}, look=RN,
      do=[fc("jh", "flustered"), *ramp("jh", {}, OPENW, "w2", -0.1), fc("jh", "scream", "w3")],
      shots=[solo(0, "jh", 0.46, -4, 0)],
      sfx=[["lg_comic", "w3", 0.35]]),
    # 7a 내 이름은 지한.
    B(AL, {"jh": [0.0, 5.8, 0]}, look=AN, text="내 이름은 지한.",
      do=[fc("jh", "smug"), *ramp("jh", {}, COCKY, "w1", -0.1), fc("jh", "wink", "w2")],
      shots=[solo(0, "jh", 0.47, 5, -3, amount=0.12)],
      sfx=[["lg_city", 0.0, 0.35], ["lg_ting", "w2", 0.45]]),
    # 7b 달리기도,
    B(AL, {"jh": [1.1, -2.6, 0], "c0": [-2.1, 2.0, 0]}, look=AN, text="달리기도,",
      do=[run("jh", 1.2, 6.4, at=-0.6), run("c0", -2.1, 4.4, at=-0.6), fc("jh", "cheer"), fc("c0", "scream")],
      props=[FULL(0.0, 5.0, 0.0, 7.0, 7.4)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["lg_dash", 0.0, 0.5], ["lg_run", 0.0, 0.4]]),
    # 7c 가위바위보도,
    B(AL, {"jh": [2.0, 4.8, 30], "c0": [-2.2, 4.4, 330]}, look=AN, text="가위바위보도,",
      do=[fc("jh", "excited"), fc("c0", "grit"), pose("jh", RPS_A, 0, keep=True), pose("c0", RPS_A, 0, keep=True), *ramp("jh", RPS_A, RPS_B, 0.15, 0.0), *ramp("c0", RPS_A, RPS_B, 0.15, 0.0), fc("jh", "cheer", 0.7), fc("c0", "cry", 0.7)],
      shots=[duo(0, ["jh", "c0"], 0.35, 0, 3)],
      sfx=[["lg_pop", 0.5, 0.45], ["lg_comic", 0.7, 0.4]]),
    # 7d 져 본 적이 없다.
    B(AL, {"jh": [0.0, 5.6, 0]}, look=AN, text="져 본 적이 없다.",
      do=[hold("jh", "lg_trophy", 0), fc("jh", "laugh"), pose("jh", {"rarm.swing": 20, "rarm.raise": 104, "larm.swing": -12, "larm.raise": 34, "torso.pitch": -4}, 0, keep=True)],
      props=[P("lg_confetti", 0.0, 3.6, 0.0, name="cf")],
      shots=[solo(0, "jh", 0.41, -4, 0, fov=54)],
      sfx=[["lg_win", 0.0, 0.5]]),
    # 8a 그런데 그날부터,
    B(AL, {"jh": [0.0, -2.0, 0]}, look=AN, text="그런데 그날부터,",
      do=[stroll("jh", 0.0, 4.6, 0.6, 0.6, at=-0.4), fc("jh", "worried")],
      props=[FULL(0.0, 2.6, 0.0, 7.0, 7.6)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["lg_city", 0.0, 0.35], ["lg_sus", "w1", 0.4]]),
    # 8b 이상한 게, 보이기 시작했다.
    B(AL, {"jh": [0.0, 5.8, 0]}, look=AN, text="이상한 게, 보이기 시작했다.",
      do=[fc("jh", "suspicious"), look("jh", 24, 0, 0.0), look("jh", -24, 0, "w2")],
      shots=[solo(0, "jh", 0.53, 4, 0)],
      sfx=[["lg_hum", 0.0, 0.4]]),
    # 9a 골목 고양이는, 매일 같은 자리에서,
    B(AL, {}, look=AN, text="골목 고양이는, 매일 같은 자리에서,",
      props=[P("lg_cat", 1.6, 5.0, 0.0, name="ct", scale=1.3, delay="w2"), mk("cv", 0.0, 5.0, 0.0, 5.4, 4.8)],
      shots=[vshot(0, size=0.52, el=6)],
      sfx=[["lg_city", 0.0, 0.3], ["lg_trip", "w3", 0.5]]),
    # 9b 똑같이 넘어졌다.
    B(AL, {"jh": [1.9, 3.4, 30]}, look=AN, text="똑같이 넘어졌다.",
      do=[fc("jh", "suspicious"), look("jh", 14, 14, 0.0), pose("jh", THINK, 0, keep=True)],
      props=[P("lg_cat", -0.5, 4.6, 0.0, name="ct"), FULL(-0.1, 4.0, 0.0, 7.4, 7.0)],
      shots=[vshot(0, size=0.56, el=6, fov=54)],
      sfx=[["lg_trip", 0.6, 0.5], ["lg_comic", 1.0, 0.35]]),
    # 10a 국숫집 아주머니는,
    B(AL, {"nd": [-3.0, -1.0, 0]}, look=AN, text="국숫집 아주머니는,",
      do=[fc("nd", "smile"), hold("nd", "lg_ladle", 0), pose("nd", {"rarm.swing": 70, "rarm.raise": 10}, 0, keep=True)],
      props=[FULL(-3.0, -0.4, 0.4, 6.4, 6.8)],
      shots=[vshot(0, size=0.58, el=2, fov=54)],
      sfx=[["lg_boil", 0.0, 0.5]]),
    # 10b 매일, 같은 말만 했다.
    B(AL, {}, look=AN, text="매일, 같은 말만 했다.",
      props=[P("lg_bowl", 0.0, 5.0, 1.6, name="bw", scale=0.95), mk("cv", 0.0, 5.0, 0.6, 5.0, 4.4)],
      shots=[vshot(0, size=0.54, el=10)],
      sfx=[["lg_boil", 0.0, 0.45], ["lg_sus", "w1", 0.3]]),
    # 11 아주머니: 밥은, 먹었니?
    B(AL, {"nd": [0.0, 5.8, 0]}, look=AN,
      do=[fc("nd", "smile"), pose("nd", {"head.tilt": 6, "arms.swing": (30, 30), "arms.raise": (-8, -8)}, 0, keep=True)],
      shots=[solo(0, "nd", 0.52, 4, 0, amount=0.12)],
      sfx=[["lg_soft", 0.0, 0.35], ["lg_city", 0.0, 0.25]]),
    # 12a 그리고 이 도시의 비는,
    B(AL, {"jh": [-0.9, 2.6, 0], "c1": [3.4, 0.6, 335], "c2": [1.0, -6.0, 0]}, look=AN, text="그리고 이 도시의 비는,",
      do=[fc("jh", "awe"), look("jh", 0, -22, 0.0), look("c1", 0, -18, 0.0), stroll("c2", 0.8, 2.0, 0.5, 0.55, at=-0.5)],
      props=[P("lg_rain", 0.0, 4.0, 0.0, name="rn"), FULL(0.3, 2.0, 0.0, 8.2, 8.8)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["lg_rain", 0.0, 0.5]]),
    # 12b 이상하게, 늘 따뜻했다.
    B(AL, {"jh": [0.0, 5.8, 0]}, look=AN, text="이상하게, 늘 따뜻했다.",
      do=[fc("jh", "awe"), fc("jh", "relief", "w1"), look("jh", 0, -10, 0.0), pose("jh", {"rarm.swing": 62, "rarm.raise": 24}, 0, keep=True)],
      props=[P("lg_rain", 0.0, 2.0, 0.0, name="rn")],
      shots=[solo(0, "jh", 0.47, -4, 0)],
      sfx=[["lg_rain", 0.0, 0.45], ["lg_warm", "w1", 0.4]]),
    # 13 지한: 설마. 여기도, 게임 속이야?
    B(AL, {"jh": [0.0, 5.8, 0]}, look=AN,
      do=[fc("jh", "suspicious"), fc("jh", "shock", "w1"), look("jh", 20, 0, "w1"), look("jh", -20, 0, "w2")],
      shots=[solo(0, "jh", 0.55, 4, 0, amount=0.14)],
      sfx=[["lg_truth", 0.0, 0.4]]),
    # 14a 그때, 노란 우비를 입은 꼬마가,
    B(AL, {"ru": [0.0, 6.0, 0]}, look=AN, text="그때, 노란 우비 꼬마가,",
      do=[fc("ru", "neutral"), fc("ru", "smile", "w2")],
      shots=[solo(0, "ru", 0.46, -4, 3, fov=54, amount=0.12)],
      sfx=[["lg_sting", 0.0, 0.3], ["lg_ting", "w1", 0.45]]),
    # 14b 내 소매를 잡았다.
    B(AL, {"jh": [1.75, 4.6, 15], "ru": [-1.5, 5.0, 340]}, look=AN, text="내 소매를 잡았다.",
      do=[fc("jh", "shock"), look("jh", 24, 16, 0.0), fc("ru", "smile"), look("ru", -20, -14, 0.0), pose("ru", TUG0, 0, keep=True), *ramp("ru", TUG0, TUG1, "w0", 0.0)],
      shots=[duo(0, ["jh", "ru"], 0.37, 0, 4)],
      sfx=[["lg_tug", 0.2, 0.55]]),
    # 15 루아: 드디어, 버튼이 보이는구나!
    B(AL, {"ru": [0.0, 6.0, 0]}, look=AN,
      do=[fc("ru", "sparkle"), *ramp("ru", {}, {"arms.swing": (20, 20), "arms.raise": (80, 80)}, "w0", 0.0)],
      shots=[solo(0, "ru", 0.46, 4, 3, fov=54)],
      sfx=[["lg_ting", 0.0, 0.45]]),
    # 16a 맞아.
    B(AL, {"jh": [2.4, 4.4, 25], "ru": [-1.9, 5.0, 335]}, look=AN, text="맞아.",
      do=[fc("jh", "flustered"), look("jh", 22, 12, 0.0), fc("ru", "calm_sad"), look("ru", -18, -14, 0.0), *ramp("ru", {}, {"head.nod": 10}, 0.1, 0.0)],
      shots=[duo(0, ["jh", "ru"], 0.33, 0, 4)],
      sfx=[["lg_city", 0.0, 0.25]]),
    # 16b 네 방도,
    B(RM, {}, look=RN, text="네 방도,",
      props=[BTN(), BWALL(7.4, 8.0, -0.2, 0.0)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["lg_flash", 0.0, 0.35]]),
    # 16c 저 하늘도, 전부 게임이야.
    B(AL, {"ru": [2.4, 3.0, 8], "jh": [-2.4, 3.0, 352]}, look=AN, text="저 하늘도, 전부 게임이야.",
      do=[fc("ru", "calm_sad"), *ramp("ru", {}, {"rarm.swing": 20, "rarm.raise": 118, "head.nod": -10}, "w0", 0.0), fc("jh", "awe"), look("jh", 0, -20, "w1")],
      props=[FULL(0.1, 2.0, 0.4, 9.6, 10.0)],
      shots=[vshot(0, size=0.60, el=-3, fov=58)],
      sfx=[["lg_truth", 0.0, 0.45]]),
    # 17 지한: 말도 안 돼! 난 매일, 게임을 껐어!
    B(AL, {"jh": [0.0, 5.8, 0]}, look=AN,
      do=[fc("jh", "scream"), pose("jh", {"arms.swing": (48, 48), "arms.raise": (30, 30)}, 0, keep=True), fc("jh", "grit", "w3"), fc("jh", "scream", "w4")],
      shots=[solo(0, "jh", 0.45, -4, 0, amount=0.09)],
      sfx=[["lg_heart", 0.0, 0.4]]),
    # 18a 루아: 끈 게 아니야.
    B(AL, {"ru": [0.0, 6.0, 0]}, look=AN, text="나온 게 아니야.",
      do=[fc("ru", "calm_sad"), pose("ru", {"head.tilt": 6}, 0, keep=True)],
      shots=[solo(0, "ru", 0.50, 4, 3, fov=54)],
      sfx=[["lg_hum", 0.0, 0.35]]),
    # 18b 가짜 방으로, 옮겨 간 거야.
    B(RM, {"jh": [0.0, 1.6, 0]}, look=RN, text="가짜 방으로, 옮겨 간 거야.",
      do=[fc("jh", "sleep"), fc("jh", "neutral", "w2"), pose("jh", {"arms.swing": (26, 26)}, 0, keep=True)],
      props=[P("lg_sparks", 0.0, 2.4, 0.6, name="sp"), FULL(0.0, 0.6, 0.0, 7.4, 8.4)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["lg_flash", 0.0, 0.45]]),
    # 19a 천 일 전, 게임이 고장 났다.
    B(AL, {}, look=AR, text="천 일 전, 게임이 고장 났다.",
      props=[P("lg_day", 0.0, 5.0, 3.9, name="dy"), mk("cv", 0.0, 4.6, 0.6, 6.0, 6.0)],
      shots=[vshot(0, size=0.60, el=0, fov=54)],
      sfx=[["lg_flash", 0.0, 0.4], ["lg_deny", "w3", 0.4]]),
    # 19b 모두 나갔는데,
    B(AL, {"jh": [0.0, 4.6, 0], "c1": [2.3, 1.7, 270], "c2": [-2.3, 2.2, 90], "c3": [1.0, 0.0, 180]}, look=AR, text="모두 나갔는데,",
      do=[fc("jh", "worried"), look("jh", 20, 0, 0.0), stroll("c1", 6.5, 2.9, 0.4, 0.5, at=0.1), stroll("c2", -6.5, 3.0, 0.4, 0.5, at=0.1), stroll("c3", 0.8, -7.0, 0.55, 0.6, at=-0.5)],
      props=[FULL(0.0, 2.0, 0.0, 8.0, 8.4)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["lg_run", 0.0, 0.4]]),
    # 19c 나만, 못 나갔다.
    B(AL, {"jh": [0.0, 5.8, 0]}, look=AR, text="나만, 못 나갔다.",
      do=[fc("jh", "teary"), fc("jh", "cry", "w1"), pose("jh", {**SAD, "arms.swing": (30, 30), "arms.raise": (-10, -10)}, 0, keep=True)],
      shots=[solo(0, "jh", 0.48, 4, 2, amount=0.1)],
      sfx=[["lg_tear", "w1", 0.4], ["lg_hum", 0.0, 0.3]]),
    # 20 지한: 그럼, 남은 퀘스트가, 뭔데?
    B(AL, {"jh": [0.0, 5.8, 0]}, look=AN,
      do=[fc("jh", "determined"), look("jh", -10, 8, 0.0), pose("jh", {"arms.swing": (34, 34), "arms.raise": (2, 2)}, 0, keep=True)],
      shots=[solo(0, "jh", 0.52, -5, 0)],
      sfx=[["lg_city", 0.0, 0.25], ["lg_quest", "w1", 0.3]]),
    # 21a 루아: 그건, 네가 찾아야 해.
    B(AL, {"jh": [2.4, 4.4, 25], "ru": [-1.9, 5.0, 335]}, look=AN, text="그건, 네가 찾아야 해.",
      do=[fc("jh", "worried"), look("jh", 22, 12, 0.0), fc("ru", "determined"), look("ru", -18, -14, 0.0), *ramp("ru", {}, {"larm.swing": 60, "larm.raise": 10}, "w1", 0.0)],
      shots=[duo(0, ["jh", "ru"], 0.33, 0, 4)],
      sfx=[["lg_soft", 0.0, 0.3]]),
    # 21b 내가 말하면, 소용없어.
    B(AL, {"ru": [0.0, 6.0, 0]}, look=AN, text="내가 말하면, 소용없어.",
      do=[fc("ru", "teary"), look("ru", 0, 6, 0.0)],
      shots=[solo(0, "ru", 0.52, -4, 3, fov=54, amount=0.12)],
      sfx=[["lg_sus", "w1", 0.3]]),
    # 22a 그 순간, 도시의 모든 화면이,
    B(AL, {}, look=AN, text="그 순간, 도시의 모든 화면이,",
      props=[FULL(0.0, -8.0, 2.0, 12.0, 13.0)],
      shots=[vshot(0, size=0.60, el=0, fov=58)],
      sfx=[["lg_city", 0.0, 0.4], ["lg_whoosh", "w3", 0.4]]),
    # 22b 빨갛게 변했다.
    B(AL, {}, look=AR, text="빨갛게 변했다.",
      props=[FULL(0.0, -8.0, 2.0, 12.0, 13.0)],
      shots=[vshot(0, size=0.60, el=0, fov=58)],
      sfx=[["lg_alarm", 0.0, 0.5]]),
    # 23a 제로: 잘못된 버튼 발견.
    B(RM, {}, look=RR, text="잘못된 버튼 발견.",
      props=[BTN("lg_btn_red"), FULL(0.0, -4.6, -1.0, 6.4, 6.8)],
      shots=[vshot(0, size=0.60, el=0, fov=54)],
      sfx=[["lg_alarm", 0.0, 0.45]]),
    # 23b 잠시 뒤, 삭제합니다.
    B(AL, {"jh": [2.4, 4.8, 5], "ru": [-2.1, 5.2, 355]}, look=AR, text="삭제를, 시작합니다.",
      do=[fc("jh", "shock"), look("jh", 0, -16, 0.0), fc("ru", "fear"), look("ru", 0, -16, 0.0), pose("ru", SCARED, 0, keep=True)],
      shots=[duo(0, ["jh", "ru"], 0.31, 0, 1, amount=0.06)],
      sfx=[["lg_alarm", 0.0, 0.4], ["lg_heart", 0.0, 0.4]]),
    # 24 도시의 관리자, 제로였다.
    B(AL, {}, look=AR,
      props=[P("lg_zero_red", 0.0, 3.6, 3.7, name="ze", scale=1.2), P("lg_drones", 0.0, -5.0, 0.0, name="dr"), FULL(0.0, 2.6, 1.6, 6.8, 7.4)],
      shots=[vshot(0, size=0.60, el=-6, fov=56)],
      sfx=[["lg_drones", 0.0, 0.5], ["lg_sting", "w1", 0.45]]),
    # 25 루아: 뛰어!
    B(AL, {"ru": [0.0, 6.0, 0]}, look=AR,
      do=[fc("ru", "scream"), pose("ru", {"rarm.swing": 30, "rarm.raise": 96, "larm.swing": 30, "torso.pitch": 6}, 0, keep=True)],
      shots=[solo(0, "ru", 0.48, 4, 3, fov=54, amount=0.14)],
      sfx=[["lg_whoosh", 0.0, 0.5]]),
    # 26a 우리는, 달리는 열차 위로,
    B(TR, {"jh": [1.9, -9.0, 0], "ru": [-2.0, -9.0, 0]}, look=TRR, text="우리는, 달리는 열차 위로,",
      do=[run("jh", 1.9, 4.2, at=-0.6), run("ru", -2.0, 3.6, at=-0.6), fc("jh", "grit"), fc("ru", "determined")],
      props=[P("lg_drones", 0.0, -8.0, 0.0, name="dr"), FULL(0.0, 2.0, 0.0, 8.0, 8.6)],
      shots=[vshot(0, size=0.60, el=7, fov=58)],
      sfx=[["lg_train", 0.0, 0.5], ["lg_run", 0.0, 0.45]]),
    # 26b 뛰어올랐다.
    B(TR, {"jh": [2.0, 5.0, 10], "ru": [-2.0, 5.4, 348]}, look=TRR, text="뛰어올랐다.",
      do=[fc("jh", "cheer"), fc("ru", "excited"), pose("jh", {"arms.swing": (24, 24), "arms.raise": (74, 74), "lleg.swing": 24, "rleg.swing": -14}, 0, keep=True), pose("ru", {"arms.swing": (24, 24), "arms.raise": (80, 80), "lleg.swing": -14, "rleg.swing": 24}, 0, keep=True)],
      shots=[duo(0, ["jh", "ru"], 0.35, 0, 3, amount=0.1)],
      sfx=[["lg_jump", 0.0, 0.55], ["lg_train", 0.0, 0.4]]),
    # 27a 그런데 드론은, 쏘지 않고,
    B(TR, {}, look=TRR, text="그런데 드론은, 쏘지 않고,",
      props=[P("lg_drone", 0.0, 4.6, 3.3, name="dn", scale=1.8), P("lg_drones", 0.0, -8.0, 0.0, name="dr"), mk("cv", 0.0, 4.6, 1.4, 5.4, 5.0)],
      shots=[vshot(0, size=0.56, el=0, fov=54)],
      sfx=[["lg_drones", 0.0, 0.26], ["lg_train", 0.0, 0.15]]),
    # 27b 자꾸 선물을 줬다.
    B(TR, {"jh": [0.0, 5.4, 0]}, look=TRR, text="자꾸 선물을 줬다.",
      do=[fc("jh", "flustered"), look("jh", 16, -10, 0.0), look("jh", -16, -10, "w1"), pose("jh", {"arms.swing": (52, 52), "arms.raise": (18, 18)}, 0, keep=True)],
      props=[P("lg_drone_gift", 2.5, 3.4, 3.4, name="d1"), P("lg_drone_cake", -2.6, 3.2, 3.2, name="d2")],
      shots=[solo(0, "jh", 0.36, 0, 1, fov=56)],
      sfx=[["lg_gift", 0.0, 0.5], ["lg_gift", "w1", 0.5]]),
    # 28a 제로: 왕관도, 케이크도 드립니다.
    B(TR, {"jh": [2.3, 4.4, 8], "ru": [-2.1, 5.0, 352]}, look=TRR, text="왕관도, 케이크도 드립니다.",
      do=[fc("jh", "flustered"), fc("ru", "pout"), look("jh", 0, -14, 0.0), look("ru", 0, -14, 0.0)],
      props=[P("lg_drone_crown", 2.3, 4.2, 5.4, name="d1"), P("lg_drone_cake", -2.2, 2.6, 4.2, name="d2"), FULL(0.0, 4.0, 0.0, 9.0, 9.2)],
      shots=[vshot(0, size=0.60, el=3, fov=56)],
      sfx=[["lg_gift", 0.0, 0.5], ["lg_gift", "w1", 0.5], ["lg_train", 0.0, 0.3]]),
    # 28b 그러니, 가지 마세요.
    B(TR, {}, look=TRR, text="그러니, 가지 마세요.",
      props=[P("lg_zero_sad", 0.0, 4.6, 2.5, name="ze", scale=1.1), ZR],
      shots=[vshot(0, size=0.56, el=0, fov=54)],
      sfx=[["lg_soft", 0.0, 0.45], ["lg_train", 0.0, 0.25]]),
    # 29 지한: 왜, 나를, 못 가게 해?
    B(TR, {"jh": [0.0, 5.8, 0]}, look=TS,
      do=[fc("jh", "angry"), pose("jh", FIST, 0, keep=True), fc("jh", "scream", "w2")],
      shots=[solo(0, "jh", 0.45, -4, 0, amount=0.09)],
      sfx=[["lg_train", 0.0, 0.3], ["lg_heart", 0.0, 0.35]]),
    # 30a 제로: 밖에서는, 질 수도 있습니다.
    B(TR, {}, look=TS, text="밖에서는, 질 수도 있습니다.",
      props=[P("lg_zero_sad", 0.0, 4.6, 2.5, name="ze", scale=1.1), ZR],
      shots=[vshot(0, size=0.52, el=0, fov=54)],
      sfx=[["lg_soft", 0.0, 0.2], ["lg_train", 0.0, 0.1]]),
    # 30b 아플 수도, 있습니다.
    B(TR, {"jh": [2.0, 4.6, 35]}, look=TS, text="아플 수도, 있습니다.",
      do=[fc("jh", "worried"), look("jh", 20, -8, 0.0)],
      props=[P("lg_zero_sad", -1.9, 3.8, 2.6, name="ze", yaw=340), FULL(0.0, 4.2, 0.0, 8.0, 8.0)],
      shots=[vshot(0, size=0.58, el=2, fov=54)],
      sfx=[["lg_train", 0.0, 0.2]]),
    # 31a 천 일 전, 당신이, 울었습니다.
    B(AL, {"jh": [0.0, 4.4, 0]}, look=AOFF, text="천 일 전, 당신이, 울었습니다.",
      do=[fc("jh", "cry"), pose("jh", {"arms.swing": (54, 54), "arms.raise": (-30, -30), "torso.pitch": 8, "head.nod": 2}, 0, keep=True)],
      props=[FULL(0.0, 3.4, 0.0, 7.0, 7.4)],
      shots=[vshot(0, size=0.58, el=6, fov=54)],
      sfx=[["lg_flash", 0.0, 0.45], ["lg_tear", "w3", 0.45]]),
    # 31b 그래서, 방을, 만들었습니다.
    B(RM, {"jh": [1.6, 2.6, 25]}, look=RN, text="그래서, 방을, 만들었습니다.",
      do=[fc("jh", "teary"), fc("jh", "awe", "w1"), look("jh", 14, -6, "w1")],
      props=[P("lg_zero_smile", -2.2, 0.6, 2.2, name="ze", yaw=346), P("lg_sparks", 0.0, 1.0, 1.0, name="sp"), FULL(0.0, 1.6, 0.0, 8.4, 8.4)],
      shots=[vshot(0, size=0.58, el=4, fov=56)],
      sfx=[["lg_ting", 0.0, 0.4], ["lg_warm", "w1", 0.4]]),
    # 32a 제로는, 나를 가둔 게 아니라,
    B(TR, {"jh": [0.0, 5.8, 0]}, look=TS, text="제로는, 나를 가둔 게 아니라,",
      do=[fc("jh", "awe"), fc("jh", "teary", "w3")],
      shots=[solo(0, "jh", 0.55, 4, 0, amount=0.12)],
      sfx=[["lg_truth", 0.0, 0.4]]),
    # 32b 달래고 있었다.
    B(TR, {}, look=TS, text="달래고 있었다.",
      props=[P("lg_zero", 0.0, 4.6, 2.5, name="ze", scale=1.1), ZR],
      shots=[vshot(0, size=0.60, el=0, fov=54)],
      sfx=[["lg_warm", 0.0, 0.4]]),
    # 33a 방으로 돌아온 나는,
    B(RM, {"jh": [2.6, 1.0, 186], "ru": [-2.6, 1.4, 174]}, look=RN, text="방으로 돌아온 나는,",
      do=[{**stroll("jh", 2.5, -2.0, 0.5, 0.55, at=-0.4), "stop": True}, {**stroll("ru", -2.5, -1.6, 0.5, 0.5, at=-0.4), "stop": True}],
      props=[BTN(), FULL(-0.2, -1.8, -0.4, 9.6, 9.8)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["lg_door", 0.0, 0.45]]),
    # 33b 버튼을, 가까이서 봤다.
    B(RM, {"jh": [0.0, 6.0, 0]}, look=RN, text="버튼을, 가까이서 봤다.",
      do=[fc("jh", "suspicious"), pose("jh", {**PEER, "torso.pitch": 14}, 0, keep=True), fc("jh", "shock", "w2")],
      shots=[solo(0, "jh", 0.56, -4, 0, amount=0.14)],
      sfx=[["lg_hum", 0.0, 0.4]]),
    # 34 삐뚤빼뚤한, 크레파스 글씨였다.
    B(RM, {}, look=RN,
      props=[P("lg_btn_big", 0.0, 5.0, 3.4, name="bb", scale=0.7), BIGB],
      shots=[vshot(0, size=0.66, el=0)],
      sfx=[["lg_crayon", 0.1, 0.55], ["lg_truth", "w1", 0.3]]),
    # 35a 지한: 나, 이 글씨 알아.
    B(RM, {"jh": [0.0, 5.8, 0]}, look=RN, text="나, 이 글씨 알아.",
      do=[fc("jh", "awe"), pose("jh", {"rarm.swing": 60, "rarm.raise": -26}, 0, keep=True)],
      shots=[solo(0, "jh", 0.50, 4, 0)],
      sfx=[["lg_soft", 0.0, 0.35]]),
    # 35b 내 동생, 글씨야.
    B(RM, {"jh": [0.0, 5.8, 0]}, look=RN, text="내 동생, 글씨야.",
      do=[fc("jh", "teary"), pose("jh", HEARTH, 0, keep=True)],
      shots=[solo(0, "jh", 0.58, -4, 0, amount=0.12)],
      sfx=[["lg_tear", 0.2, 0.35]]),
    # 36 지한: 너, 루아지?
    B(RM, {"jh": [2.3, 4.4, 35], "ru": [-2.1, 5.0, 325]}, look=RN,
      do=[fc("jh", "teary"), look("jh", 14, 14, 0.0), fc("ru", "shock"), fc("ru", "teary", "w1"), look("ru", -10, -16, 0.0)],
      shots=[duo(0, ["jh", "ru"], 0.36, 0, 4, amount=0.1)],
      sfx=[["lg_heart", 0.0, 0.16]]),
    # 37a 루아: 오빠.
    B(RM, {"ru": [0.0, 6.0, 0]}, look=RN, text="오빠.",
      do=[fc("ru", "teary"), fc("ru", "cry", 0.5)],
      shots=[solo(0, "ru", 0.54, 4, 3, fov=54, amount=0.14)],
      sfx=[["lg_tear", 0.3, 0.4]]),
    # 37b 이거 만드는 데, 천 일이나, 걸렸어.
    B(RM, {"ru": [0.0, 6.0, 0]}, look=RN, text="이거 만드는 데, 꼬박 천 일이, 걸렸어.",
      do=[hold("ru", "lg_crayon", 0), pose("ru", {"rarm.swing": 30, "rarm.raise": 44}, 0, keep=True), fc("ru", "tearsmile")],
      shots=[solo(0, "ru", 0.41, -4, 3, fov=54)],
      sfx=[["lg_warm", 0.0, 0.45]]),
    # 38a 그제야, 알았다.
    B(RM, {"jh": [0.0, 5.8, 0]}, look=RN, text="그제야, 알았다.",
      do=[fc("jh", "awe"), fc("jh", "teary", "w1")],
      shots=[solo(0, "jh", 0.56, 4, 0, amount=0.14)],
      sfx=[["lg_truth", 0.0, 0.45]]),
    # 38b 따뜻한 비는,
    B(AL, {}, look=AN, text="따뜻한 비는,",
      props=[P("lg_tear_drop", 0.0, 4.6, 0.0, name="td", scale=1.1), P("lg_rain", 0.0, 0.5, 0.0, name="rn"), mk("cv", 0.0, 4.6, 0.0, 5.6, 6.0)],
      shots=[vshot(0, size=0.56, el=8, fov=54)],
      sfx=[["lg_rain", 0.0, 0.45], ["lg_ting", 0.55, 0.4]]),
    # 38c 엄마의, 눈물이었다.
    B(WD, {"mo": [0.0, 5.8, 0]}, look=WDAWN, text="엄마의, 눈물이었다.",
      do=[fc("mo", "teary"), fc("mo", "cry", "w1"), look("mo", 0, 12, 0.0), pose("mo", {"arms.swing": (52, 52), "arms.raise": (-26, -26), "torso.pitch": 6}, 0, keep=True)],
      shots=[solo(0, "mo", 0.50, -4, 0, amount=0.1)],
      sfx=[["lg_flash", 0.0, 0.35], ["lg_tear", "w1", 0.4]]),
    # 39a 밥은 먹었니.
    B(AL, {"nd": [0.0, 5.8, 0]}, look=AN, text="밥은 먹었니.",
      do=[fc("nd", "smile"), pose("nd", {"head.tilt": 6, "arms.swing": (30, 30), "arms.raise": (-8, -8)}, 0, keep=True)],
      shots=[solo(0, "nd", 0.52, 4, 0)],
      sfx=[["lg_soft", 0.0, 0.4]]),
    # 39b 그건, 엄마가 매일, 내 귀에, 해 준 말이었다.
    B(WD, {"jr": [0.0, 0.0, 0], "mo": [-2.6, 1.0, 320]}, look=WDAWN, text="그건, 엄마가 매일, 내 귀에, 해 준 말이었다.",
      do=[seat("jr", "bed"), pose("jr", {"arms.swing": (34, 34), "arms.raise": (-14, -14)}, 0, keep=True), fc("jr", "sleep"), fc("mo", "tearsmile"), look("mo", -16, 14, 0.0), pose("mo", {"torso.pitch": 14, "arms.swing": (54, 54), "arms.raise": (-6, -6)}, 0, keep=True)],
      props=[FULL(-1.1, 0.8, 0.8, 7.2, 7.2)],
      shots=[vshot(0, size=0.60, el=6, fov=54)],
      sfx=[["lg_warm", 0.0, 0.45]]),
    # 40 지한: 나, 집에, 가고 싶어.
    B(RM, {"jh": [0.0, 5.8, 0]}, look=RN,
      do=[fc("jh", "teary"), fc("jh", "tearsmile", "w2"), pose("jh", HEARTH, 0, keep=True)],
      shots=[solo(0, "jh", 0.58, 4, 0, amount=0.14)],
      sfx=[["lg_heart", 0.0, 0.35], ["lg_tear", "w1", 0.35]]),
    # 41 제로: 마지막 퀘스트, 집에 가고 싶다고 말하기. 완료.
    B(RM, {}, look=RN,
      props=[P("lg_quest_ok", 0.0, 5.0, 3.8, name="qk", scale=0.78), P("lg_sparks", 0.0, 3.0, 0.8, name="sp"), BIGB],
      shots=[vshot(0, size=0.56, el=0)],
      sfx=[["lg_quest", 0.0, 0.4], ["lg_done", "w6", 0.55]]),
    # 42a 이제, 울지 않는군요.
    B(TR, {}, look=TS, text="이제, 울지 않는군요.",
      props=[P("lg_zero_sad", 0.0, 4.6, 2.5, name="ze", scale=1.1), ZR],
      shots=[vshot(0, size=0.56, el=0, fov=54)],
      sfx=[["lg_soft", 0.0, 0.4]]),
    # 42b 안녕히, 가세요.
    B(TR, {"jh": [1.9, 4.2, 28], "ru": [-0.6, 0.0, 350]}, look=TS, text="안녕히, 가세요.",
      do=[fc("jh", "tearsmile"), look("jh", 14, -8, 0.0), pose("jh", WAVEH2, 0, keep=True), fc("ru", "smile"), look("ru", -20, -14, 0.0)],
      props=[P("lg_zero_smile", -2.4, 3.2, 3.3, name="ze", yaw=342, scale=0.9), FULL(0.0, 4.0, 0.0, 9.6, 9.4)],
      shots=[vshot(0, size=0.60, el=2, fov=54)],
      sfx=[["lg_warm", 0.0, 0.45]]),
    # 43a 도시의 불이, 하나씩, 꺼졌다.
    B(TR, {}, look=TOFF, text="도시의 불이, 하나씩, 꺼졌다.",
      props=[FULL(0.0, -6.0, 1.0, 11.0, 12.0)],
      shots=[vshot(0, size=0.60, el=4, fov=58)],
      sfx=[["lg_shut", 0.0, 0.55]]),
    # 43b 나는, 버튼을 눌렀다.
    B(RM, {"jh": [2.7, -2.9, 184]}, look=ROFF, text="나는, 버튼을 눌렀다.",
      do=[pose("jh", HAND0, 0, keep=True), *ramp("jh", HAND0, PUSH, "w0", 0.2, n=8)],
      props=[BTN(), BWALL()],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["lg_press", "w2", 0.6], ["lg_wake", "w2+0.3", 0.5]]),
    # 44a 눈을 뜨자,
    B(WD, {"jr": [0.0, 0.0, 0]}, look=WDAWN, text="눈을 뜨자,",
      do=[seat("jr", "bed"), pose("jr", {"arms.swing": (34, 34), "arms.raise": (-14, -14)}, 0, keep=True), fc("jr", "sleep"), fc("jr", "neutral", 0.5), fc("jr", "awe", 0.9)],
      shots=[solo(0, "jr", 0.46, 0, 6, fov=52)],
      sfx=[["lg_wake", 0.2, 0.5]]),
    # 44b 엄마가, 내 손을, 꼭 잡고 있었다.
    B(WD, {"jr": [0.0, 0.0, 0], "mo": [-2.6, 1.0, 320]}, look=WDAWN, text="엄마가, 내 손을, 꼭 잡고 있었다.",
      do=[seat("jr", "bed"), pose("jr", {"arms.swing": (34, 34), "arms.raise": (-14, -14)}, 0, keep=True), fc("jr", "teary"), look("jr", -30, 0, 0.0), fc("mo", "tearsmile"), look("mo", -16, 10, 0.0), pose("mo", {"torso.pitch": 10, "arms.swing": (58, 58), "arms.raise": (-6, -6)}, 0, keep=True)],
      props=[FULL(-1.1, 0.8, 0.8, 7.2, 7.2)],
      shots=[vshot(0, size=0.62, el=6, fov=54)],
      sfx=[["lg_warm", 0.0, 0.45]]),
    # 45 엄마: 지한아. 밥은, 먹었니?
    B(WD, {"mo": [0.0, 5.8, 0]}, look=WDAWN,
      do=[fc("mo", "cry"), fc("mo", "tearsmile", "w1"), pose("mo", {"head.tilt": 6, "arms.swing": (40, 40), "arms.raise": (-14, -14)}, 0, keep=True)],
      shots=[solo(0, "mo", 0.54, 4, 0, amount=0.12)],
      sfx=[["lg_soft", 0.0, 0.35], ["lg_tear", "w0", 0.3]]),
    # 46a 여덟 살이던 루아는,
    B(AL, {"ru": [0.0, 6.0, 0]}, look=AN, text="여덟 살이던 루아는,",
      do=[fc("ru", "smile"), *ramp("ru", {}, WAVEH2, "w0", 0.0)],
      shots=[solo(0, "ru", 0.46, 4, 3, fov=54)],
      sfx=[["lg_flash", 0.0, 0.35]]),
    # 46b 벌써, 열한 살이었다.
    B(WD, {"r2": [0.0, 5.8, 0]}, look=WDAWN, text="벌써, 열한 살이었다.",
      do=[fc("r2", "tearsmile"), *ramp("r2", {}, WAVEH2, "w0", 0.0)],
      shots=[solo(0, "r2", 0.48, 4, 1, fov=54)],
      sfx=[["lg_ting", 0.0, 0.45]]),
    # 47a 그날 나는, 가위바위보를,
    B(RM, {"jo": [2.2, 4.4, 30], "r2": [-1.9, 4.8, 332]}, look=RREAL, text="그날 나는, 가위바위보를,",
      do=[fc("jo", "grit"), fc("r2", "excited"), pose("jo", RPS_A, 0, keep=True), pose("r2", RPS_A, 0, keep=True), *ramp("jo", RPS_A, RPS_B, "w2", 0.0), *ramp("r2", RPS_A, RPS_B, "w2", 0.0)],
      shots=[duo(0, ["jo", "r2"], 0.35, 0, 3)],
      sfx=[["lg_morning", 0.0, 0.35], ["lg_pop", "w2+0.3", 0.45]]),
    # 47b 열 번이나 졌다.
    B(RM, {"r2": [0.0, 5.8, 0]}, look=RREAL, text="열 번이나 졌다.",
      do=[fc("r2", "proud"), pose("r2", ARMSUP, 0, keep=True)],
      props=[P("lg_confetti", 0.0, 3.6, 0.0, name="cf"), P("lg_tickets", 3.0, -1.0, 0.0, name="tk", yaw=10)],
      shots=[solo(0, "r2", 0.43, 4, 1, fov=54)],
      sfx=[["lg_win", 0.0, 0.45]]),
    # 47c 그런데, 자꾸 웃었다.
    B(RM, {"jo": [0.0, 5.8, 0]}, look=RREAL, text="그런데, 자꾸 웃었다.",
      do=[fc("jo", "pout"), fc("jo", "laugh", "w1"), *ramp("jo", {}, {"torso.pitch": -6, "head.nod": -8, "arms.swing": (40, 40), "arms.raise": (-20, -20)}, "w1", 0.0)],
      shots=[solo(0, "jo", 0.50, -4, 0)],
      sfx=[["lg_warm", "w1", 0.4], ["lg_morning", 0.0, 0.3]]),
    # 48 지한: 한 판만, 더!
    B(RM, {"jo": [0.0, 5.8, 0]}, look=RREAL,
      do=[fc("jo", "excited"), pose("jo", {"rarm.swing": 88, "rarm.raise": 4, "torso.pitch": 6}, 0, keep=True)],
      shots=[solo(0, "jo", 0.50, 5, 0, amount=0.14)],
      sfx=[["lg_comic", 0.0, 0.35]]),
    # 49 지금도 내 방 벽에는, 버튼이, 하나 있다.
    B(RM, {"jo": [2.9, -2.4, 192]}, look=RREAL,
      do=[pose("jo", {"arms.swing": (10, 10), "arms.raise": (0, 0)}, 0, keep=True)],
      props=[BTN("lg_btn_paper"), BWALL()],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["lg_morning", 0.0, 0.4], ["lg_ting", "w4", 0.4]]),
    # 50 꾹 누르면, 소리가 난다.
    B(RM, {"jo": [2.7, -2.9, 184]}, look=RREAL,
      do=[pose("jo", HAND0, 0, keep=True), *ramp("jo", HAND0, PUSH, 0.1, 0.0, n=8)],
      props=[BTN("lg_btn_paper"), BWALL()],
      shots=[vshot(0, size=0.60, el=3, fov=54)],
      sfx=[["lg_paper", 0.6, 0.55]]),
    # 51 루아: 오빠! 밥 먹어!
    B(RM, {"r2": [0.0, 5.8, 0]}, look=RREAL,
      do=[fc("r2", "cheer"), hold("r2", "lg_bowl_h", 0), pose("r2", {"arms.swing": (62, 62), "arms.raise": (-8, -8)}, 0, keep=True)],
      shots=[solo(0, "r2", 0.47, -4, 2, fov=54, amount=0.12)],
      sfx=[["lg_door", 0.0, 0.4]]),
    # 52a 지한: 응!
    B(RM, {"jo": [0.0, 5.8, 0]}, look=RREAL, text="응.",
      do=[fc("jo", "cheer")],
      shots=[solo(0, "jo", 0.54, 4, 0, amount=0.14)],
      sfx=[["lg_ting", 0.0, 0.35]]),
    # 52b 지금, 로그아웃!
    B(RM, {"jo": [2.0, 4.0, 12], "r2": [-2.0, 4.2, 348]}, look=RREAL, text="지금, 로그아웃.",
      do=[fc("jo", "laugh"), fc("r2", "laugh"), *ramp("jo", {}, {"rarm.swing": 14, "rarm.raise": 112, "head.nod": -4}, "w1", -0.1), *ramp("r2", {}, {"larm.swing": 14, "larm.raise": 112, "head.nod": -4}, "w1", 0.05)],
      props=[BTN("lg_btn_paper"), FULL(0.0, 2.4, 0.0, 10.6, 10.0)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["lg_warm", 0.0, 0.5], ["lg_morning", 0.0, 0.35]]),
]
