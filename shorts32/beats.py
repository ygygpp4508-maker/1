# -*- coding: utf-8 -*-
# 32편 「1분 뒤가 보이는 안경」 장면 연출 (build_clip.py 가 exec 로 읽음). +y 앞(카메라), +x 화면 왼쪽.
# lens=1 인 장면은 "안경 속 1분 뒤": overlay.py 가 둥근 안경테를 화면 가장자리에 얹음


def sink(who, to, at, dur=0.5):
    return dict(who=who, do="sink", to=to, at=at, dur=dur)


def hop(who, at):
    return dict(who=who, do="hop", at=at)


def cv(x, y, z, w, h, name="cv"):
    return mk(name, x, y, z, w, h)


def cam(who, size, az=0, el=2, fov=52, amount=0.07, at=0, **kw):
    return sh(at, who, size, "chest", az, el=el, fov=fov, move="push", amount=amount, **W, **kw)


def kp(who, p, at=0):
    return pose(who, p, at, keep=True)


def seat(who, on, at=-2.5):          # 앉는 동작은 장면 전에 끝나 있어야 그 뒤 자세(-1.0)가 덮어쓰지 않음
    return dict(who=who, do="sit", on=on, at=at, sway=0.3, slow=2.0)


# 반 친구들 자리: 이름 -> (자리 이름, x, y). 가운데 앞줄은 유찬이(소품 책상), 셋째 줄 가운데 빈자리는 윤슬이
CLS = {"kd": ("s00", 5.0, 4.0), "c0": ("s02", -5.0, 4.0), "c1": ("s10", 5.0, 0.0), "c2": ("s11", 0.0, 0.0), "c3": ("s12", -5.0, 0.0),
       "c4": ("s20", 5.0, -4.0), "c5": ("s22", -5.0, -4.0), "c6": ("s30", 5.0, -8.0), "c7": ("s31", 0.0, -8.0), "c8": ("s32", -5.0, -8.0)}
ALL = list(CLS)
HOME = (0.0, 4.0)                    # 유찬이 책상 자리


def cls(ks=ALL):
    return {k: [CLS[k][1], CLS[k][2], 0] for k in ks}


def sits(ks=ALL, p=None, **own):
    """앉히고 두 손은 책상 위로 (own: 사람마다 다른 자세)."""
    out = []
    for k in ks:
        out += [seat(k, CLS[k][0]), kp(k, own.get(k, p or REST))]
    return out


def me(k):
    """책상에 앉은 유찬이 (소품 책상 "s01")."""
    return {k: [HOME[0], HOME[1], 0]}


REST = {"arms.swing": (46, 46), "arms.raise": (-6, -6), "head.nod": 2}
BACK = {"arms.swing": (64, 64), "arms.raise": (-24, -24), "torso.pitch": -7, "head.nod": -4}      # 겁먹고 뒤로 물러앉음
def edge(who, f, on=""):
    """강당 무대 앞에 서서 이야기 (바닥에 앉으면 정면에 신발 바닥이 크게 보여서 서게 함)."""
    return [fc(who, f)]


DESK_P = P("mg_desk", HOME[0], HOME[1], 0.0, name="dk")
DESK_E = P("mg_desk_empty", HOME[0], HOME[1], 0.0, name="de")
WRITE_D = {"rarm.swing": 62, "rarm.raise": -10, "larm.swing": 56, "larm.raise": -8, "head.nod": 14}
GRIP = {"arms.swing": (66, 66), "arms.raise": (4, 4), "torso.pitch": 8, "head.nod": -10}
DESK_R = {"arms.swing": (56, 56), "arms.raise": (-6, -6), "head.nod": -6}
FEAR = {"arms.swing": (96, 96), "arms.raise": (-22, -22), "torso.pitch": -6, "head.nod": -4}
ADJ = {"rarm.swing": 116, "rarm.raise": 6, "larm.swing": 4, "torso.twist": 12, "head.turn": -10}          # 안경을 추켜올림
GIVE = {"rarm.swing": 80, "rarm.raise": -4, "larm.swing": 10, "head.nod": 6}
EYE = {"rarm.swing": 107, "rarm.raise": 4, "larm.swing": 20, "torso.twist": 42, "head.turn": -40}          # 안경알을 눈앞에
FOLD = {"arms.swing": (62, 62), "arms.raise": (-34, -34), "torso.pitch": -4, "head.nod": 4}
CATCH = {"arms.swing": (78, 78), "arms.raise": (2, 2), "torso.pitch": 10, "lleg.swing": 18, "rleg.swing": -16}
DIG = [{"larm.swing": sw, "larm.raise": ra, "rarm.swing": ro, "torso.pitch": pi, "head.nod": no} for sw, ra, ro, pi, no in
       ((62, -4, 8, 10, 14), (50, -9, 14, 15, 20), (60, 6, 4, 11, 16), (76, -4, 10, 5, 6))]                                             # 상자를 뒤적이다 안경을 찾음
TRIP0 = {"arms.swing": (70, 70), "arms.raise": (26, 26), "torso.pitch": 12, "head.nod": -8, "lleg.swing": 26, "rleg.swing": -8}         # 발이 걸린 순간 (발끝은 늘 바닥 가까이)
TRIP = {"arms.swing": (100, 100), "arms.raise": (12, 12), "torso.pitch": 36, "head.nod": -18, "lleg.swing": 44, "rleg.swing": 10}
RISE = {"arms.swing": (66, 66), "arms.raise": (2, 2), "torso.pitch": 3, "head.nod": 0, "lleg.swing": 3, "rleg.swing": 3}                   # 받쳐 준 팔을 잡고 바로 섬
HELP = {"arms.swing": (66, 66), "arms.raise": (2, 2), "torso.pitch": 3, "lleg.swing": 3, "rleg.swing": 3}
CALM_S = {"arms.swing": (10, 10), "arms.raise": (5, 5)}
SEC_Z = 2.2


def sec(n, x=0.0, y=6.0, z=SEC_Z, **kw):
    return P("mg_sec_%d" % n, x, y, z, name="sec", **kw)


