# -*- coding: utf-8 -*-
# 31편 장면 연출 (build_clip.py 가 exec 로 읽음). 무덤의 관은 (0, 0), 가게 계산대는 (0, 0), 가게 바깥 정면은 y -6


def fcs(f, *who):
    return [fc(k, f) for k in who]


def sink(who, to, at, dur=0.5):
    return dict(who=who, do="sink", to=to, at=at, dur=dur)


DY = -6.0                                      # 자동문 자리 (가게 바깥)


def door(open_at=None, **kw):
    return P("kw_door_open", 0.0, DY, 0.0, name="dr", delay=open_at, **kw) if open_at else P("kw_door", 0.0, DY, 0.0, name="dr", **kw)


KB = -1.75                                     # 계산대 뒤에 서는 y
CV = mk("cv", 0.0, 0.0, 0.0, 11.0, 11.5)
BIG = mk("cv", 0.0, 5.2, 0.7, 6.8, 6.6)        # 클로즈업 소품 틀
HOLDB = {"rarm.swing": 78, "rarm.raise": -22, "larm.swing": 60, "larm.raise": -20, "head.nod": 8}      # 두 손으로 가슴 앞에 들기
GIVEB = {"rarm.swing": 72, "rarm.raise": -4, "larm.swing": 14, "head.nod": 10}       # 아이에게 내밀기
LAMPH = {"rarm.swing": 70, "rarm.raise": 14, "larm.swing": 8}                          # 등불 들기
EATB = {"rarm.swing": 86, "rarm.raise": -14, "rarm.twist": 30, "larm.swing": 30, "head.nod": 4}
SCAN1 = {"rarm.swing": 96, "rarm.raise": 4, "larm.swing": -10, "larm.raise": 30, "head.nod": -4}
STIR_A = {"arms.swing": (66, 66), "arms.raise": (-20, 4), "torso.pitch": 12, "head.nod": 12}
STIR_B = {"arms.swing": (66, 66), "arms.raise": (4, -20), "torso.pitch": 12, "head.nod": 12}
WEAK = {"arms.swing": (34, 34), "arms.raise": (-6, -6), "torso.pitch": 8, "head.nod": 10}
ANGRYW = {"torso.pitch": 12, "head.nod": 4}
BELLYH = {"arms.swing": (66, 66), "arms.raise": (-22, -22), "head.nod": 9}

