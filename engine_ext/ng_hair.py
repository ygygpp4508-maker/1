# -*- coding: utf-8 -*-
"""9편부터: 머릿결이 살아 있는 현실감 있는 헤어 (각진 블록 머리 대신).

머리(로블록스 머리: 둥근 원통, 중심 0, ±0.6, 앞 -z, 위 +y) 둘레에 머리 가닥 묶음(클럼프)을 수십 개 깐다.
가닥마다 정수리/가르마에서 출발해 '중력 + 머리 표면 충돌' 로 흘러내리게 시뮬레이션 -> 매끈한 곡면 리본 메시
(부드러운 법선) + 결 텍스처(가닥 줄무늬, 빛 받는 띠, 뿌리 쪽 어둡게). 묶은 머리는 가닥이 묶는 점으로 모였다가 꼬리로 내려옴.

hair(style, seed) -> dict(verts, normals, uvs, faces)  (make_cast 액세서리 형식, 머리 부위 좌표)
strand_texture(path)  -> 결 텍스처 png (색은 tint 로 곱함)
"""
import math
import random

import numpy as np

R_HEAD, H_HEAD, E_HEAD = 0.6, 0.6, 0.24


def sdf_head(p):
    """둥근 원통 머리 (반지름 0.6, 높이 ±0.6, 모서리 반경 E)."""
    x, y, z = p
    q = np.array([math.hypot(x, z) - R_HEAD + E_HEAD, abs(y) - H_HEAD + E_HEAD])
    return float(np.linalg.norm(np.maximum(q, 0.0)) + min(max(q[0], q[1]), 0.0) - E_HEAD)


def grad(p, e=1e-3):
    g = np.array([sdf_head(p + np.array(d)) - sdf_head(p - np.array(d)) for d in ((e, 0, 0), (0, e, 0), (0, 0, e))])
    n = np.linalg.norm(g)
    return g / n if n > 1e-9 else np.array([0, 1.0, 0])


def on_surface(dirv, off):
    """방향 dirv 로 머리 중심에서 나가서 sdf == off 인 점."""
    d = np.array(dirv, float)
    d /= np.linalg.norm(d)
    lo, hi = 0.0, 2.0
    for _ in range(40):
        m = (lo + hi) / 2
        if sdf_head(d * m) < off:
            lo = m
        else:
            hi = m
    return d * hi


def simulate(root, v0, length, off, steps=60, gravity=1.6, tie=None, neck_out=0.0, drag=0.86, stiff=0.0):
    """가닥 중심선: root 에서 v0 방향으로 출발, 중력으로 처지며 머리 표면(sdf >= off)을 따라 흐름.
    tie: 묶는 점 (있으면 그 점으로 끌려감). 반환: 점 목록."""
    pts = [np.array(root, float)]
    p = np.array(root, float)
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
        v = v * drag + g * ds * (1 - stiff)
        v /= max(1e-6, np.linalg.norm(v))
        p = p + v * ds
        s = sdf_head(p)
        if s < off:                               # 표면 밖으로 밀어냄 + 안쪽 속도 제거
            n = grad(p)
            p = p + n * (off - s)
            vn = np.dot(v, n)
            if vn < 0:
                v = v - n * vn
        if neck_out and p[1] < -0.45:            # 목/어깨 뒤로 살짝 퍼짐
            p[2] = max(p[2], 0.25 + neck_out)
        pts.append(p.copy())
    return pts


def ribbon(center, width, thick, normal_fn, taper=0.35, flip=False, u0=0.0, uw=1.0):
    """중심선 -> 납작한 타원 단면 튜브 (앞뒤 면 + 옆). 단면 꼭짓점 8개."""
    n = len(center)
    ring = 8
    verts, norms, uvs = [], [], []
    for i, c in enumerate(center):
        t = (center[min(n - 1, i + 1)] - center[max(0, i - 1)])
        t /= max(1e-6, np.linalg.norm(t))
        nn = normal_fn(c)
        nn = nn - t * np.dot(nn, t)
        nn /= max(1e-6, np.linalg.norm(nn))
        b = np.cross(t, nn)
        s = i / (n - 1)
        w = width * (1.0 - taper * s ** 1.6) * (0.7 + 0.3 * min(1, s * 6))      # 뿌리 살짝 좁게, 끝 가늘게
        th = thick * (1.0 - 0.5 * s)
        for k in range(ring):
            a = 2 * math.pi * k / ring
            off = b * math.cos(a) * w / 2 + nn * math.sin(a) * th / 2
            verts.append(c + off)
            nv = b * math.cos(a) / max(w, 1e-3) + nn * math.sin(a) / max(th, 1e-3)
            nv = nv / max(1e-6, np.linalg.norm(nv))
            nv = nv * 0.35 + nn * 0.65                    # 바깥쪽 위주로 부드럽게 (가닥 사이 경계가 덜 보이게)
            norms.append(nv / np.linalg.norm(nv))
            uvs.append((u0 + uw * (0.5 + 0.5 * math.cos(a)), s))
    faces = []
    for i in range(n - 1):
        for k in range(ring):
            a, b2 = i * ring + k, i * ring + (k + 1) % ring
            c2, d = (i + 1) * ring + (k + 1) % ring, (i + 1) * ring + k
            faces += [[a, d, c2], [a, c2, b2]]
    return verts, norms, uvs, faces