BEATS = [
    # ================= 1 1분 뒤 교실에, 나만 없었다.
    B(CL, cls(), look=CD, lens=1,
      do=sits(kd=BACK, c0=BACK, c4=BACK) + fcs("shock", *ALL) + fcs("fear", "kd", "c2", "c5"),
      props=[DESK_E, cv(0.0, 1.0, -0.6, 9.6, 8.0)],
      shots=[vshot(0, size=0.60, el=11, fov=54)],
      sfx=[["mg_glasson", 0.0, 0.5], ["mg_future", 0.0, 0.4]]),
    # 2a 시작은, 분실물 상자에서 주운,
    B(LO, {"he": [3.0, 2.3, 66]}, look=LD, text="시작은, 분실물 상자에서 주운,",
      do=[fc("he", "smile"), fc("he", "awe", "w2"), kp("he", DIG[0]), *ramp("he", DIG[0], DIG[1], 0.15, 0.0, 6, 0.06), *ramp("he", DIG[1], DIG[2], 0.65, 0.0, 6, 0.06), *ramp("he", DIG[2], DIG[1], 1.1, 0.0, 6, 0.06), *ramp("he", DIG[1], DIG[3], "w2", 0.1, 8, 0.06)],
      props=[P("mg_glass", 0.0, 0.4, 2.66, name="gl"), cv(1.0, 1.0, 0.4, 7.2, 6.8)],
      shots=[vshot(0, size=0.58, el=8, fov=50)],
      sfx=[["mg_step", 0.0, 0.3], ["mg_paper", "w1", 0.35]]),
    # 2b 안경이었다.
    B(LO, {}, look=LD, text="안경이었다.",
      props=[P("mg_glass_big", 0.0, 2.6, 3.2, name="gb"), cv(0.0, 2.6, 1.4, 7.0, 5.6)],
      shots=[vshot(0, size=0.50, el=3)],
      sfx=[["mg_glasson", 0.0, 0.6]]),
    # 3a 쓰는 순간,
    B(YA, {"hg": [0.0, 6.4, 0]}, look=YD, text="쓰는 순간,",
      do=[fc("hg", "smile"), kp("hg", ADJ)],
      shots=[cam("hg", 0.44, 4, 0)],
      sfx=[["mg_glasson", 0.0, 0.6]]),
    # 3b 날아올 리 없는 공이, 내 얼굴로 날아왔다.
    B(YA, {"kd": [0.4, -6.4, 0]}, look=YD, lens=1, text="날아올 리 없는 공이, 내 얼굴로 날아왔다.",
      do=[fc("kd", "scream"), kp("kd", KICK), kp("kd", SCARED, "w3")],
      props=[P("mg_ball", 0.4, -10.0, 1.0, name="bl", scale=1.4, path=[[0.0, 0.4, -4.8, 0, 1.0], ["w2", 0.4, -4.4, 0, 1.4], ["w4", 0.2, 3.0, 0, 5.4], ["w5+0.3", 0.0, 12.0, 0, 4.4]]), cv(0.0, 0.0, 0.0, 8.6, 9.4)],
      shots=[vshot(0, size=0.58, el=2, fov=56)],
      sfx=[["mg_future", 0.0, 0.35], ["mg_bonk", "w2", 0.4], ["mg_ball", "w4", 0.6]]),
    # 4 으악! 어? 공이, 없네?
    B(YA, {"hg": [0.0, 5.6, 0]}, look=YD,
      do=[fc("hg", "scream"), kp("hg", GUARD), fc("hg", "suspicious", "w1"), *ramp("hg", GUARD, SHRUG_S, "w1", 0.0), look("hg", 24, 0, "w2"), look("hg", -20, 0, "w3")],
      shots=[cam("hg", 0.52, -4, 0)],
      sfx=[["mg_sting", 0.0, 0.5], ["mg_comic", "w3", 0.4]]),
    # 5 그리고 딱 1분 뒤, 진짜 공이 날아왔다.
    B(YA, {"hg": [2.2, 3.4, 84], "kd": [-4.4, -2.4, 300], "c0": [-1.8, -5.0, 330]}, look=YD,
      do=[fc("kd", "scream"), kp("kd", KICK, "w3"), fc("c0", "shock"), fc("hg", "awe", "w4"), kp("c0", POINT, "w4")],
      props=[P("mg_sec_0", -0.6, 5.0, 6.4, name="sec", show="w1", hide="w3", scale=0.8),
             P("mg_ball", -5.2, -2.4, 0.9, name="bl", path=[[0.0, -3.4, -1.4, 0, 0.9], ["w3", -3.4, -1.4, 0, 0.9], ["w5", -0.6, 2.6, 0, 5.4], ["w5+0.4", 1.0, 3.2, 0, 4.9]]), cv(-0.4, 2.0, 0.0, 10.4, 9.6)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["mg_sec", "w1", 0.5], ["mg_bonk", "w3", 0.5], ["mg_ball", "w4", 0.55]]),
    # 6a 이번엔, 고개만 살짝 숙였다.
    B(YA, {"hg": [0.0, 4.6, 40], "kd": [-4.8, -3.0, 330]}, look=YD, text="이번엔, 고개만 살짝 숙였다.",
      do=[fc("hg", "smug"), fc("kd", "shock"), *ramp("hg", CALM_S, {"torso.pitch": 34, "head.nod": 16, "arms.swing": (-6, -6)}, "w1", -0.1, 5, 0.05)],
      props=[P("mg_ball", -9.0, 3.2, 5.0, name="bl", path=[[0.0, -10.0, 3.0, 0, 4.8], ["w1", -5.2, 3.4, 0, 5.2], ["w2", 0.0, 4.4, 0, 5.4], ["w3", 6.4, 5.2, 0, 4.6], ["w3+0.4", 10.4, 5.8, 0, 3.6]]), cv(0.0, 4.0, 0.0, 9.0, 9.0)],
      shots=[vshot(0, size=0.58, el=2, fov=52)],
      sfx=[["mg_duck", "w1", 0.5], ["mg_ball", "w1", 0.5]]),
    # 6b 이 안경은, 1분 뒤를 보여 준다.
    B(YA, {"hg": [0.0, 6.6, 0]}, look=YD, text="이 안경은, 일분 뒤를 보여 준다.",
      do=[fc("hg", "awe"), fc("hg", "excited", "w3"), *ramp("hg", CALM_S, ADJ, "w1", 0.0)],
      shots=[cam("hg", 0.40, 5, 0)],
      sfx=[["mg_truth", "w1", 0.45], ["mg_glasson", "w3", 0.45]]),
    # 7 그날 나는, 무적이었다.
    B(HA, {"hg": [0.0, -6.0, 0], "c1": [3.7, 3.6, 62], "c4": [3.9, 0.2, 56], "c0": [-3.7, 3.2, 298], "c8": [-3.9, -0.2, 304]}, look=HAD,
      do=[stroll("hg", 0.0, 22.0, 0.75, 0.8), fc("hg", "smug"), kp("hg", ARMS_X)] + fcs("awe", "c1", "c4", "c0", "c8"),
      props=[cv(0.0, 3.0, 0.0, 10.0, 8.6)],
      shots=[vshot(0, size=0.60, el=4, fov=54)],
      sfx=[["mg_step", 0.0, 0.4], ["mg_sting", "w2", 0.45]]),
    # 8a 급식실에선, 마지막 닭다리를 잡았고,
    B(CF, {"hg": [0.0, 4.4, 0], "ck": [2.6, -9.9, 0], "c2": [-3.4, 2.6, 315], "c6": [3.6, 2.4, 45]}, look=CFD, text="급식실에선, 마지막 닭다리를 잡았고,",
      do=[hold("hg", "mg_leg_h", 0), *ramp("hg", {"rarm.swing": 60}, {"rarm.swing": 122, "rarm.raise": -16, "larm.swing": -8, "larm.raise": 30}, "w2", 0.0), kp("hg", {"rarm.swing": 60}, 0), fc("hg", "smile"), fc("hg", "laugh", "w2"), fc("ck", "laugh"), fc("c2", "cry"), fc("c6", "shock")],
      props=[cv(0.0, 3.6, 0.0, 9.4, 9.2)],
      shots=[vshot(0, size=0.58, el=4, fov=54)],
      sfx=[["mg_cafe", 0.0, 0.35], ["mg_catch", "w2", 0.6]]),
    # 8b 복도에선, 넘어질 친구를 미리 받았다.
    B(HA, {"hg": [2.3, 4.4, 66], "c3": [-1.9, 4.2, 285]}, look=HAD, text="복도에선, 넘어질 친구를 미리 받았다.",
      do=[kp("hg", CATCH), fc("hg", "wink"), kp("c3", TRIP0), *ramp("c3", TRIP0, TRIP, "w0", 0.0, 6, 0.06), *ramp("c3", TRIP, RISE, "w3", 0.0, 12, 0.07), *ramp("hg", CATCH, HELP, "w3", 0.0, 12, 0.07), fc("c3", "scream"), fc("c3", "relief", "w4"), look("hg", -14, 0, 0.0)],
      props=[P("mg_books_fall", -3.4, 5.4, 0.0, name="bk"), cv(0.2, 4.2, 0.0, 9.0, 8.4)],
      shots=[vshot(0, size=0.58, el=4, fov=54)],
      sfx=[["mg_books", 0.0, 0.5], ["mg_catch", "w3", 0.55]]),
    # 9 유찬아, 너 뭐야? 초능력자야?
    B(HA, {"kd": [1.8, 6.0, 26], "hg": [-2.0, 5.0, 326]}, look=HAD,
      do=[fc("kd", "awe"), fc("kd", "excited", "w3"), kp("kd", POINT), *ramp("kd", POINT, SIDE_UP, "w3", 0.0), fc("hg", "smug"), kp("hg", ARMS_X)],
      props=[cv(-0.2, 5.6, 0.0, 8.0, 7.8)],
      shots=[vshot(0, size=0.58, el=2, fov=52)],
      sfx=[["mg_comic", "w3", 0.4]]),
    # 10a 쪽지 시험도 문제없었다.
    B(CL, dict(cls(["c1", "c3", "c6", "c8"]), **me("hg")), look=CD, text="쪽지 시험도 문제없었다.",
      do=sits(["c1", "c3", "c6", "c8"], WRITE_D) + [seat("hg", "s01"), kp("hg", WRITE_D), fc("hg", "smug")] + fcs("worried", "c1", "c3") + fcs("dizzy", "c6", "c8"),
      props=[DESK_P, cv(0.0, 3.6, 0.0, 8.6, 7.8)],
      shots=[vshot(0, size=0.58, el=7, fov=52)],
      sfx=[["mg_chalk", 0.0, 0.3], ["mg_class", 0.0, 0.3]]),
    # 10b 1분 뒤 칠판에, 답이 적혀 있었으니까.
    B(BD, {}, look=BDD, lens=1, text="일분 뒤 칠판에, 답이 적혀 있었으니까.",
      props=[P("mg_mathboard", -2.3, -9.5, 6.2, name="mb"), cv(-2.3, -9.0, 2.6, 9.6, 8.0)],
      shots=[vshot(0, size=0.56, el=1, fov=52)],
      sfx=[["mg_future", 0.0, 0.35], ["mg_chalk", 0.2, 0.5]]),
    # 11 유찬이가, 웬일로 백 점?
    B(BD, {"te": [0.0, 5.4, 0]}, look=BDD,
      do=[fc("te", "suspicious"), fc("te", "awe", "w1"), hold("te", "mg_paper100", 0), kp("te", {"rarm.swing": 44, "rarm.raise": 50, "larm.swing": 8})],
      shots=[cam("te", 0.46, -3, 0)],
      sfx=[["mg_paper", 0.0, 0.45], ["mg_comic", "w2", 0.4]]),
    # 12a 그런데 5교시.
    B(YA, {}, look=YD, text="그런데 오교시.",
      props=[cv(0.0, -20.0, 0.0, 22.0, 20.0)],
      shots=[vshot(0, size=0.62, el=2, fov=54)],
      sfx=[["mg_bell", 0.0, 0.5], ["mg_birds", 0.0, 0.3]]),
    # 12b 장난으로 교실을 둘러보다가, 얼어붙었다.
    B(CL, dict(cls(["c1", "c3", "c6", "c8"]), **me("hg")), look=CD, text="장난으로 교실을 둘러보다가, 얼어붙었다.",
      do=sits(["c1", "c3", "c6", "c8"]) + [seat("hg", "s01"), kp("hg", DESK_R), fc("hg", "smile"), look("hg", 26, 0, 0.0), look("hg", -24, 0, "w1"), look("hg", 0, 0, "w3"), fc("hg", "shock", "w3")] + fcs("neutral", "c1", "c3", "c6", "c8"),
      props=[DESK_P],
      shots=[cam("hg", 0.44, 0, 3)],
      sfx=[["mg_glasson", 0.0, 0.4], ["mg_freeze", "w3", 0.6]]),
    # 13a 1분 뒤, 다들 그대로인데,
    B(CL, cls(), look=CD, lens=1, text="일분 뒤, 다들 그대로인데,",
      do=sits() + fcs("shock", *ALL) + fcs("fear", "kd", "c2", "c5"),
      props=[DESK_E, cv(0.0, 0.0, 0.2, 10.6, 8.2)],
      shots=[vshot(0, size=0.60, el=11, fov=54)],
      sfx=[["mg_future", 0.0, 0.45]]),
    # 13b 내 자리만, 비어 있었다.
    B(CL, cls(["c2"]), look=CD, lens=1, text="내 자리만, 비어 있었다.",
      do=sits(["c2"], c2=BACK) + [fc("c2", "fear")],
      props=[DESK_E, cv(0.0, 4.0, 0.0, 6.4, 5.6)],
      shots=[vshot(0, size=0.52, el=12, fov=52)],
      sfx=[["mg_heart", 0.0, 0.5], ["mg_future", 0.0, 0.35]]),
    # 14a 의자는 넘어져 있고,
    B(CL, {}, look=CD, lens=1, text="의자는 넘어져 있고,",
      props=[DESK_E, cv(2.3, 3.0, -1.7, 3.2, 2.4)],
      shots=[sh(0, "prop:cv", 0.46, "chest", 6, el=34, fov=48, move="push", amount=0.02, world_az=True, drift=0.06)],
      sfx=[["mg_chair", 0.0, 0.4], ["mg_future", 0.0, 0.35]]),
    # 14b 애들은 모두, 겁먹은 얼굴이었다.
    B(CL, cls(["kd", "c1", "c2", "c4"]), look=CD, lens=1, text="애들은 모두, 겁먹은 얼굴이었다.",
      do=sits(["kd", "c1", "c2", "c4"], kd=BACK, c2=BACK) + [fc("kd", "fear"), fc("c1", "scream"), fc("c4", "worried"), fc("c2", "shock")],
      props=[cv(2.7, 1.6, 0.6, 9.0, 7.2)],
      shots=[vshot(0, size=0.58, el=11, fov=52)],
      sfx=[["mg_heart", 0.0, 0.5], ["mg_future", 0.0, 0.35]]),
    # 15 나, 1분 뒤에, 사라지는 거야?
    B(CL, me("hg"), look=CD,
      do=[seat("hg", "s01"), kp("hg", DESK_R), fc("hg", "worried"), fc("hg", "fear", "w3")],
      props=[DESK_P],
      shots=[cam("hg", 0.44, 4, 2, 50)],
      sfx=[["mg_heart", 0.0, 0.5]]),
    # 16a 남은 시간, 50초.
    B(CL, {}, look=CD, text="남은 시간, 오십초.",
      props=[sec(50), cv(0.0, 6.0, 0.9, 3.6, 2.8)],
      shots=[vshot(0, size=0.60, el=2, fov=46)],
      sfx=[["mg_sec", "w2", 0.65], ["mg_tick", 0.0, 0.5]]),
    # 16b 나는 책상을, 꽉 붙잡았다.
    B(CL, dict(cls(["c1", "c3", "c6", "c8"]), **me("hg")), look=CD, text="나는 책상을, 꽉 붙잡았다.",
      do=sits(["c1", "c3", "c6", "c8"]) + [seat("hg", "s01"), kp("hg", DESK_R), *ramp("hg", DESK_R, GRIP, "w2", 0.0, 5, 0.04), fc("hg", "grit")] + fcs("suspicious", "c1", "c3", "c6", "c8"),
      props=[DESK_P, cv(0.0, 4.0, 0.0, 6.6, 6.6)],
      shots=[vshot(0, size=0.58, el=6, fov=50)],
      sfx=[["mg_grip", "w2", 0.6], ["mg_tick", 0.0, 0.45]]),
    # 17 안 움직이면 된다. 절대로, 안 움직이면.
    B(CL, me("hg"), look=CD,
      do=[seat("hg", "s01"), kp("hg", GRIP), fc("hg", "grit"), fc("hg", "worried", "w3"), fc("hg", "grit", "w4")],
      props=[DESK_P],
      shots=[cam("hg", 0.40, -8, 2, 50, 0.02)],
      sfx=[["mg_tick", 0.0, 0.5], ["mg_heart", 0.4, 0.45]]),
    # 18 그래도 안경 속 내 자리는, 여전히 비어 있었다.
    B(CL, cls(["c2", "c6", "c7", "c8"]), look=CD, lens=1,
      do=sits(["c2", "c6", "c7", "c8"], c2=BACK) + fcs("fear", "c2", "c6", "c7", "c8"),
      props=[DESK_E, cv(0.0, 4.0, 0.0, 8.6, 7.0)],
      shots=[vshot(0, size=0.56, el=9, fov=52)],
      sfx=[["mg_future", 0.0, 0.45], ["mg_heart", 0.6, 0.5]]),
    # 19a 40초.
    B(CL, {}, look=CD, text="사십초.",
      props=[sec(40), cv(0.0, 6.0, 0.9, 3.6, 2.8)],
      shots=[vshot(0, size=0.60, el=2, fov=46)],
      sfx=[["mg_sec", 0.0, 0.65]]),
    # 19b 고개를 돌리다, 창밖 강당이 보였다.
    B(CL, me("hg"), look=CD, text="고개를 돌리다, 창밖 강당이 보였다.",
      do=[seat("hg", "s01"), kp("hg", GRIP), fc("hg", "worried"), look("hg", 34, 0, 0.0), look("hg", -14, 0, "w1"), fc("hg", "awe", "w2")],
      props=[DESK_P],
      shots=[sh(0, "hg", 0.38, "chest", 52, el=2, fov=54, move="push", amount=0.05, **W)],
      sfx=[["mg_tick", 0.0, 0.4], ["mg_glasson", "w2", 0.4]]),
    # 20 축제 무대에 매단, 커다란 별이, 바닥에 떨어져 있었다.
    B(GY, {}, look=GDIM, lens=1,
      props=[P("mg_star_down", 0.0, -1.0, 0.0, name="st"), cv(0.0, -1.0, 0.0, 14.0, 13.0)],
      shots=[vshot(0, size=0.60, el=7, fov=54)],
      sfx=[["mg_future", 0.0, 0.45], ["mg_gym", 0.0, 0.35], ["mg_heart", "w4", 0.5]]),
    # 21 그 아래에, 운동화 한 짝이, 보였다.
    B(GY, {}, look=GDIM, lens=1,
      props=[P("mg_star_down", 0.0, -1.0, 0.0, name="st"), cv(0.0, 1.6, -1.3, 4.6, 3.6)],
      shots=[vshot(0, size=0.50, el=12, fov=46)],
      sfx=[["mg_freeze", "w2", 0.6], ["mg_future", 0.0, 0.35]]),
    # 22a 안경을 벗었다.
    B(CL, me("he"), look=CD, text="안경을 벗었다.",
      do=[seat("he", "s01"), hold("he", "mg_glass", 0), kp("he", {"rarm.swing": 92, "rarm.raise": 24, "larm.swing": 56}), fc("he", "shock")],
      props=[DESK_P],
      shots=[cam("he", 0.44, -4, 2)],
      sfx=[["mg_glassoff", 0.0, 0.55]]),
    # 22b 별은 아직, 매달려 있었다.
    B(GY, {}, look=GDAY, text="별은 아직, 매달려 있었다.",
      props=[P("mg_star_hang", 0.0, -1.0, 12.0, name="st"), cv(0.0, -1.0, 7.4, 10.0, 10.0)],
      shots=[vshot(0, size=0.56, el=-10, fov=54)],
      sfx=[["mg_gym", 0.0, 0.35], ["mg_creak", 0.2, 0.45]]),
    # 22c 그 밑에, 윤슬이가 혼자 서 있었다.
    B(GY, {"gl": [0.0, 0.0, 0]}, look=GDAY, text="그 밑에, 윤슬이가 혼자 서 있었다.",
      do=[fc("gl", "calm_sad"), kp("gl", {"arms.swing": (54, 54), "arms.raise": (-8, -8), "head.nod": 12})],
      props=[P("mg_star_hang", 0.0, -1.0, 12.0, name="st"), P("mg_box", 3.0, 1.0, 0.0, name="bx"), P("mg_ladder", -4.4, -3.0, 0.0, name="ld"), cv(0.0, 0.0, -3.0, 11.0, 15.0)],
      shots=[vshot(0, size=0.64, el=2, fov=58)],
      sfx=[["mg_gym", 0.0, 0.35], ["mg_heart", "w1", 0.45]]),
    # 23 그제야 알았다. 나는, 사라진 게 아니었다.
    B(CL, me("he"), look=CD,
      do=[seat("he", "s01"), kp("he", GRIP), fc("he", "shock"), fc("he", "determined", "w3")],
      props=[DESK_P],
      shots=[cam("he", 0.42, 0, 1, 50, 0.12)],
      sfx=[["mg_truth", 0.0, 0.55]]),
    # 24 뛰어나간 거였다.
    B(CL, dict(cls(["c2", "kd", "c0", "c1", "c3"]), he=[-1.2, 8.2, 80]), look=CD + "+door_open",
      do=sits(["c2", "kd", "c0", "c1", "c3"]) + fcs("shock", "c2", "kd", "c0", "c1", "c3") + [run("he", -13.0, 9.6, -0.2, pace=0.6, stride=1.02), fc("he", "determined")],
      props=[DESK_E, cv(-3.2, 5.6, 0.0, 10.4, 8.8)],
      shots=[vshot(0, size=0.60, el=7, fov=54)],
      sfx=[["mg_chair", 0.0, 0.7], ["mg_run", 0.1, 0.55]]),
    # 25 유찬아! 어디 가!
    B(BD, {"te": [4.4, -3.6, 0]}, look=BDO,
      do=[fc("te", "scream"), kp("te", STOP), hold("te", "mg_chalk_h", 0)],
      shots=[cam("te", 0.44, 5, 0)],
      sfx=[["mg_whoosh", 0.0, 0.5]]),
    # 26a 30초.
    B(HA, {}, look=HAD, text="삼십초.",
      props=[sec(30), cv(0.0, 6.0, 0.9, 3.6, 2.8)],
      shots=[vshot(0, size=0.60, el=2, fov=46)],
      sfx=[["mg_sec", 0.0, 0.65], ["mg_tickfast", 0.0, 0.5]]),
    # 26b 계단을 세 칸씩 뛰었다.
    B(ST, {"he": [0.0, -14.5, 0, -5.5]}, look=STD, text="계단을 세 칸씩 뛰었다.",
      do=[dict(who="he", do="leaps", at=0.0, hop=0.34, pts=[[-14.5, 5.5], [-11.5, 4.0], [-8.5, 2.5], [-5.5, 1.0], [-2.4, 0.0], [0.7, 0.0], [3.8, 0.0], [6.9, 0.0], [10.0, 0.0]]), fc("he", "determined")],
      props=[cv(0.0, -2.0, 0.0, 9.6, 10.6)],
      shots=[vshot(0, size=0.60, el=2, fov=56)],
      sfx=[["mg_jump", 0.0, 0.5], ["mg_land", 0.34, 0.45], ["mg_land", 0.68, 0.45], ["mg_land", 1.02, 0.45], ["mg_land", 1.36, 0.6], ["mg_run", 1.4, 0.45]]),
    # 26c 20초.
    B(HA, {}, look=HAD, text="이십초.",
      props=[sec(20), cv(0.0, 6.0, 0.9, 3.6, 2.8)],
      shots=[vshot(0, size=0.60, el=2, fov=46)],
      sfx=[["mg_sec", 0.0, 0.65], ["mg_tickfast", 0.0, 0.5]]),
    # 26d 안경이 떨어져, 깨졌다.
    B(HA, {}, look=HAD, text="안경이 떨어져, 깨졌다.",
      props=[P("mg_glass_fall", 0.0, 4.0, 0.0, name="gf", scale=1.4, delay="w1-0.3"), cv(0.0, 4.0, 0.0, 5.0, 3.8)],
      shots=[vshot(0, size=0.54, el=16, fov=48)],
      sfx=[["mg_glassbreak", "w1", 0.7]]),
    # 27a 이제 1분 뒤는, 하나도 안 보였다.
    B(HA, {"he": [0.0, 1.0, 0]}, look=HAD, text="이제 일분 뒤는, 하나도 안 보였다.",
      do=[fc("he", "shock"), fc("he", "grit", "w3"), kp("he", {"torso.pitch": 26, "head.nod": 14, "arms.swing": (40, 40)}), *ramp("he", {"torso.pitch": 26, "head.nod": 14, "arms.swing": (40, 40)}, {"rarm.swing": 60, "larm.swing": 10, "torso.pitch": 6}, "w3", 0.0), hold("he", "mg_glass_broken_h", 0)],
      shots=[cam("he", 0.44, 4, 2)],
      sfx=[["mg_heart", 0.0, 0.5], ["mg_tickfast", 0.0, 0.4]]),
    # 27b 그래도, 멈추지 않았다.
    B(YA, {"he": [0.0, -22.0, 0]}, look=YD, text="그래도, 멈추지 않았다.",
      do=[run("he", 0.0, 34.0, -0.4, pace=0.6, stride=1.2, back=60), fc("he", "determined")],
      shots=[sh(0, "he", 0.34, "chest", 0, el=2, fov=56, follow=True, **W)],
      sfx=[["mg_runyard", 0.0, 0.65], ["mg_tickfast", 0.0, 0.4]]),
    # 28a 10초.
    B(GY, {}, look=GDIM, text="십초.",
      props=[sec(10), cv(0.0, 6.0, 0.9, 3.6, 2.8)],
      shots=[vshot(0, size=0.60, el=2, fov=46)],
      sfx=[["mg_sec", 0.0, 0.7]]),
    # 28b 뚝.
    B(GY, {}, look=GDIM, text="뚝.",
      props=[P("mg_rope_snap", 0.0, 0.0, 11.0, name="rp"), cv(0.0, 0.0, 6.6, 5.6, 6.8)],
      shots=[vshot(0, size=0.95, el=-4, fov=50)],
      sfx=[["mg_snap", 0.0, 0.75]]),
    # 28c 밧줄이 끊어졌다.
    B(GY, {"gl": [0.0, 0.4, 0]}, look=GDIM, text="밧줄이 끊어졌다.",
      do=[fc("gl", "shock"), look("gl", 0, -30, 0.0), fc("gl", "fear", "w1"), kp("gl", SCARED, "w1")],
      props=[P("mg_star_creak", 0.0, -1.0, 12.0, name="st"), cv(0.0, 0.0, -3.0, 10.6, 14.4)],
      shots=[vshot(0, size=0.64, el=2, fov=58)],
      sfx=[["mg_creak", 0.0, 0.65], ["mg_heart", 0.0, 0.5]]),
    # 29 윤슬아! 피해!
    B(GD, {"he": [0.0, -22.0, 0]}, look=GDD,
      do=[run("he", 0.0, 34.0, -0.4, pace=0.6, stride=1.2, back=60), fc("he", "scream")],
      props=[P("mg_doors_open", 0.0, -14.0, 0.0, name="dr", delay=-3.0)],
      shots=[sh(0, "he", 0.42, "chest", 0, el=2, fov=54, follow=True, **W)],
      sfx=[["mg_doors", 0.0, 0.6], ["mg_run", 0.1, 0.55], ["mg_starfall", "w1+0.75", 0.5]]),
    # 30a 쿵.
    B(GY, {}, look=GDIM, text="쿵. 별은,",
      props=[P("mg_star_fall", 0.0, -1.0, 0.0, name="st"), P("mg_dust", 0.0, 0.6, 0.0, name="ds", show=0.33, delay=0.33, scale=1.2), cv(0.0, -1.0, -2.0, 13.0, 13.4)],
      shots=[vshot(0, size=0.62, el=5, fov=56)],
      sfx=[["mg_thud", 0.31, 0.8]]),
    # 30b 별은, 운동화 한 짝만 덮었다.
    B(GY, {}, look=GDIM, text="운동화 한 짝만 덮었다.",
      props=[P("mg_star_down", 0.0, -1.0, 0.0, name="st"), cv(0.0, 1.2, -1.8, 6.0, 5.0)],
      shots=[vshot(0, size=0.52, el=11, fov=48)],
      sfx=[["mg_dust", 0.0, 0.4]]),
    # 30c 윤슬이는, 내 옆에 있었다.
    B(GY, {"he": [2.1, 5.2, 14], "gs": [-2.1, 5.0, 346]}, look=GDAY, text="윤슬이는, 내 옆에 있었다.",
      do=[fc("he", "relief"), fc("gs", "shock"), kp("he", {"arms.swing": (22, 22), "arms.raise": (6, 6), "torso.pitch": 8, "head.nod": -4}), kp("gs", {"arms.swing": (50, 50), "arms.raise": (-14, -14)}), look("gs", -10, 0, "w1")],
      props=[P("mg_star_down_clean", 0.0, -2.0, 0.0, name="st"), cv(0.0, 5.0, 0.0, 9.8, 8.2)],
      shots=[vshot(0, size=0.58, el=5, fov=52)],
      sfx=[["mg_warm", 0.0, 0.5]]),
    # 31 너, 어떻게, 알고 왔어?
    B(GY, {"gs": [0.0, -11.4, 0]}, look=GDAY,
      do=[*edge("gs", "worried"), fc("gs", "awe", "w2"), kp("gs", {"arms.swing": (40, 40), "arms.raise": (-10, -10)}, -0.8)],
      shots=[cam("gs", 0.46, 0, 5)],
      sfx=[["mg_gym", 0.0, 0.3]]),
    # 32a 나는 깨진 안경을 내밀었다.
    B(GY, {"he": [1.9, -11.4, 16], "gs": [-1.9, -11.4, 344]}, look=GDAY, text="나는 깨진 안경을 내밀었다.",
      do=[*edge("he", "shy", "edge_l"), *edge("gs", "neutral", "edge_r"), look("he", 30, 0, 0.0), look("gs", -30, 0, 0.0), hold("he", "mg_glass_broken_h", 0), kp("he", {"rarm.swing": 30, "larm.swing": 20}, -0.8), *ramp("he", {"rarm.swing": 30, "larm.swing": 20}, {"rarm.swing": 82, "rarm.raise": 4, "larm.swing": 20}, "w1", 0.0)],
      props=[cv(0.0, -11.4, 0.0, 8.0, 7.4)],
      shots=[vshot(0, size=0.60, el=6, fov=50)],
      sfx=[["mg_glassoff", "w2", 0.4]]),
    # 32b 윤슬이 눈이, 커졌다.
    B(GY, {"gs": [0.0, -11.4, 0]}, look=GDAY, text="윤슬이 눈이, 커졌다.",
      do=[*edge("gs", "neutral"), fc("gs", "shock", "w1"), kp("gs", {"arms.swing": (40, 40), "arms.raise": (-10, -10)}, -0.8)],
      shots=[cam("gs", 0.54, 4, 4, 50, 0.12)],
      sfx=[["mg_truth", "w1", 0.5]]),
    # 33 그거, 내가 버린 거야.
    B(GY, {"gs": [0.0, -11.4, 0]}, look=GDAY,
      do=[*edge("gs", "calm_sad"), kp("gs", {"arms.swing": (36, 36), "arms.raise": (-10, -10), "head.nod": 14}, -0.8)],
      shots=[cam("gs", 0.48, -5, 5)],
      sfx=[["mg_gym", 0.0, 0.3]]),
    # 34a 매일 써 봤거든.
    B(HA, {"gl": [0.0, 5.0, 0]}, look=HAD, text="매일 써 봤거든.", mute=True,
      do=[fc("gl", "calm_sad"), hold("gl", "mg_glass", 0), kp("gl", {"rarm.swing": 78, "rarm.raise": -4, "larm.swing": 6, "head.nod": 12})],
      props=[cv(0.0, 4.6, 0.0, 7.0, 8.4)],
      shots=[vshot(0, size=0.58, el=2, fov=52)],
      sfx=[["mg_glasson", 0.0, 0.4]]),
    # 34b 근데 1분 뒤에도, 난 늘 혼자더라.
    B(CL, {"gl": [0.0, -4.0, 0]}, look=CS, lens=1, text="근데 일분 뒤에도, 난 늘 혼자더라.", mute=True,
      do=[seat("gl", "s21"), fc("gl", "calm_sad"), fc("gl", "teary", "w4"), kp("gl", DESK_R)],
      props=[DESK_P, cv(0.0, -3.4, 0.0, 7.6, 7.0)],
      shots=[vshot(0, size=0.60, el=6, fov=52)],
      sfx=[["mg_future", 0.0, 0.4]]),
    # 35 같은 반인데. 나는 그걸, 한 번도 몰랐다.
    B(GY, {"he": [0.0, -11.4, 0]}, look=GDAY,
      do=[*edge("he", "worried"), fc("he", "calm_sad", "w2"), kp("he", {"arms.swing": (30, 30), "arms.raise": (-6, -6), "head.nod": 12}, -0.8)],
      shots=[cam("he", 0.48, 5, 4)],
      sfx=[["mg_heart", 0.0, 0.3]]),
    # 36 그럼, 지금 다시 봐.
    B(GY, {"he": [0.0, -11.4, 0]}, look=GDAY,
      do=[*edge("he", "smile"), hold("he", "mg_lens", 0), kp("he", {"rarm.swing": 34, "larm.swing": 16}, -0.8), *ramp("he", {"rarm.swing": 34, "larm.swing": 16}, {"rarm.swing": 84, "rarm.raise": 14, "larm.swing": 16}, "w1", 0.0)],
      shots=[cam("he", 0.42, 0, 4)],
      sfx=[["mg_warm", 0.0, 0.45]]),
    # 37 윤슬이가, 하나 남은 안경알을, 눈에 댔다.
    B(GY, {"gs": [0.0, -11.4, 0]}, look=GDAY,
      do=[*edge("gs", "neutral"), hold("gs", "mg_lens", 0), kp("gs", {"rarm.swing": 50, "larm.swing": 20}, -0.8), *ramp("gs", {"rarm.swing": 50, "larm.swing": 20}, EYE, "w4", -0.2)],
      shots=[cam("gs", 0.42, -4, 4)],
      sfx=[["mg_glasson", "w4", 0.5]]),
    # 38a 아무 말이 없었다.
    B(GY, {"gs": [-1.9, -11.4, 344], "he": [1.9, -11.4, 16]}, look=GDAY, text="아무 말이 없었다.",
      do=[*edge("gs", "awe", "edge_r"), hold("gs", "mg_lens", 0), kp("gs", EYE, -0.8), *edge("he", "worried", "edge_l"), kp("he", {"arms.swing": (24, 24)}, -0.8), look("he", 32, 0, 0.0)],
      props=[cv(0.0, -11.4, 0.0, 8.0, 7.4)],
      shots=[vshot(0, size=0.58, el=6, fov=50)],
      sfx=[["mg_gym", 0.0, 0.25]]),
    # 38b 그러더니, 울면서 웃었다.
    B(GY, {"gs": [0.0, -11.4, 0]}, look=GDAY, text="그러더니, 울면서 웃었다.",
      do=[*edge("gs", "teary"), fc("gs", "tearsmile", "w1"), hold("gs", "mg_lens", 0), kp("gs", {"rarm.swing": 64, "rarm.raise": -14, "larm.swing": 30}, -0.8)],
      shots=[cam("gs", 0.56, 4, 4, 50)],
      sfx=[["mg_warm", 0.0, 0.5]]),
    # 39 왜? 뭐가 보이는데?
    B(GY, {"he": [0.0, -11.4, 0]}, look=GDAY,
      do=[*edge("he", "suspicious"), fc("he", "awe", "w1"), kp("he", SHRUG_S, -0.8)],
      shots=[cam("he", 0.46, 4, 4)],
      sfx=[["mg_comic", 0.0, 0.35]]),
    # 40a 딱 1분 뒤, 문이 활짝 열렸다.
    B(GD, {}, look=GDD, text="딱 일분 뒤, 문이 활짝 열렸다.",
      props=[P("mg_doors_open", 0.0, -14.0, 0.0, name="dr", delay="w3-0.1"), cv(0.0, -12.0, 0.0, 10.6, 11.0)],
      shots=[vshot(0, size=0.60, el=2, fov=54)],
      sfx=[["mg_doors", "w3", 0.7], ["mg_whoosh", "w3", 0.35]]),
    # 40b 반 애들이, 전부 뛰어 들어왔다.
    B(GD, {"kd": [0.0, -8.0, 0], "c0": [2.4, -10.0, 0], "c1": [-2.4, -10.0, 0], "c4": [1.2, -13.0, 0], "c5": [-1.2, -13.2, 0], "c2": [3.0, -15.6, 0], "c3": [-3.0, -15.6, 0], "c6": [1.5, -18.4, 0], "c7": [-1.5, -18.4, 0]}, look=GDD, text="반 애들이, 전부 뛰어 들어왔다.",
      do=[run(k, x, y + 44.0, -0.5, pace=0.6, stride=0.96) for k, x, y in (("kd", 0.0, -8.0), ("c0", 2.4, -10.0), ("c1", -2.4, -10.0), ("c4", 1.2, -13.0), ("c5", -1.2, -13.2), ("c2", 3.0, -15.6), ("c3", -3.0, -15.6), ("c6", 1.5, -18.4), ("c7", -1.5, -18.4))] + fcs("worried", "kd", "c1", "c4", "c6") + fcs("scream", "c0", "c3") + fcs("shock", "c2", "c5", "c7"),
      props=[P("mg_doors_open", 0.0, -14.0, 0.0, name="dr", delay=-3.0)],
      shots=[sh(0, ["kd"], 0.27, "chest", 0, el=7, fov=58, follow=True, **W)],
      sfx=[["mg_crowdrun", 0.0, 0.7]]),
    # 41a 윤슬아, 괜찮아?
    B(GD, {"kd": [0.0, 6.0, 0], "c0": [2.8, 4.0, 10], "c1": [-2.8, 4.0, 350]}, look=GDD, text="윤슬아, 괜찮아?",
      do=[fc("kd", "worried"), kp("kd", {"arms.swing": (34, 34), "arms.raise": (4, 4), "torso.pitch": 3, "head.nod": -4}), fc("c0", "worried"), fc("c1", "teary")],
      props=[P("mg_doors_open", 0.0, -14.0, 0.0, name="dr", delay=-3.0), cv(0.0, 5.4, 0.0, 8.2, 7.4)],
      shots=[vshot(0, size=0.58, el=3, fov=52)],
      sfx=[["mg_warm", 0.0, 0.4]]),
    # 41b 우리 같이 달자!
    B(GY, {"gl": [0.0, 5.0, 0], "kd": [2.8, 4.8, 18], "c1": [-2.8, 4.8, 342], "c0": [4.6, 2.2, 20], "c3": [-4.6, 2.2, 340], "c2": [1.6, 1.6, 0], "c7": [-1.6, 1.6, 0]}, look=GDAY, text="우리 같이 달자.",
      do=[fc("gl", "tearsmile"), fc("kd", "cheer"), kp("kd", CLAP), kp("c1", CLAP), kp("c0", SIDE_UP), kp("c3", CLAP)] + fcs("laugh", "c1", "c2", "c7") + fcs("cheer", "c0", "c3"),
      props=[P("mg_garland", 0.0, -3.0, 9.0, name="gd"), cv(0.0, 4.4, 0.0, 10.8, 9.0)],
      shots=[vshot(0, size=0.58, el=4, fov=54)],
      sfx=[["mg_clap", 0.0, 0.55]]),
    # 42a 그 뒤로 우리는, 안경을 쓰지 않는다.
    B(GY, {"gl": [-1.5, 5.0, 0], "he": [1.5, 5.0, 0], "kd": [4.2, 3.2, 15], "c1": [-4.2, 3.2, 345], "c2": [2.6, 0.6, 0], "c3": [-2.6, 0.6, 0], "c0": [5.4, -0.6, 15], "c4": [-5.4, -0.6, 345], "c5": [0.0, -0.4, 0]}, look=GF, text="그 뒤로 우리는, 안경을 쓰지 않는다.",
      do=[fc("gl", "laugh"), fc("he", "laugh"), kp("kd", SIDE_UP), kp("c1", CLAP), kp("c0", SIDE_UP), kp("c4", CLAP)] + fcs("cheer", "kd", "c0", "c2") + fcs("laugh", "c1", "c3", "c4", "c5"),
      props=[P("mg_star_lit", 0.0, -1.0, 12.0, name="st"), P("mg_confetti", 0.0, -4.0, 0.0, name="cf"), cv(0.0, 2.6, -2.4, 12.0, 14.6)],
      shots=[vshot(0, size=0.62, el=2, fov=58)],
      sfx=[["mg_lights", 0.0, 0.5], ["mg_clap", 0.2, 0.45]]),
    # 42b 1분 뒤에도, 옆에 있을 걸 아니까.
    B(GY, {"gl": [-2.1, 5.6, 344], "he": [2.1, 5.6, 16]}, look=GF, text="일분 뒤에도, 옆에 있을 걸 아니까.",
      do=[fc("gl", "smile"), fc("he", "smile"), look("he", 22, 0, "w1"), look("gl", -22, 0, "w2"), fc("gl", "laugh", "w4"), kp("he", CALM_S), kp("gl", CALM_S)],
      props=[cv(0.0, 5.6, 0.0, 9.4, 8.2)],
      shots=[vshot(0, size=0.58, el=1, fov=50)],
      sfx=[["mg_warm", 0.0, 0.55]]),
    # 43a 아, 딱 한 번만 빼고.
    B(GY, {"hg": [0.0, 6.2, 0]}, look=GF, text="아, 딱 한 번만 빼고.",
      do=[fc("hg", "wink"), *ramp("hg", CALM_S, ADJ, "w1", 0.0), fc("hg", "smug", "w3")],
      shots=[cam("hg", 0.44, -4, 0)],
      sfx=[["mg_glasson", "w1", 0.55]]),
    # 43b 1분 뒤, 선생님이 교실 문 앞에, 서 계셨다.
    B(BD, {"te": [6.4, -8.4, 0]}, look=BDO, lens=1, text="일분 뒤, 선생님이 교실 문 앞에, 서 계셨다.",
      do=[fc("te", "angry"), kp("te", FOLD), fc("te", "rage", "w5")],
      props=[cv(6.0, -8.4, 0.0, 6.8, 7.8)],
      shots=[vshot(0, size=0.60, el=0, fov=52)],
      sfx=[["mg_future", 0.0, 0.4], ["mg_heart", 0.4, 0.5], ["mg_sting", "w5", 0.5]]),
    # 44 얘들아, 뛰어!
    B(HA, {"he": [1.4, -26.0, 0], "gl": [-1.4, -26.0, 0], "kd": [3.6, -28.0, 0], "c0": [-3.6, -28.0, 0], "c1": [0.0, -29.0, 0], "c2": [2.4, -31.4, 0], "c3": [-2.4, -31.4, 0]}, look=HAD,
      do=[run(k, x, y + 48.0, -0.5, pace=0.6, stride=1.02) for k, x, y in (("he", 1.4, -26.0), ("gl", -1.4, -26.0), ("kd", 3.6, -28.0), ("c0", -3.6, -28.0), ("c1", 0.0, -29.0), ("c2", 2.4, -31.4), ("c3", -2.4, -31.4))] + fcs("laugh", "he", "gl", "kd", "c1") + fcs("cheer", "c0", "c2", "c3"),
      shots=[sh(0, ["he", "gl"], 0.30, "chest", 0, el=5, fov=58, follow=True, **W)],
      sfx=[["mg_crowdrun", 0.0, 0.65], ["mg_bell", 0.3, 0.45]]),
]

# 소리의 세기 봉우리가 늦게 오는 효과음은 그만큼 먼저 틀어 화면 동작과 맞춤 (효과음 README 표의 충격 시점)
SFX_LEAD = {"mg_ball": 0.30, "mg_duck": 0.10, "mg_freeze": 0.30, "mg_chair": 0.16, "mg_doors": 0.42, "mg_truth": 0.40, "mg_warm": 0.10, "mg_whoosh": 0.22}
for _b in BEATS:
    for _s in _b["sfx"]:
        _d = SFX_LEAD.get(_s[0])
        if _d and isinstance(_s[1], str):
            _m = re.match(r"(w\d+)([+-][\d.]+)?$", _s[1])
            _s[1] = "%s%+.2f" % (_m.group(1), float(_m.group(2) or 0) - _d)
