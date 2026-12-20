# -*- coding: utf-8 -*-
"""헤어스타일 추가 시안 50종 (코르소: 장발·단발·여성·머리에 딱 붙는 머리·짧은머리·염색 다양하게).

ng_hair / wz_hair 의 가닥 시뮬레이션 위에 새 스타일을 얹음. 전부 코드로 직접 만든 메시라 상업용 OK.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 눈썹 높이 ~0.3.

hair(style, seed) -> {"main": mesh, "accent": mesh?}   (accent: 브릿지·하이라이트·반반·안쪽 염색 같은 두 번째 색)
STYLES[style] = (번호, 한글 이름, 분류, 색 정보)  색 정보: ("solid", 색) | ("two", 색, 포인트색) | ("ombre", 뿌리, 끝)
"""
import math

import numpy as np

import ng_hair as N
from ng_hair import Hair, on_surface, simulate, _outward, grad, sdf_head

OFF = 0.045


class GHair(Hair):
    """가닥을 색 그룹(main / accent)으로 나눠 기록."""

    def __init__(self, seed=1):
        super().__init__(seed)
        self.grp = "main"
        self.fgrp = []

    def add(self, center, width, thick, normal_fn, taper=0.35):
        n0 = len(self.F)
        super().add([np.array(c, float) for c in center], width, thick, normal_fn, taper)
        self.fgrp += [self.grp] * (len(self.F) - n0)

    def cap(self, *a, **k):
        n0 = len(self.F)
        super().cap(*a, **k)
        self.fgrp += ["main"] * (len(self.F) - n0)

    def add_grid(self, P, normal_fn=None, u0=0.0, u1=1.0):
        """P[i][j]: i 가로(가닥 방향에 수직), j 세로(뿌리 -> 끝). 매끈한 머리 판 (가닥 틈 없음)."""
        P = np.array(P, float)
        ni, nj = P.shape[0], P.shape[1]
        base = len(self.V)
        for i in range(ni):
            for j in range(nj):
                a = P[min(ni - 1, i + 1), j] - P[max(0, i - 1), j]
                b = P[i, min(nj - 1, j + 1)] - P[i, max(0, j - 1)]
                n = np.cross(b, a)
                n /= max(1e-9, np.linalg.norm(n))
                ref = normal_fn(P[i, j]) if normal_fn else _outward(P[i, j])
                if np.dot(n, ref) < 0:
                    n = -n
                self.V.append([float(x) for x in P[i, j]])
                self.N.append([float(x) for x in n])
                self.U.append([u0 + (u1 - u0) * i / (ni - 1), j / (nj - 1)])
        n0 = len(self.F)
        for i in range(ni - 1):
            for j in range(nj - 1):
                a, b = base + i * nj + j, base + (i + 1) * nj + j
                c, d = base + (i + 1) * nj + j + 1, base + i * nj + j + 1
                pa, pb, pc = (np.array(self.V[q]) for q in (a, b, c))
                if np.dot(np.cross(pb - pa, pc - pa), self.N[a]) < 0:     # 면 방향 = 바깥 법선 (뒷면 그늘 X)
                    self.F += [[a, c, b], [a, d, c]]
                else:
                    self.F += [[a, b, c], [a, c, d]]
        self.fgrp += [self.grp] * (len(self.F) - n0)

    def meshes(self):
        out = {}
        for g in ("main", "accent"):
            F = [f for f, q in zip(self.F, self.fgrp) if q == g]
            if not F:
                continue
            used = sorted({i for f in F for i in f})
            rm = {o: k for k, o in enumerate(used)}
            out[g] = dict(verts=[[round(self.V[i][j], 4) for j in range(3)] for i in used],
                          normals=[self.N[i] for i in used],
                          uvs=[[round(self.U[i][0], 4), round(self.U[i][1], 4)] for i in used],
                          faces=[[rm[a], rm[b], rm[c]] for a, b, c in F])
        return out


# ------------------------------------------------------------------ 몸통 충돌 (머리 좌표: 몸통 x±1, y -0.5..-2.5, z±0.5)
T_C, T_H, T_R = np.array([0.0, -1.5, 0.0]), np.array([1.0, 1.0, 0.5]), 0.06


def sdf_torso(p):
    q = np.abs(np.array(p) - T_C) - (T_H - T_R)
    return float(np.linalg.norm(np.maximum(q, 0.0)) + min(q.max(), 0.0) - T_R)


def grad_t(p, e=1e-3):
    g = np.array([sdf_torso(p + np.array(d)) - sdf_torso(p - np.array(d)) for d in ((e, 0, 0), (0, e, 0), (0, 0, e))])
    n = np.linalg.norm(g)
    return g / n if n > 1e-9 else np.array([0, 0, 1.0])


def push_body(p, off=OFF, offt=0.07, drape=1):
    """머리 면 + 몸통 면 밖으로. 어깨 아래에서는 drape 쪽(+1 등 / -1 가슴) 면에 붙임, 팔 자리(|x|>0.92)로 나가지 않게."""
    p = np.array(p, float)
    s = sdf_head(p)
    if s < off:
        p = p + grad(p) * (off - s)
    if p[1] < -0.45:
        p[0] = max(-0.92, min(0.92, p[0]))
    if p[1] < -0.2 and abs(p[0]) < 1.0:                     # 앞뒤로 멀리 뜨지 않게 (몸 면 가까이)
        if drape < 0:
            p[2] = max(p[2], -(0.5 + offt + (0.1 if p[1] < -0.5 else 0.25)))
        else:
            p[2] = min(p[2], 0.5 + offt + 0.32)
    st = sdf_torso(p)
    if st < offt:
        if p[1] < -0.62 and abs(p[0]) < 1.0:
            p[2] = drape * max(abs(p[2]) if p[2] * drape > 0 else 0.0, 0.5 + offt)
        else:
            p = p + grad_t(p) * (offt - st)
    return p


def sim2(root, v0, length, off, steps=48, gravity=2.6, drag=0.8, stiff=0.0, drape=1, offt=None, tie=None, funnel=False,
         funnel_y=0.15):
    """ng_hair.simulate + 몸통 충돌: 어깨 위에 떨어진 가닥은 drape 쪽(등/가슴)으로 미끄러져 내려가 몸 면을 따라 늘어짐."""
    offt = 0.07 + (off - OFF) if offt is None else offt
    p = np.array(root, float)
    pts = [p.copy()]
    v = np.array(v0, float)
    v /= np.linalg.norm(v)
    ds = length / steps
    for i in range(steps):
        g = np.array([0.0, -gravity, 0.0])
        if tie is not None:
            to = np.array(tie) - p
            dist = np.linalg.norm(to)
            if dist > 0.03:
                g = g * 0.2 + to / dist * 3.0
        if p[1] < -0.3 and abs(p[0]) < 1.05 and abs(p[2]) < 0.5 + offt + 0.05:
            g = g + np.array([0, 0, drape * 3.5])             # 어깨 위: 등/가슴 쪽으로 흘러내림
        elif p[1] < -0.36:
            g = g + np.array([0, -12.0, 0])                   # 어깨를 넘어가면 바로 아래로 늘어짐 (옆으로 뻗지 않게)
        v = v * drag + g * ds * (1 - stiff)
        v /= max(1e-6, np.linalg.norm(v))
        p = p + v * ds
        s = sdf_head(p)
        if s < off:
            n = grad(p)
            p = p + n * (off - s)
            vn = np.dot(v, n)
            if vn < 0:
                v = v - n * vn
        q = push_body(p, off, offt, drape)
        if np.linalg.norm(q - p) > 1e-9:
            dn = q - p
            dn /= np.linalg.norm(dn)
            vn = np.dot(v, dn)
            if vn < 0:
                v = v - dn * vn
            p = q
        if funnel and abs(p[0]) < 1.0 and p[1] < funnel_y:      # 어깨에 닿기 전에 미리 등(가슴) 쪽으로 비켜 감 (어깨 위 선반 모양 X)
            zt = drape * (0.5 + offt + 0.01)
            t = min(1.0, (funnel_y - p[1]) / 0.6)
            if drape * p[2] < drape * zt:
                p[2] += (zt - p[2]) * 0.3 * t * t
                p = push_body(p, off, offt, drape)
        pts.append(p.copy())
    return pts


# ------------------------------------------------------------------ 도움 함수
def _basis(nrm):
    n = np.array(nrm, float)
    n /= np.linalg.norm(n)
    a = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(a, n)
    u /= np.linalg.norm(u)
    return u, np.cross(n, u), n


def _push(p, off):
    s = sdf_head(p)
    if s < off:
        p = p + grad(p) * (off - s)
    return p


def _clamp_neck(pts, lim0=0.74):
    for p in pts:
        if p[1] < -0.5:
            h = math.hypot(p[0], p[2])
            lim = lim0 + 0.04 * min(1.0, (-0.5 - p[1]) / 1.2)
            if h > lim:
                p[0] *= lim / h
                p[2] *= lim / h
    return pts


def _ends_in(pts, amt, frac=0.3):
    """끝을 안으로 말기 (C컬): 마지막 frac 구간을 머리 축 쪽으로 + 살짝 위로."""
    n = len(pts)
    for i in range(int(n * (1 - frac)), n):
        s = (i - n * (1 - frac)) / (n * frac)
        p = pts[i]
        h = np.array([p[0], 0, p[2]])
        hn = np.linalg.norm(h)
        if hn > 1e-6:
            p -= h / hn * amt * s * s
        p[1] += amt * 0.6 * s * s
    return pts


def _ends_out(pts, amt, frac=0.3):
    n = len(pts)
    for i in range(int(n * (1 - frac)), n):
        s = (i - n * (1 - frac)) / (n * frac)
        p = pts[i]
        h = np.array([p[0], 0, p[2]])
        hn = np.linalg.norm(h)
        if hn > 1e-6:
            p += h / hn * amt * s * s
        p[1] += amt * 0.5 * s * s
    return pts


