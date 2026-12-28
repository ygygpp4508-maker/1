# -*- coding: utf-8 -*-
"""39편 "방패만 100개 든 기사" 무대 소품과 손 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 지어낸 중세풍 세상의 통통한 장난감 모양. 실제 문장·상표·작품의 디자인을 닮지 않음. 글자는 한글 이름만 (Black Han Sans, OFL).

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (sd_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽. 장면 첫 프레임 = 1, 반복은 48프레임.

방패 한 장 = 메시 하나 (색 네 가지를 여러 장이 나눠 씀: 100장이어도 가벼움).
반짝임(z-fighting) 방지: 벽의 방패는 여덟 겹으로 0.32 씩 띄우고 같은 겹끼리는 안 닿음. 가는 선·촘촘한 무늬·반투명 재질 없음.
"""
import math
import random

import game_props as G
import kk_fx as X
import kk_props as K
import tw_props as T

_plate, _prism, _round_rect, _lathe, _mesh, _text = G._plate, G._prism, G._round_rect, G._lathe, G._mesh, G._text
_keys, _pivot = T._keys, T._pivot
_cyc, _ease, _curve, _stube, _crisp, _bevel, _ramp, _paint, _polar, _box_b = K._cyc, K._ease, K._curve, K._stube, K._crisp, K._bevel, K._ramp, K._paint, K._polar, K._box_b
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
TEAL, CREAM, APRI, MUST = "#3F8C8A", "#E8D3A6", "#D98A5B", "#D0A13C"
COLS = (TEAL, CREAM, APRI, MUST)
RIM, RIM_HI, RIM_DK = "#8d8378", "#b0a698", "#6b635b"
BACK, BACK_DK = "#a8794c", "#7b5534"
NAMEC, BOARD, BOARD_DK = "#3A2418", "#f3dfb4", "#7b5534"
WOOD, WOOD_DK, WOOD_HI = "#b67c48", "#85542e", "#d8a368"
BARK = "#7d573a"
STEEL, STEEL_DK, STEEL_HI = "#c3ccd6", "#76818f", "#e8eef4"
GOLD, GOLD_DK = "#e0ae3e", "#a87a26"
LEATHER, ROPE = "#7a4a30", "#d9b877"
PURPLE, PURPLE_DK, PURPLE_HI = "#6a2d63", "#4a1d47", "#8b4683"
WHITE = "#fbf7ec"
NAVY, CORAL = "#33456f", "#d9583c"

R_SH = 1.30                                                  # 방패 반지름 (지름 2.6)


