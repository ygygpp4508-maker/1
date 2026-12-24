# -*- coding: utf-8 -*-
"""33편 "눈사람의 여름휴가" 주인공 눈사람 뭉치. 완전 오리지널, 전부 직접 모델링(상업용 OK).
다른 인물과 같은 avatars_classic R6 인물 (부위 이름, 관절 자리, 손 자리가 같아 자세·표정·말하는 입·걷기가 그대로 됨).
상자 몸 대신 둥근 눈덩이 두 개로 바꿈. 유명한 눈사람과 닮지 않게 두 덩이 몸, 앞니·나뭇가지 머리카락 없음.
    python make_faces_rb.py <engine_root> sv:mung
    python sv_mung.py <engine_root> [name ...]      /   python sv_mung.py --check [name ...]
좌표: 앞 -z, 위 +y, 몸통 가운데가 원점(발바닥 y -3). -x 가 화면 오른쪽 (심장·조개 자리).
"""
import json
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gp_cast as GP  # noqa: E402

DR, hexc, loft, smooth = GP.DR, GP.hexc, GP.loft, GP.smooth

SNOW, SNOW_LO = "#F4F9FF", "#B9D6F2"
TWIG, TWIG_D, BUTTON = "#7B4A2D", "#5E3520", "#5C3522"
BRICK, BRICK_D, YELLOW, YELLOW_D = "#B5472F", "#8F3423", "#F4C23A", "#D79F1F"
CARROT, SHELL, SHELL_D = "#F0832B", "#7CC8EE", "#4FA6D8"
SHIRT, STRAW, STRAW_D, BAND = "#58B7E6", "#EBCB82", "#D2A95A", "#2F7F86"
RED, LENS, WAFFLE, WAFFLE_D, PINK = "#DE3437", "#2B2A3C", "#DFA050", "#B97831", "#F7A3BC"
TW, TH = 2048, 1024                                              # 몸 그림 크기 (위 70% 몸통, 그 아래 다리, 팔)
V_TORSO, V_LEG, V_ARM = (0.004, 0.70), (0.72, 0.86), (0.88, 0.99)
HEAD_R = np.array([0.96, 0.90, 0.94])
FACE_K = 1.5                                                     # 얼굴 그림 확대 (원래 머리 반지름 0.6 기준)
SHELL_AT = (-0.39, 0.02, 0.25)                                   # 조개 가운데 x, y, 반지름


def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lump(d, seed=0.0):
    """손으로 뭉친 눈의 살짝 울퉁불퉁한 결 (-1~1, 굵은 굴곡만). d: 단위 방향."""
    x, y, z = d[..., 0], d[..., 1], d[..., 2]
    return (np.sin(5.1 * x + 2.2 * y + seed) * np.cos(4.3 * z - 1.7 * y + 2 * seed) + 0.6 * np.sin(8.3 * y + 3.1 * x - seed) * np.cos(7.1 * z + 2.6 * x)
            + 0.35 * np.sin(12.7 * x + 1.3 + seed) * np.cos(11.9 * y + 9.1 * z)) / 1.95


# ------------------------------------------------------------------ 격자 메시
def grid(P, closed_v=False, uv=None, outward=None):
    """P[i, j] (i: 한 바퀴 도는 쪽, j: 길이 쪽) -> 메시. 이음매는 법선을 이어 붙인 뒤 좌표만 한 줄 더함."""
    nu, nv = P.shape[:2]
    V = P.reshape(-1, 3)
    F = []
    for i in range(nu):
        for j in range(nv if closed_v else nv - 1):
            a, b, c, d = i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + (j + 1) % nv, i * nv + (j + 1) % nv
            F += [[a, b, c], [a, c, d]]
    F = np.array(F)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    vol = (V[F[:, 0]] * np.cross(V[F[:, 1]], V[F[:, 2]])).sum()
    if (vol < 0) if outward is None else (not outward):
        F, fn = F[:, ::-1], -fn
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, F[:, k], fn)
    if not closed_v:                                             # 양 극 (한 점에 모인 줄)
        for j in (0, nv - 1):
            q = np.arange(nu) * nv + j
            if np.ptp(V[q], axis=0).max() < 1e-6:
                N[q] = N[q].sum(0)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    V2, N2 = np.concatenate([V, V[:nv]]), np.concatenate([N, N[:nv]])
    F2 = F.copy()
    last = F2 >= (nu - 1) * nv
    wrap = last.any(1)[:, None] & (F2 < nv)
    F2[wrap] += nu * nv
    keep = np.array([len({tuple(np.round(V2[i], 6)) for i in f}) == 3 for f in F2])
    if uv is None:
        U = np.full((len(V2), 2), 0.5)
    else:
        U = np.concatenate([uv.reshape(-1, 2), uv[:1].reshape(-1, 2) + np.array([1.0, 0.0])])
    return dict(verts=V2.round(4).tolist(), normals=N2.round(4).tolist(), uvs=U.round(5).tolist(), faces=F2[keep].tolist())