def _wave(pts, amp, freq=13, ph=0.0, curl=0.0):
    n = len(pts)
    for i, p in enumerate(pts):
        s = i / n
        if amp:
            a = amp * min(1.0, s * 2.2)
            p += np.array([math.sin(s * freq + ph) * a, 0, math.cos(s * freq + ph) * a * 0.6])
        if curl:
            a = curl * min(1.0, s * 3)
            p += np.array([math.sin(s * 40 + ph) * a, math.cos(s * 40 + ph) * a * 0.4, math.cos(s * 40 + ph) * a])
    return pts


def _flow(H, rng, n, L, part_x=0.04, offs=(0.0, 0.025), wave=0.0, freq=13, curl=0.0, gravity=2.6, skip_front=False,
          width=(0.12, 0.17), thick=0.055, tuck=0, ends_in=0.0, ends_out=0.0, accent=None, steps=48, taper=0.6,
          neck=True, front_cut=None, front_drape=False, face_clear=None, front_dir=None, vol=0.0):
    """가르마에서 흘러내리는 가닥 (wz_hair._loose 일반화).
    L: 수 또는 함수 L(root) / offs: 머리 면에서 띄우는 범위 (작을수록 딱 붙음) / tuck: +1 이면 오른쪽(+x) 귀 뒤로 넘김,
    2 면 양쪽 / accent: 함수 accent(k, root) -> True 면 포인트 색 / front_cut: 얼굴 앞 가닥을 이 높이에서 자름."""
    for k in range(n):
        side = 1 if k % 2 else -1
        az = math.radians(rng.uniform(4, 178)) * side
        if skip_front and -math.cos(az) < -0.55:
            continue
        d = np.array([math.sin(az) * 0.32 + part_x, 0.95, -math.cos(az) * 0.32])
        root = on_surface(d, OFF)
        fl = np.array([math.sin(az) * 0.6, -0.7, -math.cos(az) * 0.6])
        front = -math.cos(az) < -0.2
        if front:
            fl = np.array([math.copysign(0.5, math.sin(az) or 1), -0.8, 0.35])
        if front_dir is not None and front:
            fl = np.array([math.copysign(front_dir[0], root[0] - part_x or 1), front_dir[1], front_dir[2]])
        if tuck and front and (tuck == 2 or math.copysign(1, root[0]) == tuck):
            fl = np.array([math.copysign(0.45, root[0] or 1), -0.35, 0.85])
        Ls = L(root) if callable(L) else L
        off = OFF + rng.uniform(*offs)
        dr = -1 if (front_drape and Ls > 1.35 and root[2] < 0.15 and abs(root[0] - part_x) > 0.05) else 1
        pts = sim2(root, fl, Ls * rng.uniform(0.9, 1.06), off, steps=steps, gravity=gravity, drag=0.8, drape=dr,
                   funnel=Ls > 1.35)
        if face_clear is not None:                              # 얼굴(이마·눈) 앞으로 내려오는 가닥은 거기서 끝냄
            for i, p in enumerate(pts):
                if p[2] < -0.3 and abs(p[0]) < 0.44 and p[1] < face_clear:
                    pts = pts[:i]
                    break
        if front_cut is not None and front:
            c = front_cut + rng.uniform(-0.015, 0.015)
            pts = [p for p in pts if p[1] > c or -p[2] < 0.35 or abs(p[0]) > 0.5] or pts[:2]
        if vol:                                                  # 볼륨: 정수리는 붙이고 귀 높이부터 바깥으로 부풀림
            lay = rng.uniform(0.55, 1.0)
            for p in pts:
                f = min(1.0, max(0.0, (0.55 - p[1]) / 0.6))
                if p[1] < -0.5:
                    f *= max(0.35, 1.0 - (-0.5 - p[1]) * 0.6)
                h = np.array([p[0], 0.0, p[2]])
                hn = np.linalg.norm(h)
                if hn > 1e-6:
                    d = h / hn
                    if dr < 0 and p[1] < -0.2:
                        d = np.array([math.copysign(1.0, p[0]), 0, 0])
                    p += d * vol * f * lay
        _wave(pts, wave, freq, rng.uniform(0, 6.28), curl)
        if ends_in:
            _ends_in(pts, ends_in)
        if ends_out:
            _ends_out(pts, ends_out)
        pts = [push_body(p, off, 0.07 + off - OFF, dr) for p in pts]
        if len(pts) < 3:
            continue
        H.grp = "accent" if accent and accent(k, root) else "main"
        H.add(pts, rng.uniform(*width), thick, _outward, taper=taper)
    H.grp = "main"


def _bangs(H, rng, n=16, cut=0.3, width=0.13, side=0.0, wisp=0.0, length=0.62, span=0.7, accent=None, curtain=0.0,
           off=0.012, soft=True):
    """앞머리. soft: 가운데 짧고 옆으로 갈수록 길게 둥글린 선 + 끝이 가늘고 길이가 들쭉날쭉 (일자 컷 X). curtain>0 이면 가운데 가르마에서 양옆으로 갈라져 광대 쪽으로 흐르는 커튼 앞머리."""
    for k in range(n):
        u = (k + 0.5) / n - 0.5
        root = on_surface(np.array([u * span, 1.0, -0.42]), OFF)
        if curtain:
            sx = 1.0 if u >= 0 else -1.0
            fl = np.array([sx * (0.55 + abs(u)), -0.6, -0.7])
            pts = simulate(root, fl, length * rng.uniform(0.95, 1.08), OFF + off, steps=28, gravity=3.0, drag=0.75)
            pts = [p for p in pts if p[1] > curtain or abs(p[0]) > 0.4] or pts[:2]
        else:
            fl = np.array([u * 0.35 + side * 0.5 + (rng.uniform(-0.12, 0.12) if soft else 0.0), -0.25, -1.0])
            pts = simulate(root, fl, length * rng.uniform(0.92, 1.06) * (1.15 if soft else 1.0), OFF + off, steps=26,
                           gravity=3.2, drag=0.7)
            c = cut + rng.uniform(-0.015, 0.015) + wisp * math.sin(k * 2.1) * 0.04 - side * u * 0.12
            if soft:
                c = cut + 0.035 - 0.1 * (2 * abs(u)) ** 2 + rng.uniform(-0.035, 0.035)
            pts = [p for p in pts if p[1] > c or -p[2] < 0.4] or pts[:2]
        if len(pts) >= 3:
            H.grp = "accent" if accent and accent(k, u) else "main"
            H.add(pts, width * (rng.uniform(0.75, 1.25) if soft else rng.uniform(0.85, 1.1)), 0.055, _outward,
                  taper=0.95 if soft else 0.8)
    H.grp = "main"


def _short(H, rng, n, L, whorl=(0.05, 0.62, 0.3), up=0.0, gravity=3.2, side_part=None, back_comb=False, curl=0.0,
           front_len=None, spike=0.0, offs=(0.0, 0.025), width=(0.13, 0.2), front_up=0.0, front_side=0.0,
           fringe_cut=0.3, mask=None, accent=None, thick=0.06, front_curl=0.0):
    """짧은 머리 (wz_hair._short 확장). mask(root) 가 False 면 그 자리는 건너뜀. front_up: 앞머리를 위로 세워 넘김."""
    wh = on_surface(np.array(whorl), OFF)
    for k in range(n):
        az = 2 * math.pi * k / n + rng.uniform(-0.06, 0.06)
        ring = rng.choice((0.22, 0.38, 0.55))
        d = np.array([math.sin(az) * ring, 1.0, -math.cos(az) * ring + 0.18])
        root = on_surface(d, OFF)
        if mask and not mask(root):
            continue
        fl = root - wh
        fl[1] = -0.2 + up
        if side_part is not None:
            fl[0] = (1.0 if root[0] > side_part else -1.0) * (0.6 + abs(fl[0]))
            if root[2] < -0.1:
                fl[2] = -0.4
        if back_comb:
            fl = np.array([root[0] * 0.4, -0.05 + up * 0.5, 1.0])
        Ls = L * rng.uniform(0.85, 1.08) * (1.15 if root[2] > 0 else 1.0)
        front = -root[2] > 0.2
        if front and front_up and not back_comb:
            fl = np.array([front_side + root[0] * 0.3, front_up, 0.5])
        elif front and front_len is not None and not back_comb:
            Ls = front_len
            fl = np.array([fl[0] * 0.4 + front_side + (0.6 if side_part is not None and root[0] > side_part else
                                                      (-0.6 if side_part is not None else 0.0)), -0.2, -1.0])
        st = 0.55 if spike else 0.0
        pts = simulate(root, fl, Ls, OFF + rng.uniform(*offs), steps=26, gravity=gravity * (1 - st), drag=0.7, stiff=st)
        if front and front_len is not None and not back_comb and not front_up:
            cut = fringe_cut + rng.uniform(-0.015, 0.015)
            pts = [p for p in pts if p[1] > cut or -p[2] < 0.4] or pts[:2]
            if front_curl:
                _ends_in(pts, front_curl, 0.45)
        if curl:
            ph = rng.uniform(0, 6.28)
            for i, p in enumerate(pts):
                s = i / len(pts)
                p += np.array([math.sin(s * 30 + ph), 0.3 * math.cos(s * 30 + ph), math.cos(s * 30 + ph)]) * curl * min(1, s * 4)
        if len(pts) >= 3:
            H.grp = "accent" if accent and accent(k, root) else "main"
            if spike or curl:
                H.add(pts, rng.uniform(*width) * (0.8 if spike else 1.0), thick, _outward, taper=0.9 if spike else 0.65)
            else:
                _blade(H, pts, rng.uniform(*width) * 2.0, ridge=0.03, curve=0.45)
    H.grp = "main"