KING_UP = {"arms.swing": (16, 16), "arms.raise": (74, 74), "head.nod": -4}      # 왕의 넓은 어깨 망토가 볼을 덮지 않는 만세
BEATS = [
    # 1a 천 년 만에, 눈을 떴다.
    B(TB, {}, look=TDK, text="천 년 만에, 눈을 떴다.",
      props=[P("kw_coffin_open", 0.0, 0.0, 0.0, name="cf", delay="w3"), mk("cv", 0.0, 1.0, 0.0, 9.5, 9.5)],
      shots=[vshot(0, size=0.58, el=8, fov=54)],
      sfx=[["kw_tomb_air", 0.0, 0.5], ["kw_drip", 0.4, 0.4], ["kw_stone", "w3", 0.6]]),
    # 1b 무덤 속이었다.
    B(TB, {"kg": [0.0, 0.8, 0, 1.0]}, look=TDK, text="무덤 속이었다.",
      do=[sink("kg", 0.0, 0.05, 0.5), fc("kg", "awe"), look("kg", 24, 0, "w1"), pose("kg", {"arms.swing": (62, 62), "arms.raise": (4, 4)}, -0.6, keep=True), *ramp("kg", {"arms.swing": (62, 62), "arms.raise": (4, 4)}, {"arms.swing": (8, 8), "arms.raise": (6, 6)}, 0.35, 0.0)],
      props=[P("kw_coffin_open", 0.0, 0.0, 0.0, name="cf", delay=-3.0), mk("cv", 0.0, 1.0, 0.0, 7.0, 7.6)],
      shots=[vshot(0, size=0.56, el=6, fov=54)],
      sfx=[["kw_whoosh", 0.0, 0.35], ["kw_tomb_air", 0.0, 0.4]]),
    # 2 나는 노을국의 왕, 하람이다.
    B(TB, {"kg": [0.0, 6.5, 0]}, look=TDK,
      do=[fc("kg", "smug"), fc("kg", "proud", "w2"), *ramp("kg", {}, ARMS_X, "w1", 0.0)],
      shots=[sh(0, "kg", 0.47, "chest", 6, el=-3, fov=54, move="push", amount=0.1, **W)],
      sfx=[["kw_torch", 0.0, 0.35], ["kw_warm", "w2", 0.3]]),
    # 3 왕: 여봐라! 짐이 돌아왔다!
    B(TB, {"kg": [0.0, 5.0, 0]}, look=TOP,
      do=[fc("kg", "excited"), *ramp("kg", {}, KING_UP, "w1", -0.1), fc("kg", "cheer", "w1")],
      props=[mk("cv", 0.0, 5.0, 0.0, 8.0, 8.4)],
      shots=[vshot(0, size=0.56, el=-2, fov=56)],
      sfx=[["kw_echo", "w2+0.5", 0.45], ["kw_torch", 0.0, 0.3]]),
    # 4a 대답이 없었다.
    B(TB, {"kg": [0.0, 5.0, 0]}, look=TOP, text="대답이 없었다.",
      do=[pose("kg", KING_UP, -0.4, keep=True), fc("kg", "cheer"), fc("kg", "flustered", "w1")],
      props=[P("kw_bats", 0.0, 1.5, 5.2, name="bt"), mk("cv", 0.0, 4.0, 0.0, 10.0, 10.5)],
      shots=[vshot(0, size=0.60, el=2, fov=56)],
      sfx=[["kw_bats", 0.0, 0.5], ["kw_drip", "w1", 0.45]]),
    # 4b 보물은 하나도 없고,
    B(TB, {"kg": [0.0, 4.0, 180]}, look=TOP, text="보물은 하나도 없고,",
      do=[look("kg", 40, 0, 0.0), look("kg", -40, 0, "w1"), *ramp("kg", {}, SHRUG_S, "w1", 0.0)],
      props=[mk("cv", 0.0, 1.0, 0.0, 11.0, 11.0)],
      shots=[vshot(0, size=0.58, el=7, fov=58)],
      sfx=[["kw_tomb_air", 0.0, 0.4], ["kw_truth", 0.0, 0.25]]),
    # 4c 금관은, 나무 왕관으로 바뀌어 있었다.
    B(TB, {}, look=TDK, text="금관은, 나무 왕관으로 바뀌어 있었다.",
      props=[P("kw_crown_big", 0.0, 5.0, 1.2, name="cr"), BIG],
      shots=[vshot(0, size=0.50, el=5)],
      sfx=[["kw_comic", "w1", 0.4], ["kw_torch", 0.0, 0.25]]),
    # 5a 도둑이 든 게 분명했다.
    B(TB, {"kg": [0.0, 6.5, 0]}, look=TDK, text="도둑이 든 게 분명했다.",
      do=[fc("kg", "angry"), fc("kg", "rage", "w3"), *ramp("kg", {}, FIST, "w3", -0.1)],
      shots=[sh(0, "kg", 0.49, "chest", -5, el=0, fov=52, move="push", amount=0.1, **W)],
      sfx=[["kw_sting", "w3", 0.45]]),
    # 5b 나는 씩씩거리며, 궁궐로 갔다.
    B(ST, {"kg": [0.0, 4.0, 0]}, look=SDAY, text="나는 씩씩거리며, 궁궐로 갔다.",
      do=[pose("kg", ANGRYW, -0.4, keep=True), stroll("kg", 0.0, 14.0, 0.9, 0.85), fc("kg", "angry")],
      props=[door()],
      shots=[sh(0, "kg", 0.42, "chest", 4, el=2, fov=54, follow=True, **W)],
      sfx=[["kw_march", 0.0, 0.55], ["kw_wind", 0.0, 0.25]]),
    # 6 그런데 궁궐이 있던 자리에, 편의점이 서 있었다.
    B(ST, {"kg": [0.0, 5.5, 180]}, look=SDAY,
      do=[dict(who="kg", do="turn", yaw=180, at=-0.5), fc("kg", "shock")],
      props=[door(), mk("cv", 0.0, 0.0, 0.0, 13.0, 14.0)],
      shots=[vshot(0, size=0.60, el=6, fov=58)],
      sfx=[["kw_wind", 0.0, 0.3], ["kw_truth", "w4-0.3", 0.45]]),
    # 7a 나래: 어서 오세요!
    B(RM, {"na": [0.0, KB, 0]}, look=RDAY, text="어서 오세요.",
      do=[fc("na", "smile"), *ramp("na", {}, {"larm.swing": 34, "larm.raise": 84, "head.tilt": -5}, "w0", 0.0)],
      shots=[sh(0, "na", 0.44, "chest", 5, el=2, fov=52, move="push", amount=0.06, **W)],
      sfx=[["kw_chime", 0.0, 0.5], ["kw_hum", 0.0, 0.2]]),
    # 7b 일주일만 일할, 알바 면접 오셨죠?
    B(RM, {"na": [2.1, 4.6, 10], "kg": [-2.1, 5.4, 320]}, look=RDAY, text="일주일만 일할, 알바 면접 오셨죠?",
      do=[fc("na", "excited"), pose("na", SHRUG_S, 0, keep=True), fc("kg", "shock"), fc("kg", "suspicious", "w3")],
      shots=[sh(0, ["na", "kg"], 0.36, "chest", 0, el=4, fov=52, move="push", amount=0.06, **W)],
      sfx=[["kw_hum", 0.0, 0.2], ["kw_comic", "w3", 0.3]]),
    # 8 왕: 무엄하다! 여긴, 짐의 왕좌 자리다!
    B(RM, {"kg": [0.0, 6.5, 0]}, look=RDAY,
      do=[fc("kg", "rage"), pose("kg", POINT, 0, keep=True), fc("kg", "smug", "w3"), *ramp("kg", POINT, ARMS_X, "w3", -0.1)],
      shots=[sh(0, "kg", 0.47, "chest", -6, el=-3, fov=54, move="push", amount=0.08, **W)],
      sfx=[["kw_sting", 0.0, 0.4]]),
    # 9 나래: 거긴, 계산대 자리인데요.
    B(RM, {"na": [0.0, KB, 0]}, look=RDAY,
      do=[fc("na", "flustered"), pose("na", {"arms.swing": (50, 50), "arms.raise": (6, 6)}, 0, keep=True)],
      shots=[sh(0, "na", 0.42, "chest", -3, el=3, fov=52, move="push", amount=0.06, **W)],
      sfx=[["kw_hum", 0.0, 0.2], ["kw_register", "w1", 0.45]]),
    # 10a 왕 자리는 없고,
    B(RM, {"kg": [0.0, 6.5, 0]}, look=RDAY, text="왕 자리는 없고,",
      do=[fc("kg", "calm_sad"), *ramp("kg", {}, SAD, "w1", -0.2)],
      shots=[sh(0, "kg", 0.47, "chest", 4, el=2, fov=52, move="push", amount=0.06, **W)],
      sfx=[["kw_comic", "w2", 0.35]]),
    # 10b 알바 자리는, 하나 있었다.
    B(RM, {"kw": [-2.1, 5.2, 340], "na": [2.1, 5.0, 15]}, look=RDAY, text="알바 자리는, 하나 있었다.",
      do=[fc("na", "laugh"), pose("na", CLAP, 0, keep=True), fc("kw", "flustered"), look("kw", 0, 16, "w1")],
      shots=[sh(0, ["na", "kw"], 0.36, "chest", 0, el=4, fov=52, move="push", amount=0.06, **W)],
      sfx=[["kw_whoosh", 0.0, 0.35], ["kw_warm", "w2", 0.35]]),
    # 11 그렇게 나는, 천 년 만에, 첫 출근을 했다.
    B(RM, {"kw": [-0.7, KB, 0]}, look=RDAY,
      do=[hold("kw", "kw_scanner", 0), pose("kw", {"rarm.swing": 50, "rarm.raise": 10}, 0, keep=True), *ramp("kw", {"rarm.swing": 50, "rarm.raise": 10}, SCAN1, "w5", -0.1), fc("kw", "determined"), fc("kw", "proud", "w5")],
      shots=[sh(0, "kw", 0.42, "chest", 5, el=2, fov=52, move="push", amount=0.1, **W)],
      sfx=[["kw_hum", 0.0, 0.2], ["kw_beep", "w5+0.3", 0.5]]),
    # 12a 왕: 문이 저절로 열리다니.
    B(ST, {"kw": [0.0, 0.5, 180]}, look=SDAY, text="문이 저절로 열리다니.",
      do=[fc("kw", "awe"), *ramp("kw", {}, SPREAD, "w1", 0.3)],
      props=[door("w1"), mk("cv", 0.0, -2.0, 0.0, 10.0, 10.5)],
      shots=[vshot(0, size=0.58, el=5, fov=56)],
      sfx=[["kw_door", "w1", 0.6], ["kw_chime", "w1+0.4", 0.4]]),
    # 12b 참으로, 충성스러운 문이로다.
    B(ST, {"kw": [0.0, 3.5, 0]}, look=SDAY, text="참으로, 충성스러운 문이로다.",
      do=[fc("kw", "relief"), fc("kw", "proud", "w1"), *ramp("kw", {}, {"rarm.swing": 62, "rarm.raise": -34, "larm.swing": -8, "larm.raise": 24, "head.nod": 6}, "w0", 0.0)],
      props=[door()],
      shots=[sh(0, "kw", 0.47, "chest", 5, el=0, fov=54, move="push", amount=0.08, **W)],
      sfx=[["kw_warm", "w1", 0.35]]),
    # 13a 왕: 배고픈 백성에게, 어찌 돈을 받느냐!
    B(RM, {"kw": [0.0, KB, 0]}, look=RDAY, text="배고픈 백성에게, 어찌 돈을 받느냐.",
      do=[fc("kw", "worried"), fc("kw", "angry", "w2"), *ramp("kw", {}, {"larm.swing": 58, "larm.raise": 46, "torso.pitch": 4}, "w2", -0.1)],
      shots=[sh(0, "kw", 0.44, "chest", -5, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["kw_hum", 0.0, 0.2]]),
    # 13b 그냥 가져가라!
    B(RM, {"kw": [0.0, KB, 0], "p0": [2.5, 5.2, 15], "p2": [-2.5, 5.2, 345]}, look=RDAY, text="그냥 가져가라.",
      do=[fc("kw", "laugh"), pose("kw", SIDE_UP, 0, keep=True), hold("p0", "kw_snack", 0), hold("p2", "kw_snack", 0), pose("p0", {"rarm.swing": 76, "rarm.raise": 6}, 0, keep=True), pose("p2", {"rarm.swing": 76, "rarm.raise": 6}, 0, keep=True)] + fcs("cheer", "p0", "p2"),
      shots=[sh(0, ["p0", "kw", "p2"], 0.32, "chest", 0, el=7, fov=54, move="push", amount=0.05, **W)],
      sfx=[["kw_crowd", 0.0, 0.4], ["kw_warm", 0.0, 0.3]]),
    # 14 나래: 폐하! 그러면 저희, 진짜 망해요!
    B(RM, {"na": [0.0, 6.0, 0]}, look=RDAY,
      do=[fc("na", "scream"), pose("na", {"arms.swing": (120, 120), "arms.raise": (34, 34), "head.nod": -4}, 0, keep=True), fc("na", "furious_t", "w1"), *ramp("na", {"arms.swing": (120, 120), "arms.raise": (34, 34)}, {"arms.swing": (60, 60), "arms.raise": (10, 10), "torso.pitch": 6}, "w1", -0.1)],
      shots=[sh(0, "na", 0.47, "chest", 4, el=0, fov=54, move="push", amount=0.08, **W)],
      sfx=[["kw_sting", 0.0, 0.4], ["kw_comic", "w3", 0.3]]),
    # 15a 사실 가게는, 이미 망해 가고 있었다.
    B(RM, {"kw": [-1.7, 3.0, 340], "na": [0.8, KB, 0]}, look=RNT, text="사실 가게는, 이미 망해 가고 있었다.",
      do=[*[pose("na", {"arms.swing": (44, 44), "arms.raise": (-10, -10), "head.nod": 10}, 0, keep=True)], fc("na", "calm_sad"), fc("kw", "worried"), look("kw", -30, 0, 0.0)],
      props=[mk("cv", 0.0, 1.5, 0.0, 9.0, 9.4)],
      shots=[vshot(0, size=0.60, el=5, fov=60)],
      sfx=[["kw_hum", 0.0, 0.3], ["kw_clock", 0.0, 0.3]]),
    # 15b 일주일 뒤면, 문을 닫는다고 했다.
    B(RM, {}, look=RNT, text="일주일 뒤면, 문을 닫는다고 했다.",
      props=[P("kw_calendar", 0.0, 6.0, 1.0, name="cl", delay=30.0), mk("cv", 0.0, 6.2, 0.7, 6.8, 6.6)],
      shots=[vshot(0, size=0.50, el=3)],
      sfx=[["kw_clock", 0.0, 0.4]]),
    # 16a 나래: 할머니가 그러셨어요.
    B(RM, {"na": [0.0, 6.0, 0]}, look=RNT, text="할머니가 그러셨어요.",
      do=[fc("na", "calm_sad"), look("na", 18, -10, 0.0)],
      shots=[sh(0, "na", 0.49, "chest", 5, el=0, fov=52, move="push", amount=0.05, **W)],
      sfx=[["kw_hum", 0.0, 0.2]]),
    # 16b 이 가게 불은, 절대 끄면 안 된다고.
    B(RM, {}, look=RNT, text="이 가게 불은, 절대 끄면 안 된다고.",
      props=[P("kw_lamp_big", 0.0, 5.0, 1.0, name="lb"), BIG],
      shots=[vshot(0, size=0.50, el=1)],
      sfx=[["kw_fire", 0.0, 0.25], ["kw_warm", "w2", 0.35]]),
    # 16c 이유는, 아무도 몰라요.
    B(RM, {"na": [2.15, 5.6, 20], "kw": [-2.15, 5.6, 335]}, look=RNT, text="이유는, 아무도 몰라요.",
      do=[fc("na", "worried"), pose("na", SHRUG_S, 0, keep=True), fc("kw", "suspicious"), look("kw", 10, 0, 0.0)],
      shots=[sh(0, ["na", "kw"], 0.36, "chest", 0, el=4, fov=52, move="push", amount=0.05, **W)],
      sfx=[["kw_hum", 0.0, 0.2]]),
    # 17 이상했다. 그 말이, 왠지 낯익었다.
    B(RM, {"kw": [0.0, 6.2, 0]}, look=RNT,
      do=[fc("kw", "suspicious"), look("kw", 14, -12, 0.0), *ramp("kw", {}, THINK, "w1", -0.1), fc("kw", "awe", "w3")],
      shots=[sh(0, "kw", 0.49, "chest", -5, el=0, fov=52, move="push", amount=0.1, **W)],
      sfx=[["kw_truth", "w1", 0.35], ["kw_hum", 0.0, 0.15]]),
    # 18a 그리고 매일 밤 열두 시,
    B(ST, {"ko": [0.0, 1.5, 180]}, look=SNT, text="그리고 매일 밤 열두 시,",
      props=[door(), mk("cv", 0.0, -1.0, 0.0, 12.0, 13.0)],
      shots=[vshot(0, size=0.60, el=7, fov=56)],
      sfx=[["kw_midnight", 0.0, 0.5], ["kw_wind", 0.0, 0.3]]),
    # 18b 문밖에 꼬마 하나가 서 있었다.
    B(ST, {"ko": [0.0, 5.0, 0]}, look=SNT, text="문밖에 꼬마 하나가 서 있었다.",
      do=[fc("ko", "calm_sad"), pose("ko", {"arms.swing": (40, 40), "arms.raise": (-14, -14)}, 0, keep=True)],
      props=[door()],
      shots=[sh(0, "ko", 0.42, "chest", 4, el=6, fov=54, move="push", amount=0.08, **W)],
      sfx=[["kw_wind", 0.0, 0.35]]),
    # 19a 찐빵만 한참 보다가,
    B(RM, {}, look=RNT, text="찐빵만 한참 보다가,",
      props=[P("kw_bun_big", 0.0, 5.0, 1.0, name="bn"), BIG],
      shots=[vshot(0, size=0.50, el=5)],
      sfx=[["kw_steam", 0.0, 0.4]]),
    # 19b 그냥 돌아갔다.
    B(ST, {"ko": [0.0, 1.0, 0]}, look=SNT, text="그냥 돌아갔다.",
      do=[pose("ko", {"head.nod": 10, "torso.pitch": 6}, 0, keep=True), stroll("ko", 0.0, 7.0, 0.5, 0.55), fc("ko", "calm_sad")],
      props=[door()],
      shots=[sh(0, "ko", 0.42, "chest", 5, el=8, fov=54, follow=True, **W)],
      sfx=[["kw_steps", 0.0, 0.35], ["kw_wind", 0.0, 0.3]]),
    # 20 왕: 꼬마야. 왜 들어오지 않느냐?
    B(ST, {"kw": [-1.9, 3.0, 330], "ko": [1.9, 4.2, 25]}, look=SNT,
      do=[fc("kw", "smile"), fc("kw", "worried", "w1"), pose("kw", {"torso.pitch": 10, "head.nod": 12, "rarm.swing": 40}, 0, keep=True), fc("ko", "shock"), look("ko", -20, -14, 0.0)],
      props=[door()],
      shots=[sh(0, "kw", 0.44, "chest", -6, el=0, fov=52, move="push", amount=0.05, **W), sh("w1", ["kw", "ko"], 0.34, "chest", 0, el=6, fov=54, move="push", amount=0.05, **W)],
      sfx=[["kw_wind", 0.0, 0.3]]),
    # 21a 콩이: 돈이 없어요.
    B(ST, {"ko": [0.0, 5.0, 0]}, look=SNT, text="돈이 없어요.",
      do=[fc("ko", "calm_sad"), look("ko", 0, 14, 0.0), pose("ko", {"arms.swing": (40, 40), "arms.raise": (-16, -16)}, 0, keep=True)],
      props=[door()],
      shots=[sh(0, "ko", 0.47, "chest", 5, el=5, fov=52, move="push", amount=0.05, **W)],
      sfx=[["kw_wind", 0.0, 0.3]]),
    # 21b 그래도 여긴, 밤에도 환해서 좋아요.
    B(ST, {"ko": [0.0, 5.0, 0]}, look=SNT, text="그래도 여긴, 밤에도 환해서 좋아요.",
      do=[fc("ko", "shy"), fc("ko", "smile", "w2"), look("ko", 0, -8, "w2"), *ramp("ko", {}, {"arms.swing": (20, 20), "arms.raise": (40, 40), "head.nod": -6}, "w3", 0.0)],
      props=[door()],
      shots=[sh(0, "ko", 0.44, "chest", -5, el=3, fov=52, move="push", amount=0.08, **W)],
      sfx=[["kw_warm", "w2", 0.4], ["kw_wind", 0.0, 0.2]]),
    # 22a 나는 품에서, 첫 일당을 꺼냈다.
    B(ST, {"kw": [0.0, 4.5, 0]}, look=SNT, text="나는 품에서, 첫 일당을 꺼냈다.",
      do=[hold("kw", "kw_envelope", "w2"), pose("kw", {"rarm.swing": 60, "rarm.raise": -34, "head.nod": 10}, 0, keep=True), *ramp("kw", {"rarm.swing": 60, "rarm.raise": -34, "head.nod": 10}, HOLDB, "w2", 0.0), fc("kw", "calm_sad"), fc("kw", "smile", "w2")],
      props=[door()],
      shots=[sh(0, "kw", 0.49, "chest", 5, el=1, fov=52, move="push", amount=0.08, **W)],
      sfx=[["kw_paper", "w2", 0.5]]),
    # 22b 천 년 만에 번, 첫 돈이었다.
    B(RM, {}, look=RNT, text="천 년 만에 번, 첫 돈이었다.",
      props=[P("kw_pay_big", 0.0, 5.0, 1.0, name="pay"), BIG],
      shots=[vshot(0, size=0.50, el=6)],
      sfx=[["kw_coin", "w0", 0.5]]),
    # 23a 왕: 자, 찐빵이다. 짐이 산다.
    B(RM, {"kw": [-1.7, 5.2, 320], "ko": [1.8, 5.6, 40]}, look=RNT, text="자, 찐빵이다. 짐이 산다.",
      do=[hold("kw", "kw_bun", 0), pose("kw", HOLDB, 0, keep=True), *ramp("kw", HOLDB, GIVEB, "w2", -0.1), fc("kw", "proud"), fc("ko", "awe"), look("ko", 0, -12, 0.0)],
      shots=[sh(0, ["kw", "ko"], 0.34, "chest", 0, el=5, fov=52, move="push", amount=0.06, **W)],
      sfx=[["kw_register", "w2", 0.45], ["kw_steam", 0.0, 0.3]]),
    # 23b 식기 전에 먹거라.
    B(RM, {"ko": [0.0, 6.0, 0]}, look=RNT, text="식기 전에 먹거라.", mute=True,
      do=[hold("ko", "kw_bun", 0), pose("ko", HOLDB, 0, keep=True), *ramp("ko", HOLDB, EATB, "w1", 0.0), *ramp("ko", EATB, HOLDB, "w2", 0.35), fc("ko", "excited"), fc("ko", "relief", "w2")],
      shots=[sh(0, "ko", 0.49, "chest", 5, el=4, fov=52, move="push", amount=0.06, **W)],
      sfx=[["kw_bite", "w2", 0.5], ["kw_warm", "w2", 0.4]]),
    # 24a 하지만 일주일은, 금방 갔다.
    B(RM, {}, look=RNT, text="하지만 일주일은, 금방 갔다.",
      props=[P("kw_calendar", 0.0, 6.0, 1.0, name="cl", delay=0.1), mk("cv", 0.0, 6.2, 0.7, 6.8, 6.6)],
      shots=[vshot(0, size=0.50, el=3)],
      sfx=[["kw_clock", 0.0, 0.5]]),
    # 24b 마지막 밤, 열두 시.
    B(RM, {"kw": [-2.05, 2.4, 350], "na": [2.05, 2.4, 10]}, look=RNT, text="마지막 밤, 열두 시.",
      do=fcs("calm_sad", "kw", "na") + [pose("kw", SAD, 0, keep=True), pose("na", SAD, 0, keep=True)],
      props=[mk("cv", 0.0, 2.0, 0.0, 9.0, 9.4)],
      shots=[vshot(0, size=0.58, el=3, fov=56)],
      sfx=[["kw_midnight", 0.0, 0.55]]),
    # 25a 나래: 할머니, 미안해요.
    B(RM, {"na": [0.0, 6.0, 0]}, look=RNT, text="할머니, 미안해요.",
      do=[fc("na", "teary"), fc("na", "cry", "w1"), pose("na", {"arms.swing": (60, 60), "arms.raise": (-28, -28), "head.nod": 8}, 0, keep=True)],
      shots=[sh(0, "na", 0.51, "chest", 4, el=0, fov=50, move="push", amount=0.08, **W)],
      sfx=[["kw_tear", "w1", 0.4], ["kw_hum", 0.0, 0.2]]),
    # 25b 이제, 불을 끌게요.
    B(RM, {}, look=RNT, text="이제, 불을 끌게요.",
      props=[P("kw_switch_big", 0.0, 5.0, 1.4, name="sw"), BIG],
      shots=[vshot(0, size=0.50, el=1)],
      sfx=[["kw_heart", 0.0, 0.4]]),
    # 26a 딸깍.
    B(RM, {}, look=ROFF, text="딸깍.",
      props=[P("kw_switch_off", 0.0, 5.0, 1.4, name="sw", delay="w0"), BIG],
      shots=[vshot(0, size=0.52, el=1)],
      sfx=[["kw_click_off", "w0", 0.65], ["kw_powerdown", "w0+0.1", 0.5]]),
    # 26b 가게가 어두워졌다.
    B(ST, {}, look=SOFF, text="가게가 어두워졌다.",
      props=[P("kw_door_off", 0.0, DY, 0.0, name="dr"), mk("cv", 0.0, -2.0, 0.0, 13.0, 14.0)],
      shots=[vshot(0, size=0.60, el=6, fov=56)],
      sfx=[["kw_wind", 0.0, 0.4]]),
    # 26c 그 순간, 모든 게 기억났다.
    B(RM, {"kw": [0.0, 6.5, 0]}, look=ROFF, text="그 순간, 모든 게 기억났다.",
      do=[fc("kw", "calm_sad"), fc("kw", "shock", "w2"), *ramp("kw", {}, {"arms.swing": (30, 30), "arms.raise": (14, 14), "head.nod": -6}, "w2", 0.0)],
      shots=[sh(0, "kw", 0.51, "chest", -4, el=0, fov=52, move="push", amount=0.14, **W)],
      sfx=[["kw_heart", 0.0, 0.4], ["kw_flash", "w2", 0.55]]),
    # 27a 천 년 전, 모질게 추운 겨울이었다.
    B(PA, {"kd": [0.0, 1.5, 180]}, look=PCOLD, text="천 년 전, 모질게 추운 겨울이었다.",
      props=[P("kw_snow", 0.0, 3.0, 0.0, name="sn"), mk("cv", 0.0, 0.0, 0.0, 12.0, 12.5)],
      shots=[vshot(0, size=0.60, el=7, fov=58)],
      sfx=[["kw_snowwind", 0.0, 0.5]]),
    # 27b 백성들이, 굶고 있었다.
    B(PA, {"q0": [2.7, 6.2, 15], "q1": [-2.7, 6.2, 345], "q2": [0.0, 8.0, 0]}, look=PCOLD, text="백성들이, 굶고 있었다.",
      do=[sitf("q0"), sitf("q1"), sitf("q2")] + fcs("calm_sad", "q0", "q1") + [fc("q2", "teary")] + [pose(k, BELLYH, -0.4, keep=True) for k in ("q0", "q1", "q2")],
      props=[P("kw_snow", 0.0, 3.0, 0.0, name="sn")],
      shots=[sh(0, ["q0", "q1", "q2"], 0.32, "chest", 0, el=10, fov=54, move="push", amount=0.05, **W)],
      sfx=[["kw_snowwind", 0.0, 0.45]]),
    # 28a 나는 보물도, 금관도,
    B(PA, {"kd": [-1.9, 5.0, 335]}, look=PCOLD, text="나는 보물도, 금관도,",
      do=[fc("kd", "calm_sad"), fc("kd", "determined", "w1"), look("kd", 12, 12, 0.0), *ramp("kd", {}, {"larm.swing": 50, "larm.raise": 10, "torso.pitch": 6}, "w1", 0.0)],
      props=[P("kw_chest_full", 2.1, 5.2, 0.0, name="ch")],
      shots=[sh(0, ["kd", "prop:ch"], 0.36, "chest", 0, el=8, fov=54, move="push", amount=0.05, **W)],
      sfx=[["kw_coin", "w1", 0.5], ["kw_snowwind", 0.0, 0.25]]),
    # 28b 모두 팔아, 밥을 지었다.
    B(PA, {"kp": [-1.5, 3.4, 20]}, look=PWARM, text="모두 팔아, 밥을 지었다.",
      do=[hold("kp", "kw_ladle_wood", 0), *shake("kp", STIR_A, STIR_B, -0.3, 9, 0.35), fc("kp", "smile")],
      props=[P("kw_pot", 1.2, 5.4, 0.0, name="pt"), mk("cv", 0.0, 4.4, 0.0, 7.6, 8.0)],
      shots=[vshot(0, size=0.56, el=9, fov=54)],
      sfx=[["kw_boil", 0.0, 0.5], ["kw_fire", 0.0, 0.35]]),
    # 29a 무덤이 빈 건, 도둑 때문이 아니었다.
    B(RM, {"kw": [0.0, 6.5, 0]}, look=ROFF, text="무덤이 빈 건, 도둑 때문이 아니었다.",
      do=[fc("kw", "awe"), fc("kw", "teary", "w3")],
      shots=[sh(0, "kw", 0.51, "chest", 4, el=0, fov=52, move="push", amount=0.08, **W)],
      sfx=[["kw_truth", 0.0, 0.4]]),
    # 29b 내가, 다 나눠 준 거였다.
    B(PA, {"kp": [0.0, 1.0, 0], "q0": [3.0, 6.6, 15], "q1": [-3.0, 6.6, 345]}, look=PWARM, text="내가, 다 나눠 준 거였다.",
      do=[fc("kp", "laugh"), pose("kp", SPREAD, 0, keep=True), hold("q0", "kw_bowl", 0), hold("q1", "kw_bowl", 0), pose("q0", {"rarm.swing": 74, "rarm.raise": -10}, 0, keep=True), pose("q1", {"rarm.swing": 74, "rarm.raise": -10}, 0, keep=True)] + fcs("tearsmile", "q0", "q1"),
      props=[P("kw_ricebowls", 0.0, 3.6, 0.0, name="rb")],
      shots=[sh(0, ["kp", "q0", "q1"], 0.32, "chest", 0, el=9, fov=54, move="push", amount=0.05, **W)],
      sfx=[["kw_warm", 0.0, 0.45], ["kw_fire", 0.0, 0.3]]),
    # 30 그리고 눈을 감기 전, 부엌지기 소녀에게, 마지막 명을 내렸다.
    B(PA, {"kp": [-1.7, 6.0, 335], "md": [2.0, 5.6, 35]}, look=PWARM,
      do=[pose("kp", WEAK, -0.4, keep=True), fc("kp", "calm_sad"), look("kp", 14, -8, 0.0), hold("md", "kw_lamp", 0), pose("md", LAMPH, 0, keep=True), fc("md", "worried"), fc("md", "teary", "w5"), look("md", 0, 10, 0.0)],
      shots=[sh(0, ["kp", "md"], 0.38, "chest", 0, el=5, fov=52, move="push", amount=0.1, **W)],
      sfx=[["kw_fire", 0.0, 0.35], ["kw_heart", 0.0, 0.3]]),
    # 31a 왕: 이 불을, 끄지 마라.
    B(PA, {"kp": [0.0, 7.0, 0]}, look=PWARM, text="이 불을, 끄지 마라.",
      do=[pose("kp", WEAK, -0.4, keep=True), fc("kp", "calm_sad"), fc("kp", "smile", "w2")],
      shots=[sh(0, "kp", 0.49, "chest", 5, el=4, fov=50, move="push", amount=0.06, **W)],
      sfx=[["kw_fire", 0.0, 0.3]]),
    # 31b 배고픈 이가, 언제든 찾아올 수 있게.
    B(PA, {"md": [0.0, 7.0, 0]}, look=PWARM, text="배고픈 이가, 언제든 찾아올 수 있게.", mute=True,
      do=[hold("md", "kw_lamp", 0), pose("md", LAMPH, 0, keep=True), fc("md", "teary"), fc("md", "cry", "w2"), look("md", 0, 8, 0.0)],
      shots=[sh(0, "md", 0.49, "chest", -5, el=3, fov=50, move="push", amount=0.08, **W)],
      sfx=[["kw_fire", 0.0, 0.3], ["kw_tear", "w3", 0.4]]),
    # 32a 소녀는 불을 지켰다.
    B(PA, {"md": [0.0, 6.0, 0]}, look=PWARM, text="소녀는 불을 지켰다.",
      do=[hold("md", "kw_lamp", 0), pose("md", LAMPH, 0, keep=True), fc("md", "determined")],
      shots=[sh(0, "md", 0.42, "chest", 4, el=2, fov=52, move="push", amount=0.06, **W)],
      sfx=[["kw_ignite", 0.0, 0.4]]),
    # 32b 그 딸이, 또 그 딸의 딸이,
    B(PA, {"m2": [2.15, 6.0, 10], "m3": [-2.15, 6.0, 350]}, look=PWARM, text="그 딸이, 또 그 딸의 딸이,",
      do=[d for k in ("m2", "m3") for d in (hold(k, "kw_lamp", 0), pose(k, LAMPH, 0, keep=True))] + fcs("smile", "m2", "m3"),
      shots=[sh(0, "m2", 0.44, "chest", 4, el=2, fov=52, move="push", amount=0.04, **W), sh("w2", ["m2", "m3"], 0.36, "chest", 0, el=3, fov=52, move="push", amount=0.05, **W)],
      sfx=[["kw_ignite", 0.0, 0.35], ["kw_ignite", "w2", 0.4]]),
    # 32c 천 년 동안.
    B(ST, {"na": [0.0, 5.6, 0], "m3": [2.6, 3.0, 10], "m2": [-2.6, 3.0, 350], "md": [0.0, 1.2, 0]}, look=SNT, text="천 년 동안.",
      do=[d for k in ("na", "m3", "m2") for d in (hold(k, "kw_lamp", 0), pose(k, LAMPH, 0, keep=True))] + fcs("smile", "na", "m3", "m2", "md") + [dict(who="md", do="hide", at=-1.0)],
      props=[door()],
      shots=[sh(0, ["na", "m3", "m2"], 0.33, "chest", 0, el=5, fov=54, move="pull", amount=0.05, **W)],
      sfx=[["kw_warm", 0.0, 0.5]]),
    # 33 나래: 그럼 할머니 말이, 폐하의, 명령이었어요?
    B(RM, {"na": [0.0, 6.0, 0]}, look=ROFF,
      do=[fc("na", "awe"), fc("na", "teary", "w3"), pose("na", {"arms.swing": (60, 60), "arms.raise": (-28, -28)}, 0, keep=True)],
      shots=[sh(0, "na", 0.49, "chest", 5, el=0, fov=52, move="push", amount=0.08, **W)],
      sfx=[["kw_heart", 0.0, 0.35]]),
    # 34a 나는 떨리는 손으로,
    B(RM, {"kw": [0.0, 6.0, 0]}, look=ROFF, text="나는 떨리는 손으로,",
      do=[fc("kw", "teary"), *ramp("kw", {}, {"rarm.swing": 84, "rarm.raise": 6, "head.nod": 4}, "w0", 0.0)],
      shots=[sh(0, "kw", 0.47, "chest", -6, el=0, fov=52, move="push", amount=0.08, **W)],
      sfx=[["kw_heart", 0.0, 0.45]]),
    # 34b 불을 다시 켰다.
    B(RM, {}, look="kw_store_relight", text="불을 다시 켰다.",
      props=[P("kw_lamp_light", 0.0, 5.0, 1.0, name="lb", delay="w1"), BIG],
      shots=[vshot(0, size=0.50, el=1)],
      sfx=[["kw_click_on", "w1", 0.6], ["kw_powerup", "w1", 0.45], ["kw_ignite", "w1", 0.45]]),
    # 35 왕: 천 년 동안, 고생했다. 정말, 고맙다.
    B(RM, {"kw": [-2.15, 5.4, 335], "na": [2.15, 5.4, 25]}, look=RGLOW,
      do=[fc("kw", "teary"), fc("kw", "tearsmile", "w4"), *ramp("kw", {}, {"torso.pitch": 12, "head.nod": 12, "arms.swing": (20, 20)}, "w4", 0.0), fc("na", "teary"), fc("na", "cry", "w4")],
      shots=[sh(0, "kw", 0.51, "chest", 5, el=0, fov=50, move="push", amount=0.06, **W), sh("w4", ["kw", "na"], 0.38, "chest", 0, el=4, fov=52, move="push", amount=0.06, **W)],
      sfx=[["kw_warm", 0.0, 0.45], ["kw_tear", "w4", 0.35]]),
    # 36a 그때, 문이 열렸다.
    B(RM, {"kw": [-2.1, 4.6, 350], "na": [2.1, 4.6, 10]}, look=RGLOW, text="그때, 문이 열렸다.",
      do=fcs("tearsmile", "kw", "na") + [fc("kw", "shock", "w1"), fc("na", "shock", "w1")],
      shots=[sh(0, ["kw", "na"], 0.36, "chest", 0, el=4, fov=52, move="push", amount=0.06, **W)],
      sfx=[["kw_door", "w1", 0.55], ["kw_chime", "w1+0.3", 0.5]]),
    # 36b 꼬마가, 온 동네 사람을 데려왔다.
    B(ST, {"ko": [0.0, 5.0, 0], "p0": [2.9, 2.4, 0], "p1": [-2.9, 2.4, 0], "p3": [5.2, 0.4, 0], "p4": [-5.2, 0.4, 0]}, look=SNT, text="꼬마가, 온 동네 사람을 데려왔다.",
      do=[stroll("ko", 0.0, 11.0, 0.6, 0.6, at=-0.6), stroll("p0", 2.9, 8.4, 0.55, 0.65, at=-0.6), stroll("p1", -2.9, 8.4, 0.55, 0.65, at=-0.6), stroll("p3", 5.2, 6.4, 0.55, 0.65, at=-0.6), stroll("p4", -5.2, 6.4, 0.55, 0.65, at=-0.6), hold("p0", "kw_lamp", 0), hold("p1", "kw_lamp", 0), pose("p0", LAMPH, 0, keep=True), pose("p1", LAMPH, 0, keep=True)] + fcs("smile", "p0", "p1", "p3", "p4") + [fc("ko", "cheer")],
      props=[door()],
      shots=[sh(0, ["ko", "p0", "p1"], 0.31, "chest", 0, el=6, fov=58, follow=True, **W)],
      sfx=[["kw_crowd", 0.0, 0.5], ["kw_steps", 0.0, 0.35]]),
    # 37 콩이: 여기예요! 밤에도 불 켜진 가게!
    B(ST, {"ko": [0.0, 5.0, 0], "p2": [3.2, 1.6, 15], "p4": [-3.2, 1.6, 345]}, look=SNT,
      do=[fc("ko", "excited"), pose("ko", {"rarm.swing": 14, "rarm.raise": 112, "head.nod": -4}, 0, keep=True), fc("ko", "laugh", "w1"), *ramp("ko", {"rarm.swing": 14, "rarm.raise": 112, "head.nod": -4}, SIDE_UP, "w1", -0.15, 8)] + fcs("cheer", "p2", "p4"),
      props=[door(), P("kw_spark", 0.0, 0.0, 1.0, name="sp")],
      shots=[sh(0, "ko", 0.37, "chest", 0, el=4, fov=56, move="push", amount=0.05, **W)],
      sfx=[["kw_warm", "w1", 0.45], ["kw_crowd", 0.0, 0.3]]),
    # 38a 손님은, 아침까지 끊이지 않았다.
    B(RM, {"kw": [-0.7, KB, 0], "p1": [2.6, 4.6, 160], "p3": [-2.6, 4.6, 200], "p0": [4.0, 8.0, 160]}, look=RGLOW, text="손님은, 아침까지 끊이지 않았다.",
      do=[hold("kw", "kw_scanner", 0), *shake("kw", SCAN1, {"rarm.swing": 64, "rarm.raise": -4, "larm.swing": 30, "head.nod": 10}, -0.3, 8, 0.4), fc("kw", "laugh"), dict(who="p0", do="hide", at=-1.0)],
      props=[mk("cv", 0.0, 1.5, 0.0, 9.0, 9.4)],
      shots=[vshot(0, size=0.60, el=4, fov=60)],
      sfx=[["kw_crowd", 0.0, 0.45], ["kw_beep", 0.3, 0.4], ["kw_beep", 1.1, 0.4], ["kw_register", 1.6, 0.35]]),
    # 38b 가게는, 문을 닫지 않았다.
    B(ST, {}, look=SDAWN, text="가게는, 문을 닫지 않았다.",
      props=[door("w1"), mk("cv", 0.0, -2.0, 0.0, 13.0, 14.0)],
      shots=[vshot(0, size=0.60, el=6, fov=56)],
      sfx=[["kw_door", "w1", 0.45], ["kw_wind", 0.0, 0.2]]),
    # 39a 내 나라는, 사라진 게 아니었다.
    B(ST, {"kw": [0.0, 2.0, 0]}, look=SDAWN, text="내 나라는, 사라진 게 아니었다.",
      do=[fc("kw", "relief"), fc("kw", "tearsmile", "w2"), pose("kw", {"arms.swing": (-6, -6), "arms.raise": (8, 8), "head.nod": -6}, 0, keep=True)],
      props=[door()],
      shots=[sh(0, "kw", 0.47, "chest", 6, el=-2, fov=54, move="push", amount=0.08, **W)],
      sfx=[["kw_warm", "w2", 0.4]]),
    # 39b 밤새, 불을 켜고 있었다.
    B(PA, {}, look=PWARM, text="밤새, 불을 켜고 있었다.",
      props=[P("kw_lamp_big", 0.0, 5.0, 1.0, name="lb"), P("kw_spark", 0.0, 2.5, 1.0, name="sp"), BIG],
      shots=[vshot(0, size=0.50, el=1)],
      sfx=[["kw_ignite", 0.0, 0.4], ["kw_fire", 0.0, 0.25]]),
    # 40a 그리고 나는, 새 왕좌를 찾았다.
    B(RM, {"kw": [0.0, 6.0, 0]}, look=RDAY, text="그리고 나는, 새 왕좌를 찾았다.",
      do=[fc("kw", "smug"), fc("kw", "proud", "w2"), *ramp("kw", {}, ARMS_X, "w2", -0.1)],
      shots=[sh(0, "kw", 0.47, "chest", -5, el=-3, fov=54, move="push", amount=0.08, **W)],
      sfx=[["kw_hum", 0.0, 0.15]]),
    # 40b 계산대 뒤, 작은 의자.
    B(RM, {}, look=RDAY, text="계산대 뒤, 작은 의자.",
      props=[P("kw_chair_big", 0.0, 5.0, 0.8, name="ch"), mk("cv", 0.0, 5.2, 0.5, 6.8, 6.6)],
      shots=[vshot(0, size=0.50, el=6)],
      sfx=[["kw_comic", "w2", 0.35]]),
    # 41 왕: 어서 오너라. 아니, 어서 오세요!
    B(RM, {"kw": [0.0, KB, 0]}, look=RDAY,
      do=[fc("kw", "smug"), pose("kw", {"rarm.swing": 70, "rarm.raise": 20, "larm.swing": -8, "larm.raise": 20}, 0, keep=True), fc("kw", "flustered", "w2"), fc("kw", "laugh", "w3"), *ramp("kw", {"rarm.swing": 70, "rarm.raise": 20, "larm.swing": -8, "larm.raise": 20}, {"rarm.swing": 30, "rarm.raise": 6, "larm.swing": 30, "larm.raise": 6, "torso.pitch": 12, "head.nod": 6}, "w3", -0.1)],
      shots=[sh(0, "kw", 0.44, "chest", 4, el=2, fov=52, move="push", amount=0.06, **W)],
      sfx=[["kw_chime", 0.0, 0.45], ["kw_comic", "w2", 0.3]]),
    # 42a 장군: 폐하!
    B(RM, {"ge": [0.0, 6.0, 0]}, look=RDAY, text="폐하.",
      do=[fc("ge", "excited"), pose("ge", SHOUT, 0, keep=True)],
      shots=[sh(0, "ge", 0.44, "chest", 3, el=-3, fov=56, move="push", amount=0.05, **W)],
      sfx=[["kw_armor", 0.0, 0.6], ["kw_sting", 0.0, 0.3]]),
    # 42b 소인도, 면접 보러 왔습니다!
    B(RM, {"ge": [2.15, 4.4, 15], "kw": [-2.15, 4.8, 340]}, look=RDAY, text="소인도, 면접 보러 왔습니다.",
      do=[fc("ge", "determined"), pose("ge", {"rarm.swing": 62, "rarm.raise": -36, "larm.swing": 0}, 0, keep=True), fc("ge", "laugh", "w3"), fc("kw", "shock"), fc("kw", "flustered", "w2"), *ramp("kw", {}, SHRUG_S, "w2", -0.1)],
      shots=[sh(0, ["ge", "kw"], 0.29, "chest", 0, el=3, fov=54, move="push", amount=0.01, **W)],
      sfx=[["kw_armor", 0.0, 0.4], ["kw_comic", "w3+0.6", 0.4], ["kw_warm", "w2", 0.3]]),
]

# 소리의 세기 봉우리가 늦게 오는 효과음은 그만큼 먼저 틀어 화면 동작과 맞춤
SFX_LEAD = {"kw_stone": 1.18, "kw_truth": 0.45, "kw_powerup": 0.60, "kw_flash": 0.22, "kw_whoosh": 0.23, "kw_ignite": 0.14, "kw_armor": 0.13}
for _b in BEATS:
    for _s in _b["sfx"]:
        _d = SFX_LEAD.get(_s[0])
        if _d and isinstance(_s[1], str):
            _m = re.match(r"(w\d+)([+-][\d.]+)?$", _s[1])
            _s[1] = "%s%+.2f" % (_m.group(1), float(_m.group(2) or 0) - _d)
