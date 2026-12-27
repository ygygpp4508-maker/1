# -*- coding: utf-8 -*-
"""35편 "접속을 끊을 수 없는 게임" 세트C(달리는 열차 지붕·병실) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·로고 없음.
render/ 에 복사해서 setlib/lg_train·lg_ward 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (26·28·34편 부품 재사용).

룩: lg_tr_red(빨간 경보) lg_tr_soft(남보라 + 분홍 새벽빛) lg_tr_off(불이 하나씩 꺼짐 1→60 한 번) lg_ward_dawn(해 뜨는 병실)
반짝임 방지: 무늬는 재질 안의 색, 붙는 부품은 0.04 이상 띄움, 큼직한 창만, 반투명 재질·가는 선 없음.
"""
import math

import bpy

import gp_kitc as K
import mu_kita as D
import pk_kita as P
import sets as S
import sv_kitb as V

M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Batch, Nodes, capsule, ss, cut = K.SB, K.Batch, K.Nodes, K.capsule, K.ss, K.cut
cached = K.cached
drive, sky_glow, ramp01, no_haze = D.drive, D.sky_glow, D.ramp01, D.no_haze
lathe, curve, tube, torus = P.lathe, P.curve, P.tube, P.torus
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_NOSUN = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)

S.LOOKS["lg_tr_red"] = dict(
    exposure=0.12, sat=1.06, contrast=0.05, lift=(0.008, 0.002, 0.008),
    bloom=0.32, bloom_threshold=0.94, bloom_size=0.52, haze=dict(color="#8c2148", start=45.0, scale=95.0, max=0.98), dof=_DOF,
    sun=dict(energy=1.55, elev=44.0, az=24.0, color="#fff0e6", angle=4.0), ambient=dict(color="#a894b8", strength=0.62),
    train="red", night=True, no_stars=True,
    sky=[(-0.2, "#8c2148"), (0.0, "#a02648"), (0.1, "#8a1f48"), (0.3, "#541a48"), (0.6, "#2c153e"), (1.0, "#1a1030")],
    clouds=[(0.5, "#6e1c44"), (0.75, "#c23a52")])
S.LOOKS["lg_tr_soft"] = dict(
    exposure=0.12, sat=1.06, contrast=0.04, lift=(0.008, 0.004, 0.010),
    bloom=0.34, bloom_threshold=0.93, bloom_size=0.55, haze=dict(color="#a878b4", start=45.0, scale=105.0, max=0.98), dof=_DOF,
    sun=dict(energy=1.55, elev=44.0, az=24.0, color="#fff0ea", angle=4.0), ambient=dict(color="#a8a2cc", strength=0.66),
    train="soft", night=True, no_stars=True,
    sky=[(-0.2, "#c088b4"), (0.0, "#e29cb0"), (0.08, "#c886b8"), (0.24, "#7c66b0"), (0.5, "#46488e"), (1.0, "#262c62")],
    clouds=[(0.5, "#8a6cb0"), (0.75, "#f0a8bc")])
S.LOOKS["lg_tr_off"] = dict(
    exposure=0.14, sat=1.06, contrast=0.05, lift=(0.004, 0.005, 0.014),
    bloom=0.34, bloom_threshold=0.92, bloom_size=0.55, haze=dict(color="#2c3a78", start=45.0, scale=105.0, max=0.98), dof=_DOF,
    sun=dict(energy=1.5, elev=46.0, az=24.0, color="#eef0ff", angle=4.0), ambient=dict(color="#8c98cc", strength=0.62),
    train="off", night=True, no_stars=True,
    sky=[(-0.2, "#2c3a78"), (0.0, "#33438a"), (0.12, "#283676"), (0.4, "#1a2358"), (1.0, "#10163c")],
    clouds=[(0.5, "#263270"), (0.75, "#3a4a90")])
S.LOOKS["lg_ward_dawn"] = dict(
    exposure=0.08, sat=1.07, contrast=0.04, lift=(0.008, 0.005, 0.002),
    bloom=0.3, bloom_threshold=0.95, bloom_size=0.55, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#ece0da", strength=0.74), room="ward",
    sky=[(-0.2, "#ffe0b0"), (0.0, "#ffe2b4"), (0.08, "#ffd0a4"), (0.22, "#f6bcb4"), (0.5, "#b4bce4"), (1.0, "#86aee4")],
    clouds=[(0.5, "#f4bcb0"), (0.75, "#fff0dc")])

NAVY = ("#2c3768", "#343c78", "#28305c", "#3a3f7c", "#30457a")
NEON = {"red": ("#ff3b4e", "#ff5a52", "#e02c58", "#ff7a5c", "#ff3b4e"),
        "soft": ("#5ce0f0", "#ff7cc4", "#ffd08a", "#b48cff", "#7cf0d0"),
        "off": ("#4cdcff", "#ff62bc", "#ffd27a", "#a884ff", "#6cf0c8")}


def neon(i, kind, g=0, e=1.2):
    """네온 재질. off 룩에서는 묶음 g(0~7) 순서로 불이 꺼짐 (1→60 한 번)."""
    c = NEON[kind][i % 5]
    if kind != "off":
        return K.cached("lg_n_%s%d_%d" % (kind, i % 5, int(e * 100)), lambda nm: S.emit_mat(nm, c, e))

    def mk(nm):
        m = bpy.data.materials.new(nm)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        o, em, mx, st, k = (nt.nodes.new("ShaderNode" + t) for t in ("OutputMaterial", "Emission", "Mix", "MapRange", "Value"))
        mx.data_type = "RGBA"
        mx.inputs[6].default_value, mx.inputs[7].default_value = S.hexcol("#1c2550"), S.hexcol(c)
        st.inputs["To Min"].default_value, st.inputs["To Max"].default_value = 1.0, e
        for a, b in ((k.outputs[0], mx.inputs[0]), (k.outputs[0], st.inputs["Value"]), (mx.outputs[2], em.inputs[0]), (st.outputs[0], em.inputs[1]), (em.outputs[0], o.inputs["Surface"])):
            nt.links.new(a, b)
        drive(k.outputs[0], "default_value", fade_off(g))
        return m
    return K.cached("lg_n_off%d_%d_%d" % (i % 5, g, int(e * 100)), mk)


def fade_off(g):
    return "1-min(1,max(0,(frame-%d)/4))" % (5 + 6 * g)


def star_shape(B, c, r, t, m, axis="y", n=5, q=0.5):
    """도톰하고 둥근 별 (면이 ±axis)."""
    pts = []
    for k in range(2 * n):
        a = math.pi / 2 + math.pi * k / n
        w = r if k % 2 == 0 else r * q
        pts.append((w * math.cos(a), w * math.sin(a)))

    def W(u, d, v):
        return (c[0] + u, c[1] + d, c[2] + v) if axis == "y" else (c[0] + d, c[1] + u, c[2] + v)
    order = pts if axis == "x" else pts[::-1]
    loft(B, [[W(u * s, d * t, v * s) for u, v in order] for d, s in ((-0.5, 0.86), (-0.3, 1.0), (0.3, 1.0), (0.5, 0.86))], m)