def _gathered(H, rng, n, tie, offs=(0.0, 0.02), accent=None, width=(0.14, 0.2), thick=0.06, ring=0.55, y=0.85):
    ties = tie if isinstance(tie, list) else [tie]
    for k in range(n):
        az = 2 * math.pi * k / n + rng.uniform(-0.05, 0.05)
        d = np.array([math.sin(az) * ring, y, -math.cos(az) * ring])
        root = on_surface(d, OFF)
        tt = min(ties, key=lambda q: np.linalg.norm(np.array(q) - root)) if len(ties) > 1 else ties[0]
        if len(ties) > 1 and abs(root[0]) < 0.03:
            tt = ties[k % 2]
        fl = np.array(tt) - root
        pts = simulate(root, fl, np.linalg.norm(fl) * 1.25, OFF + rng.uniform(*offs), steps=30, tie=tt, gravity=0.6)
        H.grp = "accent" if accent and accent(k, root) else "main"
        H.add(pts, rng.uniform(*width), thick, _outward, taper=0.35)
    H.grp = "main"


def _tail(H, t, length, n=22, spread=0.1, back=0.12, swing=0.0, curl=0.0, rng=None, wave=0.0, accent=None, drape=1,
          width=0.11, out=(0.0, 0.0, 0.0)):
    """묶은 꼬리: 묶는 점 t 에서 중력으로 늘어짐 (머리·몸통 충돌). out: 처음 뻗는 방향 보정, drape: 등(+1)/가슴(-1)."""
    t = np.array(t, float)
    for k in range(n):
        a = 2 * math.pi * k / n
        st = t + np.array([math.cos(a) * 0.06, math.sin(a) * 0.05, 0.02])
        v0 = np.array([swing * 2 + out[0], -1.0 + out[1], back * 2.5 + 0.25 + out[2]])
        lay = 0.01 + 0.03 * (0.5 + 0.5 * math.sin(a))
        c = sim2(st, v0, length * (0.94 + 0.06 * math.cos(a * 3)), OFF + 0.03, steps=40, gravity=2.4, drag=0.85,
                 drape=drape, offt=0.07 + lay, funnel=True)
        m = len(c)
        for i, p in enumerate(c):
            s = i / (m - 1)
            sp = spread * math.sin(min(1.0, s * 1.4) * math.pi * 0.75)
            p += np.array([math.cos(a) * sp * 0.9, 0, math.sin(a) * sp * 0.5])
            if curl:
                p += np.array([math.sin(s * 22 + k), 0, math.cos(s * 22 + k)]) * curl * s
            if wave:
                p += np.array([math.sin(s * 11 + k * 0.3) * wave * s, 0, 0])
        c = [push_body(p, OFF + 0.02, 0.08 + lay, drape) for p in c]
        H.grp = "accent" if accent and accent(k, None) else "main"
        H.add(c, width, 0.06, lambda c_: np.array([0, 0, 1.0]) if c_[1] > -0.5 else np.array([0, 0, float(drape)]),
              taper=0.7)
    H.grp = "main"


def _tie_band(H, t, r=0.09, normal=(0, 0, 1.0)):
    t = np.array(t, float)
    u, v, nn = _basis(normal)
    for k in range(10):
        a = 2 * math.pi * k / 10
        c = [t + u * math.cos(a + s * 0.7) * r + v * math.sin(a + s * 0.7) * r * 0.9 + nn * 0.04 for s in np.linspace(0, 1, 5)]
        H.add(c, 0.05, 0.05, lambda c_, nn=nn: nn, taper=0.0)


def _bun(H, c, R=0.2, normal=(0, 1.0, 0), n=18, flat=1.0):
    """둥근 똥머리 (중심 c, 방향 normal)."""
    c = np.array(c, float)
    u, v, nn = _basis(normal)
    for k in range(n):
        a = 2 * math.pi * k / n
        pts = [c + u * math.cos(a + s * 5) * R * (1 - s * 0.5) + v * math.sin(a + s * 5) * R * (1 - s * 0.5)
               + nn * (0.06 + s * R * 1.05 * flat) for s in np.linspace(0, 1, 16)]
        H.add(pts, 0.13, 0.09, lambda c_, nn=nn: nn, taper=0.5)


def _braid(H, path, r=0.07, w=0.11, nrm_fn=None, cross=9.0, taper=0.0, accent=False, drape=1):
    """세 갈래 땋은 머리: path 를 따라 세 가닥이 번갈아 꼬임."""
    path = [np.array(p, float) for p in path]
    n = len(path)
    L = sum(np.linalg.norm(path[i + 1] - path[i]) for i in range(n - 1))
    H.grp = "accent" if accent else "main"
    for k in range(3):
        c = []
        for i, p in enumerate(path):
            t = path[min(n - 1, i + 1)] - path[max(0, i - 1)]
            t /= max(1e-6, np.linalg.norm(t))
            nn = nrm_fn(p) if nrm_fn else np.array([0, 0, 1.0])
            nn = nn - t * np.dot(nn, t)
            nn /= max(1e-6, np.linalg.norm(nn))
            b = np.cross(t, nn)
            s = i / (n - 1)
            th = s * L * cross + k * 2 * math.pi / 3
            rr = r * (1 - taper * s)
            c.append(push_body(p + b * math.sin(th) * rr + nn * math.cos(th) * rr * 0.55, OFF + 0.01, 0.07, drape))
        H.add(c, w * (1 - taper * 0.5), 0.07, nrm_fn or (lambda c_: np.array([0, 0, 1.0])), taper=taper)
    H.grp = "main"


def _hang(start, end, k=26, sag=0.0):
    s = np.array(start, float)
    e = np.array(end, float)
    return [s + (e - s) * t + np.array([0, -sag * math.sin(t * math.pi), 0]) for t in np.linspace(0, 1, k)]


def _surface_path(a, b, off, k=40):
    """머리 면을 따라 a -> b (방향 보간)."""
    a, b = np.array(a, float), np.array(b, float)
    return [on_surface(a * (1 - t) + b * t, off) for t in np.linspace(0, 1, k)]


def _wisps(H, rng, off=OFF, accent=False):
    for sx in (-1, 1):
        root = on_surface(np.array([sx * 0.62, 0.42, -0.5]), off)
        H.grp = "accent" if accent else "main"
        H.add(simulate(root, (sx * 0.2, -1, 0.0), 0.5, off + 0.005, steps=20, gravity=2.0), 0.05, 0.02, _outward, taper=0.8)
    H.grp = "main"


def _messy(H, rng, n, L, fringe=0.62, cut=0.28, up=-0.1, layers=(0.03, 0.16), jitter=0.2, flick=0.06, side=0.0,
           width=(0.36, 0.5), back_low=None, accent=None, fringe_n=14, sweep=0.0):
    """부시시한 남자 머리: 끝이 뾰족한 굵은 뭉치가 여러 층(layers 만큼 띄움)으로 사방으로 뻗고, 끝은 바깥으로 살짝 튐.
    앞머리는 이마 위로 뾰족한 뭉치(눈썹 위 cut 에서 끝). sweep: 전체를 한쪽으로 쓸어 넘김."""
    wh = on_surface(np.array([0.0, 0.62, 0.3]), OFF)
    for k in range(n):
        az = 2 * math.pi * k / n + rng.uniform(-0.1, 0.1)
        ring = rng.uniform(0.2, 0.6)
        root = on_surface(np.array([math.sin(az) * ring, 1.0, -math.cos(az) * ring + 0.15]), OFF)
        if -root[2] > 0.25:
            continue
        fl = root - wh
        fl[1] = -0.1 + up
        fl = fl / max(1e-6, np.linalg.norm(fl)) + np.array([rng.uniform(-jitter, jitter), rng.uniform(-0.2, 0.05),
                                                           rng.uniform(-jitter, jitter)]) + np.array([sweep, 0, 0])
        off = OFF + rng.uniform(*layers)
        Ls = L * rng.uniform(0.75, 1.15) * (1.1 if root[2] > 0.1 else 1.0)
        pts = sim2(root, fl, Ls, off, steps=26, gravity=2.8, drag=0.74, stiff=0.1)
        _ends_out(pts, flick * rng.uniform(0.5, 1.5), 0.4)
        pts = [push_body(p, off, 0.08) for p in pts]
        H.grp = "accent" if accent and accent(k, root) else "main"
        _blade(H, pts, rng.uniform(*width))
    for k in range(fringe_n):                                   # 앞머리 뾰족 뭉치
        u = (k + 0.5) / fringe_n - 0.5
        root = on_surface(np.array([u * 0.8, 1.0, -0.3]), OFF)
        fl = np.array([u * 0.6 + sweep * 0.8 + rng.uniform(-0.15, 0.15), -0.1, -1.0])
        pts = simulate(root, fl, fringe * rng.uniform(0.85, 1.15), OFF + rng.uniform(0.04, 0.1), steps=24, gravity=3.0,
                       drag=0.72, stiff=0.2)
        c = cut - 0.08 * (2 * abs(u)) ** 2 + rng.uniform(-0.04, 0.04)
        pts = [p for p in pts if p[1] > c or -p[2] < 0.4] or pts[:2]
        if len(pts) >= 3:
            H.grp = "accent" if accent and accent(k, root) else "main"
            _blade(H, pts, rng.uniform(0.36, 0.5))
    H.grp = "main"