def rot(V, ax, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    R = dict(x=[[1, 0, 0], [0, c, -s], [0, s, c]], y=[[c, 0, s], [0, 1, 0], [-s, 0, c]], z=[[c, -s, 0], [s, c, 0], [0, 0, 1]])[ax]
    return np.asarray(V) @ np.array(R).T


def moved(m, turns=(), at=(0, 0, 0)):
    V, N = np.array(m["verts"]), np.array(m["normals"])
    for ax, deg in turns:
        V, N = rot(V, ax, deg), rot(N, ax, deg)
    return dict(m, verts=(V + np.array(at)).round(4).tolist(), normals=N.round(4).tolist())


def lathe(prof, nu=96, wob=None):
    """옆모습 (반지름, 높이) 닫힌 선을 y 축으로 돌림."""
    a = np.linspace(0, 2 * math.pi, nu, endpoint=False)[:, None]
    r, y = np.array(prof).T
    P = np.stack([np.sin(a) * r, np.broadcast_to(y, (nu, len(y))), -np.cos(a) * r], -1)
    if wob is not None:
        P = wob(P)
    return grid(P, closed_v=True)


# ------------------------------------------------------------------ 몸 (큰 눈덩이)
class Body:
    def __init__(self, r=(1.31, 1.52, 1.2), cy=-0.86, e=2.2, melt=0.0, dent=False, seed=0.7):
        self.r, self.cy, self.e, self.melt, self.dent, self.seed = r, cy, e, melt, dent, seed

    def point(self, az, t, raw=False):
        """az: 0 = 앞, t: 0 = 꼭대기 ~ 1 = 바닥."""
        az, t = np.broadcast_arrays(np.asarray(az, float), np.asarray(t, float))
        th = np.clip(t, 0, 1) * math.pi
        c, s, q = np.cos(th), np.sin(th), 2 / self.e
        y, k = np.sign(c) * np.abs(c) ** q, np.maximum(s, 0) ** q
        d = np.stack([np.sin(az) * s, c, -np.cos(az) * s], -1)
        g = 1 + 0.014 * lump(d, self.seed) * ss(s, 0.0, 0.5)
        if self.melt:                                            # 녹아 흐른 아래: 허리는 홀쭉, 밑은 물방울 자락처럼 퍼짐
            w = 0.5 + 0.5 * np.cos(7 * az + 0.9 * np.sin(2 * az))
            low = ss(-y, 0.25 - 0.2 * w, 0.85)
            g = g * (1 + self.melt * (low * (0.2 + 0.12 * w) - 0.1 * ss(-y, -0.5, 0.1) * (1 - low)))
        P = np.stack([np.sin(az) * k * self.r[0] * g, self.cy + y * self.r[1], -np.cos(az) * k * self.r[2] * g], -1)
        if self.dent and not raw:
            m = shell_mask(P, 1.0, 0.05)[0]
            P = P + np.stack([0 * m, 0 * m, 0.15 * m], -1)
        return P

    def at_y(self, az, y, off=0.0):
        """높이 y, 방위 az 의 겉면 점 + 바깥 법선으로 off."""
        az, y = np.broadcast_arrays(np.asarray(az, float), np.asarray(y, float))
        u = np.clip((y - self.cy) / self.r[1], -1, 1)
        t = np.arccos(np.sign(u) * np.abs(u) ** (self.e / 2)) / math.pi
        p = self.point(az, t, True)
        a, b = self.point(az + 0.01, t, True) - self.point(az - 0.01, t, True), self.point(az, np.minimum(t + 0.004, 1), True) - self.point(az, np.maximum(t - 0.004, 0), True)
        n = np.cross(b, a)
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
        n = np.where(((p - np.array([0, self.cy, 0])) * n).sum(-1, keepdims=True) < 0, -n, n)
        return p + n * np.asarray(off, float)[..., None], n

    def front(self, x, y, off=0.0):
        """앞에서 봐서 (x, y) 자리의 겉면 점."""
        lo, hi = -math.pi / 2, math.pi / 2
        for _ in range(40):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if self.at_y(m, y)[0][0] < x else (lo, m)
        return self.at_y(m, y, off)

    def mesh(self, nu=288, nv=180):
        a = np.linspace(0, 2 * math.pi, nu, endpoint=False) + math.pi          # 이음매는 등 뒤
        t = np.linspace(0, 1, nv)
        P = self.point(a[:, None], t[None, :])
        uv = np.stack(np.broadcast_arrays(((a - math.pi) / (2 * math.pi))[:, None], (V_TORSO[0] + t * (V_TORSO[1] - V_TORSO[0]))[None, :]), -1)
        return grid(P, uv=uv)


def shell_mask(P, k=1.0, soft=0.02):
    """부채 조개 모양 (앞쪽에서 본 x, y). -> (0~1 안쪽 정도, 골 줄무늬 0~1)."""
    cx, cy, r = SHELL_AT
    x, y = (P[..., 0] - cx) / r, (P[..., 1] - (cy - 0.62 * r)) / r             # 원점 = 아래 꼭지
    a, d = np.arctan2(x, y), np.hypot(x, y)
    edge = k * (1.42 + 0.075 * np.abs(np.cos(3.5 * a * 1.55)))
    fan = ss(edge - d, 0, soft / r + 0.02) * ss(1.02 - np.abs(a), 0, 0.12)
    foot = ss(0.36 * k - np.hypot(x / 1.35, y - 0.02), 0, soft / r + 0.02)
    m = np.maximum(fan, foot) * (P[..., 2] < 0)
    return m, (0.5 + 0.5 * np.cos(a * 1.55 * 7)) * ss(d, 0.3, 0.7)


def body_texture(path, body, shell="glow"):
    lo, hi = V_TORSO
    rows = np.arange(TH) + 0.5
    T = np.clip((rows / TH - lo) / (hi - lo), 0, 1)
    az = (np.arange(TW) + 0.5) / TW * 2 * math.pi + math.pi
    im = np.zeros((TH, TW, 3), np.float32) + hexc(SNOW)
    r1 = int(hi * TH) + 6
    P = body.point(az[None, :], T[:r1, None], True)
    S, L = hexc(SNOW).astype(np.float32), hexc(SNOW_LO).astype(np.float32)
    y = (P[..., 1] - body.cy) / body.r[1]
    k = 0.72 * ss(-y + 0.10 * lump(P * 0.9, 2.0), -0.15, 1.0)[..., None]         # 아래로 갈수록 하늘빛 그늘
    c = S * (1 - k) + L * k
    if shell:
        m, rib = shell_mask(P, 1.0, 0.07)
        halo = shell_mask(P, 1.28, 0.26)[0]
        A, D = hexc(SHELL).astype(np.float32), hexc(SHELL_D).astype(np.float32)
        if shell == "glow":                                      # 눈 속에서 은은히 비침
            c = c * (1 - 0.34 * halo[..., None]) + hexc("#CDEBFB") * 0.34 * halo[..., None]
            q = (A * (0.55 + 0.45 * rib[..., None]) + D * (0.45 - 0.45 * rib[..., None]))
            c = c * (1 - 0.72 * m[..., None]) + q * 0.72 * m[..., None]
        else:                                                    # 조개가 빠져나간 자국
            c = c * (1 - 0.8 * m[..., None]) + hexc("#8DB9DE") * 0.8 * m[..., None]
    im[:r1] = c
    a, b = int(V_LEG[0] * TH), int(V_LEG[1] * TH)
    k = ss(np.linspace(0, 1, b - a + 12), 0.45, 1.0)[:, None, None] * 0.55
    im[a - 6:b + 6] = S * (1 - k) + L * k
    a = int(V_ARM[0] * TH) - 6
    u = np.arange(TW) / TW * 2 * math.pi
    w = (0.5 + 0.5 * np.sin(3 * u))[None, :, None] * 0.35
    im[a:] = hexc(TWIG) * (1 - w) + hexc(TWIG_D) * w
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(path)


# ------------------------------------------------------------------ 머리·팔·다리
def head_mesh(cut=None, nu=200, nv=130):
    """cut: 이 높이보다 위에는 얼굴 그림을 그리지 않음 (선글라스를 쓴 모습에서 눈썹이 렌즈 위로 나오지 않게)."""
    a = np.linspace(0, 2 * math.pi, nu, endpoint=False) + math.pi
    t = np.linspace(0, math.pi, nv)
    d = np.stack(np.broadcast_arrays(np.sin(a)[:, None] * np.sin(t), np.cos(t)[None, :], -np.cos(a)[:, None] * np.sin(t)), -1)
    face = ss(-d[..., 2], 0.45, 0.8)                             # 얼굴 자리는 매끈하게
    P = d * HEAD_R * (1 + 0.014 * lump(d, 3.1) * (1 - 0.8 * face))[..., None]
    m = grid(P)
    V, N = np.array(m["verts"]), np.array(m["normals"])
    U = np.stack([0.5 - 0.82738 * V[:, 0] / FACE_K, 0.5 - 0.83165 * V[:, 1] / FACE_K], 1)
    F = np.array(m["faces"])                                     # 옆과 뒤에는 얼굴 그림 없음: 그쪽 면은 점을 따로 떼어 그림 밖으로
    back = (V[F][:, :, 2] > -0.12).any(1)
    if cut is not None:
        back |= (V[F][:, :, 1] > cut).any(1)
    F[back] += len(V)
    return dict(verts=np.concatenate([V, V]).tolist(), normals=np.concatenate([N, N]).tolist(), uvs=np.concatenate([U, U * 0 - 1.0]).round(5).tolist(), faces=F.tolist())


def head_z(x, y, off=0.0):
    q = 1 - (x / HEAD_R[0]) ** 2 - (y / HEAD_R[1]) ** 2
    return -HEAD_R[2] * math.sqrt(max(q, 0)) - off


def _uv_band(m, band, axis_y):
    V = np.array(m["verts"])
    u = (np.arctan2(V[:, 0], -V[:, 2]) / (2 * math.pi)) % 1.0
    v = np.clip((axis_y[0] - V[:, 1]) / (axis_y[0] - axis_y[1]), 0, 1)
    return dict(m, uvs=np.stack([0.02 + 0.96 * np.abs(2 * u - 1), band[0] + v * (band[1] - band[0])], 1).round(5).tolist())


def arm_mesh(s, sleeve=False):
    """도톰한 나뭇가지 팔. s: 바깥쪽 방향(-1 왼팔). 손 자리(0, -0.9)에서 가지 셋으로 갈라짐.
    sleeve: 소매를 입으면 어깨 쪽 가지를 소매 안에서 끝냄 (팔을 들 때 소매 위로 뚫고 나오지 않게)."""
    root = [(s * 0.10, 0.12, 0)] if sleeve else [(-s * 0.5, 0.5, 0), (-s * 0.22, 0.45, 0), (0.0, 0.28, 0)]   # 어깨 축에서 시작: 팔을 들어도 뿌리가 몸 밖으로 안 나옴
    pts = smooth([*root, (s * 0.17, -0.12, 0.0), (s * 0.19, -0.5, 0.0), (s * 0.10, -0.82, 0)], 40)
    n = len(pts)
    rad = [(0.155 - 0.03 * i / n + 0.014 * math.sin(i * (0.33 if sleeve else 0.55))) * (0.5 + 0.5 * float(ss(i / n, 0, 0.16)) if sleeve else 1.0) for i in range(n)]
    ms = [loft(pts, rad, 24)]
    for a, b, r in (((s * 0.26, -1.08, 0.06), (s * 0.33, -1.2, 0.08), 0.085), ((s * 0.09, -1.1, -0.27), (s * 0.09, -1.2, -0.35), 0.088), ((s * 0.09, -1.08, 0.24), (s * 0.09, -1.18, 0.31), 0.08)):
        ms.append(loft(smooth([(s * 0.06, -0.72, 0), (a[0] * 0.4, -0.88, a[2] * 0.4), a, b], 16), [r + 0.02 - 0.03 * i / 16 for i in range(len(smooth([(s * 0.06, -0.72, 0), (a[0] * 0.4, -0.88, a[2] * 0.4), a, b], 16)))], 18))
        ms.append(DR.ball(b, r - 0.012, 18, 12))
    m = DR.join(*ms)
    V = np.array(m["verts"])                                     # 길이를 따라 천천히 바뀌는 밤색 (줄무늬 없음)
    return dict(m, uvs=[[float(0.1 + 0.25 * (0.7 - y)), 0.94] for y in V[:, 1]])


def shoulder_twigs():
    """셔츠를 안 입은 모습의 어깨 가지: 몸속에서 어깨 축까지 이어진 고정 가지 (팔은 이 끝에서 돌아감)."""
    out = []
    for s in (-1, 1):
        pts = smooth([(s * 0.30, 0.02, 0), (s * 0.62, 0.30, 0), (s * 0.86, 0.46, 0), (s * 1.0, 0.5, 0)], 24)
        out.append(("Torso", DR.join(loft(pts, [0.135] * len(pts), 24), DR.ball((s * 1.0, 0.5, 0), 0.142, 24, 16)), "#74452a", None))
    return out


def leg_mesh(sx, melt=0.0):
    """짧고 둥근 눈 발. 위쪽은 몸 속에 묻힘 (걸어도 떨어지지 않게)."""
    nu, nv = 72, 64
    a = np.linspace(0, 2 * math.pi, nu, endpoint=False)[:, None]
    y = np.concatenate([[-1.0], -1 + 0.13 * (1 - np.cos(np.linspace(0, math.pi / 2, 12))), np.linspace(-0.85, 0.25, nv - 25), 0.25 + 0.3 * np.sin(np.linspace(0.1, math.pi / 2, 12))])
    r = np.concatenate([[0.0], 0.33 + 0.13 * np.sin(np.linspace(0, math.pi / 2, 12)), 0.46 - 0.07 * ss(np.linspace(-0.85, 0.25, nv - 25), -0.7, -0.1), 0.39 * np.cos(np.linspace(0.1, math.pi / 2, 12))])
    fwd = -0.12 * ss(-y, 0.3, 0.8)                               # 발끝이 앞으로 조금 나옴
    k = 1 + 0.18 * ss(-y, 0.45, 0.85) * np.maximum(np.cos(a), 0)
    P = np.stack(np.broadcast_arrays(np.sin(a) * r, y[None, :], -np.cos(a) * r * 1.1 * k + fwd), -1)
    return _uv_band(grid(P), V_LEG, (0.0, -1.0))


# ------------------------------------------------------------------ 소품: 코, 단추, 목도리
def _forward(m, x, y, z, up):
    """+y 로 세운 것을 앞(-z)으로 눕히고 끝을 up 도 들어 (x, y, z) 에 붙임."""
    return moved(m, [("x", -90 + up)], (x, y, z))


NOSE = (0.0, -0.105)


def carrot():
    prof = [(0.0, -0.12), (0.104, -0.12), (0.112, 0.0), (0.108, 0.08), (0.096, 0.16), (0.078, 0.24), (0.056, 0.31), (0.034, 0.35), (0.0, 0.362)]
    a = np.array(smooth([(r, y, 0) for r, y in prof], 48))[:, :2]
    return [("Head", _forward(lathe(np.maximum(a, [0, -9]), 48), NOSE[0], NOSE[1], head_z(*NOSE), 8), CARROT, None)]


def cone_nose():
    """와플콘 코: 뾰족한 끝을 얼굴에 꽂고, 바깥 끝에 분홍 아이스크림 한 덩이."""
    x, y0, k = NOSE[0], NOSE[1] + 0.045, 0.72                    # 입을 가리지 않게 당근보다 조금 위, 작고 짧게
    z = head_z(x, y0)
    small = lambda m: dict(m, verts=(np.array(m["verts"]) * k).round(4).tolist())
    cone = lathe([(0.0, -0.1), (0.05, -0.1), (0.066, 0.0), (0.122, 0.27), (0.126, 0.29), (0.11, 0.3), (0.0, 0.3)], 48)
    rim = lathe([(0.13 + 0.024 * math.cos(b), 0.285 + 0.034 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 48)
    a = np.linspace(0, 2 * math.pi, 48, endpoint=False)[:, None]
    t = np.linspace(0, math.pi, 28)
    r = 0.142 * (1 + 0.05 * np.sin(3 * a) * np.sin(t) ** 2)
    P = np.stack(np.broadcast_arrays(np.sin(a) * np.sin(t) * r, 0.38 + np.cos(t) * r * 0.95, -np.cos(a) * np.sin(t) * r), -1)
    return [("Head", _forward(small(m), x, y0, z, 12), c, None) for m, c in ((cone, WAFFLE), (rim, WAFFLE_D), (grid(P), PINK))]


def buttons(body, ys=(-0.32, -0.92)):
    out = []
    for y in ys:
        p, n = body.front(0.0, y, 0.0)
        tilt = math.degrees(math.asin(np.clip(n[1], -1, 1)))
        out.append(("Torso", moved(DR.ball((0, 0, 0), (0.135, 0.135, 0.085), 32, 18), [("x", tilt)], p), BUTTON, None))
    return out


def scarf(body, col, dark, small=1.0):
    """목 둘레를 감싼 도톰한 목도리 + 화면 왼쪽(+x)으로 늘어진 꼬리 (조개 자리를 가리지 않음)."""
    ring = DR.ring_tube(lambda a: np.array([0.66 * math.sin(a), 0.72 + 0.03 * math.sin(2 * a + 0.6), -0.64 * math.cos(a)]),
                        lambda a, b: (0.21 + 0.018 * math.sin(5 * a + 1.0), 0.19 + 0.014 * math.sin(4 * a)), 144, 28)
    x0 = 0.4

    def tail(y0, y1, off, w, th, dx=0.0):
        L = np.linspace(y0, y1, 34)
        B = np.linspace(0, 2 * math.pi, 28, endpoint=False)
        P = np.zeros((len(B), len(L), 3))
        for j, y in enumerate(L):
            t = (y0 - y) / (y0 - y1)
            e = min(1.0, math.sqrt(max(0.0, 1 - (max(0, abs(2 * t - 1) - 0.93) / 0.07) ** 2)))
            for i, b in enumerate(B):
                cx, cs = math.cos(b), math.sin(b)
                u, v = np.sign(cx) * abs(cx) ** 0.6 * w * (0.94 + 0.06 * e), np.sign(cs) * abs(cs) ** 0.8 * th * max(e, 0.02)
                p, n = body.front(x0 + dx + 0.06 * t + u, y, off)
                P[i, j] = p + n * v
        return grid(P)
    knot = DR.ball((0.4, 0.62, -0.78), (0.21, 0.2, 0.17), 36, 22)
    return [("Torso", ring, col, None), ("Torso", tail(0.55, -0.62, 0.12, 0.19, 0.06), col, None), ("Torso", tail(-0.36, -0.5, 0.125, 0.205, 0.095), dark, None), ("Torso", knot, col, None)]


# ------------------------------------------------------------------ 휴가 차림
FLOWERS = [(1.02, -0.22, 0.34), (-1.28, -0.62, 0.34), (2.25, -0.55, 0.36), (-2.35, -0.15, 0.34), (3.3, -0.78, 0.3)]   # 방위, 높이, 크기 (앞에 둘, 옆·뒤에 셋)
TOP = 0.47                                                       # 셔츠 목선 높이
OPEN = 0.82                                                      # 앞이 열린 반쪽 각 (조개 자리가 보임)


def shirt_texture(path, body, hem):
    w, h = 1536, 512
    az = (np.arange(w) + 0.5) / w * 2 * math.pi
    y = TOP + (hem - TOP) * (np.arange(h) + 0.5) / h
    P = body.at_y(az[None, :], y[:, None], 0.1)[0]
    c = np.zeros((h, w, 3), np.float32) + hexc(SHIRT)
    for a, yy, r in FLOWERS:
        q, n = body.at_y(a, yy, 0.1)
        e1 = np.cross([0, 1, 0], n)
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(n, e1)
        d = P - q
        u, v = d @ e1, d @ e2
        rr, an = np.hypot(u, v), np.arctan2(v, u) + a
        near = ((d @ n) > -0.5)
        pet = r * (0.62 + 0.38 * np.abs(np.cos(2.5 * an)) ** 0.7)
        m = (ss(pet - rr, 0, 0.012) * near)[..., None]
        c = c * (1 - m) + hexc("#FFFFFF") * m
        g = (ss(r * 0.24 - rr, 0, 0.012) * near)[..., None]
        c = c * (1 - g) + hexc("#F7C94B") * g
    Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(path)


def shirt(body, hem=-1.12, off=0.085, loose=0.0):
    """앞이 열린 반팔 셔츠: 몸을 따라 감싼 도톰한 천 한 장 + 팔을 따라 움직이는 둥근 소매 + 깃."""
    na, ny, th = 150, 44, 0.055
    A = np.linspace(OPEN, 2 * math.pi - OPEN, na)
    Y = np.linspace(TOP, hem, ny)
    aa, yy = np.meshgrid(A, Y, indexing="ij")
    drop = ss(TOP - yy, 0.2, 1.7)
    o = off + loose * drop + 0.014 * drop * np.sin(6 * aa)
    O, _ = body.at_y(aa, yy, o + th / 2)
    I, _ = body.at_y(aa, yy, o - th / 2)
    # 단면을 닫힌 고리로: 바깥 면 -> 끝 -> 안쪽 면 -> 끝 (끝은 둥글게)
    M = (O + I) / 2
    loops = []
    for j in range(ny):
        e0, e1 = M[0, j] - (M[1, j] - M[0, j]) / np.linalg.norm(M[1, j] - M[0, j]) * th * 0.5, M[-1, j] + (M[-1, j] - M[-2, j]) / np.linalg.norm(M[-1, j] - M[-2, j]) * th * 0.5
        loops.append(np.concatenate([O[:, j], [e1], I[::-1, j], [e0]]))
    L = np.array(loops)                                          # [ny, 고리, 3]
    mid = lambda k, dy: (np.concatenate([M[:, k], [L[k][na]], M[::-1, k], [L[k][-1]]]) + np.array([0, dy, 0]))[None]
    L = np.concatenate([mid(0, 0.022), L, mid(-1, -0.022)])
    P = np.transpose(L, (1, 0, 2))
    ua = np.concatenate([A, [A[-1]], A[::-1], [A[0]]]) / (2 * math.pi)
    va = np.concatenate([[0], np.linspace(0, 1, ny), [1]])
    uv = np.stack(np.broadcast_arrays(ua[:, None], va[None, :]), -1)
    m = grid(P, uv=uv)
    U = np.array(m["uvs"])
    U[len(ua) * (ny + 2):, 0] -= 1.0                             # 이음매 줄은 같은 자리
    m = dict(m, uvs=U.round(5).tolist())
    # 천 끝단의 법선을 매끈하게 두되, 넓은 면은 몸을 따라가도록 그대로 둠
    out = [("Torso", m, "#FFFFFF", "shirt.png")]
    for arm, s in (("Left Arm", -1), ("Right Arm", 1)):
        path = smooth([(-s * 0.85, 0.40, 0), (-s * 0.45, 0.44, 0), (0.0, 0.29, 0), (s * 0.14, 0.0, 0.0), (s * 0.16, -0.14, 0.0)], 30)
        n = len(path)
        r = [0.13 + 0.12 * float(ss(i / n, 0, 0.25)) + 0.06 * float(ss(i / n, 0.1, 0.75)) for i in range(n)]
        sl = loft(path, r, 40)
        c, d = path[-1], (path[-1] - path[-2]) / np.linalg.norm(path[-1] - path[-2])     # 도톰한 소매 끝단
        V = np.array(sl["verts"])                                # 소매 끝은 납작하게 (공처럼 튀어나오지 않게)
        g = (V - c) @ d
        far = (g > 0) & (np.linalg.norm(V - c, axis=1) < 0.4)
        V[far] -= np.outer(g[far] * 0.9, d)
        out.append((arm, DR._finish(V, sl["faces"]), SHIRT, None))
        e1 = np.cross(d, [0, 0, 1.0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(d, e1)
        out.append((arm, GP.tube([tuple(c + (e1 * math.cos(b) + e2 * math.sin(b)) * 0.295) for b in np.linspace(0, 2 * math.pi, 48, endpoint=False)], 0.06, True, 16), "#EAF6FD", None))
    coll = lambda a0, a1: loft([tuple(body.at_y(a, TOP - 0.02 - 0.2 * math.exp(-((a - OPEN) / 0.3) ** 2) - 0.2 * math.exp(-((2 * math.pi - OPEN - a) / 0.3) ** 2), 0.125)[0]) for a in np.linspace(a0, a1, 90)],
                               [0.03 + 0.075 * min(1, math.sin(math.pi * (i + 0.5) / 90) * 6) for i in range(90)], 20)
    out.append(("Torso", coll(OPEN - 0.02, 2 * math.pi - OPEN + 0.02), "#EAF6FD", None))
    return out


HAT_TILT, HAT_AT = 14, (0.0, 0.50, 0.09)


def straw_hat():
    """밀짚모자: 둥근 몸통 + 살짝 물결치는 넓은 챙 + 청록 띠. 뒤로 젖혀 눈썹 위로."""
    th = 0.038
    up = [(0.0, 0.62), (0.3, 0.605), (0.52, 0.55), (0.71, 0.42), (0.81, 0.24), (0.87, 0.06), (0.94, 0.0), (1.08, -0.02), (1.24, 0.0), (1.33, 0.025)]
    s = np.array(smooth([(a, b, 0) for a, b in up], 72))[:, :2]
    d = np.gradient(s, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1, keepdims=True)
    o, i = s + n * th, s - n * th
    o[0, 0] = i[0, 0] = 0
    end = [(s[-1] + d[-1] / np.linalg.norm(d[-1]) * th * math.cos(b) + n[-1] * th * math.sin(b)) for b in (1.0, 0.5, 0, -0.5, -1.0)]
    prof = np.concatenate([o, end, i[::-1]])

    def wave(P):
        r = np.hypot(P[..., 0], P[..., 2])
        a = np.arctan2(P[..., 0], -P[..., 2])
        P[..., 1] += ss(r, 0.95, 1.35) * (0.045 * np.cos(3 * a + 0.5) + 0.03 * np.cos(2 * a))
        return P
    hat = lathe(prof, 144, wave)
    V, W = np.array(hat["verts"]), None
    q = np.hypot(V[:, 0], V[:, 2]) - 0.8 * V[:, 1]
    hat["uvs"] = np.stack([np.full(len(q), 0.5), np.clip((q + 0.55) / 2.1, 0.01, 0.99)], 1).round(5).tolist()
    band = lathe([(0.935 - 0.33 * (0.125 + 0.095 * math.sin(b)) + 0.036 * math.cos(b), 0.125 + 0.095 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 20, endpoint=False)], 120)
    put = lambda m: moved(m, [("x", HAT_TILT)], HAT_AT)
    return [("Head", put(hat), "#FFFFFF", "straw.png"), ("Head", put(band), BAND, None)]


def straw_texture(path):
    """굵은 둥근 결 (한 줄 폭 0.13 이상, 가는 격자 없음)."""
    v = np.linspace(0, 1, 512)
    k = (0.5 + 0.5 * np.cos(2 * math.pi * v * 8))[:, None, None] * 0.55
    im = hexc(STRAW) * (1 - k) + hexc(STRAW_D) * k
    Image.fromarray(np.broadcast_to(im, (512, 16, 3)).astype(np.uint8)).save(path)


def _lens(cx, w, h, z0, z1, n=48, p=2.8):
    b = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x, y = np.sign(np.cos(b)) * np.abs(np.cos(b)) ** (2 / p) * w, np.sign(np.sin(b)) * np.abs(np.sin(b)) ** (2 / p) * h
    return np.stack([cx + x, y, 0 * x], 1)


def sunglasses(w=0.235, h=0.185, gap=0.275, bow=0.13, temple=0.75, spread=0.13):
    """빨간 선글라스 (앞 -z, 가운데가 원점). 도톰한 둥근 네모 테 + 짙은 알. bow: 옆이 뒤로 휜 정도."""
    bend = lambda P: P + np.stack([0 * P[..., 0], 0 * P[..., 0], bow * (P[..., 0] / (gap + w)) ** 2], -1)
    fr, le = [], []
    for s in (-1, 1):
        E = _lens(s * gap, w, h, 0, 0)
        fr.append(GP.tube([tuple(p) for p in bend(E)], 0.045, True, 16))
        c = np.array([s * gap, 0, 0])
        rings = [bend(c + (E - c) * k + np.array([0, 0, z])) for k, z in ((0.0, -0.012), (0.5, -0.012), (0.95, -0.004), (0.95, 0.03), (0.0, 0.03))]
        le.append(grid(np.transpose(np.array(rings), (1, 0, 2))))
        x = s * (gap + w)
        fr.append(loft(smooth([(x * 0.99, 0.05, bow), (x + s * spread * 0.55, 0.055, bow + 0.1), (x + s * spread, 0.05, bow + 0.3), (x + s * spread, 0.0, bow + temple)], 24), [0.042] * len(smooth([(x * 0.99, 0.05, bow), (x + s * spread * 0.55, 0.055, bow + 0.1), (x + s * spread, 0.05, bow + 0.3), (x + s * spread, 0.0, bow + temple)], 24)), 16))
    fr.append(loft(smooth([(-0.07, 0.05, 0.0), (0, 0.075, -0.02), (0.07, 0.05, 0.0)], 12), [0.04] * len(smooth([(-0.07, 0.05, 0.0), (0, 0.075, -0.02), (0.07, 0.05, 0.0)], 12)), 16))
    return DR.join(*fr), DR.join(*le)


def glasses_on(place):
    if place == "eyes":
        g, t = sunglasses(0.235, 0.185, 0.335, 0.24, 0.42, 0.03), [((), (0.0, 0.135, head_z(0.0, 0.135, 0.1)))]
    elif place == "brim":                                        # 챙 위, 모자 몸통 앞에 기대어 올려 둠
        g, t = sunglasses(0.24, 0.185, 0.28, 0.2, 0.3, 0.04), [([("x", 18)], (0.0, 0.265, -1.05)), ([("x", HAT_TILT)], HAT_AT)]
    else:                                                        # 머리 위 (겨울)
        g, t = sunglasses(0.24, 0.185, 0.28, 0.2, 0.42, 0.03), [((), (0.0, 0.0, -1.04)), ([("x", 47)], (0, 0, 0))]
    out = []
    for m, c in zip(g, (RED, LENS)):
        for turns, at in t:
            m = moved(m, turns, at)
        out.append(("Head", m, c, None))
    return out


# ------------------------------------------------------------------ 인물 정의
def cast():
    big = lambda: Body()
    small = lambda dent=False: Body(r=(1.12, 1.52, 1.02), melt=1.0, dent=dent, seed=1.9)
    vac = lambda b, loose=0.0: shirt(b, loose=loose)
    return {
        "sv_mung": lambda: dict(h=0.92, body=big(), acc=lambda b: carrot() + buttons(b) + shoulder_twigs() + scarf(b, BRICK, BRICK_D)),
        "sv_mung_vac": lambda: dict(h=0.92, body=big(), acc=lambda b: carrot() + buttons(b) + vac(b) + straw_hat() + glasses_on("brim")),
        "sv_mung_bare": lambda: dict(h=0.92, body=big(), acc=lambda b: buttons(b) + vac(b) + straw_hat() + glasses_on("brim")),      # 코를 토끼가 먹음
        "sv_mung_cone": lambda: dict(h=0.92, body=big(), acc=lambda b: cone_nose() + buttons(b) + vac(b) + straw_hat() + glasses_on("brim")),
        "sv_mung_small": lambda: dict(h=0.51, body=small(), melt=1.0, acc=lambda b: cone_nose() + buttons(b) + vac(b, 0.1) + straw_hat() + glasses_on("brim")),
        "sv_mung_sea": lambda: dict(h=0.432, body=small(True), melt=1.0, shell="dent", acc=lambda b: cone_nose() + buttons(b) + vac(b, 0.1)),
        "sv_mung_new": lambda: dict(h=0.92, body=big(), acc=lambda b: carrot() + buttons(b) + shoulder_twigs() + scarf(b, YELLOW, YELLOW_D) + glasses_on("head")),
        "sv_mung_cool": lambda: dict(h=0.92, body=big(), cut=-0.085, acc=lambda b: carrot() + buttons(b) + vac(b) + straw_hat() + glasses_on("eyes")),
    }


SV_MUNG = cast()
PIVOT = {"Torso": ((0, 0, 0), (0, 0, 0)), "Head": ((0, 1.5, 0), (0, 1, 0)), "Left Arm": ((-1.5, 0, 0), (-1, 0.5, 0)), "Right Arm": ((1.5, 0, 0), (1, 0.5, 0)),
         "Left Leg": ((-0.5, -2, 0), (-0.5, -1, 0)), "Right Leg": ((0.5, -2, 0), (0.5, -1, 0))}


def build(eng, name):
    s = SV_MUNG[name]()
    b = s["body"]
    out = os.path.join(eng, "assets", "avatars_classic", name)
    os.makedirs(out, exist_ok=True)
    acc = []
    for i, (part, m, col, tex) in enumerate(s["acc"](b)):
        acc.append(dict(id="%s_m%d" % (name, i), name="Gear%d" % i, part=part, texture=tex, tint=[float(v) for v in hexc(col) / 255.0], **m))
    sl = any(a["texture"] == "shirt.png" for a in acc)
    mesh = {"Torso": b.mesh(), "Head": head_mesh(s.get("cut")), "Left Arm": arm_mesh(-1, sl), "Right Arm": arm_mesh(1, sl), "Left Leg": leg_mesh(-1), "Right Leg": leg_mesh(1)}
    parts = {}
    for p, (c, pv) in PIVOT.items():
        parts[p] = dict(center=list(c), pivot=list(pv), parent=None if p == "Torso" else "Torso", texture="face.png" if p == "Head" else "body.png", **mesh[p])
    parts["Head"]["color"] = [float(v) for v in hexc(SNOW) / 255.0]
    used = {a["texture"] for a in acc}
    body_texture(os.path.join(out, "body.png"), b, s.get("shell", "glow"))
    if "shirt.png" in used:
        shirt_texture(os.path.join(out, "shirt.png"), b, -1.12)
    if "straw.png" in used:
        straw_texture(os.path.join(out, "straw.png"))
    shutil.copyfile(os.path.join(eng, "assets", "generated", "faces", "sv_mung_smile.png"), os.path.join(out, "face.png"))
    json.dump(dict(name=name, rig="R6", height=s["h"], parts=parts, accessories=acc), open(os.path.join(out, "avatar.json"), "w"))
    print("built", name, "acc", len(acc), flush=True)


def arm_check(name, angles=range(-60, 171, 5)):
    """팔을 뒤로 60도 ~ 앞·위로 170도 흔들 때, 어깨 아래 나뭇가지가 몸이나 셔츠 속으로 들어간 가장 큰 깊이."""
    s = SV_MUNG[name]()
    b, worst = s["body"], (0.0, None)
    shirted = any(t == "shirt.png" for _p, _m, _c, t in s["acc"](b))
    for part, sg in (("Left Arm", -1), ("Right Arm", 1)):
        V = np.array(arm_mesh(sg, shirted)["verts"])
        V = V[V[:, 1] < -0.1] + np.array([sg * 0.5, -0.5, 0.0])                 # 어깨 관절에서 본 자리
        for a in angles:
            P = rot(V, "x", a) + np.array([sg * 1.0, 0.5, 0.0])
            u = np.clip(np.abs((P[:, 1] - b.cy) / b.r[1]), 0, 1)
            w = (1 - u ** b.e) ** (1 / b.e)
            r = np.hypot(P[:, 0], P[:, 2])
            az = np.arctan2(P[:, 0], -P[:, 2])
            lim = w * np.hypot(np.sin(az) * b.r[0], np.cos(az) * b.r[2])
            lim = lim + (0.12 if shirted else 0.0) * ((P[:, 1] < TOP) & (P[:, 1] > -1.12) & (np.abs(az) > OPEN))
            d = np.where(u < 1, lim - r, -1.0).max()
            if d > worst[0]:
                worst = (float(d), (part, a))
    return worst


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        res = {n: arm_check(n) for n in sys.argv[2:] or list(SV_MUNG)}
        for n, (d, at) in res.items():
            print(n, "ok" if d < 0.02 else "arm digs %.3f at %s" % (d, at))
        sys.exit(1 if any(d >= 0.02 for d, _ in res.values()) else 0)
    for n in sys.argv[2:] or list(SV_MUNG):
        build(sys.argv[1], n)
