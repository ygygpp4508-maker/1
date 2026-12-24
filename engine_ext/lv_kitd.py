# -*- coding: utf-8 -*-
"""32편 "레벨이 거꾸로 내려가는 용사" 세트D(얼음 고갯길·마왕성 앞마당) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 게임·애니·영화의 성·지형·문양을 따르지 않음. 글씨·로고 없음.
render/ 에 복사해서 setlib/lv_ice·lv_castle 이 import 한다. import 되면 LOOKS 에 룩을 등록한다. (31편 kw_kita, 28편 pk_kita 필요)

룩: lv_ice_day lv_castle_dusk (성문을 열려면 "lv_castle_dusk+gate_open")
움직임(화로 불)은 프레임 식 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음. 가는 선·작은 점·반투명 재질 없음. 오로라는 하늘 색 안에서만 섞음.
"""
import math

import bpy

import kw_kita as W
import sets as S

K, D = W.K, W.D
M, glow, SB, Batch = K.M, K.glow, K.SB, K.Batch

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
S.LOOKS["lv_ice_day"] = dict(
    exposure=0.0, sat=1.1, contrast=0.05, lift=(0.0, 0.002, 0.008),
    bloom=0.2, bloom_threshold=0.96, bloom_size=0.5,
    haze=dict(color="#a9cdec", start=45.0, scale=230.0, max=0.62), dof=_DOF,
    sun=dict(energy=2.1, elev=40.0, az=42.0, color="#fff0dc", angle=3.0),
    ambient=dict(color="#a4bfea", strength=0.62), lv="ice", no_stars=True,
    sky=[(-0.2, "#c2def2"), (0.0, "#bcdcf2"), (0.12, "#8fc3ec"), (0.35, "#5a97da"), (1.0, "#3a68b8")],
    clouds=[(0.62, "#b8d6ee"), (0.85, "#dcecf8")])
S.LOOKS["lv_castle_dusk"] = dict(
    exposure=0.24, sat=1.1, contrast=0.06, lift=(0.01, 0.0, 0.012),
    bloom=0.4, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#a8444c", start=48.0, scale=210.0, max=0.6), dof=_DOF,
    sun=dict(energy=2.1, elev=38.0, az=44.0, color="#ffc09a", angle=3.5),
    ambient=dict(color="#a088c4", strength=0.72), lv="castle", no_stars=True, lights=1.0,
    sky=[(-0.2, "#f08a5c"), (0.0, "#ee7c54"), (0.1, "#dc5650"), (0.3, "#a43450"), (1.0, "#4c2048")],
    clouds=[(0.5, "#8c2f4c"), (0.75, "#c04c54")])


# ------------------------------------------------------------------ 재질
def grade(name, stops, rough=0.5, spec=0.3):
    """높이(z)에 따라 부드럽게 바뀌는 색. stops [(z, 색), ...]"""
    def mk(nm):
        n = K.Nodes(nm, rough, spec)
        col = stops[0][1]
        for (a, _), (b, c) in zip(stops, stops[1:]):
            col = n.mix(D.ramp01(n, n.z, a, b), col, c)
        return n.done(col)
    return K.cached(name, mk)


def slope_mat(name, rock, snow, lo=0.5, hi=0.68):
    """가파른 면은 바위색, 누운 면은 눈색."""
    def mk(nm):
        n = K.Nodes(nm, 0.92, 0.06)
        g = n.nt.nodes.new("ShaderNodeNewGeometry")
        s = n.nt.nodes.new("ShaderNodeSeparateXYZ")
        n.nt.links.new(g.outputs["Normal"], s.inputs[0])
        return n.done(n.mix(D.ramp01(n, s.outputs["Z"], lo, hi), rock, snow))
    return K.cached(name, mk)


