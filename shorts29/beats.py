# -*- coding: utf-8 -*-
# 29편 장면 연출 (build_clip.py 가 exec 로 읽음). 괴물은 (0, MY, 0) 에 놓음
MY = -20.0


def fcs(f, *who):
    return [fc(k, f) for k in who]


def sink(who, to, at, dur=0.5):
    return dict(who=who, do="sink", to=to, at=at, dur=dur)


def mon(kind="yg_mon", name="mon", y=MY, x=0.0, **kw):
    return P(kind, x, y, 0.0, name=name, **kw)


TBL = 5.0                                      # 집 식탁 가운데 y
SX, SY = 1.6, 2.45                             # 의자 자리 (식탁 뒤에 나란히)
SEATS = {"sd": "sodam", "mn": "mujin"}


def seat(who, f=None):
    """식탁 의자에 앉음: 다리는 가지런히, 두 팔은 앞으로 모아 옆 사람과 닿지 않게."""
    d = dict(who=who, do="sit", on=SEATS[who], at=-1.5, sway=0.3, slow=2.5)
    if f:
        d["face"] = f
    return [d, pose(who, {"legs.twist": 0, "legs.raise": 0, "arms.swing": (52, 52), "arms.raise": (-4, -4)}, -0.4, keep=True)]


SDP = {"sd": [SX, SY, 0]}
MNP = {"mn": [-SX, SY, 0]}
BOTH = dict(SDP, **MNP)
HALF = {"rarm.swing": 84, "rarm.raise": -10, "larm.swing": 10, "head.nod": 0}         # 반쪽을 내밀기
RAISE = {"rarm.swing": 130, "rarm.raise": 14, "rarm.twist": -34, "head.nod": -8}         # 손을 머리 바깥쪽 위로
EAT = {"rarm.swing": 103, "rarm.raise": -6, "rarm.twist": 48, "larm.swing": 30, "head.nod": 4}         # 한 입
NEAT = {"legs.twist": -12, "arms.swing": (44, 44), "arms.raise": (6, 6)}                 # 바닥에 나란히 앉을 때 서로 안 닿게
FRUITH = {"rarm.swing": 88, "rarm.raise": 16, "rarm.twist": -10, "larm.swing": 34, "head.nod": 2}      # 반쪽 열매를 가슴 옆에 들기 (신발이나 얼굴에 안 겹치게)
GIVE = {"rarm.swing": 66, "rarm.raise": -10, "larm.swing": 30, "head.nod": -6}           # 소담이가 두 손에 든 것을 내밂 (얼굴을 가리지 않게)
RIDE_Z = (17.75, 18.30, 18.71, 18.72, 18.34, 17.79, 17.39, 17.37)                       # 달리는 괴물 머리 위 자리의 높이 (3프레임 간격, 24프레임 반복. 괴물 README)


def ride(who, secs):
    """달리는 괴물 머리 위에 앉아 같이 위아래로 흔들림."""
    out = [sitf(who)]
    for k in range(int(secs * 8)):
        out.append(sink(who, -RIDE_Z[(k + 1) % 8] + 0.12, k * 0.125, 0.125))
    return out


SPOON = {"rarm.swing": 70, "rarm.raise": -16, "head.nod": 12}
BELLY = {"arms.swing": (72, 72), "arms.raise": (-20, -20), "head.nod": 6}   # 두 손으로 배를 감쌈
WALKTIRED = {"torso.pitch": 14, "head.nod": 14}
TOSS = {"arms.swing": (150, 150), "arms.raise": (24, 24), "lleg.swing": 34, "rleg.swing": -24, "torso.pitch": -18}
MV = mk("mv", 0.0, -12.0, 0.0, 22.0, 24.0)