# ================================================================== 방패 한 장
def _shield_data(kind, boss):
    """방패 메시 하나 (원점 = 가운데, 앞면 +y). kind = COLS 번호."""
    V, F, C, FL = [], [], [], []
    base, lo = COLS[kind], None
    b0, b1 = _ramp([(0, base)], 0), _ramp([(0, BACK)], 0)

    # 앞뒤 나무판: 세로 줄(x)마다 위아래로 (널 사이 홈은 0.05 폭으로 굵고 얕게)
    n_pl, Rb = 6, 1.20
    w = 2 * Rb / n_pl
    xs = []
    for i in range(n_pl):
        a = -Rb + i * w
        for q in (0.0, 0.055, 0.13, 0.5 * w, w - 0.13, w - 0.055):
            xs.append((a + q, i, q))
    xs = xs[1:] + [(Rb, n_pl - 1, w)]
    xs = [(max(-Rb * 0.994, min(Rb * 0.994, x)), i, q) for x, i, q in xs]
    m = 13
    for side in (1, -1):
        o = len(V)
        for x, i, q in xs:
            h = math.sqrt(max(0.0, Rb * Rb - x * x))
            edge = q < 1e-6 and 0 < i
            tone = 1.0 + 0.075 * math.sin(2.1 * i + 1.7 * kind + (0 if side > 0 else 2)) - (0.30 if edge else 0.0)
            for j in range(m):
                t = -1 + 2 * j / (m - 1)
                z = h * t
                r2 = (x * x + z * z) / (Rb * Rb)
                y = 0.075 + 0.035 * (1 - r2) - (0.035 if edge else 0.0)
                V.append((x, side * y, z))
                c = b0 if side > 0 else b1
                s = tone * (1 + 0.035 * math.sin(3 * z + 2 * i))
                C.append(tuple(min(1.0, v * s) for v in c))
        for a in range(len(xs) - 1):
            for j in range(m - 1):
                p = o + a * m + j
                q4 = (p, p + m, p + m + 1, p + 1)
                F.append(q4 if side > 0 else q4[::-1])

    # 쇠테 (단면 0.18 x 0.28, 둥근 모서리)
    prof = []
    for (sx, sy, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(4):
            a = math.radians(a0 + 30 * i)
            prof.append((R_SH - 0.09 + sx * 0.025 + 0.065 * math.cos(a), sy * 0.075 + 0.065 * math.sin(a)))
    o, ns, mp = len(V), 88, len(prof)
    rc, rh = _ramp([(0, RIM)], 0), _ramp([(0, RIM_HI)], 0)
    for i in range(ns):
        a = TAU * i / ns
        g = 0.5 + 0.5 * math.sin(3 * a + kind)
        for q, y in prof:
            V.append((q * math.cos(a), y, q * math.sin(a)))
            C.append(tuple(u + (v - u) * 0.45 * g for u, v in zip(rc, rh)))
    for i in range(ns):
        for j in range(mp):
            F.append((o + i * mp + j, o + i * mp + (j + 1) % mp, o + ((i + 1) % ns) * mp + (j + 1) % mp, o + ((i + 1) % ns) * mp + j))

    # 가운데 반구 꼭지 (지름 0.5, 밑에 납작한 받침)
    if boss:
        o = len(V)
        P = [(0.36, 0.05), (0.36, 0.125), (0.335, 0.15), (0.255, 0.155)] + [(0.25 * math.cos(math.radians(a)), 0.155 + 0.215 * math.sin(math.radians(a))) for a in (12, 26, 40, 54, 68, 80)]
        nb = 36
        for q, y in P:
            for i in range(nb):
                a = TAU * i / nb
                V.append((q * math.cos(a), y, q * math.sin(a)))
                C.append(rc if y < 0.16 else rh)
        for j in range(len(P) - 1):
            for i in range(nb):
                F.append((o + j * nb + i, o + j * nb + (i + 1) % nb, o + (j + 1) * nb + (i + 1) % nb, o + (j + 1) * nb + i))
        F.append(tuple(o + (len(P) - 1) * nb + i for i in range(nb)))
    return V, F, C


def _shield(k, kind, boss=True):
    """방패 물체 하나. 같은 색은 메시를 나눠 씀."""
    import bpy
    nm = "sd_shield_%d_%d" % (kind, boss)
    me = bpy.data.meshes.get(nm)
    if me is None:
        V, F, C = _shield_data(kind, boss)
        ob = _crisp(_mesh(k, V, F, COLS[kind], 0.6), 42)
        it = iter(C)
        _paint(ob, lambda x, y, z: next(it), rough=0.6)
        for p in ob.data.polygons:
            if len(p.vertices) > 4:
                p.use_smooth = True
        ob.data.name = nm
        return ob
    ob = bpy.data.objects.new(k.name + "_shield", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    return ob


def _set(ob, p, q, s=1.0):
    ob.rotation_mode = "QUATERNION"
    ob.location, ob.rotation_quaternion, ob.scale = p, q, (s, s, s)


def _track(ob, seq):
    """seq = [(프레임, 자리, 쿼터니언, 크기)] 를 직선으로 이음."""
    prev = None
    for f, p, q, s in seq:
        if prev is not None and prev.dot(q) < 0:
            q = -q
        prev = q
        _set(ob, p, q, s)
        for a in ("location", "rotation_quaternion", "scale"):
            ob.keyframe_insert(a, frame=f)
    T._interp(ob, "LINEAR")


# ================================================================== 방패 벽
NX, NZ, LAY, LGAP = 10, 10, 8, 0.32


def _wall_spots():
    """100장의 (자리, 방향, 색, 겹). 여덟 겹: 같은 겹끼리는 2.6 넘게 떨어짐. 앞으로 볼록."""
    from mathutils import Quaternion, Vector
    rnd = random.Random(39)
    out = []
    for j in range(NZ):
        for i in range(NX):
            x = -5.70 + 11.40 * i / (NX - 1)
            z = 1.30 + 6.40 * j / (NZ - 1)
            lay = (i + 6 * j) % LAY                             # 0 = 맨 앞
            u, v = x / 7.0, (z - 4.5) / 4.5
            n = Vector((2 * 0.95 * u / 7.0, 1.0, 2 * 0.40 * v / 4.5)).normalized()
            p = Vector((x, -0.95 * u * u - 0.40 * v * v, z)) - n * (LGAP * lay)
            q = Vector((0, 1, 0)).rotation_difference(n) @ Quaternion((0, 1, 0), math.radians(rnd.uniform(-24, 24)))
            out.append(dict(p=p, q=q, lay=lay, i=i, j=j))
    done = []
    for s in sorted(out, key=lambda s: (s["lay"], s["i"] + 0.3 * s["j"])):      # 가까운 방패끼리 색이 겹치지 않게
        w = [0.12 * sum(1 for t in done if t["c"] == c) for c in range(4)]
        for t in done:
            d = math.hypot(t["p"].x - s["p"].x, t["p"].z - s["p"].z)
            if d < 3.4:
                w[t["c"]] += (3.6 - d) / (1 + 0.35 * abs(t["lay"] - s["lay"]))
        s["c"] = min(range(4), key=lambda c: w[c])
        done.append(s)
    return out


def sd_wall(k):
    """방패 100장이 겹쳐 선 벽 (폭 14, 높이 9, 앞면 +y, 가운데 볼록. y -3.4 ~ +0.4)."""
    for s in _wall_spots():
        _set(_shield(k, s["c"]), s["p"], s["q"])


def sd_wall_open(k):
    """가운데 한 장에서 100장이 좌르르 펼쳐짐 (1 -> 16, 끝 모습 = sd_wall)."""
    from mathutils import Quaternion, Vector
    S = _wall_spots()
    c = Vector((0, 0.0, 4.5))
    first = min((s for s in S if s["lay"] == 0), key=lambda s: (s["p"] - c).length)
    rest = [s for s in S if s is not first]
    key = {}
    for s in rest:
        d = s["p"] - c
        key[id(s)] = 0.62 * math.hypot(d.x / 5.7, d.z / 3.2) / 1.42 + 0.38 * ((math.atan2(d.x, d.z) / TAU) % 1.0)
    rest.sort(key=lambda s: key[id(s)])
    c0 = first["p"]
    ob = _shield(k, first["c"])
    _set(ob, first["p"], first["q"])
    for n, s in enumerate(rest):
        t0 = 2.0 + 8.6 * n / (len(rest) - 1)
        a = Vector((c0.x, c0.y - 0.36 - 0.045 * n, c0.z))
        sg = 1 if s["p"].x > 0 else -1
        seq = []
        for f in range(1, 17):
            t = min(1.0, max(0.0, (f - t0) / 5.0))
            e = 1 - (1 - t) ** 3
            sc = 0.0 if t <= 0 else min(1.0, 0.45 + 0.85 * t)
            q = s["q"] @ Quaternion((0, 1, 0), math.radians(-150 * sg * (1 - e)))
            seq.append((f, a.lerp(s["p"], e), q, sc))
        _track(_shield(k, s["c"]), seq)


def _over(a, b, lim=2.75):
    """앞에서 볼 때 두 방패가 겹치는지."""
    return math.hypot(a["p"].x - b["p"].x, a["p"].z - b["p"].z) < lim


def _keep8(S):
    """끝까지 남는 여덟 장: 가운데의 맨 뒤쪽 방패들 (그 뒤에는 떠날 방패가 없어 나머지가 모두 앞으로 빠져나갈 수 있음)."""
    got = []
    while len(got) < 8:
        ok = [s for s in S if s not in got and all(b in got for b in S if b["lay"] > s["lay"] and _over(s, b))]
        got.append(min(ok, key=lambda s: math.hypot(s["p"].x, 1.1 * (s["p"].z - 3.0))))
    return got


ORD = 4                                                       # 떠나는 순서 번호
# 날아가는 방패마다 고른 길 번호: 서로·남은 방패·바닥을 안 뚫는 길을 sd_wall_fly_search.py 로 미리 찾음
FLY = [0, 0, 0, 0, 0, 1, 0, 0, 31, 0, 20, 0, 6, 31, 0, 19, 0, 5, 0, 19, 1, 20, 5, 0,
       0, 45, 6, 1, 40, 0, 45, 6, 45, 31, 1, 5, 34, 0, 22, 55, 1, 24, 32, 184, 0, 31, 163, 38,
       163, 44, 0, 31, 0, 19, 1, 31, 57, 328, 0, 1, 0, 309, 0, 45, 6, 35, 0, 0, 11, 45, 1, 1,
       93, 0, 0, 0, 228, 31, 31, 6, 325, 6, 45, 0, 19, 24, 0, 26, 17, 4, 31, 190]


def _fly_order():
    """(남는 여덟 장, 떠나는 92장을 떠나는 순서대로). 앞을 막는 방패가 이미 떠난 것 가운데 바깥쪽부터."""
    S = _wall_spots()
    keep = _keep8(S)
    left = [s for s in S if s not in keep]
    rnd = random.Random(ORD)
    pr = {id(s): math.hypot(s["p"].x / 6, (s["p"].z - 3.2) / 4.4) + rnd.uniform(-0.3, 0.3) for s in left}
    fly = []
    while left:
        s = max((s for s in left if not any(b["lay"] < s["lay"] and _over(s, b, 2.95) for b in left)), key=lambda s: pr[id(s)])
        left.remove(s)
        fly.append(s)
    for n, s in enumerate(fly):
        s["t0"] = 1 + round(27.0 * (n / (len(fly) - 1)) ** 0.92, 2)
    return keep, fly


def _fly_path(s, seed):
    """길 번호 seed 의 [(프레임, 자리, 방향)]: 앞으로 쑥 빠져나온 뒤 빙글 돌며 바깥으로."""
    from mathutils import Quaternion, Vector
    rnd = random.Random(seed * 7919 + 13)
    L, OUT, t0 = 12.0, rnd.uniform(3.4, 5.6), s["t0"]                           # 모두 나는 시간, 그 가운데 앞으로 빠지는 시간
    w = 0.25 + 0.05 * min(seed, 24)
    a = math.atan2(s["p"].z - 1.6, s["p"].x) + rnd.uniform(-w, w)
    v = Vector((math.cos(a) * rnd.uniform(17, 24), rnd.uniform(-1.0, 3.0), max(2.5, math.sin(a) * rnd.uniform(16, 22))))
    y1 = rnd.uniform(2.0, 5.0)                                # 벽 앞면(0.4)보다 반지름 넘게 앞으로
    ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.6), rnd.uniform(-1, 1))).normalized()
    turn = rnd.choice((-1, 1)) * rnd.uniform(200, 430)
    f0 = int(math.floor(t0))
    out = []
    for f in range(f0, min(40, f0 + int(L) + 1) + 1):
        e = min(1.0, max(0.0, (f - t0) / OUT))
        t = min(1.0, max(0.0, (f - t0 - 0.80 * OUT) / (L - 0.80 * OUT)))
        u = t * (0.35 + 0.65 * t)
        y = s["p"].y + (y1 - s["p"].y) * (1 - (1 - e) ** 1.7) + v.y * u
        out.append((f, Vector((s["p"].x + v.x * u, y, s["p"].z + v.z * u + 3.0 * t - 4.0 * t * t)), Quaternion(ax, math.radians(turn * u)) @ s["q"]))
    return out