# ------------------------------------------------------------------ 하늘
def aurora(bands):
    """하늘 색 안에 넓고 부드러운 빛 띠를 섞음. bands [(색, 가운데 높이 0..1, 반폭, 물결 크기, 위상, 세기)]"""
    nt = bpy.context.scene.world.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND" and n.inputs["Color"].is_linked)
    col = bg.inputs["Color"].links[0].from_socket

    def node(kind, **kw):
        n = nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def math_(op, a, b=0.0):
        n = node("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    tc, sp, nm = node("ShaderNodeTexCoord"), node("ShaderNodeSeparateXYZ"), node("ShaderNodeVectorMath", operation="NORMALIZE")
    nt.links.new(tc.outputs["Generated"], nm.inputs[0])
    nt.links.new(nm.outputs[0], sp.inputs[0])
    x, z = sp.outputs["X"], sp.outputs["Z"]
    for c, z0, w, amp, ph, k in bands:
        wave = math_("MULTIPLY", math_("SINE", math_("ADD", math_("MULTIPLY", x, 5.2), ph)), amp)
        d = math_("DIVIDE", math_("SUBTRACT", z, math_("ADD", wave, z0)), w)
        r = node("ShaderNodeMapRange", interpolation_type="SMOOTHERSTEP")
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 1.0, 0.0
        nt.links.new(math_("ABSOLUTE", d), r.inputs["Value"])
        mx = node("ShaderNodeMix", data_type="RGBA")
        nt.links.new(math_("MULTIPLY", r.outputs["Result"], k), mx.inputs[0])
        nt.links.new(col, mx.inputs[6])
        mx.inputs[7].default_value = S.hexcol(c)
        col = mx.outputs[2]
    nt.links.new(col, bg.inputs["Color"])


# ------------------------------------------------------------------ 얼음·눈·바위
def crystal(B, x, y, z, r, h, m, rng, lean=(0.0, 0.0), n=6):
    """굵은 얼음 기둥 하나: 각진 몸통, 비스듬히 깎인 끝."""
    a0 = rng.uniform(0, 1.0)
    q = [rng.uniform(0.9, 1.1) for _ in range(n)]
    ta = rng.uniform(0, 6.28)

    def ring(k, t, cut=0.0):
        out = []
        for i in range(n):
            a = a0 + 2 * math.pi * i / n
            dx, dy = k * r * q[i] * math.cos(a), k * r * q[i] * math.sin(a)
            out.append((x + lean[0] * t + dx, y + lean[1] * t + dy, z + t + cut * (dx * math.cos(ta) + dy * math.sin(ta))))
        return out
    K.loft(B, [ring(0.86, -0.8), ring(1.0, h * 0.35), ring(0.94, h * 0.78, 0.25), ring(0.3, h, 0.5)], m)


def crystals(name, x, y, s, m, rng, n=4, z=0.0, out=0.0):
    """얼음 기둥 무리. out: 바깥쪽(x 방향)으로 기우는 정도."""
    B = Batch(name)
    crystal(B, x, y, z, 1.0 * s, 6.4 * s, m, rng, (0.05 * out, -0.03))
    for i in range(n - 1):
        a = 0.6 + 2 * math.pi * i / (n - 1) + rng.uniform(-0.25, 0.25)
        d = 1.35 * s
        crystal(B, x + d * math.cos(a), y + d * math.sin(a), z, rng.uniform(0.55, 0.75) * s, rng.uniform(2.4, 4.4) * s, m, rng,
                (0.2 * math.cos(a), 0.2 * math.sin(a)))
    return K.bev(B.build(), 0.07 * s)


def rock(name, x, y, z, r, h, stone, snow, rng):
    """각진 바위 + 두툼한 눈 모자 (바위에 파묻힘)."""
    n = 8
    q = [rng.uniform(0.86, 1.14) for _ in range(n)]
    a0 = rng.uniform(0, 1)
    ring = lambda k, t: [(x + k * r * q[i] * math.cos(a0 + 2 * math.pi * i / n), y + k * r * 0.85 * q[(i + 3) % n] * math.sin(a0 + 2 * math.pi * i / n),
                          z + h * t) for i in range(n)]                                        # noqa: E731
    B = Batch(name)
    K.loft(B, [ring(1.05, -0.3), ring(1.0, 0.3), ring(0.82, 0.72), ring(0.45, 0.94)], stone)
    K.bev(B.build(), 0.1 * r)
    G = SB(name + "_s")
    K.ball(G, (x, y, z + h * 0.8), r * 0.86, r * 0.76, h * 0.3, snow, 32, 16)
    K.ball(G, (x + r * 0.34, y + r * 0.14, z + h * 0.74), r * 0.5, r * 0.5, h * 0.25, snow, 26, 13)
    G.build()


def mountain(name, cx, cy, R, h, seed, m, folds=7, step=9.0):
    """큰 설산 하나 (각진 면). 봉우리에서 능선이 퍼져 내려옴."""
    def f(x, y):
        dx, dy = x - cx, (y - cy) * 1.25
        d, a = math.hypot(dx, dy) / R, math.atan2(dy, dx)
        w = 0.5 + 0.5 * math.cos(folds * a + 2.2 * d * math.sin(seed + a) + seed)
        v = max(0.0, 1.0 - d) ** 1.25 * (1 - 0.34 * w * min(1.0, 2.6 * d))
        return -8.0 + h * v + 0.035 * h * math.sin(x * 0.19 + seed) * math.sin(y * 0.17 + 2 * seed) * min(1.0, 3 * d) * (d < 1)
    nx, ny = int(R / step), int(R * 0.8 / step)                                             # 삐뚤삐뚤한 세모 면 (바둑판처럼 보이지 않게)
    j = lambda i, k, q: 0.36 * step * math.sin(12.9898 * i + 78.233 * k + 37.7 * q + seed)    # noqa: E731
    P = {}
    for k in range(-ny, ny + 1):
        for i in range(-nx, nx + 1):
            x, y = cx + step * (i + (0.5 if k % 2 else 0.0)), cy + step * k
            if (i, k) != (0, 0):
                x, y = x + j(i, k, 1), y + j(i, k, 2)
            P[i, k] = (x, y, f(x, y))
    ids = {q: n for n, q in enumerate(P)}
    fs = []
    for k in range(-ny, ny):
        for i in range(-nx, nx):
            a, b, c, d = ids[i, k], ids[i + 1, k], ids[i + 1, k + 1], ids[i, k + 1]
            fs += [(a, b, c), (a, c, d)] if k % 2 else [(a, b, d), (b, c, d)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(list(P.values()), [], fs)
    me.materials.append(m)
    return S._link(bpy.data.objects.new(name, me))


# ------------------------------------------------------------------ 성
def arch_pts(w, z1, zt, n=10, x0=0.0):
    """뾰족 아치의 윤곽 (왼쪽 아래 -> 꼭대기 -> 오른쪽 아래). w 반폭."""
    L = []
    for i in range(n + 1):
        t = i / n
        L.append((x0 - w * (1 - t ** 1.9), z1 + (zt - z1) * math.sin(math.pi / 2 * t ** 0.92)))
    return L + [(2 * x0 - x, z) for x, z in L[-2::-1]]


def tower(name, x, y, r, h, rh, stone, cap, trim, win=None, gold=None, seg=32, wins=((0.0, 0.62),)):
    """둥근 탑 + 뾰족한 고깔 지붕. wins [(각도°(0=+y), 높이 비율)] 불 켜진 창."""
    B = Batch(name)
    W.lathe(B, x, y, [(r * 1.16, -0.6), (r * 1.12, 0.9), (r, 1.5), (r * 0.94, h * 0.8), (r * 1.2, h * 0.88), (r * 1.2, h)], stone, seg)
    W.lathe(B, x, y, [(r * 1.0, h * 0.76), (r * 1.06, h * 0.765), (r * 1.06, h * 0.795), (r * 0.9, h * 0.8)], trim, seg)
    p = [(r * 1.5, h - 0.35), (r * 1.52, h - 0.1), (r * 1.1, h + rh * 0.2), (r * 0.62, h + rh * 0.5), (r * 0.26, h + rh * 0.8), (0.05, h + rh)]
    W.lathe(B, x, y, [(r * 0.9, h - 0.3)] + p[:2] + W.curve(p[1:], 4)[1:], cap, seg)
    if gold:
        W.ball(B, (x, y, h + rh), r * 0.15, r * 0.15, r * 0.15, gold, 20, 12)
    K.smooth(B.build(), 40)
    if win:
        for a, k in wins:
            a = math.radians(a)
            d = (math.sin(a), math.cos(a))
            for q, m, e in ((1.0, trim, -0.12), (0.68, win, 0.0)):
                w, z = r * 0.3 * q, h * k
                P = [(-w, z - r * 0.55 * q), (w, z - r * 0.55 * q), (w, z + r * 0.25 * q), (0.0, z + r * 0.85 * q), (-w, z + r * 0.25 * q)]
                G = Batch(name + "w")
                rr = [[(x + d[0] * (r + o) + d[1] * u, y + d[1] * (r + o) - d[0] * u, zz) for u, zz in P] for o in (-0.5, 0.3 + e)]
                K.loft(G, [g[::-1] for g in rr], m)
                G.build()


def bramble(name, x, y, s, m, tip, rng, n=6, axis=None):
    """가시덤불: 굵은 줄기가 둥글게 얽히고 굵은 가시가 돋음."""
    B = SB(name)
    for i in range(n):
        a = (axis if axis is not None else 0.0) + math.pi * i / n + rng.uniform(-0.25, 0.25)
        L, H, r = rng.uniform(1.4, 2.1) * s, rng.uniform(1.5, 2.9) * s, rng.uniform(0.17, 0.25) * s
        ox, oy, k = x + rng.uniform(-0.6, 0.6) * s, y + rng.uniform(-0.6, 0.6) * s, rng.uniform(-0.5, 0.5) * s
        P = lambda t, a=a, L=L, H=H, ox=ox, oy=oy, k=k: (ox + math.cos(a) * L * math.cos(math.pi * t) - math.sin(a) * k * math.sin(2 * math.pi * t),
                                                         oy + math.sin(a) * L * math.cos(math.pi * t) + math.cos(a) * k * math.sin(2 * math.pi * t),
                                                         -0.3 + (H + 0.3) * math.sin(math.pi * t))        # noqa: E731
        W.tube(B, [P(j / 7) for j in range(8)], r, m, 14, 5)
        for j in range(5):
            t = 0.14 + 0.18 * j
            p, b = P(t), i * 1.7 + j * 2.4
            d = (math.cos(b) * 0.75, math.sin(b) * 0.75, 0.66)
            K.cyl(B, tuple(p[c] + d[c] * r * 0.5 for c in range(3)), d, r * 0.72, r * 3.2, tip, sides=14, r1=0.03)
    B.build()


def brazier(x, y, s=1.0, energy=200.0):
    """돌 받침 위 쇠 화로 + 주홍 불꽃."""
    st, iron = M("lv_c_trim", "#6d5a80", 0.8, spec=0.2), M("lv_c_iron", "#7f7796", 0.45, spec=0.5)
    B = Batch("lv_braz")
    W.lathe(B, x, y, [(0.8 * s, -0.2), (0.8 * s, 0.3 * s), (0.5 * s, 0.46 * s), (0.36 * s, 1.5 * s), (0.5 * s, 1.9 * s), (0.3 * s, 2.0 * s)], st, 28)
    W.lathe(B, x, y, [(0.3 * s, 1.82 * s), (0.72 * s, 2.1 * s), (0.98 * s, 2.5 * s), (0.98 * s, 2.66 * s), (0.82 * s, 2.66 * s), (0.6 * s, 2.36 * s), (0.05, 2.3 * s)], iron, 32)
    K.smooth(B.build(), 40)
    W.fire(x, y, 2.38 * s, 0.95 * s, "#f0643c", "#ffc45a")
    K.light((x, y + 0.4, 4.0 * s), "#ff8a50", energy, 0.7)