def _fem_base(H, rng, L, part_x=0.0, n=130, vol=0.2, wave=0.01, curl=0.0, accent=None, width=(0.32, 0.46)):
    """여자 기본 베이스 (코르소 참고 사진): 가운데 가르마, 이마는 열고 옆머리가 관자놀이·볼 가장자리를 덮으며
    부피 있게 내려와 어깨 앞(가슴)으로 넓게 흘러내림. 굵고 매끈한 결 + 광택 텍스처."""
    _flow(H, rng, n, L, part_x=part_x, wave=wave, curl=curl, steps=60, front_drape=True, width=width, thick=0.09,
          taper=0.18, offs=(0.0, 0.03), vol=vol, accent=accent, front_dir=(0.9, -0.55, -0.15))
    for k in range(26):                                     # 얼굴 옆을 감싸는 앞 옆머리 (가르마에서 관자놀이로)
        sx = 1 if k % 2 else -1
        t = (k // 2) / 13.0
        root = on_surface(np.array([part_x + sx * (0.04 + 0.1 * t), 1.0, -0.45 + 0.25 * t]), OFF)
        fl = np.array([sx * 0.9, -0.4, -0.2])
        pts = sim2(root, fl, L * rng.uniform(0.85, 1.0), OFF + 0.02 + 0.02 * t, steps=60, gravity=2.6, drag=0.8,
                   drape=-1, funnel=True)
        for p in pts:
            f = min(1.0, max(0.0, (0.55 - p[1]) / 0.6))
            if p[1] < -0.5:
                f *= 0.6
            p[0] += sx * vol * 0.9 * f
        pts = [p for p in pts]
        out = []
        for p in pts:                                        # 얼굴(눈) 앞으로 들어오지 않게
            if p[2] < -0.3 and abs(p[0]) < 0.5 and p[1] > -0.45:
                p[0] = sx * 0.5
            out.append(push_body(p, OFF + 0.02, 0.08, -1))
        H.grp = "accent" if accent and accent(k, root) else "main"
        H.add(out, rng.uniform(0.3, 0.42), 0.09, _outward, taper=0.2)
    H.grp = "main"


def _resample(pts, m):
    P = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.linspace(0, d[-1], m)
    return np.stack([np.interp(t, d, P[:, k]) for k in range(3)], 1)


def _guide(a, L, part_x, vol, drape, front, rng, off, frac=0.5):
    s = 1.0 if math.sin(a) >= 0 else -1.0
    root = on_surface(np.array([part_x + math.sin(a) * 0.22, 1.0, -math.cos(a) * 0.22 + 0.05]), off)
    if front:
        fl = np.array([s * 1.0, -0.35, -0.05])
    else:
        fl = np.array([math.sin(a) * 0.8, -0.5, -math.cos(a) * 0.8])
    pts = sim2(root, fl, L, off, steps=70, gravity=2.6, drag=0.8, drape=drape, funnel=True, funnel_y=-0.25)
    for p in pts:
        f = min(1.0, max(0.0, (0.6 - p[1]) / 0.7))
        if p[1] < -0.5:
            f *= max(0.85, 1.0 - (-0.5 - p[1]) * 0.3)
        h = np.array([p[0], 0.0, p[2]])
        hn = np.linalg.norm(h)
        if hn > 1e-6:
            d = h / hn if not front else np.array([s, 0, 0])           # 앞 판은 옆으로만 부풀림 (얼굴 앞으로 나오지 않게)
            p += d * vol * f
        if front and p[1] < 0.05:                                  # 가슴 앞: 판이 한 줄로 모이지 않게 가로로 펼침
            k = min(1.0, (0.05 - p[1]) / 0.55)
            p[0] = p[0] * (1 - k) + s * (0.42 + 0.45 * frac) * k
        if p[2] < -0.28 and abs(p[0]) < 0.52 and p[1] > -0.5:          # 얼굴 앞은 비움 (옆으로 감쌈)
            p[0] = s * 0.52
    return [push_body(p, off, 0.08 + off - OFF, drape) for p in pts]


def _sheet(H, rng, L, a0, a1, drape, front, part_x=0.0, vol=0.2, cols=26, m=60, layer=0.0, groove=0.03, jag=0.08,
           wave=0.0, ends_in=0.0, ends_out=0.0, Lfn=None, accent=False):
    """머리 판: 가르마에서 a0..a1 (0 = 얼굴 앞, pi = 뒤) 사이를 매끈한 곡면으로 덮어 내림. 결 홈(groove)과 들쭉날쭉한 끝(jag).
    wave: 물결, ends_in/out: 끝 C컬/바깥 뻗침, Lfn(a): 방향별 길이 배수."""
    rows = []
    CL = 4                                                    # 뭉치 하나 = 가로 4줄
    cj = [rng.uniform(0, 1) for _ in range(cols // CL + 2)]
    for i, a in enumerate(np.linspace(a0, a1, cols)):
        q = i % CL
        Li = L * (Lfn(a) if Lfn else 1.0) * (1.0 - jag * cj[i // CL]) * (1.0 - 0.05 * abs(q - 1))
        g = _guide(a, Li, part_x, vol + layer, drape, front, rng, OFF + 0.02 + layer, i / (cols - 1))
        if wave:
            _wave(g, wave, 9, 0.0)
        if ends_in:
            _ends_in(g, ends_in, 0.35)
        if ends_out:
            _ends_out(g, ends_out, 0.35)
        rows.append(_resample(g, m))
    P = np.array(rows)
    ni = P.shape[0]
    for i in range(ni):                                       # 끝을 뭉치마다 모아 뾰족하게 (뭉치 사이 갈라짐)
        c0 = min(ni - 1, (i // CL) * CL + CL // 2)
        if c0 >= ni:
            continue
        for j in range(m):
            s = j / (m - 1)
            if s > 0.7:
                k = ((s - 0.7) / 0.3) ** 1.5 * 0.6
                P[i, j] = P[i, j] * (1 - k) + P[c0, j] * k
    for i in range(ni):                                       # 결 홈: 뭉치 가운데가 솟고 사이가 파임
        w = groove * math.cos(2 * math.pi * ((i % CL) - CL / 2) / CL)
        for j in range(m):
            s = j / (m - 1)
            n = _outward(P[i, j])
            P[i, j] = P[i, j] + n * w * min(1.0, s * 3)
    H.grp = "accent" if accent else "main"
    H.add_grid(P)
    H.grp = "main"


def _col_path(theta, phi, s, y_end, part_x, vol, lay, front_grp, xf):
    """여자 머리 한 줄(가르마 -> 머리 옆 phi 방향으로 내려옴 -> 어깨에서 가슴 앞/등으로 -> y_end)."""
    off0 = OFF + 0.02 + lay
    root = on_surface(np.array([part_x + s * 0.02, 1.0, -math.cos(theta) * 0.55 + 0.05]), off0 + vol * 0.2)
    pts = []
    d0 = root / np.linalg.norm(root)
    d1 = np.array([s * math.sin(phi), 0.1, -math.cos(phi)])
    d1 /= np.linalg.norm(d1)
    for u in np.linspace(0, 1, 18):                           # 머리 위를 옆으로 넘어감 (부피는 점점)
        d = d0 * (1 - u) + d1 * u
        o = off0 + vol * (0.2 + 0.9 * u ** 0.8)
        pts.append(on_surface(d, o))
    top = pts[-1]
    R = math.hypot(top[0], top[2])
    ang = math.atan2(top[0], -top[2])
    ys = np.linspace(top[1], max(y_end, -0.42), 16)[1:]
    for y in ys:                                              # 옆으로 늘어짐 (귀~턱 높이에서 가장 부풂)
        k = (top[1] - y) / max(1e-6, top[1] + 0.42)
        r = R + vol * 0.75 * min(1.0, k * 1.6) ** 0.7
        pts.append(np.array([math.sin(ang) * r, y, -math.cos(ang) * r]))
    if y_end < -0.42:
        a = pts[-1]
        if front_grp:
            b = np.array([s * xf, -0.62, -0.6 - lay])
        else:
            b = np.array([max(-0.9, min(0.9, a[0] * 0.95)), -0.62, 0.62 + lay])
        mid = (a + b) / 2 + np.array([0, 0.03, 0])
        for u in np.linspace(0, 1, 10)[1:]:                    # 어깨 위로 넘어감 (2차 곡선)
            pts.append((1 - u) ** 2 * a + 2 * (1 - u) * u * mid + u * u * b)
        for y in np.linspace(-0.62, y_end, 24)[1:]:
            pts.append(np.array([b[0], y, b[2]]))
    return [push_body(p, OFF + 0.01, 0.07 + lay, -1 if front_grp else 1) for p in pts]


def _fem_fringe(H, rng, kind, vol, part_x=0.0, n=40, mirror=1.0):
    """여자 앞머리 곡면: 가르마 근처 정수리에서 이마를 덮고 내려옴. 볼륨 위에 얹혀 시작해 끝은 이마에 붙음.
    kind: full (눈썹 위 둥근 앞머리), curtain (가운데 살짝 갈라져 양옆으로 길게 흐름), side (한쪽으로 넘긴 앞머리)."""
    CL, m = 4, 40
    rows = []
    cj = [rng.uniform(-1, 1) for _ in range(n // CL + 2)]
    for i in range(n):
        u = -1.0 + 2.0 * i / (n - 1)
        j = cj[i // CL] * 0.025
        if kind == "full":
            xe, cut = u * 0.64, 0.17 - 0.07 * u * u + j
        elif kind == "curtain":
            sg = 1.0 if u >= part_x else -1.0
            xe = u * 0.6 + sg * 0.16
            cut = 0.2 - 0.28 * abs(u) ** 1.4 + j
        else:
            uu = u * mirror
            xe = (uu * 0.58 + 0.22) * mirror
            cut = 0.26 - 0.24 * (uu + 1) / 2 + j
        d0 = np.array([part_x + u * 0.42, 1.0, -0.2])
        d0 /= np.linalg.norm(d0)
        yc = cut / 0.62
        d1 = np.array([xe, yc, -1.0])
        d1 /= np.linalg.norm(d1)
        pts = []
        for t in np.linspace(0, 1, m):
            d = d0 * (1 - t) + d1 * t
            o = OFF + 0.03 + vol * 0.45 * (1 - t) ** 1.3 + 0.025 * math.sin(t * math.pi)
            pts.append(on_surface(d, o))
        rows.append(pts)
    P = np.array(rows)
    ni = len(P)
    for i in range(ni):
        c0 = min(ni - 1, (i // CL) * CL + CL // 2)
        for jj in range(m):
            t = jj / (m - 1)
            if t > 0.7:
                k = ((t - 0.7) / 0.3) ** 1.4 * 0.6
                P[i, jj] = P[i, jj] * (1 - k) + P[c0, jj] * k
            w = 0.018 * math.cos(2 * math.pi * ((i % CL) - CL / 2) / CL) * min(1.0, t * 4)
            P[i, jj] = P[i, jj] + _outward(P[i, jj]) * w
    H.grp = "main"
    H.add_grid(P)


def _fem_sheets(H, rng, L, part_x=0.0, vol=0.32, groove=0.025, wave=0.0, ends_in=0.0, ends_out=0.0, Lfn=None,
                front_scale=1.0, accent_side=0, layers=(0.0, 0.05), a0=14, phi0=52, split=112, fringe="full", mirror=1.0):
    """여자 기본 베이스 (코르소 참고 사진): 가운데 가르마에서 양옆으로 넘어가 얼굴 가장자리를 감싸며 부피 있게 내려오고,
    어깨에서 앞쪽 줄은 가슴 앞으로, 뒤쪽 줄은 등으로. 뭉치(4줄)마다 결 홈 + 끝이 모여 뾰족. 직접 그린 곡면 (시뮬레이션 X)."""
    CL, m = 6, 70
    y_base = 0.6 - L
    for lay in layers:
        for s in (-1.0, 1.0):
            for grp, (t0, t1, n) in (("front", (0.0, 0.62, 28)), ("back", (0.62, 1.0, 22))):
                rows = []
                cj = [rng.uniform(0, 1) for _ in range(n // CL + 2)]
                for i in range(n):
                    t = t0 + (t1 - t0) * i / (n - 1)
                    theta = t * math.pi
                    phi = math.radians(phi0 + (180 - phi0) * t)
                    fg = grp == "front"
                    ln = (Lfn(s * phi) if Lfn else 1.0) * (front_scale if fg else 1.0)
                    ye = 0.6 - L * ln * (1.0 - 0.07 * cj[i // CL]) * (1.0 - 0.03 * abs((i % CL) - 1.5))
                    xf = 0.36 + 0.5 * (i / (n - 1)) if fg else 0.0
                    pts = _col_path(theta, phi, s, ye, part_x, vol + lay, lay, fg, xf)
                    if wave:
                        _wave(pts, wave, 9, 0.0)
                    if ends_in:
                        _ends_in(pts, ends_in, 0.3)
                    if ends_out:
                        _ends_out(pts, ends_out, 0.3)
                    rows.append(_resample(pts, m))
                P = np.array(rows)
                ni = len(P)
                for i in range(ni):
                    c0 = min(ni - 1, (i // CL) * CL + CL // 2)
                    for j in range(m):
                        u = j / (m - 1)
                        if u > 0.75:
                            k = ((u - 0.75) / 0.25) ** 1.5 * 0.55
                            P[i, j] = P[i, j] * (1 - k) + P[c0, j] * k
                        w = groove * math.cos(2 * math.pi * ((i % CL) - CL / 2) / CL) * min(1.0, u * 4)
                        P[i, j] = P[i, j] + _outward(P[i, j]) * w
                H.grp = "accent" if (accent_side and s == accent_side) else "main"
                if s > 0:
                    P = P[::-1]
                H.add_grid(P)
    H.grp = "main"
    if fringe:
        _fem_fringe(H, rng, fringe, vol, part_x, mirror=mirror)


def _blade(H, pts, width, ridge=0.04, curve=0.6):
    """뾰족한 머리 뭉치(날 모양): 뿌리는 넓고 끝은 뾰족, 가운데 등이 솟은 매끈한 판 (애니풍 부시시 머리)."""
    P = _resample(pts, 18)
    m = len(P)
    cols = []
    for c in (-1.0, -0.5, 0.0, 0.5, 1.0):
        col = []
        for j in range(m):
            t = P[min(m - 1, j + 1)] - P[max(0, j - 1)]
            t /= max(1e-6, np.linalg.norm(t))
            nn = _outward(P[j])
            nn = nn - t * np.dot(nn, t)
            nn /= max(1e-6, np.linalg.norm(nn))
            b = np.cross(t, nn)
            s = j / (m - 1)
            w = width * 0.5 * (1 - s) ** curve
            col.append(P[j] + b * c * w + nn * ridge * (1 - c * c) * (1 - s * 0.6))
        cols.append(col)
    H.add_grid(cols)


def _dir(az_deg, y):
    a = math.radians(az_deg)
    r = math.sqrt(max(0.0, 1 - y * y))
    return np.array([math.sin(a) * r, y, -math.cos(a) * r])


def _mblade(H, rng, d0, d1, o0, o1, width, tip=0.25, bulge=0.06, ridge=0.07, curl=0.0, accent=False):
    """남자 부시시 머리 뭉치: 머리 면 방향 d0 -> d1 을 따라 (띄움 o0 -> o1, 가운데 볼록) 가다가 끝을 tip 만큼 뻗어 뾰족하게."""
    pts = []
    for u in np.linspace(0, 1, 16):
        d = d0 * (1 - u) + d1 * u
        o = o0 + (o1 - o0) * u + bulge * math.sin(u * math.pi)
        pts.append(on_surface(d, o))
    t = pts[-1] - pts[-2]
    t /= np.linalg.norm(t)
    out = _outward(pts[-1])
    for u in np.linspace(0, 1, 7)[1:]:
        pts.append(pts[-1] + (t + out * curl) / np.linalg.norm(t + out * curl) * tip / 6)
    H.grp = "accent" if accent else "main"
    _blade(H, pts, width, ridge=ridge, curve=0.55)
    H.grp = "main"


def _male_base(H, rng, vol=0.2, fringe_y=0.36, side_y=-0.28, back_y=-0.4, length=1.0, spread=1.0, accent=None,
               fringe_n=8, sweep=0.0, up=0.0):
    """남자 기본 베이스 (코르소 참고 사진: 은발 부시시): 부피 있는 바탕 껍질 + 굵고 끝이 뾰족한 뭉치를 층층이.
    정수리에서 사방으로 덮고, 옆은 귀를 덮어 턱 위까지, 앞머리는 눈썹 위까지 뾰족한 뭉치."""
    H.cap(OFF + vol * 0.45, front_line=0.4, back_low=back_y + 0.1, side_low=side_y + 0.12)
    wh = _dir(180, 0.8)
    acc = accent or (lambda k: False)
    k = 0
    for az in np.linspace(70, 290, 16):                       # 뒤·옆 (정수리 가마에서)
        az += rng.uniform(-5, 5)
        ye = back_y if abs(az - 180) < 60 else side_y
        d1 = _dir(az, ye * length)
        _mblade(H, rng, wh, d1, OFF + vol * 0.7, OFF + vol * (0.9 + rng.uniform(-0.2, 0.3)), rng.uniform(0.5, 0.62),
                tip=0.26 * length, bulge=vol * 0.5, curl=0.45 + up, accent=acc(k))
        k += 1
    for az in list(np.linspace(-110, -40, 5)) + list(np.linspace(40, 110, 5)):   # 위 -> 관자놀이·귀 덮음
        az += rng.uniform(-5, 5) + sweep * 20
        d0 = _dir(az * 0.3 + 180 * 0.0, 0.95)
        d1 = _dir(az, (side_y + 0.25) * length)
        _mblade(H, rng, d0, d1, OFF + vol * 0.8, OFF + vol * (1.0 + rng.uniform(-0.1, 0.3)), rng.uniform(0.48, 0.6),
                tip=0.28 * length, bulge=vol * 0.6, curl=0.4 + up, accent=acc(k))
        k += 1
    for i in range(fringe_n):                                 # 앞머리: 이마 위로 뾰족한 뭉치
        u = (i + 0.5) / fringe_n - 0.5
        x = u * 1.1 * spread + sweep * 0.25
        d0 = np.array([x * 0.25, 1.0, -0.15])
        d0 /= np.linalg.norm(d0)
        yy = fringe_y + 0.06 * (2 * abs(u)) ** 2 + rng.uniform(-0.04, 0.03) - (0.05 if abs(u) < 0.12 else 0.0)
        d1 = np.array([x * 0.9 + sweep * 0.2, yy, -0.75])
        d1 /= np.linalg.norm(d1)
        _mblade(H, rng, d0, d1, OFF + vol * 0.8, OFF + vol * 0.55, rng.uniform(0.3, 0.4), tip=0.18 * length,
                bulge=vol * 0.7, curl=-0.1, ridge=0.06, accent=acc(k))
        k += 1
    for az in np.linspace(0, 330, 14):                         # 정수리 위로 삐친 뭉치 (부시시)
        az += rng.uniform(-12, 12)
        d0 = _dir(180 + rng.uniform(-30, 30), 0.97)
        d1 = _dir(az, rng.uniform(0.45, 0.7))
        _mblade(H, rng, d0, d1, OFF + vol * 1.1, OFF + vol * 1.6, rng.uniform(0.36, 0.5), tip=0.26 * length,
                bulge=vol * 0.6, curl=0.8 + up, accent=acc(k))
        k += 1


LONG_CAP = dict(front_line=0.3, back_low=-0.42, side_low=0.0)
SLEEK_CAP = dict(front_line=0.4, back_low=-0.42, side_low=0.0)
TIED_CAP = dict(front_line=0.32, back_low=-0.4, side_low=0.0)

# ------------------------------------------------------------------ 스타일 목록
# (번호, 이름, 분류, 색)
STYLES = {
    # 장발
    "hx_long_seethru": (1, "긴 생머리 + 시스루 앞머리", "장발", ("solid", "#2A1E18")),
    "hx_long_curtain": (2, "긴 레이어드 + 커튼 앞머리", "장발", ("solid", "#6B4430")),
    "hx_long_scurl": (3, "긴 S컬 웨이브", "장발", ("solid", "#8A5A3A")),
    "hx_long_hippie": (4, "긴 히피펌", "장발", ("solid", "#3A2A22")),
    "hx_long_waist": (5, "허리까지 초장발", "장발", ("solid", "#15151C")),
    "hx_long_tuck": (6, "긴 머리 한쪽 귀 넘김", "장발", ("solid", "#B07A48")),
    "hx_man_long": (7, "남자 중장발 (어깨 기장)", "장발", ("solid", "#3E2E26")),
    "hx_long_hime": (8, "히메컷", "장발", ("solid", "#1A1418")),
    # 단발
    "hx_bob_sleek": (9, "슬릭 턱선 단발 (딱 붙는)", "단발", ("solid", "#1E1A18")),
    "hx_bob_ccurl": (10, "C컬 단발", "단발", ("solid", "#5A3826")),
    "hx_bob_blunt": (11, "일자 단발 + 일자 앞머리", "단발", ("solid", "#2A2230")),
    "hx_bob_asym": (12, "비대칭 단발", "단발", ("solid", "#3A3E4A")),
    "hx_bob_aline": (13, "앞이 긴 A라인 단발", "단발", ("solid", "#7A4E34")),
    "hx_bob_tuck": (14, "단발 귀 뒤로 넘김", "단발", ("solid", "#C99A62")),
    "hx_hush": (15, "허쉬컷", "단발", ("solid", "#4A3428")),
    "hx_wolf": (16, "울프컷", "단발", ("solid", "#2E2A2C")),
    "hx_mid_layer": (17, "중단발 레이어드", "단발", ("solid", "#6A4A3A")),
    "hx_pixie": (18, "픽시컷", "단발", ("solid", "#C8B8A8")),
    # 여성 묶음·업스타일
    "hx_pony_sleek": (19, "슬릭 하이 포니테일 (딱 붙는)", "여성", ("solid", "#1C1614")),
    "hx_pony_low_sleek": (20, "슬릭 로우 포니 (딱 붙는)", "여성", ("solid", "#4A2E22")),
    "hx_bun_ballet": (21, "발레리나 번 (딱 붙는)", "여성", ("solid", "#2A1E1A")),
    "hx_bun_low": (22, "슬릭 로우 번 (딱 붙는)", "여성", ("solid", "#7A5236")),
    "hx_space_buns": (23, "양쪽 똥머리", "여성", ("solid", "#3A2620")),
    "hx_twin_braids": (24, "양갈래 땋은 머리", "여성", ("solid", "#5A3A28")),
    "hx_crown_braid": (25, "왕관 땋기 (딱 붙는)", "여성", ("solid", "#A8743E")),
    "hx_halfup_bun": (26, "반묶음 번", "여성", ("solid", "#2E2220")),
    "hx_side_pony": (27, "옆으로 넘긴 포니테일", "여성", ("solid", "#6A3E2A")),
    "hx_pony_bangs": (28, "앞머리 포니테일", "여성", ("solid", "#3A2A24")),
    "hx_messy_bun": (29, "잔머리 똥머리", "여성", ("solid", "#8A6248")),
    "hx_low_twins": (30, "낮은 양갈래 (딱 붙는)", "여성", ("solid", "#24201E")),
    # 짧은 머리
    "hx_twoblock": (31, "투블럭 댄디컷", "짧은머리", ("solid", "#1E1A18")),
    "hx_leaf": (32, "리프컷", "짧은머리", ("solid", "#3A2C24")),
    "hx_gareuma": (33, "가르마펌", "짧은머리", ("solid", "#2A2220")),
    "hx_comma": (34, "쉼표머리", "짧은머리", ("solid", "#18161A")),
    "hx_as_perm": (35, "애즈펌", "짧은머리", ("solid", "#4A3226")),
    "hx_crop": (36, "크롭컷", "짧은머리", ("solid", "#2A2420")),
    "hx_slickback": (37, "슬릭백 올백 (딱 붙는)", "짧은머리", ("solid", "#141216")),
    "hx_pomade": (38, "포마드 사이드 (딱 붙는)", "짧은머리", ("solid", "#3A2A20")),
    "hx_regent": (39, "리젠트", "짧은머리", ("solid", "#24201C")),
    "hx_afro": (40, "둥근 곱슬", "짧은머리", ("solid", "#1E1612")),
    "hx_mohawk": (41, "소프트 모히칸", "짧은머리", ("solid", "#2A2224")),
    "hx_man_bun": (42, "남자 묶음 머리 (맨번)", "짧은머리", ("solid", "#3A2A22")),
    "hx_cornrow": (43, "콘로우 (딱 붙는 땋기)", "짧은머리", ("solid", "#1A1414")),
    # 염색
    "hx_ombre_pink": (44, "옴브레 (흑발 -> 핑크)", "염색", ("ombre", "#241A1E", "#F08AB8")),
    "hx_secret_mint": (45, "시크릿 투톤 (안쪽 민트)", "염색", ("two", "#2A2226", "#5ED6C0")),
    "hx_split_dye": (46, "반반 염색 (블루/실버)", "염색", ("two", "#3A5ED0", "#D8DCE6")),
    "hx_bridge_red": (47, "앞머리 브릿지 (레드)", "염색", ("two", "#1E1A1C", "#E0303A")),
    "hx_highlight_ash": (48, "애쉬 하이라이트 웨이브", "염색", ("two", "#6A6A70", "#D8D2C4")),
    "hx_lavender_bob": (49, "라벤더 -> 화이트 단발", "염색", ("ombre", "#9A86D8", "#F2EEF8")),
    "hx_sunset_twin": (50, "선셋 양갈래 (오렌지 -> 옐로)", "염색", ("ombre", "#E0602A", "#FFD45A")),
    # 부시시 남자 머리 (코르소 참고 사진 느낌: 볼륨 + 뾰족한 뭉치 + 이마 덮는 앞머리)
    "hx_messy_silver": (51, "부시시 레이어드 (은발)", "부시시", ("solid", "#C8CCD6")),
    "hx_messy_black": (52, "부시시 레이어드 (흑발)", "부시시", ("solid", "#1C1A1E")),
    "hx_messy_wolf": (53, "부시시 울프 (뒷머리 김)", "부시시", ("solid", "#4A3A30")),
    "hx_bedhead": (54, "자다 일어난 머리", "부시시", ("solid", "#6A4A34")),
    "hx_messy_perm": (55, "부시시 펌", "부시시", ("solid", "#3A2C26")),
    "hx_windswept": (56, "바람에 쓸린 머리", "부시시", ("solid", "#8A9AB8")),
    "hx_messy_mop": (57, "부시시 덮은머리", "부시시", ("solid", "#2A2224")),
    "hx_messy_spiky": (58, "삐죽삐죽 애니 머리", "부시시", ("solid", "#D8A040")),
    "hx_messy_long": (59, "부시시 남자 중단발", "부시시", ("solid", "#30282A")),
    "hx_messy_tips": (60, "부시시 + 끝 탈색", "부시시", ("ombre", "#26201E", "#E8D8B0")),
}


def hair(style, seed=1):
    """-> {"main": mesh, "accent": mesh?}"""
    H = GHair(seed)
    rng = H.rng
    s = style
    # ---------------------------------------------------------------- 장발
    if s == "hx_long_seethru":
        H.cap(OFF * 0.8, front_line=0.3, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 2.5, a0=24, fringe=None)
        _bangs(H, rng, n=18, cut=0.31, width=0.1, length=0.62, span=0.66)
    elif s == "hx_long_curtain":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 2.2, ends_out=0.05, fringe=None)
        _bangs(H, rng, n=12, length=1.0, curtain=-0.2, width=0.18, span=0.44)
    elif s == "hx_long_scurl":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 2.3, part_x=0.15, wave=0.07)
    elif s == "hx_long_hippie":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 2.1, vol=0.34, wave=0.05, groove=0.06)
    elif s == "hx_long_waist":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 3.0, fringe="full")
    elif s == "hx_long_tuck":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 2.4, part_x=-0.18, fringe=None)
        _bangs(H, rng, n=10, cut=0.3, width=0.14, length=0.7, span=0.42, side=-0.6)
    elif s == "hx_man_long":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 1.55, vol=0.16, ends_out=0.04, fringe="side")
    elif s == "hx_long_hime":
        H.cap(OFF * 0.8, front_line=0.3, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 2.5, a0=24, Lfn=lambda a: 0.45 if abs(a) < math.radians(60) else 1.0, fringe=None)
        _bangs(H, rng, n=18, cut=0.3, width=0.12, length=0.62, soft=False)
    elif s == "hx_bob_sleek":
        H.cap(OFF * 0.6, **SLEEK_CAP)
        _fem_sheets(H, rng, 1.35, part_x=0.16, vol=0.08, ends_in=0.04, groove=0.015, fringe="side")
    elif s == "hx_bob_ccurl":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 1.35, part_x=0.1, vol=0.24, ends_in=0.12, fringe="full")
    elif s == "hx_bob_blunt":
        H.cap(OFF * 0.8, front_line=0.3, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 1.3, a0=24, vol=0.2, groove=0.02, fringe=None)
        _bangs(H, rng, n=20, cut=0.31, width=0.12, length=0.62, span=0.74, soft=False)
    elif s == "hx_bob_asym":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 1.3, part_x=0.22, Lfn=lambda a: 1.35 if a > 0 else 0.85, fringe="side", mirror=-1.0)
    elif s == "hx_bob_aline":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 1.2, Lfn=lambda a: 1.0 + 0.4 * max(0.0, math.cos(a)), ends_in=0.05)
    elif s == "hx_bob_tuck":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 1.35, part_x=-0.14, vol=0.2, fringe="side")
    elif s == "hx_hush":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 1.6, vol=0.3, ends_out=0.1, groove=0.05, fringe=None)
        _bangs(H, rng, n=12, length=0.85, curtain=0.0, width=0.16, span=0.46)
    elif s == "hx_wolf":
        H.cap(OFF * 0.8, **LONG_CAP)
        _flow(H, rng, 80, 1.45, part_x=0.0, skip_front=True, ends_out=0.1, width=(0.1, 0.14))
        _short(H, rng, 90, 0.75, front_len=0.66, gravity=2.6, offs=(0.03, 0.055), fringe_cut=0.31)
    elif s == "hx_mid_layer":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 1.85, part_x=0.12, vol=0.28, ends_out=0.06, fringe="side")
    elif s == "hx_pixie":
        H.cap(OFF * 0.7, front_line=0.36, back_low=-0.28, side_low=0.0)
        _short(H, rng, 100, 0.55, side_part=0.2, front_len=0.62, gravity=2.4, front_side=-0.3, fringe_cut=0.32)
    # ---------------------------------------------------------------- 여성 묶음
    elif s == "hx_pony_sleek":
        H.cap(OFF * 0.6, **TIED_CAP)
        _fem_fringe(H, rng, "curtain", 0.1)
        t = (0.0, 0.42, 0.62)
        _gathered(H, rng, 100, t, offs=(-0.018, -0.008), width=(0.17, 0.22), thick=0.04)
        _tail(H, t, 1.55, n=26, spread=0.07, back=0.2, swing=0.04, rng=rng)
        _tie_band(H, t)
    elif s == "hx_pony_low_sleek":
        H.cap(OFF * 0.6, **TIED_CAP)
        _fem_fringe(H, rng, "side", 0.1)
        t = (0.0, -0.32, 0.62)
        _gathered(H, rng, 100, t, offs=(-0.018, -0.008), width=(0.17, 0.22), thick=0.04)
        _tail(H, t, 1.3, n=22, spread=0.05, back=0.1, rng=rng)
        _tie_band(H, t)
    elif s == "hx_bun_ballet":
        H.cap(OFF * 0.6, **TIED_CAP)
        _fem_fringe(H, rng, "curtain", 0.1)
        t = (0.0, 0.5, 0.5)
        _gathered(H, rng, 100, t, offs=(-0.018, -0.008), width=(0.17, 0.22), thick=0.04)
        _bun(H, (0.0, 0.52, 0.5), 0.2, normal=(0, 0.6, 0.8))
    elif s == "hx_bun_low":
        H.cap(OFF * 0.6, **TIED_CAP)
        _fem_fringe(H, rng, "side", 0.1)
        t = (0.0, -0.2, 0.6)
        _gathered(H, rng, 100, t, offs=(-0.018, -0.008), width=(0.17, 0.22), thick=0.04)
        _bun(H, (0.0, -0.22, 0.6), 0.2, normal=(0, -0.1, 1.0), flat=0.8)
        _wisps(H, rng)
    elif s == "hx_space_buns":
        H.cap(OFF * 0.8, **TIED_CAP)
        ts = [(-0.42, 0.58, 0.12), (0.42, 0.58, 0.12)]
        _gathered(H, rng, 100, ts)
        for t in ts:
            _bun(H, t, 0.17, normal=(math.copysign(0.6, t[0]), 0.8, 0.1))
        _bangs(H, rng, n=12, cut=0.33, width=0.1, wisp=1.0, length=0.55)
    elif s == "hx_twin_braids":
        H.cap(OFF * 0.8, **TIED_CAP)
        _fem_fringe(H, rng, "full", 0.1)
        ts = [(-0.62, -0.05, 0.2), (0.62, -0.05, 0.2)]
        _gathered(H, rng, 100, ts)
        for t in ts:
            sx = math.copysign(1, t[0])
            path = sim2(np.array(t) + np.array([sx * 0.06, -0.04, -0.05]), (sx * 0.3, -1.0, -0.5), 1.9, OFF + 0.08, steps=44,
                        gravity=2.2, drag=0.85, drape=-1, offt=0.13, funnel=True)
            _braid(H, path, r=0.06, w=0.1, nrm_fn=lambda c_, sx=sx: np.array([sx * 0.3, 0.2, -1.0]), taper=0.35, drape=-1)
            _tie_band(H, path[-5], 0.05, normal=(sx * 0.3, 0, -1.0))
        _bangs(H, rng, n=14, cut=0.32, width=0.1, wisp=1.0, length=0.58)
    elif s == "hx_crown_braid":
        H.cap(OFF * 0.6, **TIED_CAP)
        _fem_fringe(H, rng, "curtain", 0.1)
        _gathered(H, rng, 90, (0.0, 0.2, 0.66), offs=(-0.018, -0.008), width=(0.17, 0.22), thick=0.04, ring=0.3, y=0.95)
        ring = [on_surface(np.array([math.sin(a) * 1.0, 0.55, -math.cos(a) * 1.0]), OFF + 0.06)
                for a in np.linspace(math.radians(-150), math.radians(150), 70)]
        ring = [p for p in ring]
        _braid(H, ring, r=0.07, w=0.12, nrm_fn=lambda c_: grad(np.array(c_)), cross=6.0)
    elif s == "hx_halfup_bun":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 2.1, vol=0.24, fringe="full")
        t = (0.0, 0.42, 0.7)
        _tie_band(H, t, 0.07)
        _bun(H, (0.0, 0.45, 0.72), 0.15, normal=(0, 0.3, 1.0))
    elif s == "hx_side_pony":
        H.cap(OFF * 0.8, **TIED_CAP)
        _fem_fringe(H, rng, "side", 0.1)
        t = (0.52, -0.3, 0.1)
        _gathered(H, rng, 100, t)
        _tail(H, t, 1.7, n=22, spread=0.08, back=-0.3, swing=0.0, rng=rng, wave=0.02, drape=-1, out=(0.2, 0.0, -0.9))
        _tie_band(H, t, 0.08, normal=(0.8, -0.2, 0.5))
        _wisps(H, rng)
    elif s == "hx_pony_bangs":
        H.cap(OFF * 0.8, **TIED_CAP)
        t = (0.0, 0.3, 0.64)
        _gathered(H, rng, 90, t)
        _tail(H, t, 1.4, n=26, spread=0.12, back=0.2, swing=0.06, rng=rng, wave=0.02)
        _tie_band(H, t)
        _bangs(H, rng, n=16, cut=0.31, width=0.11, length=0.6, wisp=0.6)
    elif s == "hx_messy_bun":
        H.cap(OFF * 0.8, **TIED_CAP)
        _fem_fringe(H, rng, "full", 0.1)
        t = (0.0, 0.62, 0.3)
        _gathered(H, rng, 90, t, offs=(0.0, 0.04))
        tt = np.array(t)
        for k in range(22):
            a = 2 * math.pi * k / 22 + rng.uniform(-0.2, 0.2)
            R = 0.22 + rng.uniform(-0.03, 0.04)
            c = [tt + np.array([math.cos(a + u * 5) * R * (1 - u * 0.45), 0.1 + u * 0.26 + math.sin(a + u * 5) * 0.04,
                                math.sin(a + u * 5) * R * (1 - u * 0.45)]) for u in np.linspace(0, 1, 16)]
            H.add(c, 0.12, 0.08, lambda c_: np.array([0, 1.0, 0]), taper=0.5)
        for sx in (-1, 1):
            for yy in (0.42, 0.15):
                root = on_surface(np.array([sx * 0.62, yy, -0.45]), OFF)
                H.add(simulate(root, (sx * 0.2, -1, -0.1), 0.6, OFF + 0.008, steps=20, gravity=2.0), 0.05, 0.02, _outward,
                      taper=0.8)
    elif s == "hx_low_twins":
        H.cap(OFF * 0.6, **TIED_CAP)
        _fem_fringe(H, rng, "full", 0.1)
        ts = [(-0.5, -0.38, 0.38), (0.5, -0.38, 0.38)]
        _gathered(H, rng, 100, ts, offs=(-0.018, -0.008), width=(0.17, 0.22), thick=0.04)
        for t, sw in zip(ts, (-0.08, 0.08)):
            _tail(H, t, 1.0, n=18, spread=0.06, back=0.02, swing=sw, rng=rng)
            _tie_band(H, t, 0.07, normal=(math.copysign(0.7, t[0]), 0, 0.7))
    # ---------------------------------------------------------------- 짧은 머리
    elif s == "hx_twoblock":
        H.cap(OFF * 0.55, front_line=0.36, back_low=-0.25, side_low=0.0)
        H.grp = "main"
        _short(H, rng, 100, 0.8, front_len=0.6, gravity=3.0, fringe_cut=0.32,
               mask=lambda r: r[1] > 0.22, offs=(0.02, 0.045))
    elif s == "hx_leaf":
        H.cap(OFF * 0.7, front_line=0.36, back_low=-0.25, side_low=0.0)
        _short(H, rng, 100, 0.8, side_part=-0.2, front_len=0.75, gravity=2.6, front_side=0.35, fringe_cut=0.22,
               front_curl=0.08)
    elif s == "hx_gareuma":
        H.cap(OFF * 0.7, front_line=0.38, back_low=-0.25, side_low=-0.05)
        _short(H, rng, 100, 0.75, side_part=0.08, front_up=0.5, front_side=0.0, gravity=2.2, curl=0.012)
    elif s == "hx_comma":
        H.cap(OFF * 0.7, front_line=0.36, back_low=-0.25, side_low=-0.05)
        _short(H, rng, 100, 0.72, side_part=0.25, front_up=0.6, front_side=-0.3, gravity=2.4)
        root = on_surface(np.array([0.12, 0.9, -0.5]), OFF)          # 이마로 떨어지는 쉼표 한 가닥
        c = simulate(root, (-0.2, 0.1, -1.0), 0.55, OFF + 0.02, steps=24, gravity=3.0)
        _ends_in(c, 0.08, 0.5)
        H.add(c, 0.16, 0.06, _outward, taper=0.7)
    elif s == "hx_as_perm":
        H.cap(OFF * 0.8, front_line=0.32, back_low=-0.3, side_low=-0.05)
        _short(H, rng, 110, 0.85, front_len=0.7, gravity=2.6, curl=0.02, fringe_cut=0.3)
        _bangs(H, rng, n=10, length=0.75, curtain=0.05, width=0.13, span=0.46, off=0.03)
    elif s == "hx_crop":
        H.cap(OFF * 0.6, front_line=0.42, back_low=-0.2, side_low=-0.05)
        _short(H, rng, 110, 0.4, front_len=0.4, gravity=3.0, fringe_cut=0.44, width=(0.12, 0.16))
    elif s == "hx_slickback":
        H.cap(OFF * 0.55, front_line=0.42, back_low=-0.25, side_low=-0.05)
        _short(H, rng, 110, 0.7, back_comb=True, gravity=3.2, offs=(-0.018, -0.008), width=(0.18, 0.23), thick=0.04)
    elif s == "hx_pomade":
        H.cap(OFF * 0.55, front_line=0.42, back_low=-0.25, side_low=0.0)
        _short(H, rng, 110, 0.65, side_part=0.28, front_up=0.45, front_side=-0.5, gravity=3.0, offs=(-0.015, -0.005),
               width=(0.18, 0.23), thick=0.04)
    elif s == "hx_regent":
        H.cap(OFF * 0.55, front_line=0.42, back_low=-0.25, side_low=0.0)
        _short(H, rng, 90, 0.6, back_comb=True, gravity=3.2, offs=(-0.015, -0.005), width=(0.17, 0.22), thick=0.045,
               mask=lambda r: r[2] > -0.05)
        for k in range(26):                                     # 앞머리를 위로 크게 말아 올림
            u = (k + 0.5) / 26 - 0.5
            root = on_surface(np.array([u * 0.8, 1.0, -0.4]), OFF)
            c = []
            for t in np.linspace(0, 1, 24):
                ang = t * math.pi * 1.1
                c.append(root + np.array([u * 0.1 * t, math.sin(ang) * 0.13, -math.cos(ang) * 0.1 + 0.1 + t * 0.4]))
            H.add([_push(p, OFF + 0.02) for p in c], 0.13, 0.06, _outward, taper=0.5)
    elif s == "hx_afro":
        H.cap(OFF * 0.8, front_line=0.36, back_low=-0.3, side_low=-0.05)
        _short(H, rng, 200, 0.5, curl=0.04, gravity=2.2, up=0.1, offs=(0.0, 0.04), width=(0.13, 0.18))
    elif s == "hx_mohawk":
        H.cap(OFF * 0.45, front_line=0.42, back_low=-0.2, side_low=-0.05)
        _short(H, rng, 140, 0.55, up=1.3, spike=1.0, gravity=1.0, mask=lambda r: abs(r[0]) < 0.2)
    elif s == "hx_man_bun":
        H.cap(OFF * 0.6, front_line=0.4, back_low=-0.25, side_low=0.0)
        t = (0.0, 0.5, 0.5)
        _gathered(H, rng, 100, t, offs=(-0.012, 0.0), width=(0.16, 0.21), thick=0.045)
        _bun(H, (0.0, 0.52, 0.5), 0.15, normal=(0, 0.5, 0.85))
    elif s == "hx_cornrow":
        H.cap(OFF * 0.5, front_line=0.4, back_low=-0.3, side_low=-0.05)
        for x in np.linspace(-0.5, 0.5, 7):
            a = np.array([x * 0.8, 0.9, -0.55])
            b = np.array([x * 0.9, -0.3, 0.6])
            mid = np.array([x * 1.1, 1.0, 0.3])
            path = _surface_path(a, mid, OFF + 0.035, 24)[:-1] + _surface_path(mid, b, OFF + 0.035, 24)
            _braid(H, path, r=0.04, w=0.07, nrm_fn=lambda c_: grad(np.array(c_)), cross=14.0)
    # ---------------------------------------------------------------- 염색
    elif s == "hx_ombre_pink":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 2.4, wave=0.05, fringe="side")
    elif s == "hx_secret_mint":
        H.cap(OFF * 0.8, **LONG_CAP)
        H.grp = "accent"
        for k in range(70):                                     # 안쪽 층 (귀 높이 아래에서 시작)
            az = 2 * math.pi * k / 70 + rng.uniform(-0.04, 0.04)
            if -math.cos(az) < -0.6:
                continue
            root = on_surface(np.array([math.sin(az), 0.05, -math.cos(az) * 0.9]), OFF - 0.01)
            pts = simulate(root, (math.sin(az) * 0.2, -1, -math.cos(az) * 0.2), 0.8, OFF - 0.005, steps=30, gravity=3.0)
            _clamp_neck(pts)
            H.add(pts, rng.uniform(0.13, 0.17), 0.05, _outward, taper=0.5)
        H.grp = "main"
        _flow(H, rng, 120, 1.15, part_x=0.04, offs=(0.02, 0.04))
    elif s == "hx_split_dye":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 1.6, accent_side=1, fringe="full")
    elif s == "hx_bridge_red":
        H.cap(OFF * 0.8, **LONG_CAP)
        _flow(H, rng, 120, 1.6, part_x=0.1, skip_front=True)
        _bangs(H, rng, n=16, cut=0.31, width=0.12, length=0.6, accent=lambda k, u: -0.32 < u < -0.12)
    elif s == "hx_highlight_ash":
        H.cap(OFF * 0.8, **LONG_CAP)
        _flow(H, rng, 130, 1.9, part_x=0.1, wave=0.05, accent=lambda k, r: k % 4 == 0, front_drape=True, width=(0.24, 0.32), thick=0.07, taper=0.22, offs=(0.005, 0.06))
    elif s == "hx_lavender_bob":
        H.cap(OFF * 0.8, front_line=0.3, back_low=-0.42, side_low=0.0)
        _fem_sheets(H, rng, 1.3, a0=24, ends_in=0.07, vol=0.22, fringe=None)
        _bangs(H, rng, n=16, cut=0.32, width=0.11, length=0.6, wisp=0.8)
    elif s == "hx_sunset_twin":
        H.cap(OFF * 0.8, **TIED_CAP)
        ts = [(-0.58, 0.32, 0.22), (0.58, 0.32, 0.22)]
        _gathered(H, rng, 100, ts)
        for t, sw in zip(ts, (-0.12, 0.12)):
            _tail(H, t, 1.25, n=20, spread=0.1, back=0.05, swing=sw * 2.0, rng=rng, wave=0.03)
            _tie_band(H, t, 0.08, normal=(math.copysign(1, t[0]), 0, 0.3))
        _bangs(H, rng, n=14, cut=0.32, width=0.1, wisp=1.0, length=0.56)
    elif s.startswith("hx_messy") or s in ("hx_bedhead", "hx_windswept"):
        H.cap(OFF * 0.8, front_line=0.34, back_low=-0.32, side_low=-0.1)
        if s in ("hx_messy_silver", "hx_messy_black", "hx_messy_tips"):
            H.F, H.V, H.N, H.U, H.fgrp = [], [], [], [], []
            _male_base(H, rng)
        else:
            H.F, H.V, H.N, H.U, H.fgrp = [], [], [], [], []
            kw = {"hx_messy_wolf": dict(back_y=-0.8, length=1.15),
                  "hx_bedhead": dict(up=0.5, vol=0.18),
                  "hx_messy_perm": dict(vol=0.2, up=0.2, fringe_n=10),
                  "hx_windswept": dict(sweep=1.0),
                  "hx_messy_mop": dict(fringe_y=0.32, vol=0.1, up=-0.25, fringe_n=10),
                  "hx_messy_spiky": dict(up=0.9, length=0.85),
                  "hx_messy_long": dict(side_y=-0.7, back_y=-0.95, length=1.35)}[s]
            _male_base(H, rng, **kw)
    else:
        raise KeyError(style)
    return H.meshes()


def color_texture(path, root_hex, tip_hex, t0=0.35, t1=0.85, seed=3, contrast=0.4):
    """옴브레 결 텍스처: 결(밝기) x 뿌리색 -> 끝색 그라데이션 (가닥 uv v = 뿌리 0 -> 끝 1)."""
    from PIL import Image
    import tempfile
    import os
    tmp = os.path.join(tempfile.gettempdir(), "hx_strand_%d.png" % seed)
    N.strand_texture(tmp, seed=seed, contrast=contrast)
    g = np.asarray(Image.open(tmp).convert("L"), float) / 255.0
    h = g.shape[0]
    v = np.linspace(0, 1, h)[:, None]
    m = np.clip((v - t0) / (t1 - t0), 0, 1)
    m = m * m * (3 - 2 * m)
    a = np.array([int(root_hex[i:i + 2], 16) for i in (1, 3, 5)], float) / 255.0
    b = np.array([int(tip_hex[i:i + 2], 16) for i in (1, 3, 5)], float) / 255.0
    col = a[None, None, :] * (1 - m[..., None]) + b[None, None, :] * m[..., None]
    img = np.clip(col * (g[..., None] * 1.15), 0, 1)
    Image.fromarray((img * 255).astype(np.uint8), "RGB").save(path)


def gloss_texture(path, base_hex, seed=3, hi=0.3, stripe=0.1):
    """광택 결 텍스처 (색 포함, tint 흰색으로 씀): 매끈한 굵은 결 + 정수리 쪽 밝은 하이라이트 띠 (검은 머리도 빛남)."""
    from PIL import Image, ImageFilter
    rng = np.random.default_rng(seed)
    w, h = 256, 1024
    u = np.arange(w)
    st = np.zeros(w)
    for f, a in ((13, 0.22), (23, 0.2), (41, 0.14), (67, 0.1)):
        st += a * np.sin(2 * np.pi * (u / w * f + rng.uniform(0, 1)))
    v = np.linspace(0, 1, h)[:, None]
    g = 0.82 + st[None, :] * stripe
    g = g * (0.8 + 0.2 * np.clip(v * 5, 0, 1))
    band = np.exp(-((v - 0.2 - 0.04 * np.sin(u[None, :] / w * 9 + 1)) / 0.07) ** 2)
    band += 0.25 * np.exp(-((v - 0.55 - 0.05 * np.sin(u[None, :] / w * 7)) / 0.06) ** 2)
    band *= 0.75 + 0.25 * np.sin(u[None, :] / w * 30)
    base = np.array([int(base_hex[i:i + 2], 16) for i in (1, 3, 5)], float) / 255.0
    lite = base + (np.array([1.0, 0.97, 0.92]) - base) * hi
    col = base[None, None, :] * g[..., None]
    col = col + (lite[None, None, :] - col) * np.clip(band, 0, 1)[..., None]
    img = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(0.8))
    img.save(path)