def sd_wall_break(k):
    """sd_wall 에서 한 장씩 앞으로 쑥 빠져나온 뒤 빙글 돌며 바깥으로 날아가 여덟 장만 남음 (1 -> 40, 방패는 깨지지 않음)."""
    keep, fly = _fly_order()
    for s in keep:
        _set(_shield(k, s["c"]), s["p"], s["q"])
    for n, s in enumerate(fly):
        path = _fly_path(s, FLY[n] if n < len(FLY) else 0)
        seq = [(1, s["p"].copy(), s["q"], 1.0)] if path[0][0] > 1 else []
        seq += [(f, p, q, 1.0) for f, p, q in path]
        f, p, q, _s = seq[-1]
        seq.append((f + 1, p, q, 0.0))
        _track(_shield(k, s["c"]), seq)


# ================================================================== 쌓인·흩어진 방패
def sd_pile(k):
    """차곡차곡 쌓은 방패 세 무더기에 두 장을 기대 놓음 (폭 6, 높이 4.5, 방패 38장)."""
    from mathutils import Quaternion, Vector
    rnd = random.Random(3)
    n, h0 = 0, 0.29
    F_ = (1.42, 0.0, 9)                                       # 앞 두 무더기와 뒤 한 무더기
    for x, y, top in ((-1.42, 0.0, 12), F_, (0.05, -2.50, 14)):
        for h in range(top):
            _p, q = _lying(0, 0, rnd.uniform(0, 360))
            a, e = rnd.uniform(0, TAU), (0.03 if h == 0 else 0.085)
            _set(_shield(k, (n * 3 + n // 4) % 4), (x + e * math.cos(a), y + e * math.sin(a), 0.155 + h0 * h), q)
            n += 1
    for x, a, c, top in ((-1.42, 97, 3, 12), (1.48, 80, 2, 9)):      # 앞에 기댄 두 장 (얼굴이 앞을 봄)
        a = math.radians(a)
        d = Vector((math.cos(a), math.sin(a), 0))
        t = math.radians(16)
        up = Vector((0, 0, 1))
        nrm = d * math.cos(t) + up * math.sin(t)
        hz = R_SH * math.cos(t) + 0.14 * math.sin(t) + 0.01
        c0 = Vector((x, 0, 0)) + d * (R_SH + 0.10 + 0.15 / math.cos(t) + (2.55 - hz) * math.tan(t)) + up * hz
        _set(_shield(k, c), c0, Vector((0, 1, 0)).rotation_difference(nrm) @ Quaternion((0, 1, 0), 0.4 * d.x + 0.2))


def _lying(x, y, spin, tilt=0.0, az=0.0, z=None):
    """누운 방패의 자리·방향: tilt = 기운 각, az = 들린 쪽 방위."""
    from mathutils import Quaternion, Vector
    q = Quaternion((-math.sin(math.radians(az)), math.cos(math.radians(az)), 0), -math.radians(tilt)) @ Quaternion((0, 0, 1), math.radians(spin)) @ Quaternion((1, 0, 0), math.radians(90))
    h = R_SH * math.sin(math.radians(tilt)) + 0.14 * math.cos(math.radians(tilt)) + 0.012 if z is None else z
    return Vector((x, y, h)), q


SCAT = [  # x, y, 돌림, 기울기, 들린 쪽
    (-5.6, 3.6, 20, 0, 0), (-3.9, 1.0, 80, 0, 0), (-6.0, -0.6, 130, 0, 0), (-3.4, -2.6, 45, 0, 0), (-6.2, -4.2, 10, 0, 0), (-0.6, -4.4, 70, 0, 0),
    (5.4, 3.9, 35, 0, 0), (3.8, 0.9, 110, 0, 0), (6.45, -0.15, 60, 0, 0), (3.2, -2.5, 15, 0, 0), (6.0, -3.6, 95, 0, 0), (2.3, -5.2, 140, 0, 0), (-3.4, -5.6, 100, 0, 0),
    (-3.0, 4.6, 5, 0, 0), (3.0, 5.0, 65, 0, 0),
    (-5.15, 1.75, 30, 24, 40), (4.95, 2.35, 75, 26, 150), (4.70, -1.25, 20, 25, 200), (-4.75, -3.60, 100, 25, 330), (0.95, -4.75, 50, 24, 20)]


def sd_scatter(k):
    """바닥에 흩어진 방패 스무 장 (폭 14, 가운데 4 x 7 은 비움. 다섯 장은 다른 방패에 비스듬히 걸침)."""
    for i, (x, y, sp, ti, az) in enumerate(SCAT):
        p, q = _lying(x, y, sp, ti, az)
        if ti:
            p.z += 0.16
        _set(_shield(k, (i * 3 + 1 + i // 5) % 4), p, q)


# ================================================================== 무대 소품
def _logx(k, R, L, seed=0.0):
    """누운 통나무 (x 방향, 원점 = 가운데)."""
    def b(kk):
        K._bark(_crisp(_lathe(kk, [(0, -L / 2 + 0.03), (0.92 * R, -L / 2 + 0.03), (R, -L / 2 + 0.10), (1.03 * R, 0), (R, L / 2 - 0.10), (0.92 * R, L / 2 - 0.03), (0, L / 2 - 0.03)], BARK, sides=64, rough=0.95), 50))
        for s in (1, -1):
            z = s * L / 2
            pr = [(0, z - 0.08 * s), (0.83 * R, z - 0.08 * s), (0.86 * R, z), (0.83 * R, z + 0.03 * s)] + [(0.83 * R * (1 - j / 14), z + 0.03 * s) for j in range(1, 14)] + [(0, z + 0.03 * s)]
            K._ring_face(_crisp(_lathe(kk, pr, K.FACE, sides=64, rough=0.85), 60), 0.83 * R, n=2.5)
    return _pivot(k, "log", (0, 0, 0), b, rot=(0, 90, 0))


def sd_logseat(k):
    """통나무 의자 (폭 4, 앉는 높이 1.35, 앞뒤 1.5)."""
    def b(kk):
        _logx(kk, 0.66, 4.0)
    _pivot(k, "seat", (0, 0, 0.69), b)
    for s in (1, -1):                                         # 굴러가지 않게 괸 돌
        for y in (0.62, -0.62):
            _stone(k, (s * 1.35, y, 0.17), (0.34, 0.26, 0.24), s + y)


def _stone(k, c, r, seed=0.0, col=("#7f8187", "#a6a8ac")):
    def rad(dx, dy, dz):
        e = 1 / math.sqrt((dx / r[0]) ** 2 + (dy / r[1]) ** 2 + (dz / r[2]) ** 2)
        return e * (1 + 0.05 * math.sin(3 * dx + 2 * dz + 5 * seed) + 0.04 * math.sin(4 * dy - 2 * dx + 3 * seed))
    ob = _polar(k, rad, col[0], c, 40, 20, rough=0.9)
    return _paint(ob, lambda x, y, z: _ramp([(0, col[0]), (1, col[1])], 0.35 + 0.5 * (z - c[2]) / r[2] + 0.15 * math.sin(5 * seed)), rough=0.9)


def sd_fire(k):
    """통통한 만화 모닥불 (폭 2.6, 높이 2.4, 48 반복. 불빛 등은 세트 조명으로)."""
    for i in range(9):
        a = TAU * i / 9 + 0.2
        _stone(k, (1.12 * math.cos(a), 1.12 * math.sin(a), 0.16), (0.36, 0.33, 0.27), i * 1.3)
    for i, a in enumerate((20, 140, 260)):                    # 가운데로 기댄 통나무 셋
        t = math.radians(a)
        _pivot(k, "lg", (0.40 * math.cos(t), 0.40 * math.sin(t), 0.36), lambda kk: _logx(kk, 0.17, 1.15), rot=(0, 32, a))
    for i, (x, y, r, h, ph, ln) in enumerate(((0.0, 0.0, 0.62, 2.0, 0.0, 0.10), (0.46, 0.20, 0.36, 1.25, 2.1, 0.30), (-0.46, 0.16, 0.38, 1.35, 4.0, -0.30), (0.05, 0.52, 0.30, 0.90, 1.2, 0.05))):
        p = _pivot(k, "flame", (x, y, 0.30), lambda kk: X._flame(kk, r, h, ln, ph))
        X._waver(p, 48, 0.9, ph / TAU)


def _wheel(k, R=0.95):
    """대포 바퀴 (축 = x, 원점 = 가운데)."""
    k.torus(R - 0.13, 0.14, (0, 0, 0), WOOD_DK, rot=(0, 90, 0), seg=72, ring=16, rough=0.75)
    for i in range(3):
        _pivot(k, "sp", (0, 0, 0), lambda kk: _stube(kk, [(0, 0, -(R - 0.16)), (0, 0, 0), (0, 0, R - 0.16)], [0.085, 0.10, 0.085], WOOD, n=4, sides=16, rough=0.75), rot=(60 * i + 15, 0, 0))
    _pivot(k, "hub", (0, 0, 0), lambda kk: _crisp(_lathe(kk, [(0, -0.21), (0.20, -0.21), (0.25, -0.16), (0.25, 0.16), (0.20, 0.21), (0, 0.21)], GOLD, sides=40, rough=0.4), 40), rot=(0, 90, 0))


def sd_cannon(k):
    """통통한 자주색 큰 대포 (포구가 앞 +y, 폭 3.2, 높이 3.4. 포구 가운데 = (0, 2.2, 2.55))."""
    def barrel(kk):
        P = [(0, -1.86), (0.13, -1.85), (0.20, -1.74), (0.20, -1.64), (0.13, -1.52), (0.30, -1.46), (0.70, -1.34), (0.98, -1.05), (1.06, -0.62), (1.04, -0.1), (0.95, 0.6), (0.86, 1.25), (0.84, 1.55),
             (0.90, 1.68), (1.02, 1.76), (1.07, 1.90), (1.02, 2.05), (0.90, 2.12), (0.72, 2.12), (0.64, 2.05), (0.62, 1.90), (0.62, 1.15), (0, 1.15)]
        ob = _crisp(_lathe(kk, P, PURPLE, sides=88, rough=0.35), 50)
        _paint(ob, lambda x, y, z: _ramp([(0, "#1d0f1d"), (0.5, "#1d0f1d"), (0.52, PURPLE), (1, PURPLE)], 0.0 if (math.hypot(x, y) < 0.66 and z > 1.1) else 1.0), rough=0.35)
        for z, r in ((-1.02, 1.02), (0.02, 1.03), (1.18, 0.885)):
            kk.torus(r, 0.085, (0, 0, z), GOLD, seg=88, ring=14, rough=0.35)
        _stube(kk, [(0, 0.62, -1.36), (0, 0.86, -1.60), (0.10, 0.98, -1.86)], [0.05, 0.05, 0.045], ROPE, n=8, sides=12, rough=0.9)      # 심지
    _pivot(k, "barrel", (0, 0.12, 2.18), barrel, rot=(-80, 0, 0))
    for s in (1, -1):
        O = [(-2.05, 0.30), (-1.55, 0.18), (0.95, 0.62), (1.10, 1.10), (0.95, 1.62), (0.30, 1.78), (-0.65, 1.55), (-1.45, 0.86), (-2.0, 0.72)]
        _bevel(_prism(k, K._smooth(O, (0, 8)), 0.24, WOOD, "yz", 1.10 * s, rough=0.75), 0.06)
        _pivot(k, "wh", (1.44 * s, 0.30, 0.96), lambda kk: _wheel(kk))
    _pivot(k, "axle", (0, 0.30, 0.96), lambda kk: kk.cyl(0.12, 2.7, (0, 0, 0), WOOD_DK, rot=(0, 90, 0), sides=28, bevel=0.0))
    _box_b(k, (2.02, 0.34, 0.26), (0, -1.55, 0.45), WOOD_DK, 0.06)


def sd_balls0(k):
    """빈 대포알 상자 (폭 2.6, 앞뒤 1.9, 높이 1.25. 안이 비어 보이게 앞이 낮음)."""
    W, D_, H = 2.6, 1.9, 1.25
    _box_b(k, (W - 0.50, D_ - 0.40, 0.14), (0, 0, 0.13), "#5d3d25", 0.03)
    for i in range(3):
        z = 0.24 + 0.40 * i
        _box_b(k, (W - 0.16, 0.15, 0.36), (0, -D_ / 2 + 0.09, z), WOOD, 0.05)
        if i < 2:
            _box_b(k, (W - 0.16, 0.15, 0.36), (0, D_ / 2 - 0.09, z), WOOD_HI if i else WOOD, 0.05)
            for s in (1, -1):
                _box_b(k, (0.15, D_ - 0.40, 0.36), (s * (W / 2 - 0.15), 0, z), WOOD, 0.05)
    for s in (1, -1):
        _box_b(k, (0.24, 0.24, H + 0.08), (s * (W / 2 - 0.10), -D_ / 2 + 0.10, H / 2 + 0.04), WOOD_DK, 0.05)
        _box_b(k, (0.24, 0.24, 0.92), (s * (W / 2 - 0.10), D_ / 2 - 0.10, 0.46), WOOD_DK, 0.05)
    for x in (-0.72, 0.0, 0.72):                              # 대포알이 놓였던 둥근 받침 자국
        for y in (-0.38, 0.38):
            k.torus(0.27, 0.05, (x, y, 0.205), "#3f2917", seg=40, ring=12, rough=0.9)


# ================================================================== 칼과 창
def _ribbon(k, pts, ws, th, col, rough=0.25, dk=STEEL_DK):
    """x-z 평면의 길을 따라 납작한 마름모 단면을 이은 칼날. pts = [(x, z)], ws = 반폭."""
    n, V, F = len(pts), [], []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        nx, nz = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
        w = ws[i]
        t = th * min(1.0, 0.25 + w / 0.16)
        for u, v in ((1, 0.22), (0.62, 0.72), (0.0, 1.0), (-0.62, 0.72), (-1, 0.22), (-1, -0.22), (-0.62, -0.72), (0.0, -1.0), (0.62, -0.72), (1, -0.22)):
            V.append((x + nx * w * u, t / 2 * v, z + nz * w * u))
    m = 10
    for i in range(n - 1):
        F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    F += [tuple(range(m))[::-1], tuple((n - 1) * m + j for j in range(m))]
    return _crisp(_mesh(k, V, F, col, rough), 30)


def _sword(k, L=2.3, bend=0.0, w=0.20, guard=RIM, gem=None, grip=LEATHER):
    """칼 (원점 = 손잡이 가운데, 날은 +z). bend: 활처럼 휜 정도 (도)."""
    z0, n = 0.52, 30
    pts, ws = [], []
    for i in range(n + 1):
        u = i / n
        if bend:
            a = math.radians(bend) * u
            R = L / math.radians(bend)
            pts.append((R * (1 - math.cos(a)), z0 + R * math.sin(a)))
        else:
            pts.append((0.0, z0 + L * u))
        ws.append(w * (1.0 if u < 0.80 else max(0.10, math.sqrt(max(0.0, 1 - ((u - 0.80) / 0.20) ** 2)))))
    _ribbon(k, pts, ws, 0.15, STEEL)
    _stube(k, [(0, 0, -0.36), (0, 0, 0.0), (0, 0, 0.44)], [0.105, 0.125, 0.11], grip, n=6, sides=24, rough=0.85)
    for z in (-0.20, 0.02, 0.24):
        k.torus(0.118, 0.032, (0, 0, z), ROPE, seg=32, ring=10, rough=0.9)
    _stube(k, [(-0.52, 0, 0.56), (-0.40, 0, 0.47), (0, 0, 0.45), (0.40, 0, 0.47), (0.52, 0, 0.56)], [0.10, 0.105, 0.125, 0.105, 0.10], guard, n=6, sides=20, rough=0.4)
    k.sphere(0.17, (0, 0, -0.45), guard, rough=0.4)
    if gem:
        k.sphere(0.12, (0, 0.10, 0.45), gem, rough=0.25)


def _spear_tip(k, z):
    P = _curve([(0.10,), (0.23,), (0.20,), (0.12,), (0.02,)], 5)
    n = len(P) - 1
    _ribbon(k, [(0.0, z + 0.10 + 0.80 * i / n) for i in range(n + 1)], [p[0] for p in P], 0.17, STEEL)
    _crisp(_lathe(k, [(0, z - 0.22), (0.115, z - 0.22), (0.135, z - 0.16), (0.12, z + 0.10), (0.08, z + 0.20), (0, z + 0.20)], RIM, sides=28, rough=0.4), 45)


def _shaft(k, a, b, r=0.085, end=True):
    _stube(k, [(0, 0, a), (0, 0, a + 0.3 * (b - a)), (0, 0, a + 0.7 * (b - a)), (0, 0, b)], [r, r, r, r], WOOD, n=5, sides=22, rough=0.7)
    if end:
        k.sphere(0.115, (0, 0, a), RIM, rough=0.45)


def _splinter(k, z, up=1, r=0.085, seed=0):
    """부러진 나무 끝: 밝은 속살이 뾰족뾰족 (굵게 다섯 갈래)."""
    n, V, F = 30, [], []
    H = [0.06 + 0.20 * abs(math.sin(2.5 * TAU * i / n + seed)) * (1 + 0.4 * math.sin(TAU * i / n)) for i in range(n)]
    for q, h in ((0.70, None), (0.95, 0.0), (1.0, 1.0), (0.45, 0.62)):
        for i in range(n):
            a = TAU * i / n
            zz = -0.05 if h is None else H[i] * h
            V.append((1.04 * r * q * math.cos(a), 1.04 * r * q * math.sin(a), z + up * zz))
    V.append((0, 0, z + up * 0.05))
    for j in range(3):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F += [(3 * n + i, 3 * n + (i + 1) % n, 4 * n) for i in range(n)]
    return _crisp(_mesh(k, V, F, "#efcd98", 0.85), 35)


def sd_brokenw(k):
    """휘고 부러진 창칼 더미 (폭 5.4, 앞뒤 3.4, 높이 2.6)."""
    def put(kk, fn, x, y, z, el, az, roll=0):
        # el: 바닥에서 든 각, az: 향한 방위. 물건의 +z 가 그 방향으로 눕는다
        def tilt(k2):
            _pivot(k2, "in", (0, 0, 0), fn, rot=(0, 0, roll))
        _pivot(kk, "wp", (x, y, z), tilt, rot=(0, 90 - el, az))

    def lower(kk):
        _shaft(kk, -1.5, 1.1)
        _splinter(kk, 1.1)

    def upper(kk):
        _shaft(kk, -0.9, 0.9, end=False)
        _splinter(kk, -0.9, -1, seed=2)
        _spear_tip(kk, 0.9)
    A = [(lambda q: _sword(q, 2.1, 95), -1.3, 0.55, 0.22, 4, 20, 90), (lambda q: _sword(q, 2.1, 70), 1.2, 0.75, 0.22, 4, 165, 90), (lower, 0.3, -0.55, 0.16, 3, 8, 0), (upper, -1.2, -0.35, 0.44, 5, 150, 90),
         (lambda q: _sword(q, 2.1, 110), 0.7, 0.10, 0.50, 6, 55, 90), (lower, -0.6, 0.35, 0.62, 7, 200, 0), (lambda q: _sword(q, 2.1, 80), -0.35, -0.10, 0.86, 10, 335, 90), (upper, 1.0, -0.50, 0.70, 8, 25, 90),
         (lambda q: _sword(q, 2.1, 60), 0.25, -0.25, 1.02, 30, 100, 0)]
    for i, (fn, r, el) in enumerate(((lambda q: _sword(q, 2.1, 100), 1.15, 52), (upper, 1.45, 44), (lambda q: _sword(q, 2.1, 65), 1.35, 47), (lower, 1.50, 42), (lambda q: _sword(q, 2.1, 85), 1.20, 50),
                                     (upper, 1.40, 40), (lambda q: _sword(q, 2.1, 110), 1.30, 45))):      # 가운데로 서로 기댄 것들
        az = 360.0 * i / 7 + 12
        t = math.radians(az + 14)
        A.append((fn, r * math.cos(t), 0.72 * r * math.sin(t), 0.76, el, math.degrees(math.atan2(-0.72 * math.sin(t), -math.cos(t))), 90))
    for fn, x, y, z, el, az, ro in A:
        put(k, fn, x, y, z, el, az, ro)


def _flag(k, x0, z1, W, H, sway, col=WHITE, th=0.07, dr=0.10):
    """왼쪽(+x) 끝이 장대에 묶여 -x 로 펄럭이는 깃발 (48 반복)."""
    nx, nz = 30, 16
    P = [[(x0 - W * i / nx, 0.0, z1 - H * j / nz - dr * (i / nx) ** 1.5) for i in range(nx + 1)] for j in range(nz + 1)]
    ob = K._sheet(k, P, th, col)

    def wave(x, y, z):
        u = min(1.0, max(0.0, (x0 - x) / W))
        A = sway * u ** 0.9
        p = 6.2 * u + 0.5 * (z1 - z) / H
        s = 0.055 * W * u ** 1.4
        return ((0.03 * W * u * u * math.cos(2 * 0 + p), A * math.sin(p), s * math.sin(p - 0.8)), (0.03 * W * u * u * math.sin(p), -A * math.cos(p), -s * math.cos(p - 0.8)))
    K._shape_wave(ob, wave)
    return ob


def sd_whiteflag(k):
    """흰 깃발을 꽂은 장대 (높이 5.6, 깃발은 화면 오른쪽 -x 로 2.7, 48 반복 펄럭)."""
    _stube(k, [(0, 0, 0.0), (0, 0, 1.8), (0.03, 0, 3.6), (0, 0, 5.4)], [0.115, 0.105, 0.10, 0.09], WOOD, n=6, sides=24, rough=0.75)
    k.sphere(0.17, (0, 0, 5.46), GOLD, rough=0.4)
    _flag(k, -0.10, 5.15, 2.6, 1.6, 0.34)
    for z in (5.05, 4.35, 3.66):
        k.torus(0.125, 0.045, (0.01, 0, z), ROPE, seg=32, ring=10, rough=0.9)
    for i in range(6):
        a = TAU * i / 6
        _stone(k, (0.40 * math.cos(a), 0.40 * math.sin(a), 0.17), (0.33, 0.30, 0.27), i * 0.9)
    _stone(k, (0.04, 0.02, 0.38), (0.30, 0.28, 0.20), 3.3)


# ================================================================== 손 소품 (원점 = 쥐는 자리 또는 아래 설명, 팔을 앞으로 들면 +z 가 위, +y 가 몸에서 먼 쪽)
SH_UP = 0.72                                                  # 방패를 쥐는 자리: 가운데에서 위로 (윗가장자리가 턱 아래에 오게)


def _straps(k):
    """등 뒤 손잡이 (손과 방패 사이를 채움)."""
    z = SH_UP
    _bevel(_plate(k, 0.96, 0.62, 0.10, LEATHER, 0, -0.145, z - 0.06, 0.2, 0.85), 0.03)
    _box_b(k, (0.74, 0.16, 0.26), (0, -0.24, z), "#5f3823", 0.06, 0.85)


def _hsh(k, kind, name=None):
    _shield(k, kind, boss=name is None)
    _straps(k)
    if name:
        _bevel(_plate(k, 2.02, 0.92, 0.16, BOARD_DK, 0, 0.12, 0, 0.16, 0.8), 0.04)
        _bevel(_plate(k, 1.88, 0.78, 0.18, BOARD, 0, 0.18, 0, 0.12, 0.8), 0.04)
        _name(k, name, 0.80, (0, 0.27, -0.05))


def _name(k, name, size, loc):
    """나무판 위의 이름: 앞면은 짙은 밤색, 옆면은 판과 비슷한 밝은 색 (위에서 비스듬히 보아도 획 사이가 안 뭉침)."""
    import bpy
    import proplib
    t = _text(k, name, loc, size, NAMEC, emit=0.0, extrude=0.045)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(dg), depsgraph=dg)
    ob = bpy.data.objects.new(k.name + "_name", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent, ob.location, ob.rotation_euler = k.root, t.location, t.rotation_euler
    bpy.data.objects.remove(t, do_unlink=True)
    me.materials.clear()
    me.materials.append(proplib._m(NAMEC, 0.7, 0.0))
    me.materials.append(proplib._m("#d8b986", 0.8, 0.0))
    for p in me.polygons:
        p.use_smooth = False
        p.material_index = 0 if abs(p.normal.z) > 0.7 else 1
    return ob


def sd_hshield(k):
    """청록 방패 (손 소품, 앞을 막음)."""
    _hsh(k, 0)


def sd_hsh_roan(k):
    """이름 방패 "로안" (청록)."""
    _hsh(k, 0, "로안")


def sd_hsh_mari(k):
    """이름 방패 "마리" (살구)."""
    _hsh(k, 2, "마리")


def sd_hsh_toto(k):
    """이름 방패 "토토" (크림)."""
    _hsh(k, 1, "토토")


def sd_hsh_bram(k):
    """이름 방패 "브람" (새것, 겨자)."""
    _hsh(k, 3, "브람")


def sd_hsword(k):
    """병사 칼 (길이 3.2)."""
    _sword(k, 2.3)


def sd_hswordbent(k):
    """활처럼 휜 병사 칼 (화면 왼쪽으로 휨)."""
    _sword(k, 2.3, 118)


def sd_hsword0(k):
    """십 년 전 브람의 긴 칼 (길이 4, 금빛 날밑과 주홍 구슬)."""
    _sword(k, 3.1, 0.0, 0.23, GOLD, CORAL, "#8a3a2c")


def sd_hspear(k):
    """창 (길이 5.4, 쥐는 자리 위로 3.5)."""
    _shaft(k, -1.9, 2.7)
    _spear_tip(k, 2.7)


def sd_hspearbk(k):
    """부러진 창 (쥐는 자리 위 1.1 에서 뚝)."""
    _shaft(k, -1.9, 1.1)
    _splinter(k, 1.1)


def sd_hcup(k):
    """나무 물컵 (원점 = 바닥, 물이 담김, 지름 0.8, 높이 0.85)."""
    ob = _crisp(_lathe(k, [(0, 0), (0.30, 0), (0.34, 0.04), (0.39, 0.80), (0.37, 0.85), (0.32, 0.85), (0.30, 0.80), (0.27, 0.14), (0, 0.14)], WOOD, sides=64, rough=0.7), 50)
    K._wood_band(ob, n=8)
    for z, r in ((0.18, 0.345), (0.66, 0.378)):
        k.torus(r, 0.042, (0, 0, z), RIM, seg=64, ring=12, rough=0.45)
    _crisp(_lathe(k, [(0, 0.30), (0.27, 0.30), (0.302, 0.68), (0.27, 0.70), (0, 0.70)], "#6fc4e8", sides=48, rough=0.15), 60)


def sd_hjug(k):
    """물병 (원점 = 바닥, 흙빛 통통한 병, 높이 1.5, 주둥이가 앞 +y)."""
    C = _curve([(0.0, 0.0), (0.36, 0.0), (0.50, 0.12), (0.60, 0.45), (0.54, 0.82), (0.32, 1.08), (0.25, 1.22), (0.30, 1.40), (0.33, 1.46)], 5)
    P = [(max(0.0, r), max(0.0, z)) for r, z in C] + [(0.28, 1.47), (0.23, 1.38), (0.19, 1.22), (0.0, 1.12)]
    ob = _crisp(_lathe(k, P, "#c98a55", sides=72, rough=0.5), 50)
    me = ob.data
    for v in me.vertices:                                     # 앞으로 뾰족한 주둥이
        x, y, z = v.co
        if z > 1.22 and y > 0:
            u = _ease((z - 1.22) / 0.2)
            v.co = (x * (1 - 0.35 * u * min(1.0, y / 0.3)), y * (1 + 0.55 * u), z + 0.05 * u * y / 0.3)
    _paint(ob, lambda x, y, z: _ramp([(0, "#b87847"), (0.40, "#c98a55"), (0.44, CREAM), (0.62, CREAM), (0.66, "#c98a55"), (1, "#d69a66")], z / 1.45), rough=0.5)
    _stube(k, [(0, -0.26, 1.34), (0, -0.62, 1.30), (0, -0.80, 0.98), (0, -0.70, 0.66), (0, -0.50, 0.56)], [0.075, 0.085, 0.09, 0.085, 0.075], "#b87847", n=8, sides=18, rough=0.5)


def sd_hflag(k):
    """작은 흰 손수건 깃발 (막대 길이 2.4, 쥐는 자리 = 원점, 48 반복)."""
    _stube(k, [(0, 0, -0.45), (0, 0, 0.6), (0.02, 0, 1.95)], [0.075, 0.07, 0.06], WOOD, n=6, sides=20, rough=0.8)
    k.sphere(0.095, (0.02, 0, 1.97), WOOD_DK, rough=0.7)
    f = _flag(k, -0.05, 1.86, 1.30, 0.86, 0.17, th=0.06, dr=0.06)
    f.rotation_euler[2] = math.pi                                 # 얼굴을 가리지 않게 바깥쪽(+x)으로 펄럭임
    for z in (1.78, 1.10):
        k.torus(0.075, 0.034, (0.012, 0, z), CORAL, seg=28, ring=10, rough=0.9)


def sd_hknife(k):
    """새김칼 (길이 1.2, 날은 +z)."""
    _ribbon(k, [(0.0, 0.28 + 0.52 * i / 12) for i in range(13)], [0.105 * (1.0 if i < 6 else max(0.08, 1 - ((i - 6) / 6.0) ** 1.6)) for i in range(13)], 0.09, STEEL)
    _stube(k, [(0, 0, -0.38), (0, 0, -0.05), (0, 0, 0.24)], [0.10, 0.125, 0.085], WOOD, n=7, sides=24, rough=0.65)
    _crisp(_lathe(k, [(0, 0.19), (0.115, 0.19), (0.125, 0.23), (0.115, 0.31), (0, 0.31)], GOLD, sides=32, rough=0.4), 45)


def sd_hhorn(k):
    """대장의 확성 나팔 (손잡이가 아래, 나팔은 앞 +y 로 2.4, 입구 지름 1.7)."""
    def horn(kk):
        P = _curve([(0.17, -0.80), (0.20, -0.50), (0.26, 0.0), (0.40, 0.60), (0.62, 1.10), (0.84, 1.45)], 6)
        inn = [(r - 0.09, z) for r, z in P][::-1]
        ob = _crisp(_lathe(kk, [(0.0, -0.74)] + [(0.10, -0.74)] + [(0.11, -0.82)] + P + [(0.80, 1.50)] + inn[:-3] + [(0.0, inn[-4][1])], PURPLE, sides=80, rough=0.35), 50)
        c0, c1 = _ramp([(0, PURPLE)], 0), _ramp([(0, GOLD)], 0)
        def inside(x, y, z):
            o = next((a[0] + (b[0] - a[0]) * (z - a[1]) / max(1e-6, b[1] - a[1]) for a, b in zip(P, P[1:]) if a[1] <= z <= b[1]), 9.0 if z > 1.4 else 0.0)
            return math.hypot(x, y) < o - 0.045
        _paint(ob, lambda x, y, z: c1 if inside(x, y, z) else c0, rough=0.35)
        kk.torus(0.84, 0.075, (0, 0, 1.46), GOLD, seg=80, ring=14, rough=0.35)
        kk.torus(0.17, 0.065, (0, 0, -0.80), GOLD, seg=40, ring=12, rough=0.35)
        kk.torus(0.255, 0.05, (0, 0, -0.06), GOLD, seg=48, ring=12, rough=0.35)
    _pivot(k, "horn", (0, 0.15, 0.96), horn, rot=(-84, 0, 0))
    _stube(k, [(0, 0, -0.42), (0, 0, 0.10), (0, 0.02, 0.76)], [0.12, 0.125, 0.10], LEATHER, n=7, sides=24, rough=0.8)
    k.sphere(0.15, (0, 0, -0.44), GOLD, rough=0.4)


def _bun(k, c, r, yaw, seed=0):
    """통통한 빵 하나 (길쭉, 윗면에 굵은 칼집 둘)."""
    def rad(dx, dy, dz):
        e = 1 / math.sqrt((dx / r[0]) ** 2 + (dy / r[1]) ** 2 + (dz / r[2]) ** 2)
        x = e * dx / r[0]
        g = max(math.exp(-((x - s) / 0.13) ** 2) for s in (-0.42, 0.0, 0.42)) if dz > 0 else 0.0
        return e * (1 - 0.075 * g * max(0.0, dz) ** 0.5)

    def b(kk):
        ob = _polar(kk, rad, "#d9914a", (0, 0, 0), 72, 40, rough=0.6)

        def col(x, y, z):
            q = x / r[0]
            g = max(math.exp(-((q - s) / 0.13) ** 2) for s in (-0.42, 0.0, 0.42)) if z > 0.35 * r[2] else 0.0
            return _ramp([(0, "#f0c684"), (0.45, "#dc9a50"), (1, "#b96a2c")], 0.25 + 0.62 * max(0.0, z / r[2]) - 0.75 * g)
        _paint(ob, col, rough=0.6)
    _pivot(k, "bun", c, b, rot=(0, 0, yaw))


def sd_hbread(k):
    """둥근 빵 바구니 (두 손으로 앞에 듦, 지름 2.2, 높이 1.6, 원점 = 바닥)."""
    P = [(0, 0), (0.70, 0), (0.78, 0.05), (1.00, 0.66), (0.98, 0.74), (0.88, 0.74), (0.85, 0.66), (0.68, 0.18), (0, 0.18)]
    ob = _crisp(_lathe(k, P, "#c98f4c", sides=96, rough=0.85), 50)
    _paint(ob, lambda x, y, z: _ramp([(0, "#a86f35"), (0.5, "#c98f4c"), (1, "#dfab68")], 0.5 + 0.38 * math.sin(12 * math.atan2(y, x) + (0 if z < 0.37 else math.pi))), rough=0.85)
    for r, z in ((0.80, 0.10), (0.915, 0.40), (1.0, 0.72)):
        k.torus(r, 0.075, (0, 0, z), "#b67a3c" if z < 0.5 else "#d39c58", seg=96, ring=14, rough=0.85)
    _crisp(_lathe(k, [(0, 0.40), (0.76, 0.40), (0.84, 0.60), (0.80, 0.67), (0.5, 0.70), (0, 0.71)], WHITE, sides=64, rough=0.95), 60)      # 깔린 흰 천
    _bun(k, (0.36, -0.02, 0.98), (0.56, 0.36, 0.34), 74, 0)
    _bun(k, (-0.36, 0.02, 0.98), (0.56, 0.36, 0.34), 104, 1)
    _bun(k, (0.0, 0.10, 1.38), (0.60, 0.38, 0.34), 8, 2)


# ------------------------------------------------------------------ 목록
NAMES = ("sd_wall sd_wall_open sd_wall_break sd_pile sd_scatter sd_fire sd_logseat sd_cannon sd_balls0 sd_brokenw sd_whiteflag "
         "sd_hshield sd_hsh_roan sd_hsh_mari sd_hsh_toto sd_hsh_bram sd_hsword sd_hswordbent sd_hspear sd_hspearbk sd_hcup sd_hjug sd_hflag sd_hknife sd_hsword0 sd_hhorn sd_hbread").split()
_NS_PART = ("flame",)                                         # 불꽃은 그림자를 안 만듦


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:
            q, ns = o, False
            while q is not None and not ns:
                ns = q.name.startswith(_NS_PART)
                q = q.parent
            if ns:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}

_R90 = (-90.0, 0.0, 0.0)
_SH = dict(size=(2.6, 0.75, 2.6), hand=True, grip=(-0.50, -SH_UP, -1.34), hold_rot=_R90)
_ST = dict(hand=True, grip=(0.0, 0.0, -1.13), hold_rot=_R90)
SIZES = {
    "sd_wall": dict(size=(14.0, 3.8, 9.0)), "sd_wall_open": dict(size=(14.0, 3.8, 9.0)), "sd_wall_break": dict(size=(14.0, 3.8, 9.0)),
    "sd_pile": dict(size=(6.0, 6.0, 4.5)), "sd_scatter": dict(size=(14.6, 13.0, 1.4)), "sd_fire": dict(size=(2.8, 2.8, 2.4)),
    "sd_logseat": dict(size=(4.0, 1.7, 1.35)), "sd_cannon": dict(size=(3.2, 4.6, 3.4)), "sd_balls0": dict(size=(2.6, 1.9, 1.25)),
    "sd_brokenw": dict(size=(5.4, 3.4, 2.6)), "sd_whiteflag": dict(size=(3.2, 1.0, 5.6)),
    "sd_hshield": _SH, "sd_hsh_roan": _SH, "sd_hsh_mari": _SH, "sd_hsh_toto": _SH, "sd_hsh_bram": _SH,
    "sd_hsword": dict(size=(1.2, 0.3, 3.4), **_ST), "sd_hswordbent": dict(size=(2.2, 0.3, 2.4), **_ST), "sd_hsword0": dict(size=(1.2, 0.3, 4.2), **_ST),
    "sd_hspear": dict(size=(0.5, 0.3, 5.6), **_ST), "sd_hspearbk": dict(size=(0.3, 0.3, 3.4), **_ST),
    "sd_hcup": dict(size=(0.85, 0.85, 0.85), hand=True, grip=(0.0, 0.50, -0.70), hold_rot=_R90),
    "sd_hjug": dict(size=(1.2, 1.6, 1.5), hand=True, grip=(0.0, 0.50, -0.62), hold_rot=_R90),
    "sd_hflag": dict(size=(1.5, 0.5, 2.5), **_ST), "sd_hknife": dict(size=(0.3, 0.3, 1.2), **_ST),
    "sd_hhorn": dict(size=(1.8, 2.6, 2.4), **_ST),
    "sd_hbread": dict(size=(2.2, 2.2, 1.75), hand=True, grip=(-1.35, -0.21, -1.48), hold_rot=(-62.0, 0.0, 0.0)),
}
