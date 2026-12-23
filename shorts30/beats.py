# -*- coding: utf-8 -*-
# 30편 장면 연출 (build_clip.py 가 exec 로 읽음)


def fcs(f, *who):
    return [fc(k, f) for k in who]


def sink(who, to, at, dur=0.5):
    return dict(who=who, do="sink", to=to, at=at, dur=dur)


def show_from(at, *who):
    return [dict(who=k, do="hide", at=-1.0) for k in who] + [dict(who=k, do="show", at=at) for k in who]


# 등에 타는 자리 (소품 원점 기준 y, z). 각 README 의 값
SEAT = {"fly": (-0.6, 2.5), "up": (-2.1, 0.6), "gold": (-1.45, 4.3)}
RIDEP = {"legs.twist": -14, "arms.swing": (62, 62), "arms.raise": (-6, -6), "torso.pitch": 8, "head.nod": -6}       # 두 손으로 목을 잡음
RIDEUP = dict(RIDEP, **{"torso.pitch": -52, "head.nod": 14})       # 위로 솟을 때 몸도 같이 눕힘
RIDEW = {"legs.twist": -14, "larm.swing": 60, "larm.raise": -6, "rarm.swing": 14, "rarm.raise": 116, "head.nod": -6}       # 한 손은 높이


def on(kind, x, y, z, yaw=0):
    """소품 등에 앉은 사람 자리 (place 4번째 값: 음수 = 위로)."""
    sy, sz = SEAT[kind]
    r = np.radians(yaw)
    return [x - sy * np.sin(r), y + sy * np.cos(r), yaw, -(z + sz)]


def smooth(pts, step=0.125):
    """[(t, x, y, z)] 를 부드러운 곡선으로 잘게 나눔 (속도가 꺾이지 않게)."""
    t = [p[0] for p in pts]
    v = np.array([p[1:] for p in pts], float)
    m = np.gradient(v, t, axis=0)
    out = []
    for q in np.append(np.arange(t[0], t[-1], step), t[-1]):
        i = min(len(t) - 2, max(0, int(np.searchsorted(t, q, "right")) - 1))
        h = t[i + 1] - t[i]
        u = (q - t[i]) / h
        c = (2 * u**3 - 3 * u**2 + 1) * v[i] + (u**3 - 2 * u**2 + u) * h * m[i] + (3 * u**2 - 2 * u**3) * v[i + 1] + (u**3 - u**2) * h * m[i + 1]
        out.append([round(float(q), 3)] + [round(float(w), 3) for w in c])
    return out


def ppath(pts, yaw=0):
    """소품 path (t, x, y, yaw, z)."""
    return [[t, x, y, yaw, z] for t, x, y, z in smooth(pts)]


def glide(who, pts):
    """탄 사람을 같은 길로 (처음 자리 = pts 첫 점의 on())."""
    q = smooth(pts)
    return dict(who=who, do="glide", at=0.0, pts=[[t, x - q[0][1], y - q[0][2], z - q[0][3]] for t, x, y, z in q])


BLAST = [(0.0, 0.0, -1.6, 0.8), (0.5, 0.0, -0.6, 2.0), (4.2, 0.0, 1.6, 4.0)]
UPG = [(0.0, 0.0, 1.0, 1.0), (0.7, 0.2, -5.0, 6.0), (2.6, 1.0, -28.0, 26.0)]      # 26a 세 마리가 날아오르는 길
UPB = [(0.0, 6.8, 0.0, 1.0), (0.8, 7.0, -6.0, 5.0), (2.6, 7.6, -30.0, 21.0)]
UPR = [(0.0, -6.8, 0.0, 1.0), (0.75, -7.0, -6.0, 5.5), (2.6, -7.6, -30.0, 24.0)]
PASS = [(0.0, 1.0, -34.0, 9.0), (1.3, 2.0, -22.0, 10.0), (3.0, 3.9, -4.0, 11.0)]      # 33 세빈 뒤에서 따라오는 길
PASB = [(0.0, 7.6, 8.0, 7.6), (0.75, 7.7, -11.0, 8.1), (1.5, 7.8, -30.0, 8.6), (3.2, 8.0, -62.0, 9.4)]      # 32b 제쳐지는 파란 드래곤
PASR = [(0.0, -8.4, 5.0, 5.2), (0.6, -8.4, 1.0, 5.3), (1.4, -8.4, -14.0, 5.9), (2.2, -8.4, -30.0, 6.4), (3.2, -8.4, -48.0, 6.9)]      # 32b 초록 드래곤
GOAL = [(0.0, 0.0, -20.0, 0.6), (1.1, 0.0, -4.0, 0.4), (2.6, 0.0, 9.0, 0.6)]

RAISE = {"rarm.swing": 130, "rarm.raise": 14, "rarm.twist": -34, "head.nod": -8}
HOLDF = {"rarm.swing": 78, "rarm.raise": -22, "larm.swing": 60, "larm.raise": -22, "head.nod": 14}      # 가슴 앞에 들고 내려다봄
CALL = {"rarm.swing": 124, "rarm.raise": 2, "larm.swing": 12, "head.tilt": 6}       # 수화기를 귀 옆에
REACH = {"rarm.swing": 92, "rarm.raise": 6, "larm.swing": 40, "larm.raise": 14, "torso.pitch": 8, "head.nod": -4}
BOXARMS = {"arms.swing": (66, 66), "arms.raise": (-12, -12), "head.nod": -4}       # 두 팔로 상자를 안음
CROSSF = {"arms.swing": (16, 16), "arms.raise": (30, 30), "torso.pitch": -6, "head.nod": -8}
V11 = mk("cv", 0.0, 0.0, 0.0, 11.0, 11.0)
BOX0 = (0.0, 0.0)                      # 큰 상자 자리 (앞면 y 2.5)