BEATS = [
    # 1 이 세상엔, 바위가 빵이고, 폭포가 국물인 땅이 있다
    B(BR, {"mj": [-1.4, 5.2, 180]}, look=DAY,
      do=[dict(who="mj", do="hide", at=0.0), dict(who="mj", do="show", at="w5"), stroll("mj", -1.4, -3.4, 0.5, 0.7, at="w5-0.1"), fc("mj", "awe")],
      props=[mk("ca", -8.0, -7.0, 2.0, 9.0, 11.0), mk("cb", 0.0, -5.0, 0.0, 9.0, 8.0), mk("cv", -0.4, 0.0, 0.0, 11.0, 12.0)],
      shots=[vshot(0, "ca", size=0.62, el=4, fov=52), vshot("w3", "cb", size=0.60, el=10, fov=52), vshot("w5", "cv", size=0.62, el=3, fov=56)],
      sfx=loopsfx("yg_broth", 4, 0.45) + [["yg_truth", 0.2, 0.35]]),
    # 2a 나는 무진
    B(BR, {"mj": [0.0, 7.0, 0]}, look=DAY, text="나는 무진.",
      do=[fc("mj", "smile"), *ramp("mj", {}, dict(RAISE, **{"rarm.twist": -42, "head.nod": 0, "head.tilt": 6}), "w0", 0.1)],
      shots=[sh(0, "mj", 0.42, "chest", 6, el=0, fov=52, move="push", amount=0.08, **W)],
      sfx=[["yg_broth", 0.0, 0.25]]),
    # 2b 신기한 맛을 찾아다니는, 맛 사냥꾼이다
    B(BR, {"mj": [0.0, 6.0, 0]}, look=DAY, text="신기한 맛을 찾아다니는, 맛 사냥꾼이다.",
      do=[hold("mj", "yg_ladle", 0), fc("mj", "proud"), *ramp("mj", {"rarm.swing": 88, "rarm.raise": -4}, dict(RAISE, **{"larm.swing": -10, "larm.raise": 34}), "w3", -0.25)],
      props=[P("yg_spark", 0.0, 1.0, 0.5, name="sp")],
      shots=[sh(0, "mj", 0.36, "chest", -6, el=-3, fov=54, move="push", amount=0.1, **W)],
      sfx=[["yg_whoosh", "w3-0.1", 0.35], ["yg_warm", "w3", 0.35]]),
    # 3 그런데 내가 사냥꾼이 된 해, 동생 소담이가, 맛을 잃었다
    B(HM, SDP, look=DIM,
      do=[*seat("sd"), fc("sd", "calm_sad"), look("sd", 0, 14, "w6")],
      props=[P("yg_bowl", 0.75, TBL - 0.2, 2.0, name="bw"), mk("cv", 0.0, TBL, 0.0, 8.0, 6.6)],
      shots=[vshot(0, size=0.54, el=0, fov=54)],
      sfx=[["yg_fire", 0.0, 0.3]]),
    # 4 소담: 오빠. 뭘 먹어도, 종이 맛이야
    B(HM, SDP, look=DIM,
      do=[*seat("sd"), hold("sd", "yg_spoon", 0), pose("sd", SPOON, -0.4, keep=True), fc("sd", "calm_sad"), fc("sd", "teary", "w3")],
      shots=[sh(0, "sd", 0.36, "chest", 2, el=-1, fov=50, move="push", amount=0.08, **W)],
      sfx=[["yg_plate", 0.0, 0.3]]),
    # 5a 나는 귀한 재료를 찾아,
    B(FD, {"mj": [0.0, 1.0, 0]}, look=MORN, text="나는 귀한 재료를 찾아,",
      do=[stroll("mj", 0.0, 8.0, 0.75, 0.8), fc("mj", "determined")],
      shots=[sh(0, "mj", 0.38, "chest", 0, el=4, fov=54, follow=True, **W)],
      sfx=[["yg_step_grass", 0.0, 0.45], ["yg_wind", 0.0, 0.3]]),
    # 5b 더 멀리, 더 오래 떠났다
    B(FD, {"mj": [0.0, 9.0, 180]}, look=DUSK, text="더 멀리, 더 오래 떠났다.",
      do=[stroll("mj", 0.0, -6.0, 0.75, 0.8), fc("mj", "neutral")],
      props=[mk("cv", 0.0, 2.0, 0.0, 10.0, 11.0)],
      shots=[vshot(0, size=0.52, el=8, fov=56)],
      sfx=[["yg_step_grass", 0.0, 0.4], ["yg_wind", 0.0, 0.35]]),
    # 6a 국물 폭포에서,
    B(BR, {"mj": [-1.2, 5.0, 0]}, look=BSUN, text="국물 폭포에서,",
      do=[run("mj", -1.2, 13.0, 0.0, pace=0.75, stride=0.7), fc("mj", "excited")],
      shots=[sh(0, "mj", 0.36, "chest", 0, el=8, fov=56, follow=True, **W)],
      sfx=[["yg_broth", 0.0, 0.45], ["yg_run_grass", 0.0, 0.4]]),
    # 6b 집채만 한 버섯을 따고,
    B(BR, {"mj": [-3.7, 6.0, 330]}, look=BSUN, text="집채만 한 버섯을 따고,",
      do=[fc("mj", "grit"), hold("mj", "yg_ladle", 0), *ramp("mj", {}, {"rarm.swing": 150, "rarm.raise": 20}, "w0", 0.0), pose("mj", {"rarm.swing": 60, "rarm.raise": 6, "torso.twist": 20, "torso.pitch": 10}, "w2", keep=True), fc("mj", "cheer", "w2+0.4")],
      props=[P("yg_mush_cut", 2.7, 1.0, 0.0, name="mc", delay="w2"), mk("cv", -0.3, 3.0, 0.0, 12.0, 11.5)],
      shots=[vshot(0, size=0.52, el=6, fov=56)],
      sfx=[["yg_chop", "w2", 0.6], ["yg_broth", 0.0, 0.3]]),
    # 7a 고추 화산 꼭대기에서,
    B(PP, {"mj": [0.0, 0.0, 0]}, look=HOT, text="고추 화산 꼭대기에서,",
      do=[run("mj", 0.0, 9.0, 0.0, pace=0.7, stride=0.6), fc("mj", "grit")],
      shots=[sh(0, "mj", 0.34, "chest", 0, el=8, fov=56, follow=True, **W)],
      sfx=[["yg_lava", 0.0, 0.45], ["yg_run_grass", 0.0, 0.35]]),
    # 7b 불타는 고추도 땄다
    B(PP, {"mj": [0.0, 6.0, 0]}, look=HOT, text="불타는 고추도 땄다.",
      do=[hold("mj", "yg_chili", 0), pose("mj", {"rarm.swing": 100, "rarm.raise": 26}, -0.4, keep=True), *ramp("mj", {"rarm.swing": 100, "rarm.raise": 26}, {"rarm.swing": 112, "rarm.raise": 30, "larm.swing": 20, "larm.raise": 24, "head.nod": -8}, "w1", -0.2), fc("mj", "pain"), fc("mj", "laugh", "w1")],
      shots=[sh(0, "mj", 0.38, "chest", 6, el=-2, fov=54, move="push", amount=0.08, **W)],
      sfx=[["yg_lava", 0.0, 0.35], ["yg_pick", "w1-0.1", 0.55]]),
    # 8 소담: 미안해, 오빠. 아무 맛도 안 나
    B(HM, BOTH, look=DIM,
      do=[*seat("sd"), *seat("mn"), hold("sd", "yg_spoon", 0), pose("sd", SPOON, -0.4, keep=True), fc("sd", "calm_sad"), fc("sd", "teary", "w3"), fc("mn", "smile"), fc("mn", "worried", "w2")],
      props=[P("yg_dish2", 1.9, TBL - 0.1, 2.0, name="d2"), P("yg_dish1", -0.05, TBL + 0.3, 2.0, name="d1"), mk("cv", 0.0, TBL, 0.0, 8.0, 6.6)],
      shots=[sh(0, "sd", 0.36, "chest", 2, el=-1, fov=50, move="push", amount=0.05, **W), vshot("w2", size=0.54, el=0, fov=54)],
      sfx=[["yg_plate", 0.0, 0.3], ["yg_fire", 0.0, 0.25]]),
    # 9a 남은 건 하나. 잃어버린 맛이 돌아온다는,
    B(HM, {}, look=DIM, text="남은 건 하나. 잃어버린 맛이 돌아온다는,",
      props=[P("yg_map", 0.0, 6.0, 1.2, name="mp"), mk("cv", 0.0, 6.2, 0.6, 8.6, 7.2)],
      shots=[vshot(0, size=0.42, el=3)],
      sfx=[["yg_truth", 0.0, 0.4]]),
    # 9b 전설의 첫맛 열매
    B(FD, {}, look=NIGHT, text="전설의 첫맛 열매.",
      props=[P("yg_fruit_big", 0.0, 5.0, 1.2, name="fr"), P("yg_spark", 0.0, 2.0, 0.6, name="sp"), mk("cv", 0.0, 5.0, 0.6, 7.6, 7.6)],
      shots=[vshot(0, size=0.42, el=3)],
      sfx=[["yg_gold", 0.0, 0.55]]),
    # 10 그 열매는, 으르렁산의 괴물이 지킨다고 했다
    B(FD, {"mj": [0.0, 1.5, 180]}, look=DUSK,
      do=[stroll("mj", 0.0, -1.8, 0.4, 0.7)],
      props=[mon("yg_mon_sleep"), MV],
      shots=[vshot(0, "mv", size=0.60, el=5, fov=56)],
      sfx=[["yg_growl", "w2", 0.4], ["yg_wind", 0.0, 0.4]]),
    # 11 소담: 오빠, 이거 가져가. 내가 만든 주먹밥이야
    B(HM, {"sd": [2.0, 9.0, 40], "mj": [-2.2, 8.6, 325]}, look=DIM,
      do=[hold("sd", "yg_rice", 0), pose("sd", GIVE, -0.4, keep=True), fc("sd", "smile"), fc("mj", "awe"), fc("mj", "smile", "w3"), look("mj", 0, 12, 0.0)],
      shots=[sh(0, "sd", 0.36, "chest", 8, el=4, fov=52, move="push", amount=0.05, **W), sh("w3", ["sd", "mj"], 0.3, "chest", 0, el=5, fov=52, move="push", amount=0.05, **W)],
      sfx=[["yg_warm", "w3", 0.35], ["yg_fire", 0.0, 0.2]]),
    # 12 까맣게 탄 주먹밥이, 딱 하나였다
    B(HM, {}, look=WARM,
      props=[P("yg_rice_big", 0.0, 6.5, 0.05, name="rb"), mk("cv", 0.0, 6.7, -0.45, 7.6, 7.2)],
      shots=[vshot(0, size=0.42, el=4)],
      sfx=[["yg_comic", "w3", 0.35]]),
    # 13a 사흘을 굶으며 걸었다
    B(FD, {"mj": [0.0, 0.0, 0]}, look=DUSK, text="사흘을 굶으며 걸었다.",
      do=[pose("mj", WALKTIRED, -0.4, keep=True), stroll("mj", 0.0, 6.0, 0.5, 0.6), fc("mj", "dizzy")],
      shots=[sh(0, "mj", 0.38, "chest", 4, el=6, fov=54, follow=True, **W)],
      sfx=[["yg_step_grass", 0.0, 0.4], ["yg_wind", 0.0, 0.35]]),
    # 13b 주먹밥은, 아까워서 못 먹었다
    B(FD, {"mj": [0.0, 7.0, 0]}, look=DUSK, text="주먹밥은, 아까워서 못 먹었다.",
      do=[hold("mj", "yg_rice", 0), pose("mj", {"rarm.swing": 76, "rarm.raise": -26, "head.nod": 16}, -0.4, keep=True), fc("mj", "excited"), fc("mj", "sulky", "w1"), look("mj", 28, -4, "w2")],
      shots=[sh(0, "mj", 0.42, "chest", 6, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["yg_wind", 0.0, 0.3]]),
    # 14a 그런데 산이, 눈을 떴다
    B(FD, {"mj": [0.0, -1.8, 180]}, look=DUSK, text="그런데 산이, 눈을 떴다.",
      do=[fc("mj", "shock")],
      props=[mon("yg_mon_wake", delay="w2"), MV],
      shots=[vshot(0, "mv", size=0.58, el=5, fov=56)],
      sfx=[["yg_quake", 0.0, 0.45], ["yg_eye", "w2", 0.6], ["yg_wake", "w2", 0.55]]),
    # 14b 산이 통째로, 괴물이었다
    B(FD, {"mj": [0.0, 8.0, 0]}, look=DUSK, text="산이 통째로, 괴물이었다.",
      do=[fc("mj", "scream"), pose("mj", SCARED, -0.4, keep=True)],
      props=[mon()],
      shots=[sh(0, "mj", 0.30, "chest", 0, el=-4, fov=62, move="pull", amount=0.08, **W)],
      sfx=[["yg_sting", 0.0, 0.5]]),
    # 15 크르르르. 땅이 흔들리고, 바위가 굴러떨어졌다
    B(FD, {"mj": [0.0, -3.0, 180]}, look=DUSK,
      do=[fc("mj", "fear"), pose("mj", BLOCK, "w1", keep=True)],
      props=[mon(), P("yg_rocks", 0.0, -8.0, 0.0, name="rk", show="w2", delay="w2"), MV],
      shots=[vshot(0, "mv", size=0.54, el=4, fov=56)],
      sfx=[["yg_growl", 0.0, 0.65], ["yg_quake", "w1", 0.55]]),
    # 16 벨로: 비켜라, 꼬마! 열매는 우리 황금 냄비단 거다!
    B(FD, {"be": [0.0, 7.0, 0], "p0": [3.8, 4.0, 345], "p1": [-3.8, 4.0, 15]}, look=DUSK,
      do=fcs("rage", "be") + fcs("angry", "p0", "p1") + [pose("be", POINT, -0.4, keep=True), fc("be", "smug", "w2"), pose("be", ARMS_X, "w2", keep=True)],
      shots=[sh(0, "be", 0.40, "chest", -6, el=-4, fov=54, move="push", amount=0.05, **W), sh("w2", ["be", "p0", "p1"], 0.3, "chest", 0, el=2, fov=54, move="push", amount=0.06, **W)],
      sfx=[["yg_whoosh", 0.0, 0.4], ["yg_comic", "w2", 0.3]]),
    # 17a 단장이 대포를 쐈다
    B(FD, {"be": [-3.0, 6.0, 335]}, look=DUSK, text="단장이 대포를 쐈다.",
      do=[fc("be", "excited"), pose("be", POINT, -0.4, keep=True), pose("be", {"rarm.swing": 60, "rarm.raise": 30, "torso.pitch": -8}, "w2", keep=True)],
      props=[P("yg_cannon", 1.8, 4.6, 0.0, name="cn"), P("yg_boom", 1.8, 7.0, 2.2, name="bm", scale=0.6, show="w2", delay="w2", hide="w2+0.7")],
      shots=[sh(0, ["be", "prop:cn"], 0.32, "chest", 0, el=6, fov=54, move="push", amount=0.05, **W)],
      sfx=[["yg_cannon", "w2", 0.65]]),
    # 17b 괴물은 콧김 한 번에, 모두 날려 버렸다
    B(FD, {"be": [0.0, -5.0, 180], "p0": [3.4, -3.6, 180], "p1": [-3.4, -3.6, 180]}, look=DUSK, text="괴물은 콧김 한 번에, 모두 날려 버렸다.",
      do=[pose(k, STOP, -0.4, keep=True) for k in ("be", "p0", "p1")] + [pose(k, TOSS, "w4", keep=True) for k in ("be", "p0", "p1")]
      + [sink("be", -66.0, "w4", 1.0), sink("p0", -62.0, "w4+0.08", 1.0), sink("p1", -64.0, "w4+0.04", 1.0)] + [dict(who=k, do="hide", at="w4+1.05") for k in ("be", "p0", "p1")],
      props=[mon("yg_mon_snort", delay="w1"), P("yg_wind", 0.0, -4.0, 0.0, name="wd", show="w3", delay="w3"), MV],
      shots=[vshot(0, "mv", size=0.54, el=5, fov=56)],
      sfx=[["yg_snort", "w2", 0.6], ["yg_blow", "w4", 0.6]]),
    # 18 이제, 나 혼자 남았다
    B(FD, {"mj": [0.0, -3.0, 180]}, look=DUSK,
      do=[fc("mj", "fear")],
      props=[mon(), MV],
      shots=[vshot(0, "mv", size=0.62, el=7, fov=56)],
      sfx=[["yg_heart", 0.0, 0.55]]),
    # 19a 괴물이 코앞까지 다가왔다
    B(FD, {"mj": [0.0, 0.8, 180]}, look=DUSK, text="괴물이 코앞까지 다가왔다.",
      props=[P("yg_mon", 0.0, -20.0, 0.0, name="mon", path=[["w0", 0.0, -24.0, 0, 0.0], ["w2+0.5", 0.0, -14.0, 0, 0.0]]), mk("cv", 0.0, -4.0, 0.0, 16.0, 17.0)],
      shots=[vshot(0, size=0.60, el=4, fov=56)],
      sfx=[["yg_quake", 0.0, 0.5], ["yg_heart", 0.0, 0.45]]),
    # 19b 나는, 눈을 꼭 감았다
    B(FD, {"mj": [0.0, 7.0, 0]}, look=DUSK, text="나는, 눈을 꼭 감았다.",
      do=[fc("mj", "fear"), pose("mj", SCARED, -0.4, keep=True), fc("mj", "grit", "w1")],
      props=[mon(y=-17.0)],
      shots=[sh(0, "mj", 0.42, "chest", 0, el=0, fov=54, move="push", amount=0.08, **W)],
      sfx=[["yg_heart", 0.0, 0.55]]),
    # 20a 크르르르. 어?
    B(FD, {"mj": [0.0, 7.0, 0]}, look=DUSK, text="크르르르. 어?",
      do=[fc("mj", "grit"), pose("mj", SCARED, -0.4, keep=True), fc("mj", "wink", "w1-0.1"), pose("mj", {"head.tilt": 10}, "w1-0.1", keep=True)],
      props=[mon(y=-17.0)],
      shots=[sh(0, "mj", 0.42, "chest", 0, el=0, fov=54, move="push", amount=0.04, **W)],
      sfx=[["yg_tummy", 0.0, 0.65], ["yg_comic", "w1", 0.3]]),
    # 20b 이 소리, 입에서 나는 게 아니었다
    B(FD, {}, look=DUSK, text="이 소리, 입에서 나는 게 아니었다.",
      props=[mon("yg_mon_rumble"), mk("cv", 0.0, -11.0, 7.0, 13.0, 12.0)],
      shots=[vshot(0, size=0.50, el=2, fov=52)],
      sfx=[["yg_tummy", 0.3, 0.5]]),
    # 21a 배였다.
    B(FD, {}, look=DUSK, text="배였다.",
      props=[mon("yg_mon_rumble"), mk("cv", 0.0, -10.0, 1.2, 10.0, 8.0)],
      shots=[vshot(0, size=0.46, el=1, fov=52)],
      sfx=[["yg_tummy", 0.0, 0.65]]),
    # 21b 으르렁이 아니라, 꼬르륵이었다
    B(FD, {"mj": [0.0, 7.0, 0]}, look=DUSK, text="으르렁이 아니라, 꼬르륵이었다.",
      do=[fc("mj", "shock"), fc("mj", "flustered", "w2"), pose("mj", SHRUG_S, "w2", keep=True)],
      props=[mon("yg_mon_rumble")],
      shots=[sh(0, "mj", 0.36, "chest", 4, el=-2, fov=56, move="push", amount=0.08, **W)],
      sfx=[["yg_tummy", "w2", 0.6]]),
    # 22 무진: 너, 배고프구나?
    B(FD, {"mj": [0.0, 6.0, 150]}, look=DUSK,
      do=[turn("mj", 8, 0.05), fc("mj", "smile"), look("mj", 0, -6, 0.0)],
      props=[mon("yg_mon_sad")],
      shots=[sh(0, "mj", 0.34, "chest", 4, el=-2, fov=58, move="push", amount=0.08, **W)],
      sfx=[["yg_warm", 0.0, 0.35]]),
    # 23 그런데 발밑에 쌓인 고기는, 한 입도 먹지 않았다
    B(FD, {"mj": [0.0, 0.5, 185]}, look=DUSK,
      do=[fc("mj", "suspicious")],
      props=[mon("yg_mon_sad"), P("yg_meatpile", 6.0, -5.0, 0.0, name="m0", scale=0.85), P("yg_meatpile", -6.2, -5.4, 0.0, name="m1", yaw=160, scale=0.85), mk("cv", 0.0, -6.0, 0.0, 17.0, 18.0)],
      shots=[vshot(0, size=0.58, el=8, fov=56)],
      sfx=[["yg_wind", 0.0, 0.35], ["yg_truth", "w4", 0.3]]),
    # 24a 나는 하나뿐인 주먹밥을,
    B(FD, {"mj": [0.0, 7.0, 0]}, look=NIGHT, text="나는 하나뿐인 주먹밥을,",
      do=[hold("mj", "yg_rice", 0), pose("mj", {"rarm.swing": 76, "rarm.raise": -26, "larm.swing": 60, "larm.raise": -20, "head.nod": 14}, -0.4, keep=True), fc("mj", "calm_sad"), fc("mj", "smile", "w1")],
      shots=[sh(0, "mj", 0.42, "chest", 4, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["yg_wind", 0.0, 0.25]]),
    # 24b 반으로 쪼갰다
    B(FD, {}, look=NIGHT, text="반으로 쪼갰다.",
      props=[P("yg_rice_split", 0.0, 5.0, 1.4, name="rs", delay="w1"), mk("cv", 0.0, 5.2, 0.6, 8.0, 7.6)],
      shots=[vshot(0, size=0.42, el=4)],
      sfx=[["yg_split", "w1", 0.6]]),
    # 25 무진: 좀 탔지만, 내 동생이 만든 거야. 같이 먹자
    B(FD, {"mj": [2.9, 1.0, 340]}, look=NIGHT,
      do=[hold("mj", "yg_rice_half", 0), pose("mj", HALF, -0.4, keep=True), fc("mj", "shy"), fc("mj", "smile", "w2"), fc("mj", "laugh", "w5"), pose("mj", {"rarm.swing": 120, "rarm.raise": 16, "head.nod": -8}, "w5", keep=True)],
      props=[mon("yg_mon_near"), mk("cv", 0.6, -2.0, 0.0, 12.5, 13.0)],
      shots=[vshot(0, size=0.50, el=2, fov=56), sh("w5", "mj", 0.40, "chest", 10, el=0, fov=56, move="push", amount=0.05, **W)],
      sfx=[["yg_warm", "w5", 0.4]]),
    # 26a 괴물은 백 년 만에, 밥을 먹었다
    B(FD, {"mj": [-3.6, -2.0, 8]}, look=NIGHT, text="괴물은 백 년 만에, 밥을 먹었다.",
      do=[hold("mj", "yg_rice_half", 0), pose("mj", FRUITH, -0.4, keep=True), *ramp("mj", FRUITH, EAT, "w3", -0.3), *ramp("mj", EAT, FRUITH, "w4", 0.35), fc("mj", "smile"), fc("mj", "relief", "w3")],
      props=[mon("yg_mon_chew"), mk("cv", 0.0, -6.0, 0.0, 15.0, 17.0)],
      shots=[vshot(0, size=0.58, el=4, fov=56)],
      sfx=[["yg_bite", "w4", 0.55], ["yg_chew", "w4+0.3", 0.5]]),
    # 26b 그리고, 울었다
    B(FD, {}, look=NIGHT, text="그리고, 울었다.",
      props=[mon("yg_mon_cry"), mk("cv", 0.0, -9.0, 7.0, 13.0, 12.0)],
      shots=[vshot(0, size=0.50, el=2, fov=52)],
      sfx=[["yg_tear", "w1", 0.55]]),
    # 27 그 순간, 괴물의 등에, 꽃이 활짝 피었다
    B(FD, {"mj": [0.0, -3.5, 180]}, look=NIGHT,
      do=[fc("mj", "awe")],
      props=[mon("yg_mon_bloom", delay="w3"), P("yg_petal", 0.0, 0.0, 2.0, name="pt", show="w5"), MV],
      shots=[vshot(0, "mv", size=0.58, el=9, fov=56)],
      sfx=[["yg_bloom", "w3", 0.65]]),
    # 28a 열매는, 지키는 게 아니었다
    B(FD, {"mj": [0.0, 7.0, 0]}, look=NIGHT, text="열매는, 지키는 게 아니었다.",
      do=[hold("mj", "yg_fruit", 0), pose("mj", {"rarm.swing": 80, "rarm.raise": -24, "larm.swing": 66, "larm.raise": -22, "head.nod": 10}, -0.4, keep=True), fc("mj", "awe")],
      props=[P("yg_petal", 0.0, 1.0, 1.0, name="pt")],
      shots=[sh(0, "mj", 0.42, "chest", 4, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["yg_gold", 0.0, 0.5]]),
    # 28b 괴물이 행복해야, 열리는 거였다
    B(FD, {"mj": [-3.4, -2.0, 25]}, look=NIGHT, text="괴물이 행복해야, 열리는 거였다.",
      do=[hold("mj", "yg_fruit", 0), pose("mj", {"rarm.swing": 80, "rarm.raise": -24}, -0.4, keep=True), fc("mj", "laugh")],
      props=[mon("yg_mon_happy0"), P("yg_petal", 0.0, -6.0, 2.0, name="pt"), MV],
      shots=[vshot(0, "mv", size=0.54, el=5, fov=56)],
      sfx=[["yg_warm", 0.0, 0.5]]),
    # 29 괴물은 나를 태우고, 집까지 달려 줬다
    B(FD, {"mr": [0.0, MY + 1.5, 0, -RIDE_Z[0] + 0.12]}, look=RUN,
      do=[*ride("mr", 5.0), fc("mr", "laugh"), pose("mr", {"legs.twist": -14, "larm.swing": 150, "larm.raise": 26, "rarm.swing": 40, "rarm.raise": 10}, "w1", keep=True)],
      props=[mon("yg_mon_run0"), P("yg_petal", 0.0, 0.0, 2.0, name="pt"), MV],
      shots=[vshot(0, "mv", size=0.56, el=3, fov=56)],
      sfx=[["yg_mon_run", 0.0, 0.6], ["yg_wind", 0.0, 0.4]]),
    # 30 무진: 소담아! 이제 맛이 날 거야!
    B(HM, {"mn": [0.0, 9.6, 0]}, look=WARM,
      do=[hold("mn", "yg_fruit", 0), pose("mn", {"rarm.swing": 130, "rarm.raise": 20, "head.nod": -6}, -0.4, keep=True), fc("mn", "cheer"), fc("mn", "excited", "w1")],
      props=[P("yg_spark", 0.0, 7.8, 0.0, name="sp", scale=0.72)],
      shots=[sh(0, "mn", 0.38, "chest", 6, el=0, fov=54, move="push", amount=0.1, **W)],
      sfx=[["yg_door", 0.0, 0.5], ["yg_gold", "w1", 0.4]]),
    # 31 소담이가, 열매를 한 입 베어 물었다
    B(HM, BOTH, look=WARM,
      do=[*seat("sd"), *seat("mn"), hold("sd", "yg_fruit", 0), pose("sd", dict(SPOON, **{"larm.raise": -14, "larm.swing": 50}), -0.35, keep=True), pose("mn", {"arms.swing": (54, 54), "arms.raise": (-14, -14)}, -0.35, keep=True), *ramp("sd", SPOON, EAT, "w2", 0.1), *ramp("sd", EAT, FRUITH, "w3", 0.6), fc("sd", "excited"), fc("sd", "relief", "w3"), fc("mn", "excited")],
      props=[mk("cv", 0.55, TBL, 0.0, 8.0, 6.6)],
      shots=[vshot(0, size=0.47, el=0, fov=54), sh("w2", "sd", 0.36, "chest", 2, el=-1, fov=50, move="push", amount=0.06, **W)],
      sfx=[["yg_bite", "w3+0.1", 0.6]]),
    # 32 소담: 미안해, 오빠. 아무 맛도, 안 나
    B(HM, SDP, look=DIM,
      do=[*seat("sd"), hold("sd", "yg_fruit", 0), pose("sd", {"rarm.swing": 62, "rarm.raise": -20, "head.nod": 14}, -0.4, keep=True), fc("sd", "calm_sad"), fc("sd", "teary", "w2")],
      shots=[sh(0, "sd", 0.37, "chest", 2, el=-1, fov=50, move="push", amount=0.08, **W)],
      sfx=[["yg_sting", 0.0, 0.25]]),
    # 33a 다리에 힘이 풀렸다
    B(HM, {"mn": [0.0, 10.0, 0]}, look=DIM, text="다리에 힘이 풀렸다.",
      do=[sitf("mn"), fc("mn", "shock"), fc("mn", "calm_sad", "w1"), look("mn", 0, 8, "w1")],
      shots=[sh(0, "mn", 0.38, "chest", -4, el=10, fov=52, move="push", amount=0.1, **W)],
      sfx=[["yg_heart", 0.0, 0.4]]),
    # 33b 그때, 꼬르륵. 이번엔, 내 배였다
    B(HM, {"mn": [0.0, 10.0, 0]}, look=DIM, text="그때, 꼬르륵. 이번엔, 내 배였다.",
      do=[sitf("mn"), fc("mn", "calm_sad"), fc("mn", "flustered", "w1"), pose("mn", BELLY, "w1+0.1", keep=True), fc("mn", "shy", "w3")],
      shots=[sh(0, "mn", 0.40, "chest", 4, el=10, fov=52, move="push", amount=0.05, **W)],
      sfx=[["yg_tummy_s", "w1", 0.7]]),
    # 34 소담: 오빠, 굶었어? 자, 반씩 먹자
    B(HM, {"sd": [1.9, 9.6, 40], "mn": [-2.1, 9.6, 320]}, look=WARM,
      do=[sitf("mn"), hold("sd", "yg_fruit", 0), pose("sd", {"rarm.swing": 50, "rarm.raise": -12}, -0.4, keep=True), fc("sd", "worried"), fc("sd", "smile", "w2"), *ramp("sd", {"rarm.swing": 50, "rarm.raise": -12}, GIVE, "w2"), fc("mn", "shy"), fc("mn", "awe", "w3"), look("mn", 14, -4, 0.0)],
      shots=[sh(0, "sd", 0.40, "chest", 8, el=6, fov=52, move="push", amount=0.05, **W), sh("w2", ["sd", "mn"], 0.32, "chest", 0, el=6, fov=52, move="push", amount=0.05, **W)],
      sfx=[["yg_warm", "w2", 0.4]]),
    # 35a 소담이가 열매를 쪼갰다
    B(HM, {}, look=WARM, text="소담이가 열매를 쪼갰다.",
      props=[P("yg_fruit_split", 0.0, 6.5, 0.1, name="fs", delay="w2"), mk("cv", 0.0, 6.7, -0.6, 8.0, 7.6)],
      shots=[vshot(0, size=0.42, el=4)],
      sfx=[["yg_split", "w2", 0.6], ["yg_gold", "w2", 0.4]]),
    # 35b 우리는, 같이 먹었다
    B(HM, {"sd": [2.15, 9.4, 14], "mn": [-2.35, 9.4, 348]}, look=WARM, text="우리는, 같이 먹었다.",
      do=[sitf("sd"), sitf("mn"), pose("sd", NEAT, -0.4, keep=True), pose("mn", NEAT, -0.4, keep=True), hold("sd", "yg_fruit_half", 0), hold("mn", "yg_fruit_half", 0), pose("sd", FRUITH, -0.4, keep=True), pose("mn", FRUITH, -0.4, keep=True), *ramp("sd", FRUITH, EAT, "w1", -0.25), *ramp("mn", FRUITH, EAT, "w1", -0.15), *ramp("sd", EAT, FRUITH, "w1", 0.75), *ramp("mn", EAT, FRUITH, "w1", 0.85)] + fcs("smile", "sd", "mn") + [fc("sd", "relief", "w2"), fc("mn", "relief", "w2")],
      shots=[sh(0, ["sd", "mn"], 0.34, "chest", 0, el=5, fov=52, move="push", amount=0.08, **W)],
      sfx=[["yg_bite", "w2", 0.6]]),
    # 36 소담: 어? 달다. 오빠, 달아!
    B(HM, {"sd": [2.15, 9.4, 14], "mn": [-2.35, 9.4, 338]}, look=WARM,
      do=[sitf("sd"), sitf("mn"), pose("sd", NEAT, -0.4, keep=True), pose("mn", NEAT, -0.4, keep=True), hold("sd", "yg_fruit_half", 0), pose("sd", FRUITH, -0.4, keep=True), fc("sd", "shock"), fc("sd", "excited", "w1"), fc("sd", "tearsmile", "w2"), fc("mn", "shock"), fc("mn", "tearsmile", "w3")],
      props=[P("yg_spark", 0.0, 7.6, 0.0, name="sp", show="w1", scale=0.72)],
      shots=[sh(0, "sd", 0.42, "chest", 6, el=5, fov=50, move="push", amount=0.06, **W), sh("w2", ["sd", "mn"], 0.34, "chest", 0, el=5, fov=52, move="push", amount=0.06, **W)],
      sfx=[["yg_gold", "w1", 0.55]]),
    # 37a 그제야 알았다. 내가 떠날 때마다,
    B(HM, {"mn": [0.0, 9.6, 0]}, look=WARM, text="그제야 알았다. 내가 떠날 때마다,",
      do=[sitf("mn"), fc("mn", "awe"), fc("mn", "calm_sad", "w2")],
      shots=[sh(0, "mn", 0.42, "chest", -4, el=10, fov=50, move="push", amount=0.08, **W)]),
    # 37b 소담이는 빈 의자 옆에서, 혼자 밥을 먹었다
    B(HM, SDP, look=DIM, text="소담이는 빈 의자 옆에서, 혼자 밥을 먹었다.",
      do=[*seat("sd"), hold("sd", "yg_spoon", 0), pose("sd", SPOON, -0.4, keep=True), fc("sd", "calm_sad"), look("sd", 0, 14, "w2")],
      props=[P("yg_bowl", 0.75, TBL - 0.2, 2.0, name="bw"), mk("cv", 0.75, TBL, 0.0, 8.0, 6.6)],
      shots=[vshot(0, size=0.49, el=0, fov=54)],
      sfx=[["yg_plate", "w2", 0.35]]),
    # 38 동생이 잃어버린 건, 맛이 아니라, 나였다
    B(HM, {"mn": [0.0, 9.6, 0]}, look=WARM,
      do=[sitf("mn"), fc("mn", "calm_sad"), fc("mn", "teary", "w3"), fc("mn", "cry", "w5")],
      shots=[sh(0, "mn", 0.46, "chest", 4, el=10, fov=50, move="push", amount=0.1, **W)],
      sfx=[["yg_heart", 0.0, 0.3], ["yg_tear", "w5", 0.4]]),
    # 39 무진: 미안해. 이제, 매일 같이 먹자
    B(HM, {"mn": [-1.25, 9.4, 300], "sd": [1.25, 9.4, 60]}, look=WARM,
      do=[pose("mn", {"arms.swing": (78, 78), "arms.raise": (20, 20), "head.nod": 8}, -0.4, keep=True), pose("sd", {"arms.swing": (62, 62), "arms.raise": (22, 22), "head.nod": -6}, -0.4, keep=True), fc("mn", "tearsmile"), fc("sd", "tearsmile")],
      shots=[sh(0, ["mn", "sd"], 0.36, "chest", 0, el=4, fov=50, move="push", amount=0.1, **W)],
      sfx=[["yg_warm", "w1", 0.45]]),
    # 40a 나는 사냥을 그만두고,
    B(FD, {"mj": [0.0, 7.0, 0]}, look=MORN, text="나는 사냥을 그만두고,",
      do=[fc("mj", "proud"), pose("mj", ARMS_X, -0.4, keep=True)],
      shots=[sh(0, "mj", 0.38, "chest", 6, el=-2, fov=54, move="push", amount=0.08, **W)],
      sfx=[["yg_wind", 0.0, 0.3]]),
    # 40b 세상에서 제일 긴 식탁을 만들었다
    B(FD, {}, look=MORN, text="세상에서 제일 긴 식탁을 만들었다.",
      props=[P("yg_table_long", 0.0, 0.0, 0.0, name="tb"), mk("cv", 0.0, 2.0, 0.0, 12.0, 12.0)],
      shots=[vshot(0, size=0.56, el=17, fov=58)],
      sfx=[["yg_party", 0.0, 0.5]]),
    # 41 이제 밥때가 되면, 황금 냄비단도, 산도, 걸어온다
    B(FD, {"be": [0.0, -1.0, 0], "p0": [3.4, -3.0, 0], "p1": [-3.4, -3.0, 0]}, look=MORN,
      do=[stroll("be", 0.0, 7.0, 0.55, 0.65, "carry", at=-0.7), stroll("p0", 3.4, 5.0, 0.55, 0.65, at=-0.7), stroll("p1", -3.4, 5.0, 0.55, 0.65, at=-0.7), hold("be", "yg_mush", 0), pose("be", BUCKET, -0.4, keep=True)] + fcs("laugh", "be") + fcs("smile", "p0", "p1"),
      props=[mon("yg_mon_happy", y=-26.0, x=-3.4), MV],
      shots=[sh(0, ["be", "p0", "p1"], 0.27, "chest", 0, el=2, fov=58, follow=True, **W)],
      sfx=[["yg_step_grass", 0.0, 0.4], ["yg_quake", "w5", 0.35]]),
    # 42 세상에서 제일 맛있는 맛. 그건, 같이 먹는 맛이었다
    B(FD, {"mj": [-2.3, 12.5, 350], "sd": [2.3, 12.5, 10], "be": [5.6, 4.0, 330], "p0": [-5.6, 4.0, 30], "v0": [5.6, 0.0, 330], "v2": [-5.6, 0.0, 30]}, look=MORN,
      do=fcs("proud", "mj") + fcs("laugh", "sd", "be", "v0") + fcs("cheer", "p0", "v2") + [hold("mj", "yg_ladle", 0), pose("mj", {"rarm.swing": 40, "rarm.raise": 20}, -0.4, keep=True)],
      props=[P("yg_table_long", 0.0, -4.0, 0.0, name="tb"), mon("yg_mon_happy", y=-32.0), mk("cv", 0.0, 6.0, 0.0, 12.5, 12.0)],
      shots=[sh(0, ["mj", "sd"], 0.32, "chest", 0, el=6, fov=54, move="push", amount=0.05, **W), vshot("w3", size=0.58, el=12, fov=58)],
      sfx=[["yg_party", 0.0, 0.5], ["yg_warm", "w4", 0.4]]),
    # 43 소담: 오빠! 산이, 또 배고프대!
    B(FD, {"sd": [2.8, 0.5, 350]}, look=MORN,
      do=[fc("sd", "excited"), pose("sd", {"rarm.swing": 14, "rarm.raise": 112, "head.nod": -4}, -0.4, keep=True), fc("sd", "laugh", "w2")],
      props=[mon("yg_mon_happy", x=-1.0), mk("cv", 0.6, 0.0, 0.0, 11.5, 13.0)],
      shots=[vshot(0, size=0.60, el=2, fov=56)],
      sfx=[["yg_tummy", "w3+0.6", 0.7], ["yg_comic", "w1", 0.3]]),
]

# 소리의 세기 봉우리가 늦게 오는 효과음은 그만큼 먼저 틀어 화면 동작과 맞춤 (장면 맨 앞에서 시작하는 소리는 그대로)
SFX_LEAD = {"yg_wake": 0.5, "yg_snort": 0.35, "yg_truth": 0.3, "yg_gold": 0.25, "yg_growl": 0.12, "yg_quake": 0.12, "yg_eye": 0.1, "yg_split": 0.1, "yg_chop": 0.09, "yg_whoosh": 0.2}
for _b in BEATS:
    for _s in _b["sfx"]:
        _d = SFX_LEAD.get(_s[0])
        if _d and isinstance(_s[1], str):
            _m = re.match(r"(w\d+)([+-][\d.]+)?$", _s[1])
            _s[1] = "%s%+.2f" % (_m.group(1), float(_m.group(2) or 0) - _d)
