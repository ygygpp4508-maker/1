# -*- coding: utf-8 -*-
# 34편 장면 연출 (build_clip.py 가 exec 로 읽음). 문은 wl_door (0, -3), 자물쇠 높이 z 3.6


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

BEATS = [
    # 1 세상에서 제일 약한, 자물쇠가 있다.
    B(DO, {}, look=NIGHT,
      props=[P("wl_lock_big", 0.0, 5.0, 0.0, name="lk"), LOCK],
      shots=[vshot(0, size=0.60, el=2)],
      sfx=[["wl_night", 0.0, 0.35], ["wl_glint", "w2", 0.5]]),
    # 2a 입김만 불어도, 열린다.
    B(DO, {}, look=NIGHT, text="입김만 불어도, 열린다.",
      props=[P("wl_lock_breeze", 0.0, 5.0, 0.0, name="lk"), LOCK],
      shots=[vshot(0, size=0.64, el=2)],
      sfx=[["wl_whoosh", 0.1, 0.4], ["wl_click", "w2", 0.55]]),
    # 2b 그런데 백 년 동안, 아무도 안 열었다.
    B(SQ, {}, look=SDAY, text="그런데 백 년 동안, 아무도 안 열었다.",
      props=[FULL(0.0, -8.0, 0.0, 12.0, 13.0)],
      shots=[vshot(0, size=0.60, el=6, fov=56)],
      sfx=[["wl_village", 0.0, 0.4], ["wl_hum", "w1", 0.35]]),
    # 3a 내 이름은 제비.
    B(SQ, {"jb": [0.0, 5.8, 0]}, look=SDAY, text="내 이름은 제비.",
      do=[fc("jb", "smug"), *ramp("jb", {}, COCKY, "w1", -0.1)],
      shots=[solo(0, "jb", 0.47, 5, -3, amount=0.12)],
      sfx=[["wl_cape", 0.0, 0.5], ["wl_shine", "w2", 0.4]]),
    # 3b 못 여는 문이 없는, 도둑이다.
    B(SQ, {"jb": [0.0, 5.8, 0]}, look=SDAY, text="못 여는 문이 없는, 도둑이다.",
      do=[hold("jb", "wl_key", 0), pose("jb", {"rarm.swing": 70, "rarm.raise": -10}, 0, keep=True), fc("jb", "smug"), fc("jb", "wink", "w4"), *ramp("jb", {"rarm.swing": 70, "rarm.raise": -10}, {"rarm.swing": 88, "rarm.raise": -12, "head.tilt": 6}, "w2", 0.0)],
      shots=[solo(0, "jb", 0.45, -5, -1, fov=54)],
      sfx=[["wl_shine", "w4", 0.45], ["wl_village", 0.0, 0.25]]),
    # A 세상 어떤 자물쇠도, 내 앞에선, 삼 초를 못 버틴다.
    B(SQ, {"jb": [0.0, 5.8, 0]}, look=SDAY,
      do=[hold("jb", "wl_lock_h", 0), pose("jb", {"rarm.swing": 80, "rarm.raise": -10, "head.tilt": 5}, 0, keep=True), fc("jb", "smug"), fc("jb", "proud", "w5")],
      shots=[solo(0, "jb", 0.49, 4, -2, amount=0.1)],
      sfx=[["wl_tinker", 0.0, 0.35], ["wl_click", "w5", 0.55]]),
    # 4 제비: 훗. 오늘 밤, 내가 처음으로 연다!
    B(SQ, {"jb": [0.0, 5.8, 0]}, look=SDAY,
      do=[fc("jb", "smug"), *ramp("jb", {}, HAIRFLIP, "w0", 0.0), fc("jb", "proud", "w3"), *ramp("jb", HAIRFLIP, COCKY, "w3", 0.0)],
      props=[P("wl_spark", 0.0, 3.0, 1.0, name="sp")],
      shots=[solo(0, "jb", 0.48, 4, -2, amount=0.1)],
      sfx=[["wl_cape", "w0", 0.4], ["wl_shine", "w3", 0.45]]),
    # 5 그런데 마을 사람들이, 좀 이상했다.
    B(SQ, {"v0": [2.9, 3.2, 338], "v1": [-2.9, 2.8, 22], "v2": [0.0, 1.4, 0]}, look=SDAY,
      do=[fc("v0", "flustered"), fc("v1", "worried"), fc("v2", "flustered"), look("v0", -20, 0, 0.0), look("v1", 20, 0, 0.0), look("v0", 24, 0, "w3"), look("v1", -24, 0, "w3"), look("v2", 28, 0, "w3")],
      shots=[duo(0, ["v0", "v1", "v2"], 0.31, 0, 4, fov=54)],
      sfx=[["wl_village", 0.0, 0.35], ["wl_sus", "w3", 0.4]]),
    # 6a 빵집: 저 문? 아무도 안 열었어!
    B(SQ, {"bk": [0.0, 5.6, 0]}, look=SDAY, text="저 문? 아무도 안 열었어.",
      do=[fc("bk", "shock"), fc("bk", "flustered", "w2"), pose("bk", NOPE, 0, keep=True), *wob("bk", NOPE, NOPE2, 0.55, 6, 0.26)],
      shots=[solo(0, "bk", 0.44, 4, 0)],
      sfx=[["wl_sting", 0.0, 0.35], ["wl_sweat", "w2", 0.45]]),
    # 6b 나도 안 열었고!
    B(SQ, {"bk": [0.0, 5.8, 0]}, look=SDAY, text="나도 안 열었고.",
      do=[fc("bk", "scream"), pose("bk", {"arms.swing": (56, 56), "arms.raise": (10, 10), "torso.pitch": 6}, 0, keep=True)],
      shots=[solo(0, "bk", 0.52, -4, 0, amount=0.12)],
      sfx=[["wl_comic", 0.0, 0.45]]),
    # 7 묻지도 않았는데, 빵집 아저씨는, 땀을 뻘뻘 흘렸다.
    B(SQ, {"jb": [2.4, 5.0, 25], "bk": [-2.3, 4.6, 338]}, look=SDAY,
      do=[fc("jb", "suspicious"), look("jb", 18, 0, 0.0), fc("bk", "flustered"), look("bk", 26, -4, 0.0), pose("bk", {"arms.swing": (40, 40), "arms.raise": (-10, -10)}, 0, keep=True)],
      props=[P("wl_sweat", -2.3, 4.6, 4.2, name="sw", scale=0.9)],
      shots=[duo(0, ["jb", "bk"], 0.32, 0, 3)],
      sfx=[["wl_sweat", 0.1, 0.45], ["wl_sweat", "w4", 0.45], ["wl_sus", "w2", 0.35]]),
    # 8 대장장이: 백 년 동안, 아무도! 절대로!
    B(SQ, {"sm": [0.0, 5.2, 0]}, look=SDAY,
      do=[hold("sm", "wl_hammer", 0), fc("sm", "determined"), pose("sm", {"rarm.swing": 40, "rarm.raise": 24, "larm.swing": 10}, 0, keep=True), fc("sm", "flustered", "w4")],
      props=[P("wl_sweat", 0.0, 5.2, 4.7, name="sw", show="w4")],
      shots=[solo(0, "sm", 0.42, 5, 0, fov=54)],
      sfx=[["wl_hammer", 0.0, 0.5], ["wl_sweat", "w4", 0.45]]),
    # 9 꼬마: 맞아요! 우리 할머니도, 안 열었다고 하랬어요!
    B(SQ, {"kd": [0.0, 6.0, 0]}, look=SDAY,
      do=[fc("kd", "cheer"), fc("kd", "excited", "w3"), *ramp("kd", {}, {"rarm.swing": 14, "rarm.raise": 118}, "w0", 0.0)],
      shots=[solo(0, "kd", 0.45, -4, 3, fov=54)],
      sfx=[["wl_pop", 0.0, 0.4], ["wl_comic", "w4", 0.4]]),
    # 10 할머니가, 꼬마의 입을, 얼른 막았다.
    B(SQ, {"kd": [1.35, 4.3, 10], "gr": [-1.05, 5.4, 352]}, look=SDAY,
      do=[fc("kd", "shock"), fc("gr", "flustered"), pose("gr", {"rarm.swing": 20, "rarm.raise": 20, "larm.swing": 12, "larm.raise": 10}, 0, keep=True), *ramp("gr", {"rarm.swing": 20, "rarm.raise": 20, "larm.swing": 12, "larm.raise": 10}, {"rarm.swing": 16, "rarm.raise": 94, "larm.swing": 18, "larm.raise": 14}, "w2", -0.1), fc("kd", "flustered", "w2"), look("gr", -26, 0, "w3")],
      props=[P("wl_sweat", -1.05, 5.4, 4.0, name="sw", show="w2", scale=0.8)],
      shots=[duo(0, ["kd", "gr"], 0.36, 0, 6)],
      sfx=[["wl_mouth", "w2", 0.6], ["wl_sweat", "w3", 0.4]]),
    # 11a 수상하다.
    B(SQ, {"jb": [0.0, 6.0, 0]}, look=SDAY, text="수상하다.",
      do=[fc("jb", "suspicious"), pose("jb", THINK, 0, keep=True)],
      shots=[solo(0, "jb", 0.54, 4, 0, amount=0.12)],
      sfx=[["wl_sus", 0.0, 0.5]]),
    # 11b 분명히, 무시무시한 함정이 있는 거다.
    B(DO, {}, look=NIGHT, text="분명히, 무시무시한 함정이 있는 거다.",
      props=[P("wl_trap_fire", 0.0, 0.4, 0.0, name="fi"), FULL(0.0, 0.5, 0.0, 8.6, 9.4)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["wl_fire", 0.0, 0.55], ["wl_sting", "w2", 0.35]]),
    # 12a 그날 밤, 나는 냄비를 뒤집어쓰고,
    B(SQ, {"jp": [0.0, 5.8, 0]}, look=SNIGHT, text="그날 밤, 나는 냄비를 뒤집어쓰고,",
      do=[fc("jp", "determined"), *ramp("jp", {}, {"rarm.swing": 14, "rarm.raise": 96, "head.nod": 4}, "w3", 0.0)],
      shots=[solo(0, "jp", 0.47, -5, 0)],
      sfx=[["wl_night", 0.0, 0.4], ["wl_pot", "w3", 0.55]]),
    # 12b 문 앞으로 갔다.
    B(SQ, {"jp": [0.6, 1.0, 180]}, look=SNIGHT, text="문 앞으로 갔다.",
      do=[stroll("jp", 0.2, -6.0, 0.55, 0.55, at=-0.4), pose("jp", TIPTOE, -0.6, keep=True)],
      props=[FULL(0.0, -5.0, 0.0, 10.0, 11.0)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["wl_sneak", 0.0, 0.5], ["wl_night", 0.0, 0.3]]),
    # 13a 화살을 피해, 한 발.
    B(DO, {"jp": [0.0, 4.4, 0]}, look=NIGHT, text="화살을 피해, 한 발.",
      do=[fc("jp", "grit"), pose("jp", READY, 0, keep=True), *ramp("jp", READY, DODGE, "w1", -0.1)],
      props=[P("wl_trap_arrows", 0.0, 0.4, 0.0, name="ar"), FULL(0.0, 3.4, 0.0, 7.0, 7.4)],
      shots=[vshot(0, size=0.58, el=3, fov=54)],
      sfx=[["wl_arrows", 0.0, 0.55], ["wl_whoosh", "w1", 0.35]]),
    # 13b 불길을 피해, 또 한 발.
    B(DO, {"jp": [0.0, 5.0, 0]}, look=NIGHT, text="불길을 피해, 또 한 발.",
      do=[fc("jp", "scream"), pose("jp", TIPTOE, 0, keep=True), *ramp("jp", TIPTOE, {"arms.swing": (20, 20), "arms.raise": (84, 84), "lleg.swing": 44, "torso.pitch": -4}, "w1", -0.1)],
      props=[P("wl_trap_fire", 0.0, 1.0, 0.0, name="fi"), FULL(0.0, 3.8, 0.0, 7.0, 7.4)],
      shots=[vshot(0, size=0.58, el=3, fov=54)],
      sfx=[["wl_fire", 0.0, 0.55], ["wl_whoosh", "w1", 0.35]]),
    # 14a 아무 일도, 없었다.
    B(DO, {"jp": [0.0, 4.6, 0]}, look=NIGHT, text="아무 일도, 없었다.",
      do=[fc("jp", "neutral"), pose("jp", {"arms.swing": (20, 20), "arms.raise": (84, 84), "lleg.swing": 30}, 0, keep=True), look("jp", 24, 0, "w1"), look("jp", -24, 0, "w2")],
      props=[FULL(0.0, 3.4, 0.0, 8.0, 8.4)],
      shots=[vshot(0, size=0.58, el=3, fov=54)],
      sfx=[["wl_nothing", 0.0, 0.5]]),
    # 14b 고양이만, 하품을 했다.
    B(DO, {}, look=NIGHT, text="고양이만, 하품을 했다.",
      props=[P("wl_cat", 0.0, 5.0, 0.0, name="ct", scale=1.5, delay="w1"), mk("cv", 0.0, 5.0, 0.0, 5.0, 4.8)],
      shots=[vshot(0, size=0.52, el=5)],
      sfx=[["wl_yawn", "w1", 0.55], ["wl_night", 0.0, 0.3]]),
    # 15a 나는 숨을 참고, 자물쇠에, 손을 뻗었다.
    B(DO, {"jp": [1.0, 0.6, 196]}, look=NIGHT, text="나는 숨을 참고, 자물쇠에, 손을 뻗었다.",
      do=[pose("jp", {"head.nod": -4}, 0, keep=True), *ramp("jp", {"head.nod": -4}, {"rarm.swing": 84, "rarm.raise": 4, "torso.pitch": 6}, "w3", 0.0, n=10)],
      props=[FULL(0.0, -0.5, 0.0, 7.6, 8.2)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["wl_heart", 0.0, 0.5], ["wl_night", 0.0, 0.25]]),
    # 15b 그때.
    B(DO, {"jp": [0.0, 6.0, 0]}, look=NIGHT, text="그때.",
      do=[fc("jp", "shock"), look("jp", 0, -8, 0.0)],
      shots=[solo(0, "jp", 0.56, 0, 0, amount=0.14)],
      sfx=[["wl_sting", 0.0, 0.4]]),
    # 16 내 배가, 꼬르륵!
    B(DO, {"jp": [0.0, 5.8, 0]}, look=NIGHT,
      do=[fc("jp", "shock"), pose("jp", BELLY0, 0, keep=True), *wob("jp", BELLY0, BELLY1, 0.6, 5, 0.14), fc("jp", "worried", "w2")],
      shots=[solo(0, "jp", 0.49, 4, 0, amount=0.1)],
      sfx=[["wl_growl", "w2", 0.8], ["wl_pot", "w2+0.5", 0.25]]),
    # 17 툭. 자물쇠가, 열렸다.
    B(DO, {}, look=NIGHT,
      props=[P("wl_lock_pop", 0.0, 5.0, 0.0, name="lk", delay=0.1), LOCK],
      shots=[vshot(0, size=0.64, el=2)],
      sfx=[["wl_click", 0.2, 0.65], ["wl_creak", "w1", 0.45]]),
    # 18 제비: 진짜, 꼬르륵 소리에 열리네?
    B(DO, {"jb": [0.0, 5.8, 0]}, look=NAJAR,
      do=[fc("jb", "shock"), fc("jb", "awe", "w1"), pose("jb", SHRUG_S, 0, keep=True)],
      shots=[solo(0, "jb", 0.50, -4, 0)],
      sfx=[["wl_comic", "w1", 0.45]]),
    # 19 그런데 가까이서 보니, 더 이상했다.
    B(DO, {"jb": [1.5, 1.0, 215]}, look=NAJAR,
      do=[pose("jb", PEER, 0, keep=True), fc("jb", "suspicious")],
      props=[FULL(0.0, -0.5, 0.0, 7.6, 8.4)],
      shots=[vshot(0, size=0.62, el=3, fov=54)],
      sfx=[["wl_hum", 0.0, 0.45], ["wl_night", 0.0, 0.25]]),
    # 20a 백 년을 닫아 둔 문인데,
    B(DO, {}, look=NAJAR, text="백 년을 닫아 둔 문인데,",
      props=[P("wl_hinge", 0.0, 5.0, 0.0, name="hg"), LOCK],
      shots=[vshot(0, size=0.62, el=2)],
      sfx=[["wl_glint", "w2", 0.4]]),
    # 20b 먼지가, 하나도 없었다.
    B(DO, {"jb": [0.0, 5.8, 0]}, look=NAJAR, text="먼지가, 하나도 없었다.",
      do=[fc("jb", "suspicious"), pose("jb", {"rarm.swing": 74, "rarm.raise": -4, "head.nod": 10}, 0, keep=True), fc("jb", "shock", "w2")],
      shots=[solo(0, "jb", 0.49, 5, 1)],
      sfx=[["wl_wipe", 0.0, 0.5], ["wl_truth", "w2", 0.4]]),
    # 21a 자물쇠는, 수많은 사람의 손길로,
    B(DO, {}, look=NAJAR, text="자물쇠는, 수많은 사람의 손길로,",
      props=[P("wl_handprints", 0.0, 5.0, 0.0, name="hp"), LOCK],
      shots=[vshot(0, size=0.62, el=2)],
      sfx=[["wl_hum", 0.0, 0.45]]),
    # 21b 반질반질 닳아 있었다.
    B(DO, {}, look=NAJAR, text="반질반질 닳아 있었다.",
      props=[P("wl_lock_big", 0.0, 5.0, 0.0, name="lk"), mk("cv", 0.0, 6.0, 2.7, 3.4, 3.8)],
      shots=[vshot(0, size=0.60, el=6)],
      sfx=[["wl_glint", "w0", 0.55]]),
    # 22 제비: 뭐야. 다들, 열었잖아!
    B(DO, {"jb": [0.0, 5.8, 0]}, look=NAJAR,
      do=[fc("jb", "suspicious"), fc("jb", "scream", "w2"), *ramp("jb", {}, {"arms.swing": (40, 40), "arms.raise": (40, 40), "torso.pitch": 4}, "w2", -0.1)],
      shots=[solo(0, "jb", 0.48, -4, 0, amount=0.12)],
      sfx=[["wl_truth", "w2", 0.5]]),
    # 23a 문 안에는, 보물도, 괴물도,
    B(DO, {"jb": [1.4, 2.0, 190]}, look=NOPEN, text="문 안에는, 보물도, 괴물도,",
      props=[FULL(0.0, -1.0, 0.0, 7.8, 8.8)],
      do=[pose("jb", {"arms.swing": (14, 14), "arms.raise": (14, 14)}, 0, keep=True)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["wl_creak", 0.0, 0.55], ["wl_hearth", 0.0, 0.25]]),
    # 23b 없었다.
    B(RM, {"jb": [0.0, 5.8, 0]}, look=WARM, text="없었다.",
      do=[fc("jb", "awe"), look("jb", 14, -4, 0.0)],
      shots=[solo(0, "jb", 0.50, 4, 0, amount=0.1)],
      sfx=[["wl_hearth", 0.0, 0.4]]),
    # 24a 따뜻한 난로와,
    B(RM, {}, look=WARM, text="따뜻한 난로와,",
      props=[FULL(3.5, -5.0, -0.4, 5.8, 6.4)],
      shots=[vshot(0, size=0.56, el=0, fov=56)],
      sfx=[["wl_hearth", 0.0, 0.55]]),
    # 24b 갓 구운 빵,
    B(RM, {}, look=WARM, text="갓 구운 빵,",
      props=[P("wl_table", 0.0, 5.0, 0.0, name="tb"), mk("cv", 0.0, 5.2, -0.6, 6.4, 5.4)],
      shots=[vshot(0, size=0.54, el=5)],
      sfx=[["wl_warm", 0.0, 0.4], ["wl_hearth", 0.0, 0.3]]),
    # 24c 그리고 두꺼운 이불.
    B(RM, {"jb": [0.0, 5.6, 0]}, look=WARM, text="그리고 두꺼운 이불.",
      do=[fc("jb", "awe"), fc("jb", "calm_sad", "w2"), look("jb", -18, 6, 0.0), pose("jb", {"arms.swing": (30, 30), "arms.raise": (-6, -6)}, 0, keep=True)],
      shots=[solo(0, "jb", 0.44, -5, 2, fov=54)],
      sfx=[["wl_hearth", 0.0, 0.35]]),
    # B1 이상했다.
    B(RM, {"jb": [0.0, 5.8, 0]}, look=WARM, text="이상했다.",
      do=[fc("jb", "suspicious"), look("jb", -10, 6, 0.0)],
      shots=[solo(0, "jb", 0.54, 4, 0, amount=0.12)],
      sfx=[["wl_hum", 0.0, 0.4]]),
    # B2 백 년 된 방인데, 빵이, 아직 따뜻했다.
    B(RM, {"jb": [0.0, 5.6, 0]}, look=WARM, text="백 년 된 방인데, 빵이, 아직 따뜻했다.",
      do=[hold("jb", "wl_bread", 0), pose("jb", HOLDB, 0, keep=True), fc("jb", "suspicious"), look("jb", 0, 10, 0.0), fc("jb", "awe", "w5")],
      shots=[solo(0, "jb", 0.48, -4, 2)],
      sfx=[["wl_hearth", 0.0, 0.35], ["wl_truth", "w5", 0.35]]),
    # 25 벽에는, 오래된 글씨가 있었다.
    B(RM, {"jb": [1.6, 1.8, 192]}, look=WARM,
      do=[look("jb", 0, -10, 0.0)],
      props=[P("wl_writing", 0.0, -6.7, 3.4, name="wr"), FULL(0.0, -3.0, 0.0, 8.0, 7.6)],
      shots=[vshot(0, size=0.56, el=0, fov=54)],
      sfx=[["wl_hearth", 0.0, 0.35], ["wl_hum", "w1", 0.4]]),
    # 26a 배고프면 먹고, 추우면 자고 가렴.
    B(RM, {}, look=WARM, text="배고프면 먹고, 추우면 자고 가렴.",
      props=[P("wl_writing", 0.0, -6.7, 3.4, name="wr"), mk("cv", 0.0, -6.3, 2.4, 6.0, 5.4)],
      shots=[vshot(0, size=0.46, el=-3)],
      sfx=[["wl_warm", 0.0, 0.4], ["wl_hearth", 0.0, 0.3]]),
    # 26b 아무한테도, 말 안 할게.
    B(RM, {"jb": [0.0, 5.8, 0]}, look=WARM, text="아무한테도, 말 안 할게.",
      do=[fc("jb", "calm_sad"), fc("jb", "teary", "w1"), look("jb", 0, -8, 0.0)],
      shots=[solo(0, "jb", 0.54, 4, 0, amount=0.12)],
      sfx=[["wl_warm", 0.0, 0.35], ["wl_hearth", 0.0, 0.25]]),
    # 27a 나는 사흘을 굶었다.
    B(RM, {"jb": [0.0, 5.6, 0]}, look=WARM, text="나는 사흘을 굶었다.",
      do=[fc("jb", "calm_sad"), *ramp("jb", {}, {"arms.swing": (44, 44), "arms.raise": (-34, -34), "torso.pitch": 10, "head.nod": 12}, "w1", 0.0)],
      shots=[solo(0, "jb", 0.45, -4, 3, fov=54)],
      sfx=[["wl_growl", 0.2, 0.55], ["wl_hearth", 0.0, 0.25]]),
    # 27b 그걸, 아무한테도, 말 못 했다.
    B(RM, {"jb": [0.0, 5.8, 0]}, look=WARM, text="그걸, 아무한테도, 말 못 했다.",
      do=[fc("jb", "calm_sad"), look("jb", -16, 4, 0.0), pose("jb", {**SAD, "head.nod": 4}, 0, keep=True)],
      shots=[solo(0, "jb", 0.52, 5, 1, amount=0.1)],
      sfx=[["wl_truth", "w1", 0.35], ["wl_hearth", 0.0, 0.25]]),
    # 28 빵을 한 입 먹었는데, 자꾸, 눈물이 났다.
    B(RM, {"jq": [0.0, 5.6, 0]}, look=WARM,
      do=[hold("jq", "wl_bread_bit", 0), pose("jq", EAT, 0, keep=True), fc("jq", "smile"), fc("jq", "teary", "w4"), fc("jq", "cry", "w5"), look("jq", 0, 4, 0.0)],
      shots=[solo(0, "jq", 0.49, 4, 1, amount=0.1)],
      sfx=[["wl_bite", "w1", 0.55], ["wl_tear", "w5", 0.45], ["wl_hearth", 0.0, 0.25]]),
    # 29 그때, 문밖에서, 발소리가 들렸다.
    B(RM, {"jq": [0.0, 5.8, 0]}, look=WARM,
      do=[hold("jq", "wl_bread_bit", 0), pose("jq", EAT, 0, keep=True), fc("jq", "teary"), fc("jq", "shock", "w1"), look("jq", -34, 0, "w1")],
      shots=[solo(0, "jq", 0.50, -4, 0)],
      sfx=[["wl_steps", 0.0, 0.6], ["wl_heart", "w1", 0.4]]),
    # 30 제비: 큰일 났다! 들켰어!
    B(RM, {"jq": [0.0, 5.8, 0]}, look=WARM,
      do=[fc("jq", "scream"), pose("jq", {"arms.swing": (62, 62), "arms.raise": (30, 30), "torso.pitch": 4}, 0, keep=True), fc("jq", "fear", "w2")],
      shots=[solo(0, "jq", 0.47, 4, 0, amount=0.14)],
      sfx=[["wl_sting", 0.0, 0.5], ["wl_heart", 0.2, 0.4]]),
    # 31a 그런데, 아무도 들어오지 않았다.
    B(RM, {"jq": [-0.2, 3.4, 62]}, look=WAJAR, text="그런데, 아무도 들어오지 않았다.",
      do=[fc("jq", "worried"), look("jq", 0, 0, 0.0), pose("jq", {"arms.swing": (50, 50), "arms.raise": (-20, -20)}, 0, keep=True)],
      props=[FULL(-2.2, 3.6, 0.0, 7.6, 7.4)],
      shots=[sh(0, "prop:cv", 0.56, "chest", -36, el=1, fov=56, move="push", amount=0.01, world_az=True, drift=0.05)],
      sfx=[["wl_hearth", 0.0, 0.35], ["wl_nothing", "w1", 0.35]]),
    # 31b 문틈으로, 밖을 보니.
    B(RM, {"jq": [0.0, 6.0, 0]}, look=WARM, text="문틈으로, 밖을 보니.",
      do=[fc("jq", "worried"), pose("jq", {"torso.pitch": 8, "arms.swing": (46, 46), "arms.raise": (-10, -10), "head.tilt": 8}, 0, keep=True), fc("jq", "awe", "w2")],
      shots=[solo(0, "jq", 0.56, -4, 0, amount=0.12)],
      sfx=[["wl_creak", 0.0, 0.35]]),
    # 32a 빵집 아저씨는, 빵을.
    B(DO, {"bk": [0.6, 4.2, 20]}, look=NAJAR, text="빵집 아저씨는, 빵을.",
      do=[fc("bk", "smile"), hold("bk", "wl_basket_h", 0), pose("bk", CARRY, 0, keep=True), look("bk", 24, 0, "w1")],
      shots=[solo(0, "bk", 0.42, 4, 2, fov=54)],
      sfx=[["wl_put", "w2", 0.5], ["wl_night", 0.0, 0.3]]),
    # 32b 대장장이는, 장작을.
    B(DO, {"sm": [-0.4, 4.0, 345]}, look=NAJAR, text="대장장이는, 장작을.",
      do=[fc("sm", "smile"), hold("sm", "wl_logs_h", 0), pose("sm", {"arms.swing": (72, 72), "arms.raise": (-12, -12), "head.nod": 2}, 0, keep=True)],
      shots=[solo(0, "sm", 0.41, -4, 2, fov=54)],
      sfx=[["wl_logs", "w1", 0.55], ["wl_night", 0.0, 0.3]]),
    # 32c 몰래 두고, 가고 있었다.
    B(DO, {"bk": [2.6, 2.6, 0], "sm": [-2.6, 2.0, 0]}, look=NAJAR, text="몰래 두고, 가고 있었다.",
      do=[stroll("bk", 3.1, 5.0, 0.5, 0.55, at=-0.5), stroll("sm", -3.1, 4.7, 0.5, 0.55, at=-0.5), pose("bk", TIPTOE, -0.7, keep=True), pose("sm", TIPTOE, -0.7, keep=True), fc("bk", "whisper"), fc("sm", "relief")],
      props=[P("wl_basket", 0.7, 0.4, 0.0, name="ba"), P("wl_logs", -0.9, 0.2, 0.0, name="lo"), FULL(0.0, 2.0, 0.0, 10.6, 11.0)],
      shots=[vshot(0, size=0.60, el=6, fov=56)],
      sfx=[["wl_sneak", 0.0, 0.45], ["wl_warm", "w1", 0.4]]),
    # C1 할머니는, 작은 털양말을 놓다가,
    B(DO, {"gr": [0.9, 3.4, 336]}, look=NAJAR, text="할머니는, 작은 털양말을 놓다가,",
      do=[fc("gr", "smile"), pose("gr", {"torso.pitch": 18, "head.nod": 10, "arms.swing": (46, 46), "arms.raise": (-8, -8)}, 0, keep=True)],
      props=[P("wl_socks", -1.7, 4.9, 0.0, name="sk"), mk("cv", 0.0, 4.2, 0.0, 6.0, 5.8)],
      shots=[vshot(0, size=0.56, el=8, fov=54)],
      sfx=[["wl_night", 0.0, 0.3], ["wl_put", "w3", 0.45]]),
    # C2 나와, 눈이 딱 마주쳤다.
    B(DO, {"jb": [2.4, 4.4, 25], "gr": [-2.4, 4.6, 335]}, look=NAJAR, text="나와, 눈이 딱 마주쳤다.",
      do=[fc("jb", "shock"), look("jb", 14, 8, 0.0), fc("gr", "shock"), look("gr", -12, -6, 0.0), pose("jb", {"arms.swing": (44, 44), "arms.raise": (4, 4)}, 0, keep=True), pose("gr", {"arms.swing": (30, 30), "arms.raise": (2, 2)}, 0, keep=True)],
      shots=[duo(0, ["jb", "gr"], 0.35, 0, 3, amount=0.12)],
      sfx=[["wl_comic", 0.0, 0.5]]),
    # 33a 제비: 할머니. 저, 도둑이에요.
    B(DO, {"jb": [2.4, 4.4, 25], "gr": [-2.4, 4.6, 335]}, look=NAJAR, text="할머니. 저, 도둑이에요.",
      do=[fc("jb", "teary"), look("jb", 12, 8, 0.0), pose("jb", SAD, 0, keep=True), fc("gr", "smile"), look("gr", -10, -4, 0.0)],
      shots=[duo(0, ["jb", "gr"], 0.34, 0, 3)],
      sfx=[["wl_night", 0.0, 0.3]]),
    # 33b 왜, 안 잡아가요?
    B(DO, {"jb": [0.0, 5.8, 0]}, look=NAJAR, text="왜, 안 잡아가요?",
      do=[fc("jb", "teary"), pose("jb", {"arms.swing": (34, 34), "arms.raise": (-4, -4)}, 0, keep=True)],
      shots=[solo(0, "jb", 0.54, 4, 0, amount=0.1)],
      sfx=[["wl_tear", "w1", 0.4]]),
    # 34a 할머니: 무슨 소리니.
    B(DO, {"gr": [0.0, 5.8, 0]}, look=NAJAR, text="무슨 소리니.",
      do=[fc("gr", "neutral"), pose("gr", {"head.tilt": 7}, 0, keep=True)],
      shots=[solo(0, "gr", 0.50, -4, 1)],
      sfx=[["wl_night", 0.0, 0.25]]),
    # 34b 그 문은, 아무도 안 열었는데.
    B(DO, {"gr": [0.0, 5.8, 0]}, look=NAJAR, text="그 문은, 아무도 안 열었는데.",
      do=[fc("gr", "smile"), fc("gr", "wink", "w3"), pose("gr", HEARTH, 0, keep=True)],
      shots=[solo(0, "gr", 0.55, 4, 0, amount=0.12)],
      sfx=[["wl_warm", "w2", 0.5]]),
    # 35a 그제야, 알았다.
    B(DO, {"jb": [0.0, 5.8, 0]}, look=NAJAR, text="그제야, 알았다.",
      do=[fc("jb", "awe"), fc("jb", "teary", "w1")],
      shots=[solo(0, "jb", 0.55, -4, 0, amount=0.14)],
      sfx=[["wl_truth", 0.0, 0.45]]),
    # 35b 이 마을 사람들은, 모두, 그 문을 열었다.
    B(SQ, {"bk": [4.3, 1.3, 0], "sm": [-4.0, 1.1, 0], "gr": [2.2, 2.9, 0], "kd": [-1.0, 4.4, 0], "v0": [0.7, 0.2, 0]}, look=SNIGHT, text="이 마을 사람들은, 모두, 그 문을 열었다.",
      do=[*fcs("smile", "bk", "sm", "gr", "v0"), fc("kd", "cheer"), fc("bk", "relief", "w4")],
      props=[FULL(0.0, 1.0, 0.0, 10.0, 10.4)],
      shots=[vshot(0, size=0.62, el=5, fov=56)],
      sfx=[["wl_night", 0.0, 0.3], ["wl_warm", "w3", 0.45]]),
    # 36a 빵집 아저씨는, 가게가 불탄 날.
    B(RM, {"by": [0.0, 5.6, 0]}, look=PAST, text="빵집 아저씨는, 가게가 불탄 날.",
      do=[fc("by", "calm_sad"), fc("by", "teary", "w2"), hold("by", "wl_bread", 0), pose("by", {**HOLDB, "torso.pitch": 6}, 0, keep=True)],
      shots=[solo(0, "by", 0.44, 4, 1, fov=54)],
      sfx=[["wl_flash", 0.0, 0.45], ["wl_hearth", 0.0, 0.3]]),
    # 36b 대장장이는, 혼자가 된 날.
    B(RM, {"sy": [0.0, 5.4, 0]}, look=PAST, text="대장장이는, 혼자가 된 날.",
      do=[fc("sy", "calm_sad"), look("sy", -12, 14, 0.0), pose("sy", SAD, 0, keep=True)],
      shots=[solo(0, "sy", 0.42, -4, 1, fov=54)],
      sfx=[["wl_flash", 0.0, 0.4], ["wl_hearth", 0.0, 0.3]]),
    # 37a 할머니는, 꼬마만 하던,
    B(DO, {"gk": [0.3, 0.9, 186]}, look=DSNOW, text="할머니는, 꼬마만 하던,",
      do=[pose("gk", {"arms.swing": (40, 40), "arms.raise": (-24, -24), "torso.pitch": 6}, 0, keep=True)],
      props=[P("wl_snowfall", 0.0, -1.6, 0.0, name="sn"), FULL(0.0, 0.0, 0.0, 7.8, 8.8)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["wl_flash", 0.0, 0.4], ["wl_snow", 0.0, 0.4]]),
    # 37b 아주 추운 겨울에.
    B(DO, {"gk": [0.0, 6.0, 0]}, look=DSNOW, text="아주 추운 겨울에.",
      do=[fc("gk", "teary"), pose("gk", {"arms.swing": (54, 54), "arms.raise": (-30, -30), "torso.pitch": 6, "head.nod": 6}, 0, keep=True)],
      props=[P("wl_snowfall", 0.0, -2.0, 0.0, name="sn")],
      shots=[solo(0, "gk", 0.46, 4, 3, fov=54)],
      sfx=[["wl_snow", 0.0, 0.4], ["wl_tear", "w1", 0.3]]),
    # D 모두 한 번은, 말 못 할 밤이, 있었던 거다.
    B(SQ, {"bk": [4.3, 1.8, 345], "sm": [-4.0, 1.9, 15], "gr": [2.2, 3.4, 0], "kd": [-1.0, 4.8, 0]}, look=SNIGHT,
      do=[fc("bk", "tearsmile"), fc("sm", "calm_sad"), fc("sm", "smile", "w4"), fc("gr", "relief"), fc("kd", "smile"), look("kd", 24, -10, 0.0)],
      props=[FULL(0.0, 2.4, 0.0, 10.0, 10.2)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["wl_night", 0.0, 0.3], ["wl_warm", "w3", 0.4]]),
    # 38a 그래서 모두, 거짓말을 한다.
    B(SQ, {"bk": [3.7, 3.4, 345], "sm": [-3.7, 3.0, 15], "gr": [0.0, 5.0, 0]}, look=SDAY, text="그래서 모두, 거짓말을 한다.",
      do=[fc("bk", "flustered"), fc("sm", "flustered"), fc("gr", "smile"), pose("bk", NOPE, 0, keep=True), pose("sm", NOPE, 0, keep=True), fc("bk", "laugh", "w3"), fc("sm", "laugh", "w3"), fc("gr", "wink", "w3")],
      shots=[duo(0, ["bk", "sm", "gr"], 0.39, 0, 4, fov=54)],
      sfx=[["wl_village", 0.0, 0.3], ["wl_warm", "w2", 0.4]]),
    # 38b 다음에 열 사람이, 부끄럽지 않도록.
    B(DO, {}, look=NAJAR, text="다음에 열 사람이, 부끄럽지 않도록.",
      props=[P("wl_basket", 1.8, 0.6, 0.0, name="ba"), P("wl_logs", -2.0, 0.5, 0.0, name="lo"), P("wl_socks", 0.0, 1.2, 0.0, name="sk"), FULL(0.0, -1.0, 0.0, 7.8, 8.8)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["wl_night", 0.0, 0.3], ["wl_warm", 0.0, 0.45]]),
    # 39 제비: 그럼, 자물쇠는, 왜 달아 놨어요?
    B(DO, {"jb": [0.0, 5.8, 0]}, look=NAJAR,
      do=[fc("jb", "tearsmile"), fc("jb", "smile", "w2"), hold("jb", "wl_lock_h", 0), pose("jb", HOLDB, 0, keep=True)],
      shots=[solo(0, "jb", 0.50, -4, 1)],
      sfx=[["wl_night", 0.0, 0.25], ["wl_glint", "w1", 0.35]]),
    # 40a 할머니: 잠그려고 단 게 아니야.
    B(DO, {"gr": [0.0, 5.8, 0]}, look=NAJAR, text="잠그려고 단 게 아니야.",
      do=[fc("gr", "smile"), pose("gr", {"head.tilt": -5}, 0, keep=True)],
      shots=[solo(0, "gr", 0.52, 4, 0)],
      sfx=[["wl_night", 0.0, 0.2]]),
    # 40b 누구든, 열라고 단 거지.
    B(DO, {"jb": [2.4, 4.6, 25], "gr": [-2.4, 4.8, 335]}, look=NOPEN, text="누구든, 열라고 단 거지.",
      do=[fc("jb", "tearsmile"), look("jb", 12, 6, 0.0), fc("gr", "relief"), look("gr", -10, -4, 0.0), *ramp("gr", {}, GIVEB, "w1", 0.0)],
      shots=[duo(0, ["jb", "gr"], 0.33, 0, 3)],
      sfx=[["wl_warm", "w1", 0.5]]),
    # E 제비: 그러면 저도, 오늘, 안 연 거네요?
    B(DO, {"jb": [0.0, 5.8, 0]}, look=NOPEN,
      do=[fc("jb", "shy"), fc("jb", "tearsmile", "w3"), pose("jb", PRAY, 0, keep=True)],
      shots=[solo(0, "jb", 0.52, -4, 0)],
      sfx=[["wl_night", 0.0, 0.2]]),
    # F 할머니: 그럼! 너는 오늘, 여기 온 적도 없단다.
    B(DO, {"gr": [0.0, 5.8, 0]}, look=NOPEN,
      do=[fc("gr", "laugh"), fc("gr", "wink", "w3"), pose("gr", {"rarm.swing": 44, "rarm.raise": 4, "larm.swing": 14, "larm.raise": 4, "head.nod": 4, "head.tilt": 5}, 0, keep=True)],
      shots=[solo(0, "gr", 0.50, 4, 0, amount=0.1)],
      sfx=[["wl_warm", 0.0, 0.4], ["wl_shine", "w5", 0.35]]),
    # 41a 그날부터 나는, 도둑질을 그만두고,
    B(SQ, {"jb": [0.0, 5.8, 0]}, look=SDAY, text="그날부터 나는, 도둑질을 그만두고,",
      do=[fc("jb", "smile"), fc("jb", "proud", "w3"), hold("jb", "wl_bread", 0), pose("jb", GIVEB, 0, keep=True)],
      shots=[solo(0, "jb", 0.46, 4, -1, fov=54)],
      sfx=[["wl_village", 0.0, 0.35], ["wl_cape", 0.0, 0.3]]),
    # 41b 자물쇠 고치는 사람이 됐다.
    B(SH, {"jw": [0.0, -0.8, 0]}, look=SHOP, text="자물쇠 고치는 사람이 됐다.",
      do=[fc("jw", "proud"), hold("jw", "wl_lock_h", 0), pose("jw", {**GIVEB, "rarm.swing": 88}, 0, keep=True)],
      props=[FULL(0.0, 0.0, 0.2, 6.6, 6.2)],
      shots=[vshot(0, size=0.60, el=2, fov=56)],
      sfx=[["wl_bell", 0.0, 0.5], ["wl_tinker", "w1", 0.45]]),
    # 42a 그리고 이 자물쇠만은,
    B(DO, {"jw": [1.1, -0.1, 192]}, look=DDAY, text="그리고 이 자물쇠만은,",
      do=[hold("jw", "wl_hammer", 0), *wob("jw", {"rarm.swing": 86, "rarm.raise": 4}, {"rarm.swing": 70, "rarm.raise": 4}, 0.0, 6, 0.24)],
      props=[FULL(0.0, -0.5, 0.0, 7.6, 8.4)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["wl_tinker", 0.0, 0.5], ["wl_village", 0.0, 0.3]]),
    # 42b 더 약하게, 고쳐 놨다.
    B(DO, {}, look=DDAY, text="더 약하게, 고쳐 놨다.",
      props=[P("wl_fix", 0.0, 5.0, 0.0, name="fx"), mk("cv", 0.0, 5.2, -0.3, 6.8, 6.6)],
      shots=[vshot(0, size=0.52, el=2)],
      sfx=[["wl_tinker", 0.0, 0.45], ["wl_glint", "w2", 0.45]]),
    # G 이제는, 꼬르륵 소리도, 필요 없다.
    B(DO, {"jw": [0.0, 5.8, 0]}, look=DDAY,
      do=[fc("jw", "smug"), fc("jw", "proud", "w2"), *ramp("jw", {}, COCKY, "w1", 0.0)],
      shots=[solo(0, "jw", 0.48, 4, -2, amount=0.1)],
      sfx=[["wl_click", 0.2, 0.4], ["wl_shine", "w2", 0.45]]),
    # 43a 십 년 뒤, 눈 오는 밤.
    B(SQ, {}, look=SSNOW, text="십 년 뒤, 눈 오는 밤.",
      props=[P("wl_snowfall", 0.0, 0.0, 0.0, name="sn"), FULL(0.0, -8.0, 0.0, 12.0, 13.0)],
      shots=[vshot(0, size=0.60, el=6, fov=56)],
      sfx=[["wl_page", 0.0, 0.45], ["wl_snow", 0.0, 0.45]]),
    # 43b 꽁꽁 언 아이가, 나에게 물었다.
    B(SQ, {"nw": [2.0, 5.4, 25], "jo": [-1.9, 4.4, 338]}, look=SSNOW, text="꽁꽁 언 아이가, 나에게 물었다.",
      do=[fc("nw", "calm_sad"), look("nw", 12, -14, 0.0), pose("nw", {"arms.swing": (50, 50), "arms.raise": (-28, -28), "torso.pitch": 5}, 0, keep=True), fc("jo", "neutral"), fc("jo", "worried", "w3"), look("jo", -12, 14, 0.0)],
      props=[P("wl_snowfall", 0.0, -2.5, 0.0, name="sn")],
      shots=[duo(0, ["nw", "jo"], 0.33, 0, 3, fov=54)],
      sfx=[["wl_snowstep", 0.0, 0.4], ["wl_snow", 0.0, 0.35]]),
    # 44 새 아이: 아저씨. 저 문, 열어 본 사람, 있어요?
    B(SQ, {"nw": [0.0, 6.0, 0]}, look=SSNOW,
      do=[fc("nw", "calm_sad"), pose("nw", {"arms.swing": (50, 50), "arms.raise": (-28, -28), "torso.pitch": 4}, 0, keep=True), look("nw", 0, -8, 0.0), fc("nw", "shy", "w3")],
      props=[P("wl_snowfall", 0.0, -2.5, 0.0, name="sn")],
      shots=[solo(0, "nw", 0.48, 4, 3, fov=54)],
      sfx=[["wl_snow", 0.0, 0.35]]),
    # 45a 십 년 뒤 제비: 아, 아니!
    B(SQ, {"jo": [0.0, 5.6, 0]}, look=SSNOW, text="아, 아니.",
      do=[fc("jo", "shock"), fc("jo", "flustered", "w1"), pose("jo", {"arms.swing": (54, 54), "arms.raise": (20, 20)}, 0, keep=True)],
      shots=[solo(0, "jo", 0.50, -4, 0, amount=0.14)],
      sfx=[["wl_sting", 0.0, 0.4], ["wl_sweat", "w1", 0.45]]),
    # 45b 백십 년 동안, 아무도!
    B(SQ, {"jo": [0.0, 5.4, 0]}, look=SSNOW, text="백십 년 동안, 아무도.",
      do=[fc("jo", "flustered"), *wob("jo", NOPE, NOPE2, 0.0, 8, 0.26)],
      props=[P("wl_sweat", 0.0, 5.4, 4.6, name="sw")],
      shots=[solo(0, "jo", 0.43, 4, 0, fov=54)],
      sfx=[["wl_sweat", 0.1, 0.45], ["wl_comic", "w3", 0.45]]),
    # H 새 아이: 그럼, 제가, 처음이에요?
    B(SQ, {"nw": [0.0, 6.0, 0]}, look=SSNOW,
      do=[fc("nw", "awe"), look("nw", 0, -8, 0.0), pose("nw", {"arms.swing": (54, 54), "arms.raise": (-20, -20)}, 0, keep=True)],
      props=[P("wl_snowfall", 0.0, -2.5, 0.0, name="sn")],
      shots=[solo(0, "nw", 0.51, -4, 3, fov=54)],
      sfx=[["wl_snow", 0.0, 0.35]]),
    # I 제비: 그래. 네가, 처음이야.
    B(SQ, {"nw": [2.4, 5.0, 25], "jo": [-2.3, 4.4, 336]}, look=SSNOW,
      do=[fc("jo", "smile"), look("jo", -12, 14, 0.0), pose("jo", GIVEB, 0, keep=True), fc("nw", "smile"), look("nw", 12, -14, 0.0)],
      props=[P("wl_snowfall", 0.0, -2.5, 0.0, name="sn")],
      shots=[duo(0, ["nw", "jo"], 0.35, 0, 3, fov=54)],
      sfx=[["wl_snow", 0.0, 0.3], ["wl_warm", "w1", 0.45]]),
    # 46 그날 밤, 나는 문 앞에, 갓 구운 빵을, 두고 왔다.
    B(DO, {"jo": [0.4, 4.6, 350]}, look=DSNOWA,
      do=[fc("jo", "smile"), hold("jo", "wl_basket_h", 0), pose("jo", CARRY, 0, keep=True), fc("jo", "relief", "w5"), look("jo", 0, 6, "w4")],
      props=[P("wl_snowfall", 0.0, -1.0, 0.0, name="sn")],
      shots=[solo(0, "jo", 0.41, 4, 2, fov=54)],
      sfx=[["wl_snow", 0.0, 0.35], ["wl_put", "w6", 0.5], ["wl_warm", "w4", 0.4]]),
    # 47a 세상에서 제일 약한 자물쇠는,
    B(DO, {}, look=DSNOWA, text="세상에서 제일 약한 자물쇠는,",
      props=[P("wl_basket", 1.5, 0.6, 0.0, name="ba"), P("wl_cat_sit", -1.9, 0.2, 0.0, name="ct"), P("wl_snowfall", 0.0, 2.0, 0.0, name="sn"), FULL(0.0, -1.0, -0.9, 7.8, 8.8)],
      shots=[vshot(0, size=0.60, el=5, fov=56)],
      sfx=[["wl_snow", 0.0, 0.4], ["wl_warm", 0.0, 0.35]]),
    # 47b 오늘도, 아무도 안 열었다.
    B(DO, {"jo": [0.0, 5.8, 0]}, look=DSNOWA, text="오늘도, 아무도 안 열었다.",
      do=[fc("jo", "smile"), pose("jo", HUSH, 0, keep=True), fc("jo", "wink", "w3")],
      props=[P("wl_snowfall", 0.0, -2.0, 0.0, name="sn")],
      shots=[solo(0, "jo", 0.50, 4, 0, amount=0.1)],
      sfx=[["wl_shine", "w3", 0.45], ["wl_snow", 0.0, 0.35]]),
]