class Hair:
    def __init__(self, seed=1):
        self.rng = random.Random(seed)
        self.V, self.N, self.U, self.F = [], [], [], []

    def add(self, center, width, thick, normal_fn, taper=0.35):
        u0 = self.rng.uniform(0, 0.7)
        v, n, u, f = ribbon(center, width, thick, normal_fn, taper, u0=u0, uw=0.3)
        o = len(self.V)
        self.V += [list(map(float, x)) for x in v]
        self.N += [list(map(float, x)) for x in n]
        self.U += [list(map(float, x)) for x in u]
        self.F += [[a + o, b + o, c + o] for a, b, c in f]
        self._close(o, len(v) // 8, center, normal_fn, thick)

    def _close(self, o, n, center, normal_fn, thick):
        """가닥 양 끝 구멍을 살짝 볼록한 뚜껑으로 막음 (속이 비쳐 검은 점으로 보이던 것, 22편)."""
        for i, j, th in ((0, 1, thick), (n - 1, n - 2, thick * 0.5)):
            t = np.asarray(center[i], float) - np.asarray(center[j], float)
            t /= max(1e-6, np.linalg.norm(t))
            ring = np.array(self.V[o + i * 8:o + i * 8 + 8])
            mid = ring.mean(0) + t * th * 0.35
            nn = normal_fn(center[i]) * 0.8 + t * 0.35
            m = len(self.V)
            self.V.append(list(map(float, mid)))
            self.N.append(list(map(float, nn / np.linalg.norm(nn))))
            uv = np.array(self.U[o + i * 8:o + i * 8 + 8]).mean(0)
            self.U.append(list(map(float, uv)))
            for k in range(8):
                p, q = o + i * 8 + k, o + i * 8 + (k + 1) % 8
                g = np.cross(np.array(self.V[q]) - self.V[p], mid - np.array(self.V[p]))
                self.F.append([p, q, m] if np.dot(g, t) > 0 else [q, p, m])

    def cap(self, off=0.035, front_line=0.32, back_low=-0.35, side_low=-0.05):
        """두피를 덮는 얇은 바탕 껍질. 머리선은 방향에 따라 부드럽게: 앞(얼굴)은 이마선, 옆은 귀 높이, 뒤는 목덜미."""
        nu, nv = 48, 20

        def limit(az):                                  # az: 0 = 얼굴 앞, pi = 뒤
            a = abs((az + math.pi) % (2 * math.pi) - math.pi)
            def ss(x, e0, e1):
                u = min(1, max(0, (x - e0) / (e1 - e0)))
                return u * u * (3 - 2 * u)
            y = front_line + (side_low - front_line) * ss(a, math.radians(38), math.radians(80))
            return y + (back_low - side_low) * ss(a, math.radians(95), math.radians(150))

        grid = {}
        for i in range(nu + 1):
            az = 2 * math.pi * i / nu
            lim = limit(az)
            pmax = 0.05
            for k in range(1, 121):                     # 이 방향에서 머리선까지의 각
                pol = math.pi * k / 120
                d = np.array([math.sin(pol) * math.sin(az), math.cos(pol), -math.sin(pol) * math.cos(az)])
                if on_surface(d, off)[1] < lim:
                    break
                pmax = pol
            for j in range(nv + 1):
                pol = pmax * j / nv
                d = np.array([math.sin(pol) * math.sin(az), math.cos(pol), -math.sin(pol) * math.cos(az)])
                p = on_surface(d, off * (1 - 0.5 * (j / nv) ** 4))
                grid[(i, j)] = len(self.V)
                self.V.append(list(map(float, p)))
                self.N.append(list(map(float, grad(p))))
                self.U.append([i / nu, 0.3 * j / nv])
        for j in range(nv):
            for i in range(nu):
                a, b, c, d = grid[(i, j)], grid[(i + 1, j)], grid[(i + 1, j + 1)], grid[(i, j + 1)]
                self.F += [[a, b, c], [a, c, d]]

    def mesh(self):
        return dict(verts=[[round(v, 4) for v in p] for p in self.V], normals=self.N,
                    uvs=[[round(a, 4), round(b, 4)] for a, b in self.U], faces=self.F)


def _outward(c):
    g = grad(np.array(c))
    h = np.array([c[0], 0.0, c[2]])
    if np.linalg.norm(h) > 1e-6 and c[1] < -0.2:            # 늘어진 부분: 수평으로 바깥
        g = g * 0.3 + h / np.linalg.norm(h) * 0.7
    return g / np.linalg.norm(g)


def hair(style, seed=1):
    """style: long_tied (낮게 묶은 긴 생머리 + 잔머리), bob_kid (짧은 남자아이 머리, 결 있게),
    wave_tied (어깨 아래 웨이브를 대충 묶음), thin_old (숱 적은 흰머리), short_man, bun_woman, long_down(풀어 내린 젖은 머리)."""
    H = Hair(seed)
    rng = H.rng
    off = 0.045
    part_x = 0.06                                              # 가르마 (왼쪽으로 살짝)
    if style in ("long_tied", "wave_tied", "long_down", "bun_woman"):
        H.cap(off * 0.8, front_line=0.3, back_low=-0.4, side_low=0.0)
        tie = None
        if style == "long_tied":
            tie = (0.0, -0.42, 0.62)                            # 목 뒤 낮게
        if style == "wave_tied":
            tie = (0.0, -0.2, 0.64)
        if style == "bun_woman":
            tie = (0.0, 0.1, 0.66)
        n = 64
        for k in range(n):
            # 가르마에서 양쪽으로: 각도 az (0 = 앞, 180 = 뒤)
            side = 1 if k % 2 else -1
            az = math.radians(rng.uniform(8, 178)) * side
            d = np.array([math.sin(az) * 0.32 + part_x, 0.95, -math.cos(az) * 0.32])
            root = on_surface(d, off)
            # 출발 방향: 가르마에서 멀어지며 아래로 (앞쪽 가닥은 얼굴을 비켜 옆/뒤로 넘김)
            fl = np.array([math.sin(az), -0.15, -math.cos(az)])
            if -math.cos(az) < -0.2:                            # 앞머리 쪽 출발: 이마선을 따라 옆-뒤로 넘김
                fl = np.array([math.copysign(0.7, math.sin(az) or 1), -0.6, 0.45])
            L = {"long_tied": 1.5, "wave_tied": 1.25, "long_down": 2.4, "bun_woman": 1.0}[style] * rng.uniform(0.92, 1.05)
            pts = simulate(root, fl, L, off + rng.uniform(0.0, 0.03), steps=48, tie=tie)
            if style == "wave_tied" or style == "long_down":
                for i, p in enumerate(pts):                     # 웨이브 / 젖어서 뭉친 결
                    s = i / len(pts)
                    amp = (0.035 if style == "wave_tied" else 0.015) * s
                    p += np.array([math.sin(s * 14 + k) * amp, 0, math.cos(s * 14 + k) * amp * 0.5])
            H.add(pts, rng.uniform(0.2, 0.3), 0.07, _outward, taper=0.3 if tie else 0.55)
        if tie is not None:
            t = np.array(tie)
            if style == "bun_woman":                           # 쪽 (둥근 뭉치) + 비녀는 따로
                for k in range(14):
                    a = 2 * math.pi * k / 14
                    c = [t + np.array([math.cos(a + s * 5) * 0.16 * (1 - s * 0.4), math.sin(a + s * 5) * 0.14,
                                       0.1 + s * 0.08]) for s in np.linspace(0, 1, 14)]
                    H.add(c, 0.13, 0.08, lambda c_: np.array([0, 0, 1.0]), taper=0.5)
            else:                                              # 묶은 꼬리 (등으로 늘어짐)
                tl = 1.4 if style == "long_tied" else 0.8
                for k in range(16):
                    a = 2 * math.pi * k / 16
                    st = t + np.array([math.cos(a) * 0.06, math.sin(a) * 0.05, 0.02])
                    c = []
                    for s in np.linspace(0, 1, 30):
                        spread = 0.06 + 0.1 * s
                        c.append(st + np.array([math.cos(a) * spread * 0.9 + math.sin(s * 4 + k) * 0.01,
                                                -tl * s, 0.06 + 0.05 * math.sin(a) * s + 0.12 * s]))
                    H.add(c, 0.12, 0.06, lambda c_: np.array([0, 0, 1.0]), taper=0.6)
                # 머리끈
                for k in range(10):
                    a = 2 * math.pi * k / 10
                    c = [t + np.array([math.cos(a + s * 0.7) * 0.09, math.sin(a + s * 0.7) * 0.08, 0.04]) for s in np.linspace(0, 1, 5)]
                    H.add(c, 0.05, 0.05, lambda c_: np.array([0, 0, 1.0]), taper=0.0)
        # 잔머리 (얼굴 옆으로 흘러내린 가는 가닥) + 이마 가장자리 결
        for sx in (-1, 1):
            for j in range(1):
                root = on_surface(np.array([sx * 0.62, 0.42, -0.5]), off)
                pts = simulate(root, (sx * 0.2, -1, 0.0), 0.5, off + 0.005, steps=20, gravity=2.0)
                H.add(pts, 0.05, 0.02, _outward, taper=0.8)
    elif style in ("bob_kid", "short_man", "thin_old"):
        H.cap(off * (0.6 if style == "thin_old" else 0.8), front_line=0.42 if style != "bob_kid" else 0.3,
              back_low=-0.3 if style == "bob_kid" else -0.2)
        n = 48 if style != "thin_old" else 30
        whorl = np.array([0.05, 0.62, 0.3])                    # 가마 (정수리 뒤)
        for k in range(n):
            az = 2 * math.pi * k / n + rng.uniform(-0.08, 0.08)
            d = np.array([math.sin(az) * 0.25, 1.0, -math.cos(az) * 0.25 + 0.25])
            root = on_surface(d, off)
            fl = root - on_surface(whorl, off)
            fl[1] = -0.2
            L = {"bob_kid": 0.95, "short_man": 0.6, "thin_old": 0.55}[style] * rng.uniform(0.9, 1.05)
            back = root[2] > 0.0
            if back:
                L *= 1.15
            front = -root[2] > 0.2
            if front and style == "bob_kid":                    # 앞머리: 이마 위로 내려오되 눈썹 위에서 멈춤
                L = 0.62
                fl = np.array([fl[0] * 0.3, -0.2, -1.0])
            pts = simulate(root, fl, L, off + rng.uniform(0.0, 0.02), steps=30, gravity=3.2 if style != "short_man" else 1.6, drag=0.7)
            if front:                                           # 앞머리는 눈썹 위 (y 0.3 근처)에서 끝
                cut = 0.31 + rng.uniform(-0.012, 0.012)
                pts = [p for p in pts if p[1] > cut or -p[2] < 0.4] or pts[:2]
            # 끝을 살짝 튀게 (아이 머리 부스스)
            if len(pts) >= 3:
                H.add(pts, (0.15 if front else rng.uniform(0.18, 0.26)) * (0.7 if style == "thin_old" else 1.0), 0.06, _outward,
                      taper=0.85 if front else 0.6)
    return H.mesh()


def strand_texture(path, w=256, h=1024, seed=3, sheen=True, contrast=0.6):
    """흰 바탕 결 텍스처 (색은 액세서리 tint 로 곱해짐): 세로 가닥 줄무늬 + 빛 띠 + 뿌리 쪽 어둡게."""
    from PIL import Image, ImageFilter
    rng = np.random.default_rng(seed)
    u = np.arange(w)
    stripes = np.zeros(w)
    for f, a in ((3, 0.25), (9, 0.18), (23, 0.14), (61, 0.1), (140, 0.07)):
        stripes += a * np.sin(2 * np.pi * (u / w * f + rng.uniform(0, 1)))
    stripes += rng.normal(0, 0.07, w)
    img = np.ones((h, w)) * 0.78 + stripes[None, :] * contrast
    v = np.linspace(0, 1, h)[:, None]
    img *= 0.72 + 0.28 * np.clip(v * 6, 0, 1)                  # 뿌리 쪽 어둡게
    img *= 1.0 - 0.15 * np.clip((v - 0.85) * 6, 0, 1)
    if sheen:                                                 # 빛 받는 띠 (가닥마다 조금씩 어긋남)
        band = np.exp(-((v - 0.22 - 0.03 * np.sin(u[None, :] / w * 12)) / 0.05) ** 2)
        img += band * (0.35 + 0.2 * np.sin(u[None, :] / w * 40))
    img = np.clip(img, 0, 1.25) / 1.25
    im = Image.fromarray((img * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.6)).convert("RGB")
    im.save(path)