BEATS = [
    # 1a 우리 마을에서는, 열네 살이 되면,
    B(SK, {}, look=SKY, text="우리 마을에서는, 열네 살이 되면,",
      props=[P("ud_blue_fly", 5.0, -8.0, 9.0, name="d0", path=[[0.0, 6.0, -12.0, 0, 10.0], [3.4, 2.2, 0.0, 0, 7.8]]),
             P("ud_green_fly", -5.0, -12.0, 4.0, name="d1", path=[[0.0, -6.0, -16.0, 0, 3.6], [3.0, -3.4, -1.0, 0, 3.0]]),
             P("ud_white_fly", 0.0, -20.0, 12.0, name="d2", path=[[0.0, 0.0, -26.0, 0, 14.0], [3.0, -1.0, -14.0, 0, 13.0]]), mk("cv", 0.0, -4.0, 0.0, 15.0, 17.0)],
      shots=[vshot(0, size=0.62, el=2, fov=58)],
      sfx=[["ud_wind", 0.0, 0.4], ["ud_take", 0.0, 0.5], ["ud_pass", "w3", 0.4]]),
    # 1b 드래곤을 탄다
    B(YD, {"nr": [0.0, 6.0, 26]}, look=DAY, text="드래곤을 탄다.",
      do=[fc("nr", "excited"), look("nr", 14, -18, 0.0), *ramp("nr", {}, RAISE, "w0", 0.0)],
      shots=[sh(0, "nr", 0.42, "chest", 4, el=-3, fov=54, move="push", amount=0.1, **W)],
      sfx=[["ud_warm", 0.0, 0.35]]),
    # 2a 그런데 새 드래곤은,
    B(RC, {"sb": [2.4, 4.4, 10]}, look=RDAY, text="그런데 새 드래곤은,",
      do=[fc("sb", "smug"), pose("sb", ARMS_X, -0.4, keep=True)],
      props=[P("ud_gold_stand", -1.4, 0.0, 0.0, name="gd"), P("ud_spark", 0.0, -3.0, 2.0, name="sp"), mk("cv", 0.4, 1.0, 0.0, 11.0, 10.5)],
      shots=[vshot(0, size=0.56, el=3, fov=56)],
      sfx=[["ud_whoosh", 0.0, 0.35]]),
    # 2b 집 한 채 값이다
    B(MK, {}, look=MDUSK, text="집 한 채 값이다.",
      props=[P("ud_price", 0.0, 5.0, 0.0, name="pr"), mk("cv", 0.0, 5.2, 0.0, 8.4, 7.6)],
      shots=[vshot(0, size=0.54, el=4)],
      sfx=[["ud_coin", 0.0, 0.5], ["ud_sting", "w1", 0.3]]),
    # 3 그래서 나는, 중고로 샀다
    B(MK, {"nr": [0.0, 6.5, 0]}, look=MDUSK,
      do=[hold("nr", "ud_piggy", 0), pose("nr", {"rarm.swing": 76, "rarm.raise": -16, "larm.swing": 20}, -0.4, keep=True), fc("nr", "neutral"), fc("nr", "proud", "w2")],
      shots=[sh(0, "nr", 0.44, "chest", 6, el=1, fov=52, move="push", amount=0.08, **W)],
      sfx=[["ud_market", 0.0, 0.35], ["ud_comic", "w2", 0.4]]),
    # 4 거의 새것. 불 잘 나옴. 단, 환불은 안 됨
    B(MK, {}, look=MDUSK,
      props=[P("ud_ad", 0.0, 6.5, 2.3, name="ad", scale=0.6), mk("cv", 0.0, 6.6, -0.4, 4.8, 6.4)],
      shots=[vshot(0, size=0.66, el=2)],
      sfx=[["ud_paper", 0.0, 0.5], ["ud_market", 0.0, 0.3], ["ud_truth", "w5", 0.35]]),
    # 5 판매자는, 긴 외투에, 모자를 푹 눌러쓰고 있었다
    B(MK, {"nr": [2.5, 4.4, 145]}, look=MDUSK,
      do=[fc("nr", "suspicious"), dict(who="nr", do="hide", at="w3")],
      props=[P("ud_seller", -1.0, 1.0, 0.0, name="sl", yaw=8), mk("cv", 0.6, 2.0, 0.0, 10.8, 8.8), mk("cs", -1.0, 1.0, 1.6, 5.0, 4.4)],
      shots=[vshot(0, size=0.52, el=3, fov=54), vshot("w3", "cs", size=0.42, el=-2, fov=48)],
      sfx=[["ud_market", 0.0, 0.4], ["ud_truth", 0.0, 0.35]]),
    # 6a 말 한마디 없이, 상자만 두고,
    B(MK, {"nr": [4.4, 2.6, 130]}, look=MDUSK, text="말 한마디 없이, 상자만 두고,",
      do=[fc("nr", "flustered")],
      props=[P("ud_box", 0.2, 0.6, 0.0, name="bx", scale=0.8), P("ud_seller", -4.0, 2.2, 0.0, name="sl", yaw=22, scale=0.95), mk("cv", 0.1, 2.0, 0.0, 13.2, 9.0)],
      shots=[vshot(0, size=0.46, el=3, fov=64)],
      sfx=[["ud_market", 0.0, 0.35], ["ud_box", "w3", 0.6]]),
    # 6b 후다닥 사라졌다
    B(MK, {"nr": [4.4, 2.6, 150]}, look=MDUSK, text="후다닥 사라졌다.",
      do=[fc("nr", "shock"), pose("nr", {"rarm.swing": 80, "rarm.raise": 10}, 0.0, keep=True)],
      props=[P("ud_box", 0.2, 0.6, 0.0, name="bx", scale=0.8), P("ud_seller_run", -4.4, 2.0, 0.0, name="sl", path=[[0.0, -4.0, 3.0, 190, 0.0], [0.55, -4.0, -2.4, 176, 0.0], [1.0, -1.2, -4.0, 92, 0.0], [1.4, 0.4, -4.0, 90, 0.0]]), mk("cv", 0.1, 2.0, 0.0, 13.2, 9.0)],
      shots=[vshot(0, size=0.46, el=3, fov=64)],
      sfx=[["ud_run", 0.0, 0.65], ["ud_whoosh", "w1", 0.35]]),
    # 7 상자를 열자, 통통한 아기 드래곤이, 고개를 내밀었다
    B(YD, {"nr": [4.7, 3.6, 130]}, look=DAY,
      do=[fc("nr", "excited"), fc("nr", "awe", "w2"), look("nr", 0, 6, 0.0)],
      props=[P("ud_box_lid", 0.0, 0.0, 0.0, name="bx", delay="w1"),
             P("ud_bung_t", 0.0, 0.0, -2.8, name="bb", path=[[0.0, 0.0, 0.0, 0, -2.8], ["w4", 0.0, 0.0, 0, -2.8], ["w4+0.22", 0.0, 0.1, 0, 0.9], ["w4+0.38", 0.0, 0.1, 0, 0.36]]), mk("cv", 1.0, 1.0, 0.0, 11.5, 9.4), mk("cb", 0.0, 1.0, 1.6, 6.4, 5.4)],
      shots=[vshot(0, size=0.52, el=8, fov=56), vshot("w3", "cb", size=0.44, el=6, fov=50)],
      sfx=[["ud_open", "w1", 0.55], ["ud_pop", "w4", 0.6], ["ud_wind", 0.0, 0.25]]),
    # 8 나래: 우와! 자, 불 뿜어 봐!
    B(YD, {"nr": [2.1, 5.8, 20]}, look=DAY,
      do=[fc("nr", "excited"), fc("nr", "cheer", "w2"), *ramp("nr", {}, {"arms.swing": (60, 60), "arms.raise": (20, 20), "head.nod": -4}, "w0", 0.0), *ramp("nr", {"rarm.swing": 60, "rarm.raise": 20}, {"rarm.swing": 24, "rarm.raise": 112, "larm.swing": 30}, "w2", -0.1)],
      props=[P("ud_bung_t", -2.0, 3.6, 0.0, name="bb", yaw=14, show="w1"), mk("cv", 0.2, 5.0, 0.0, 9.4, 7.6)],
      shots=[sh(0, "nr", 0.42, "chest", 4, el=0, fov=52, move="push", amount=0.06, **W), vshot("w1", size=0.49, el=3, fov=54)],
      sfx=[["ud_warm", 0.0, 0.35]]),
    # 9 푸슉. 입에서는, 연기만 나왔다
    B(YD, {"nr": [3.6, 1.6, 35]}, look=DAY,
      do=[fc("nr", "excited"), fc("nr", "flustered", "w2")],
      props=[P("ud_bung_puff_t", -0.8, 4.0, 0.0, name="bb", delay="w0"), mk("cv", 0.4, 4.0, 0.0, 8.8, 7.0)],
      shots=[vshot(0, size=0.48, el=2, fov=52)],
      sfx=[["ud_puff", "w0+0.3", 0.65], ["ud_comic", "w2", 0.35]]),
    # 10 불은, 엉덩이에서 나왔다
    B(YD, {"nr": [3.9, 1.0, 40]}, look=DAY,
      do=[fc("nr", "neutral"), fc("nr", "shock", "w1"), pose("nr", SHRUG_S, "w1", keep=True)],
      props=[P("ud_bung_butt_t", -1.0, 3.0, 0.0, name="bb", delay="w1-0.3"), mk("cv", 0.2, 3.2, 0.0, 11.2, 8.4)],
      shots=[vshot(0, size=0.50, el=3, fov=54)],
      sfx=[["ud_fart", "w1", 0.7]]),
    # 11 그날 우리 집 빨래가, 전부 탔다
    B(YD, {"nr": [2.4, 5.0, 185]}, look=SUN,
      do=[fc("nr", "shock"), pose("nr", {"arms.swing": (20, 20), "arms.raise": (40, 40)}, "w4", keep=True), turn("nr", 25, "w4+0.2"), fc("nr", "sulky", "w4")],
      props=[P("ud_laundry", 0.0, -4.0, 0.0, name="l0", hide="w4"), P("ud_laundry_burnt", 0.0, -4.0, 0.0, name="l1", show="w4"), P("ud_bung_look_t", -2.6, 3.6, 0.0, name="bb", yaw=8), P("ud_dust", 0.0, -2.0, 1.0, name="ds", show="w4-0.1", delay="w4-0.1", hide="w4+0.75"), mk("cv", 0.0, 0.0, 0.0, 12.6, 9.6)],
      shots=[vshot(0, size=0.55, el=5, fov=56)],
      sfx=[["ud_burn", "w3", 0.6], ["ud_comic", "w4+0.2", 0.4]]),
    # 12 세빈: 하하! 그거 완전 불량품이잖아!
    B(YD, {"sb": [0.6, 6.4, 0]}, look=SUN,
      do=[fc("sb", "laugh"), pose("sb", LAUGH, -0.4, keep=True), fc("sb", "smug", "w3"), pose("sb", {"rarm.swing": 78, "rarm.raise": 24, "larm.raise": 30, "head.nod": -8}, "w1", keep=True)],
      props=[P("ud_gold_stand", -3.0, -4.0, 0.0, name="gd", yaw=14)],
      shots=[sh(0, "sb", 0.42, "chest", -5, el=-2, fov=54, move="push", amount=0.08, **W)],
      sfx=[["ud_whoosh", 0.0, 0.3], ["ud_sting", "w3", 0.25]]),
    # 13a 자세히 보니,
    B(YD, {"nr": [2.6, 3.6, 42]}, look=SUN, text="자세히 보니,",
      do=[fc("nr", "suspicious"), pose("nr", {"torso.pitch": 16, "head.nod": 10, "arms.swing": (24, 24)}, -0.4, keep=True)],
      props=[P("ud_bung_look_t", -1.8, 4.0, 0.0, name="bb", yaw=10), mk("cv", 0.2, 4.2, 0.0, 8.8, 7.2)],
      shots=[vshot(0, size=0.50, el=4, fov=52)],
      sfx=[["ud_tag", "w1", 0.4]]),
    # 13b 목에 반품 딱지가, 아홉 장이나 붙어 있었다
    B(YD, {}, look=SUN, text="목에 반품 딱지가, 아홉 장이나 붙어 있었다.",
      props=[P("ud_tags", 0.0, 5.0, 1.0, name="tg"), mk("cv", 0.0, 5.2, 0.4, 9.0, 8.0)],
      shots=[vshot(0, size=0.46, el=2)],
      sfx=[["ud_tag", 0.0, 0.55], ["ud_tag", "w3", 0.45], ["ud_sad", "w3", 0.35]]),
    # 14a 모두 하루 만에 돌려보냈으니,
    B(YD, {}, look=SUN, text="모두 하루 만에 돌려보냈으니,",
      props=[P("ud_bung_look_t", 0.0, 0.0, 0.0, name="bb"), mk("cv", 0.0, 0.0, 0.0, 8.0, 7.6)],
      shots=[vshot(0, size=0.60, el=9, fov=54)],
      sfx=[["ud_wind", 0.0, 0.4], ["ud_sad", 0.0, 0.3]]),
    # 14b 거의 새것은, 맞는 말이었다
    B(YD, {"nr": [0.0, 6.5, 0]}, look=SUN, text="거의 새것은, 맞는 말이었다.",
      do=[hold("nr", "ud_ad_hand", 0), pose("nr", HOLDF, -0.4, keep=True), fc("nr", "neutral"), fc("nr", "calm_sad", "w2")],
      shots=[sh(0, "nr", 0.44, "chest", 5, el=1, fov=52, move="push", amount=0.08, **W)],
      sfx=[["ud_paper", 0.0, 0.45]]),
    # 15 나도 환불하려고, 판매자에게 전화를 걸었다
    B(BN, {"nr": [0.0, 8.0, 0]}, look=BNIGHT,
      do=[hold("nr", "ud_handset", 0), pose("nr", CALL, -0.4, keep=True), fc("nr", "neutral"), fc("nr", "determined", "w2"), look("nr", 14, 0, "w2")],
      props=[P("ud_box", 0.0, 0.0, 0.0, name="bx")],
      shots=[sh(0, "nr", 0.40, "chest", 5, el=3, fov=54, move="push", amount=0.08, **W)],
      sfx=[["ud_barn", 0.0, 0.4]]),
    # 16a 따르릉.
    B(BN, {}, look=BNIGHT, text="따르릉.",
      props=[P("ud_phone", 0.0, 6.0, 0.0, name="ph"), mk("cv", 0.0, 6.2, -0.4, 6.6, 6.0)],
      shots=[vshot(0, size=0.42, el=5)],
      sfx=[["ud_ring", 0.0, 0.65]]),
    # 16b 그런데 벨 소리가, 상자 안에서 났다
    B(BN, {"nr": [3.4, 4.8, 26]}, look=BNIGHT, text="그런데 벨 소리가, 상자 안에서 났다.",
      do=[hold("nr", "ud_handset", 0), pose("nr", CALL, -0.4, keep=True), fc("nr", "shock"), look("nr", 16, 4, 0.0)],
      props=[P("ud_box", 0.0, 0.0, 0.0, name="bx", path=[[k * 0.09, 0.07 * (1 if k % 2 else -1) * (1 if k % 16 < 9 else 0), 0.0, 0.8 * (1 if k % 2 else -1) * (1 if k % 16 < 9 else 0), 0.0] for k in range(48)]), mk("cv", 0.9, 2.0, 0.0, 11.8, 8.2)],
      shots=[vshot(0, size=0.45, el=3, fov=62)],
      sfx=[["ud_ring_box", 0.0, 0.7], ["ud_truth", "w3", 0.35]]),
    # 17 드래곤이 전화기를 든 채, 딱 굳어 있었다
    B(BN, {}, look=BNIGHT,
      props=[P("ud_box_open", 0.0, 0.0, 0.0, name="bx"), P("ud_bung_phone_t", 0.0, 0.1, 0.4, name="bb"), mk("cv", 0.0, 1.0, 0.8, 7.4, 6.2)],
      shots=[vshot(0, size=0.46, el=5, fov=52)],
      sfx=[["ud_open", 0.0, 0.4], ["ud_freeze", "w4", 0.6]]),
    # 18 나래: 설마, 네가 너를 판 거야?
    B(BN, {"nr": [0.0, 7.6, 0]}, look=BNIGHT,
      do=[fc("nr", "suspicious"), fc("nr", "shock", "w1"), *ramp("nr", {}, {"rarm.swing": 86, "rarm.raise": -8, "torso.pitch": 6}, "w1", -0.1)],
      shots=[sh(0, "nr", 0.60, "chest", -5, el=1, fov=52, move="push", amount=0.1, **W)],
      sfx=[["ud_sting", "w1", 0.35]]),
    # 19 외투도, 모자도, 내가 낸 돈도, 상자 안에 그대로였다
    B(BN, {}, look=BNIGHT,
      props=[P("ud_box_things", 0.0, 5.0, 0.0, name="bt"), mk("cv", 0.0, 5.2, 0.0, 8.0, 6.4)],
      shots=[vshot(0, size=0.66, el=36, fov=46)],
      sfx=[["ud_truth", 0.0, 0.4], ["ud_coin", "w4", 0.45]]),
    # 20a 나는 삐뚤삐뚤한 광고를, 다시 읽었다
    B(BN, {"nr": [0.0, 7.6, 0]}, look=BNIGHT, text="나는 삐뚤삐뚤한 광고를, 다시 읽었다.",
      do=[hold("nr", "ud_ad_hand", 0), pose("nr", HOLDF, -0.4, keep=True), fc("nr", "neutral"), fc("nr", "calm_sad", "w3")],
      shots=[sh(0, "nr", 0.44, "chest", 5, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["ud_paper", 0.0, 0.5], ["ud_barn", 0.0, 0.25]]),
    # 20b 환불은 안 됨
    B(BN, {}, look=BNIGHT, text="환불은 안 됨.",
      props=[P("ud_ad_refund", 0.0, 6.5, 2.3, name="ad", scale=0.6), mk("cv", 0.0, 6.6, -0.4, 4.8, 6.4)],
      shots=[vshot(0, size=0.66, el=2)],
      sfx=[["ud_heart", 0.0, 0.45]]),
    # 21a 그건 규칙이 아니라, 부탁이었다
    B(BN, {"nr": [0.0, 7.6, 0]}, look=BNIGHT, text="그건 규칙이 아니라, 부탁이었다.",
      do=[hold("nr", "ud_ad_hand", 0), pose("nr", dict(HOLDF, **{"head.nod": 4}), -0.4, keep=True), fc("nr", "awe"), fc("nr", "teary", "w3")],
      shots=[sh(0, "nr", 0.48, "chest", -4, el=1, fov=50, move="push", amount=0.1, **W)],
      sfx=[["ud_truth", 0.0, 0.35]]),
    # 21b 이번엔, 버리지 말아 달라는
    B(BN, {}, look=BNIGHT, text="이번엔, 버리지 말아 달라는.",
      props=[P("ud_bung_plead_t", 0.0, 5.0, 0.0, name="bb"), mk("cv", 0.0, 5.0, 0.0, 7.0, 6.0)],
      shots=[vshot(0, size=0.44, el=6, fov=50)],
      sfx=[["ud_sad", 0.0, 0.4], ["ud_tear", "w2", 0.4]]),
    # 22 나래: 알았어. 환불 안 해. 네 이름은, 이제 붕붕이야
    B(BN, {"nr": [2.3, 6.0, 30]}, look=BWARM,
      do=[fc("nr", "tearsmile"), fc("nr", "smile", "w3"), *ramp("nr", {}, {"rarm.swing": 76, "rarm.raise": -4, "head.nod": 4}, "w4", 0.0)],
      props=[P("ud_bung_plead_t", -1.9, 5.2, 0.0, name="b0", yaw=18, hide="w4"), P("ud_bung_happy", -1.9, 5.2, 0.0, name="b1", yaw=12, show="w4"), mk("cv", 0.1, 5.6, 0.0, 10.6, 7.8)],
      shots=[vshot(0, size=0.50, el=4, fov=52), vshot("w4", size=0.52, el=2, fov=52)],
      sfx=[["ud_warm", 0.0, 0.45], ["ud_pop", "w4", 0.45], ["ud_warm", "w6", 0.4]]),
    # 23 그런데 다음 날은, 드래곤 달리기 대회였다
    B(RC, {}, look=RDAY,
      props=[P("ud_start", 0.0, 0.0, 0.0, name="st"), P("ud_blue_stand", 6.6, 1.6, 0.0, name="d0", scale=0.8), P("ud_green_stand", -6.6, 1.6, 0.0, name="d1", scale=0.8), P("ud_white_stand", 0.0, 1.6, 0.0, name="d2", scale=0.8), P("ud_confetti", 0.0, -4.0, 2.0, name="cf"), mk("cv", 0.0, 1.0, 0.0, 21.0, 17.0)],
      shots=[vshot(0, size=0.58, el=7, fov=58)],
      sfx=[["ud_crowd", 0.0, 0.5], ["ud_horn", 0.0, 0.5]]),
    # 24 꼴찌 한 드래곤은, 마을을 떠나야 한다
    B(RC, {"nr": [2.3, 6.0, 15]}, look=RDAY,
      do=[fc("nr", "worried"), look("nr", 14, 4, "w2"), fc("nr", "fear", "w4")],
      props=[P("ud_bung", -1.9, 5.0, 0.0, name="bb", yaw=8), mk("cv", 0.1, 5.6, 0.0, 10.6, 7.8)],
      shots=[vshot(0, size=0.50, el=2, fov=54)],
      sfx=[["ud_crowd", 0.0, 0.3], ["ud_heart", "w3", 0.45]]),
    # 25 세빈: 먼저 간다, 불량품!
    B(RC, {"sb": on("gold", 0.0, 2.0, 3.0)}, look=RDAY,
      do=[sitf("sb"), pose("sb", RIDEP, -0.4, keep=True), fc("sb", "smug"), *ramp("sb", RIDEP, RIDEW, "w2", -0.2), fc("sb", "laugh", "w2")],
      props=[P("ud_gold_fly", 0.0, 2.0, 3.0, name="gd"), mk("cv", 0.0, 2.0, 5.4, 9.0, 8.6)],
      shots=[sh(0, "prop:cv", 0.54, "chest", 26, el=8, fov=54, move="push", amount=0.04, world_az=True, drift=0.06)],
      sfx=[["ud_take", 0.0, 0.5], ["ud_whoosh", "w2", 0.4]]),
    # 26a 모두 하늘로 날아올랐다
    B(RC, {"sb": on("gold", 0.0, 1.0, 1.0, 180), "o0": on("gold", 6.8, 0.0, 1.0, 180), "o3": on("gold", -6.8, 0.0, 1.0, 180)}, look=RDAY, text="모두 하늘로 날아올랐다.",
      do=[sitf(k) for k in ("sb", "o0", "o3")] + [pose(k, RIDEP, -0.4, keep=True) for k in ("sb", "o0", "o3")] + [glide("sb", UPG), glide("o0", UPB), glide("o3", UPR)],
      props=[P("ud_gold_fly", 0.0, 0.0, 1.0, name="d0", path=ppath(UPG, 180)),
             P("ud_blue_fly", 6.0, 0.0, 1.0, name="d1", path=ppath(UPB, 180)),
             P("ud_green_fly", -6.0, 0.0, 1.0, name="d2", path=ppath(UPR, 180)), P("ud_dust", 0.0, 3.0, 0.0, name="ds", hide=0.8), mk("cv", 0.0, -2.0, 0.0, 20.0, 17.0)],
      shots=[vshot(0, size=0.58, el=4, fov=58)],
      sfx=[["ud_horn", 0.0, 0.45], ["ud_take", 0.0, 0.65]]),
    # 26b 날개가 작은 붕붕이만, 뜨지 못했다
    B(RC, {"nr": [3.4, 3.0, 30]}, look=RDAY, text="날개가 작은 붕붕이만, 뜨지 못했다.",
      do=[fc("nr", "worried"), pose("nr", {"arms.swing": (40, 40), "arms.raise": (18, 18)}, -0.4, keep=True)],
      props=[P("ud_bung_flap", -0.8, 4.4, 0.0, name="bb"), mk("cv", 0.5, 4.2, 0.0, 10.8, 8.0)],
      shots=[vshot(0, size=0.50, el=3, fov=54)],
      sfx=[["ud_flap", 0.0, 0.6], ["ud_flap", 1.5, 0.6], ["ud_comic", "w4", 0.3]]),
    # 27a 그때 붕붕이가, 그 모자를 다시 썼다
    B(RC, {}, look=RDAY, text="그때 붕붕이가, 그 모자를 다시 썼다.",
      props=[P("ud_bung", 0.0, 5.0, 0.0, name="b0", hide="w4"), P("ud_bung_hat", 0.0, 5.0, 0.0, name="b1", show="w4"), mk("cv", 0.0, 5.0, 0.0, 7.6, 6.8)],
      shots=[vshot(0, size=0.46, el=3, fov=52)],
      sfx=[["ud_wind", 0.0, 0.4], ["ud_sad", "w3", 0.45]]),
    # 27b 스스로, 떠나려는 거였다
    B(RC, {"nr": [2.6, 6.8, 172]}, look=RDAY, text="스스로, 떠나려는 거였다.",
      do=[fc("nr", "shock")],
      props=[P("ud_bung_hatwalk", -1.0, 0.0, 0.0, name="bb", path=[[0.0, -0.6, 2.0, 184, 0.0], [3.2, -1.4, -6.0, 184, 0.0]]), mk("cv", 0.6, 2.0, 0.0, 11.4, 9.2)],
      shots=[vshot(0, size=0.53, el=7, fov=56)],
      sfx=[["ud_wind", 0.0, 0.4], ["ud_heart", "w1", 0.5]]),
    # 28 나래: 가지 마! 환불은, 안 된다고 했잖아!
    B(RC, {"nr": [0.0, 7.0, 0]}, look=RDAY,
      do=[fc("nr", "scream"), pose("nr", REACH, -0.4, keep=True), fc("nr", "teary", "w2"), fc("nr", "cry", "w5")],
      shots=[sh(0, "nr", 0.40, "chest", 5, el=1, fov=54, move="push", amount=0.08, **W), sh("w2", "nr", 0.52, "chest", -3, el=0, fov=50, move="push", amount=0.08, **W)],
      sfx=[["ud_sting", 0.0, 0.35], ["ud_heart", "w2", 0.4]]),
    # 29a 그 말에, 붕붕이가 엉엉 울었다
    B(RC, {}, look=RDAY, text="그 말에, 붕붕이가 엉엉 울었다.",
      props=[P("ud_bung_hat", 0.0, 5.0, 0.0, name="b0", hide="w2"), P("ud_bung_cry", 0.0, 5.0, 0.0, name="b1", show="w2"), mk("cv", 0.0, 5.0, 0.0, 7.2, 6.4)],
      shots=[vshot(0, size=0.46, el=2, fov=50), vshot("w2", size=0.60, el=1, fov=48)],
      sfx=[["ud_tear", "w2", 0.55], ["ud_tear", "w4", 0.45]]),
    # 29b 그리고, 배에 힘을 꽉 줬다
    B(RC, {"nr": on("fly", 0.0, 3.0, 0.9)}, look=RDAY, text="그리고, 배에 힘을 꽉 줬다.",
      do=[dict(who="nr", do="hide", at=-1.0)],
      props=[P("ud_bung_push", 0.0, 5.0, 0.0, name="bb", delay="w1"), mk("cv", 0.0, 5.0, 0.0, 7.0, 6.0)],
      shots=[vshot(0, size=0.45, el=1, fov=50)],
      sfx=[["ud_push", "w1", 0.65]]),
    # 30 뿌우웅! 엉덩이에서, 불기둥이 터졌다
    B(RC, {"nr": on("fly", 0.0, -1.6, 0.8)}, look=RDAY,
      do=[sitf("nr"), pose("nr", RIDEP, -0.4, keep=True), fc("nr", "scream"), glide("nr", BLAST)],
      props=[P("ud_bung_fly", 0.0, -1.6, 0.8, name="bb", path=ppath(BLAST)), P("ud_boomring", 0.0, -4.0, 3.4, name="rg", delay=0.05), P("ud_dust", 0.0, -5.0, 0.0, name="ds", hide=0.85, scale=1.5), mk("cv", 0.0, 0.0, 1.0, 10.0, 9.4)],
      shots=[sh(0, "prop:cv", 0.54, "chest", 38, el=4, fov=56, move="push", amount=0.04, world_az=True, drift=0.1)],
      sfx=[["ud_blast", 0.0, 0.8]]),
    # 31 우리는 로켓처럼, 하늘로 솟아올랐다
    B(SK, {"nr": on("up", 0.0, 0.0, 5.0)}, look=SKYUP,
      do=[sitf("nr"), pose("nr", RIDEUP, -0.4, keep=True), fc("nr", "scream"), fc("nr", "excited", "w3")],
      props=[P("ud_bung_fly_up", 0.0, 0.0, 5.0, name="bb"), mk("cv", 0.0, 0.0, 1.6, 11.0, 12.0)],
      shots=[sh(0, "prop:cv", 0.55, "chest", 72, el=0, fov=58, move="push", amount=0.02, world_az=True, drift=0.08)],
      sfx=[["ud_rocket", 0.0, 0.6], ["ud_whoosh", "w3", 0.5]]),
    # 32a 구름을 뚫고,
    B(SK, {"nr": on("fly", 0.0, 0.0, 5.0)}, look=SKY, text="구름을 뚫고,",
      do=[sitf("nr"), pose("nr", RIDEP, -0.4, keep=True), fc("nr", "excited")],
      props=[P("ud_bung_fly", 0.0, 0.0, 5.0, name="bb"), mk("cv", 0.0, 1.0, 4.6, 7.4, 7.4)],
      shots=[vshot(0, size=0.48, el=3, fov=54)],
      sfx=[["ud_rocket", 0.0, 0.55], ["ud_whoosh", 0.0, 0.5]]),
    # 32b 앞선 드래곤을, 하나씩 제쳤다
    B(SK, {"nr": on("fly", 0.0, 0.0, 5.0), "o0": on("gold", *PASB[0][1:]), "o3": on("gold", *PASR[0][1:])}, look=SKY, text="앞선 드래곤을, 하나씩 제쳤다.",
      do=[sitf(k) for k in ("nr", "o0", "o3")] + [pose(k, RIDEP, -0.4, keep=True) for k in ("nr", "o0", "o3")] + [fc("nr", "laugh"), fc("o0", "shock"), fc("o3", "shock"), glide("o0", PASB), glide("o3", PASR)],
      props=[P("ud_bung_fly", 0.0, 0.0, 5.0, name="bb"),
             P("ud_blue_fly", 7.5, 6.0, 7.0, name="d0", path=ppath(PASB)),
             P("ud_green_fly", -7.5, 12.0, 3.0, name="d1", path=ppath(PASR)), mk("cv", 0.0, 0.0, 1.0, 15.0, 15.0)],
      shots=[vshot(0, size=0.55, el=6, fov=58)],
      sfx=[["ud_rocket", 0.0, 0.5], ["ud_pass", 0.2, 0.6], ["ud_pass", "w2", 0.6]]),
    # 33 세빈: 말도 안 돼! 저게 불량품이라고?
    B(SK, {"sb": on("gold", 0.0, 0.0, 5.0), "nr": on("fly", 1.0, -34.0, 9.0)}, look=SKY,
      do=[sitf("nr"), pose("nr", RIDEP, -0.4, keep=True), fc("nr", "excited"), glide("nr", PASS), sitf("sb"), pose("sb", RIDEP, -0.4, keep=True), fc("sb", "shock"), fc("sb", "scream", "w3")],
      props=[P("ud_gold_fly", 0.0, 0.0, 5.0, name="gd"), P("ud_bung_fly", 1.0, -34.0, 9.0, name="bb", path=ppath(PASS)), mk("cv", 1.0, 0.0, 7.4, 10.6, 10.6)],
      shots=[sh(0, "prop:cv", 0.54, "chest", -12, el=6, fov=56, move="push", amount=0.04, world_az=True, drift=0.06)],
      sfx=[["ud_wind", 0.0, 0.4], ["ud_pass", "w3", 0.55]]),
    # 34a 광고는, 전부 사실이었다
    B(SK, {"nr": on("fly", 0.0, 0.0, 5.0)}, look=SKY, text="광고는, 전부 사실이었다.",
      do=[sitf("nr"), pose("nr", RIDEP, -0.4, keep=True), fc("nr", "smile"), *ramp("nr", RIDEP, RIDEW, "w1", 0.0), fc("nr", "laugh", "w1")],
      props=[P("ud_bung_fly", 0.0, 0.0, 5.0, name="bb"), mk("cv", 0.0, 1.0, 4.8, 7.0, 8.0)],
      shots=[sh(0, "prop:cv", 0.50, "chest", -24, el=2, fov=54, move="push", amount=0.04, world_az=True, drift=0.08)],
      sfx=[["ud_rocket", 0.0, 0.4], ["ud_truth", 0.0, 0.4]]),
    # 34b 불이, 정말 잘 나왔다
    B(SK, {"nr": on("fly", 0.0, 0.0, 5.0)}, look=SKY, text="불이, 정말 잘 나왔다.",
      do=[sitf("nr"), pose("nr", RIDEW, -0.4, keep=True), fc("nr", "laugh")],
      props=[P("ud_bung_fly", 0.0, 0.0, 5.0, name="bb"), mk("cv", 0.0, -1.7, 2.4, 15.6, 10.5)],
      shots=[sh(0, "prop:cv", 0.54, "chest", 76, el=3, fov=56, move="push", amount=0.04, world_az=True, drift=0.08)],
      sfx=[["ud_rocket", 0.0, 0.6], ["ud_fart", "w1", 0.45]]),
    # 35a 우리는 일 등으로 들어왔다
    B(RC, {"nr": on("fly", 0.0, -20.0, 0.6)}, look=RDAY, text="우리는 일 등으로 들어왔다.",
      do=[sitf("nr"), pose("nr", RIDEW, -0.4, keep=True), fc("nr", "cheer"), glide("nr", GOAL)],
      props=[P("ud_goal", 0.0, -2.0, 0.0, name="gl", scale=1.0), P("ud_bung_fly", 0.0, -20.0, 0.6, name="bb", path=ppath(GOAL)), P("ud_confetti", 0.0, 2.0, 1.0, name="cf", show="w2"), mk("cv", 0.0, 0.0, 0.0, 14.0, 13.0)],
      shots=[vshot(0, size=0.55, el=5, fov=58)],
      sfx=[["ud_rocket", 0.0, 0.5], ["ud_goal", "w2", 0.65], ["ud_crowd", "w2", 0.5]]),
    # 35b 멈추는 법은, 몰랐지만
    B(RC, {"nr": [3.1, 4.6, 25]}, look=RDAY, text="멈추는 법은, 몰랐지만.",
      do=[fc("nr", "dizzy"), fc("nr", "flustered", "w2"), pose("nr", SHRUG_S, "w2", keep=True)],
      props=[P("ud_bung_stuck", -1.0, 1.6, 0.0, name="bb"), P("ud_dust", -1.0, 3.4, 0.0, name="ds", hide=0.8), mk("cv", 0.4, 2.6, 0.0, 12.0, 8.6)],
      shots=[vshot(0, size=0.52, el=5, fov=54)],
      sfx=[["ud_crash", 0.0, 0.7], ["ud_comic", "w2", 0.45]]),
    # 36 그날 밤, 옛 주인 아홉 명이, 금화를 들고 찾아왔다
    B(YD, {"o2": [2.3, 7.0, 355], "o6": [-2.3, 7.0, 5], "o1": [5.0, 3.0, 350], "o0": [0.0, 3.0, 0], "o4": [-5.0, 3.0, 10], "o5": [2.7, -1.4, 0], "o3": [-2.8, -1.4, 0], "o7": [6.4, -2.0, 350], "o8": [-6.6, -2.0, 10]}, look=NIGHT,
      do=fcs("excited", "o0", "o2", "o4", "o7") + fcs("smile", "o1", "o3", "o6") + fcs("cheer", "o5", "o8") + [hold(k, "ud_goldbag", 0) for k in ("o0", "o1", "o4")] + [pose(k, OFFER, -0.4, keep=True) for k in ("o0", "o1", "o4")],
      props=[P("ud_coins", 0.0, 9.6, 0.0, name="cn", scale=0.7), mk("cv", 0.0, 3.0, 0.0, 14.5, 11.0)],
      shots=[vshot(0, size=0.56, el=13, fov=56)],
      sfx=[["ud_coin", "w5", 0.55], ["ud_barn", 0.0, 0.3], ["ud_coin", 0.2, 0.35]]),
    # 37 나는 대답 대신, 그 광고에, 한 줄을 고쳐 썼다
    B(YD, {"nr": [0.9, 6.0, 20]}, look=NIGHT,
      do=[hold("nr", "ud_pen", 0), fc("nr", "neutral"), fc("nr", "determined", "w3"), pose("nr", {"rarm.swing": 70, "rarm.raise": 2, "larm.swing": 40, "head.nod": 12}, -0.4, keep=True)]
      + [pose("nr", {"rarm.swing": 70 + 10 * (k % 2), "rarm.raise": 2 + 14 * (k % 2), "larm.swing": 40, "head.nod": 12}, "w5%+.2f" % (0.28 * k), keep=True) for k in range(4)],
      props=[P("ud_bung", -2.9, 1.6, 0.0, name="bb", yaw=14), mk("cv", -0.4, 4.6, 0.0, 9.8, 7.6)],
      shots=[vshot(0, size=0.47, el=2, fov=54)],
      sfx=[["ud_barn", 0.0, 0.3], ["ud_write", "w5", 0.6]]),
    # 38 나래: 안 팝니다. 평생
    B(YD, {}, look=NIGHT,
      props=[P("ud_ad_new", 0.0, 5.0, 3.9, name="ad"), mk("cv", 0.0, 5.2, -0.6, 8.0, 10.6)],
      shots=[vshot(0, size=0.66, el=2)],
      sfx=[["ud_paper", 0.0, 0.5], ["ud_warm", "w2", 0.5]]),
    # 39 붕붕이는 그 종이를, 꼭 안고 잠들었다
    B(BN, {"nr": [3.0, 3.6, 30]}, look=BWARM,
      do=[sitf("nr"), fc("nr", "relief"), look("nr", 16, 12, 0.0)],
      props=[P("ud_bung_hug", -1.2, 5.0, -0.2, name="bb"), mk("cv", 0.4, 4.6, 0.0, 10.0, 6.4)],
      shots=[vshot(0, size=0.42, el=11, fov=62)],
      sfx=[["ud_snore", 0.0, 0.5], ["ud_barn", 0.0, 0.25], ["ud_warm", "w3", 0.4]]),
    # 40 며칠 뒤, 세빈이가 상자를 안고, 신나게 달려왔다
    B(YD, {"sb": [0.0, -11.0, 0]}, look=DAY,
      do=[stroll("sb", 0.0, 26.0, 0.55, 0.9, "carry", at=-0.6), hold("sb", "ud_newbox", 0), pose("sb", BOXARMS, -0.6, keep=True), fc("sb", "excited")],
      shots=[sh(0, "sb", 0.38, "chest", 0, el=13, fov=56, follow=True, **W)],
      sfx=[["ud_run", 0.0, 0.45], ["ud_run", 1.5, 0.45], ["ud_drip", "w4", 0.4]]),
    # 41 세빈: 나도 중고로 하나 샀어! 거의 새것, 물 잘 나옴이래!
    B(YD, {"sb": [0.0, 7.0, 0]}, look=DAY,
      do=[hold("sb", "ud_newbox", 0), pose("sb", dict(BOXARMS, **{"arms.swing": (54, 54)}), -0.4, keep=True), fc("sb", "excited"), fc("sb", "proud", "w4")],
      shots=[sh(0, "sb", 0.40, "chest", 5, el=7, fov=54, move="push", amount=0.05, **W), sh("w4", "sb", 0.48, "chest", -4, el=8, fov=52, move="push", amount=0.05, **W)],
      sfx=[["ud_drip", 0.3, 0.5], ["ud_drip", "w6", 0.55]]),
    # 42 나는, 물이 어디서 나오는지는, 말해 주지 않았다
    B(YD, {"nr": [2.3, 6.0, 15]}, look=DAY,
      do=[fc("nr", "neutral"), look("nr", 12, 2, "w1"), fc("nr", "flustered", "w1"), fc("nr", "smug", "w4"), *ramp("nr", {}, {"arms.swing": (-14, -14), "arms.raise": (10, 10), "head.tilt": 6}, "w4", 0.0)],
      props=[P("ud_bung", -1.9, 5.0, 0.0, name="b0", yaw=10, hide="w4"), P("ud_bung_happy", -1.9, 5.0, 0.0, name="b1", yaw=6, show="w4"), mk("cv", 0.1, 5.6, 0.0, 10.6, 7.8)],
      shots=[vshot(0, size=0.50, el=2, fov=54)],
      sfx=[["ud_drip", "w1", 0.5], ["ud_comic", "w5", 0.45]]),
]

# 소리의 세기 봉우리가 늦게 오는 효과음은 그만큼 먼저 틀어 화면 동작과 맞춤 (효과음 README 표). 장면 맨 앞 소리는 그대로
SFX_LEAD = {"ud_push": 0.3, "ud_open": 0.4, "ud_goal": 0.45, "ud_truth": 0.45, "ud_horn": 0.26, "ud_pass": 0.24, "ud_paper": 0.22, "ud_take": 0.2, "ud_whoosh": 0.24, "ud_burn": 0.12}
for _b in BEATS:
    for _s in _b["sfx"]:
        _d = SFX_LEAD.get(_s[0])
        if _d and isinstance(_s[1], str):
            _m = re.match(r"(w\d+)([+-][\d.]+)?$", _s[1])
            _s[1] = "%s%+.2f" % (_m.group(1), float(_m.group(2) or 0) - _d)