# 소리의 세기 봉우리가 늦게 오는 효과음은 그만큼 먼저 틀어 화면 동작과 맞춤 (README 의 충격 시점)
SFX_LEAD = {"wl_cape": 0.16, "wl_shine": 0.2, "wl_sweat": 0.3, "wl_fire": 0.12, "wl_click": 0.03, "wl_truth": 0.45, "wl_flash": 0.45, "wl_whoosh": 0.24}
for _b in BEATS:
    for _s in _b["sfx"]:
        _d = SFX_LEAD.get(_s[0])
        if _d and isinstance(_s[1], str):
            _m = re.match(r"(w\d+)([+-][\d.]+)?$", _s[1])
            _s[1] = "%s%+.2f" % (_m.group(1), float(_m.group(2) or 0) - _d)

# 방 장면에는 벽에 같은 글씨판이 처음부터 계속 걸려 있음 (40, 41은 장면 안에 따로 있음)
for _b in BEATS[34:40] + BEATS[42:50]:
    if _b["set"] == RM and _b.get("look") in (WARM, WAJAR):
        _b["props"].append(P("wl_writing", 0.0, -6.7, 3.4, name="wall"))
# 옛날 이야기 두 장면(빵집 아저씨, 대장장이)도 같은 방이라 글씨판이 걸려 있음
for _b in BEATS[61:63]:
    _b["props"].append(P("wl_writing", 0.0, -6.7, 3.4, name="wall"))
# 글씨판 양옆 기둥 사이 틈이 1픽셀로 비쳐 깜빡이지 않게 조금 줄여 틈을 넓힘
for _b in BEATS:
    for _p in _b["props"]:
        if _p.get("prop") == "wl_writing":
            _p["scale"], _p["pos"] = 0.92, [_p["pos"][0], _p["pos"][1], 3.6]
# 눈 오는 밤 광장은 이어지는 모든 장면에 같은 눈송이가 내림
for _b in BEATS[81:83]:
    _b["props"].append(P("wl_snowfall", 0.0, -2.5, 0.0, name="sn"))
# 말소리가 효과음에 묻히던 줄(화살·불길, 추운 겨울)은 효과음을 줄임
for _i in (18, 19, 63, 64):
    for _s in BEATS[_i]["sfx"]:
        _s[2] = round(_s[2] * 0.5, 3)
