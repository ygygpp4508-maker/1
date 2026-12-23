# -*- coding: utf-8 -*-
"""ud_sky: 30편 구름 위 하늘 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음). 바닥 없음.

- 인물과 드래곤은 (0, 0, 6) 근처에서 +y 를 봄. 구름이 지나가는 24프레임 반복.
- ud_sky_day: 구름이 -y 쪽으로 24프레임에 72 만큼 지나감. 비어 있는 통로 |x| < 22, z -4..19 (y 전체).
- ud_sky_up: 구름이 아래(-z)로 24프레임에 72 만큼 지나감. 비어 있는 통로 |x| < 20, y -16..32 (z 전체).
- 멀리 떠 있는 섬은 멈춰 있음. 구름은 그림자를 만들지 않음.
"""
import math
import random

import ud_kitb as K

L = 72.0


def build(rng, lk):
    up = lk.get("ud") == "up"
    rng = random.Random(3002)
    me = [K.cloud_mesh("ud_s_cl%d" % i, rng, K.cloud_mat(i % 2), 7 + i % 2) for i in range(5)]
    low = [K.cloud_mesh("ud_s_lo%d" % i, rng, K.cloud_mat(2), 7 + i % 2) for i in range(3)]
    tile = []                                                       # (가로, 세로, 흐름 자리 0..L, 크기)
    if up:
        ring = [(-36, -4), (37, 6), (-31, 24), (33, -18), (-14, -32), (12, -36), (-44, -30), (46, -34), (0, -58), (-26, -56), (28, -60), (-60, 0), (62, 14), (-34, 48), (32, 50), (8, 56), (-14, 62)]
        for k, (x, y) in enumerate(ring):
            r = max(5.0, min(11.0, 0.24 * math.hypot(x, y - 4) + rng.uniform(-1, 1)))
            if abs(x) < 20:                                         # 앞뒤 구름: 통로 y -16..32 밖
                r = min(r, (abs(y + 16) if y < 0 else y - 32) / 1.3)
            else:
                r = min(r, max(5.0, (abs(x) - 20) / 1.5))
            tile.append((x, y, (k * 0.381966 % 1.0) * L, r))
        for x, y in ((-96, -90), (90, -110), (-40, -130), (30, -150), (-120, 30), (124, 20), (-60, 130), (70, 120)):
            tile.append((x, y, rng.uniform(0, L), rng.uniform(17, 24)))
    else:
        ring = [(-34, 4), (35, 12), (-33, -9), (36, -8), (-13, -17), (12, -19), (0, -27), (-26, -24), (27, -26), (-52, -14), (54, -10), (-17, 31), (15, 33), (-46, 22), (48, 26), (2, 44), (-62, 6), (66, 10)]
        for k, (x, z) in enumerate(ring):
            r = max(5.0, min(11.0, 0.22 * math.hypot(x, z - 7) + rng.uniform(-0.8, 0.8)))
            if abs(x) < 22:                                         # 위아래 구름: 통로 z -4..19 밖
                r = min(r, ((-4 - z) if z < 0 else (z - 19)) / 1.02)
            else:
                r = min(r, max(6.0, (abs(x) - 22) / 1.42))
            tile.append((x, z, (k * 0.381966 % 1.0) * L, r))
        for x, z in ((-110, -30), (104, -34), (-120, 40), (118, 52), (-60, 66), (56, 74)):
            tile.append((x, z, rng.uniform(0, L), rng.uniform(16, 23)))
    k0, k1 = (-5, 5) if not up else (-4, 5)
    for i, (a, b, c, r) in enumerate(tile):
        yaw = rng.uniform(-0.35, 0.35)
        s = (r, r * 0.95, r * 0.8)
        for k in range(k0, k1 + 1):
            if up:
                K.stream(me[i % 5], (a, b, c - L * 0.5), s, yaw, 2, L, k, k0, k1)
            else:
                K.stream(me[i % 5], (a, c - L * 0.5, b), s, yaw, 1, L, k, k0, k1)
    # ---------------- 아래 구름바다
    if up:                                                          # 이미 뚫고 나온 구름: 멀리 아래에 멈춰 있음
        for k in range(110):
            a, d = k * 2.399963, 26.0 * math.sqrt(k + 1.5)
            s = 26.0 + 0.05 * d
            K.put(low[k % 3], (d * math.cos(a), d * math.sin(a), -150.0 - 0.2 * s), (s, s, s * 0.62), a)
    else:
        l2 = 48.0
        for i, x in enumerate(range(-240, 241, 40)):
            for j in range(2):
                r = rng.uniform(23, 30)
                yaw, y0 = rng.uniform(-0.4, 0.4), 24.0 * j + rng.uniform(-6, 6)
                for k in range(-8, 6):
                    K.stream(low[(i + j) % 3], (x + 14.0 * j, y0, -58.0 + rng.uniform(-0.01, 0.01) - 0.2 * r), (r, r, r * 0.62), yaw, 1, l2, k, -8, 5)
    # ---------------- 멀리 떠 있는 섬
    if up:
        spots = ((-74, -300, -50, 3.4), (88, -330, -10, 3.8), (-190, -160, -40, 3.8), (190, -120, -60, 3.8), (-60, 300, -40, 3.6), (70, 320, -10, 3.8))
    else:
        spots = ((74, -270, 26, 3.4), (-66, -300, 44, 3.8), (6, -400, 4, 4.0), (190, -220, 60, 4.4), (-200, -200, 14, 4.0), (-230, 20, 30, 4.0), (220, 40, 20, 4.0), (-70, 280, 30, 3.6), (74, 310, 46, 3.8))
    for k, (x, y, z, q) in enumerate(spots):
        K.islet("ud_s_is%d" % k, x, y, z, q, rng, k)
    K.K.front_fill("#f0f7ff", 0.55)
