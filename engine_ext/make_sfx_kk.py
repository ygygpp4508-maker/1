"""38편(사기꾼 사부의 진짜 제자) 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

kk_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_kk.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_sfx_cl as cl  # noqa: E402
import make_sfx_hp as base  # noqa: E402
import make_sfx_jj as jj  # noqa: E402
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
from make_sfx_cv import bell, bp, place  # noqa: E402
from make_sfx_hp import norm, soft_saw, thud, tone  # noqa: E402
from make_sfx_cl import bump, noise, sweep, tail  # noqa: E402
from make_sfx_mu import flutter, grains, swell, wood, zeros  # noqa: E402
from make_sfx_kw import cave, clink, metal  # noqa: E402
from make_sfx_fk import boom, hum, slow  # noqa: E402
from make_sfx_jj import GLASS, SOFT, put, strings  # noqa: E402

rs = cl.rs
HILL = (0.17, 0.35, 0.55)          # 산에 부딪혀 돌아오는 메아리


def plop(x, at, f, a, L=0.16, up=0.9):
    """물방울 한 알: 음이 톡 올라감"""
    q = t_(L)
    s = tone(f * (1 + up * np.clip(q / 0.045, 0, 1)), q) * np.exp(-q * 30)
    return put(x, s * a, at, 0.003, L * 0.5)


def clack(q, f, a=1.0):
    """나무가 딱: 짧고 마른 소리"""
    return (wood(q, f, 38, 0.9) + wood(q, f * 1.62, 52, 0.4) + norm(bp(noise(q), 16, 4)) * np.exp(-q * 130) * 0.4) * a


def drumhit(L, f=74.0, a=1.0):
    """큰 북: 가죽이 둥 울리고 채가 닿는 소리"""
    q = t_(L)
    s = tone(f * (1 + 0.5 * np.exp(-q * 24)), q) * np.exp(-q * 5.2) + 0.5 * tone(f * 1.59 * (1 + 0.3 * np.exp(-q * 30)), q) * np.exp(-q * 8)
    s += 0.85 * tone(f * 4.2, q) * np.exp(-q * 9) + 0.5 * tone(f * 6.1, q) * np.exp(-q * 15) + norm(bp(noise(q), 30, 7)) * np.exp(-q * 38) * 0.75
    return s * a


# ---------------------------------------------------------------- 몸과 집안일

def kick(d=0.4):
    """발차기 휙: 0.13초가 가장 큼. 옷자락이 펄럭"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.32, 0, 1) ** 1.8 * np.clip((1 - u) / 0.68, 0, 1) ** 1.9
    x = (sweep(t, 480 * 2 ** (2.0 * np.sin(np.pi * np.clip(u * 1.2, 0, 1))), 0.55) + 0.3 * sweep(t, 360 + 200 * u, 0.5)) * env
    q = t_(0.1)
    return put(x, norm(bp(noise(q), 44, 9)) * np.exp(-q * 40) * 0.5, 0.12, 0.004, 0.05)


def fall(d=0.8):
    """우당탕: 0.03·0.14·0.25초에 부딪히고 0.38초에 엉덩방아 쿵, 통이 데굴"""
    x = zeros(d)
    for at, f, a in ((0.03, 330, 0.6), (0.14, 260, 0.75), (0.25, 410, 0.65)):
        q = t_(0.2)
        put(x, clack(q, f) * a + thud(q, 120, 90, 26, 40) * a * 0.5, at)
    q = t_(d - 0.38)
    put(x, boom(q, 80, 13) * 0.75 + wood(q, 230, 22, 0.7) + norm(bp(noise(q), 40, 8)) * np.exp(-q * 24) * 0.45, 0.38, 0.002, 0.25)
    for k, at in enumerate((0.52, 0.6, 0.66, 0.71)):
        q = t_(0.08)
        put(x, clack(q, 520 - 20 * k, 0.24 - 0.045 * k), at, 0.001, 0.04)
    return x * tail(t_(d), 0.15)


def coin(d=0.4):
    """동전 톡: 0.015초에 손바닥에 닿고 여리게 한 번 더"""
    x = zeros(d)
    for at, f, a in ((0.015, 2350, 1.0), (0.095, 2620, 0.42)):
        place(x, clink(d - at, f, 0.6 * a, 15), at)
    q = t_(0.1)
    return put(x, thud(q, 190, 60, 50, 60) * 0.3, 0.015, 0.001, 0.05) * tail(t_(d), 0.2)


def wash(d=1.6):
    """빨래 비비기: 0.4초마다 쓱싹 네 번, 거품이 자글자글"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.34)
        u = q / q[-1]
        rib = 0.55 + 0.45 * np.clip(np.sin(2 * np.pi * 34 * q), 0, 1)
        s = sweep(q, (760 if k % 2 == 0 else 1050) * (1 + 0.35 * u), 0.7) * np.sin(np.pi * u ** 0.8) ** 1.3 * rib
        place(x, s * (0.95 if k % 2 == 0 else 0.75), 0.02 + 0.39 * k)
    for at in np.sort(rs.uniform(0.05, 1.42, 26)):
        plop(x, at, rs.uniform(700, 1700), rs.uniform(0.05, 0.16), 0.07)
    return x * tail(t_(d), 0.15)


def splash(d=0.7):
    """첨벙: 0.03초, 물기둥과 방울"""
    x = zeros(d)
    q = t_(d - 0.03)
    s = norm(bp(noise(q), 24, 5)) * np.exp(-q * 11) * (0.7 + 0.3 * flutter(q, 700)) * 0.8 + sweep(q, 900 * np.exp(-q * 3), 0.8) * np.exp(-q * 7) * 0.5
    s += thud(q, 130, 90, 18, 30) * 0.5 + tone(240 * (1 + 0.8 * np.clip(q / 0.09, 0, 1)), q) * np.exp(-q * 18) * 0.5
    put(x, s, 0.03, 0.004, 0.3)
    for at in np.sort(rs.uniform(0.18, 0.55, 9)):
        plop(x, at, rs.uniform(650, 1500), rs.uniform(0.12, 0.28), 0.1)
    return x * tail(t_(d), 0.25)


def bub(d=0.8):
    """보글: 거품 방울 여덟이 0.03초부터 올라옴"""
    x = zeros(d)
    for k in range(8):
        plop(x, 0.03 + 0.078 * k + rs.uniform(0, 0.02), 340 + 62 * k + rs.uniform(-40, 40), rs.uniform(0.45, 0.8), 0.15, 0.7)
    return x * tail(t_(d), 0.12)


def chop(d=0.5):
    """장작 쩍: 0.03초 도끼가 박히고 갈라짐, 0.22·0.29초에 두 쪽이 툭"""
    x = zeros(d)
    q = t_(d - 0.03)
    s = clack(q, 300, 1.0) + thud(q, 140, 110, 22, 50) * 0.8 + norm(bp(noise(q), 20, 4)) * np.exp(-q * 34) * 0.7
    put(x, s, 0.03, 0.001, 0.2)
    grains(x, 0.035, 0.15, 12, 0.35, 14, 3.5, 0.003, 0.012)
    for at, f in ((0.22, 420), (0.29, 360)):
        put(x, clack(t_(0.15), f, 0.34), at, 0.001, 0.08)
    return x * tail(t_(d), 0.12)


def well(d=1.2):
    """두레박: 0.05초부터 도르래가 삐걱삐걱, 0.62초에 물이 찰랑"""
    x = zeros(d)
    for k in range(3):
        q = t_(0.17)
        u = q / q[-1]
        s = lp(soft_saw(410 * (1 + 0.16 * np.sin(np.pi * u)) + 30 * k, q, 7), 12) * (0.6 + 0.4 * np.sin(2 * np.pi * 46 * q))
        place(x, s * np.sin(np.pi * u) ** 1.4 * 0.24, 0.05 + 0.19 * k)
    q = t_(d - 0.62)
    put(x, norm(bp(noise(q), 26, 7)) * np.exp(-q * 9) * (0.6 + 0.4 * flutter(q, 500)) * 0.6 + tone(300 * (1 + 0.7 * np.clip(q / 0.1, 0, 1)), q) * np.exp(-q * 14) * 0.5, 0.62, 0.012, 0.3)
    for at in np.sort(rs.uniform(0.74, 1.06, 7)):
        plop(x, at, rs.uniform(560, 1250), rs.uniform(0.2, 0.42), 0.12)
    return x * tail(t_(d), 0.2)


def eat(d=0.8):
    """달그락: 숟가락이 그릇에 0.02·0.17·0.42·0.53초"""
    x = zeros(d)
    for at, f, a in ((0.02, 1480, 0.9), (0.17, 1720, 0.6), (0.42, 1410, 0.8), (0.53, 1890, 0.5)):
        place(x, clink(min(0.3, d - at), f, 0.5 * a, 24), at)
        put(x, wood(t_(0.12), 640, 50, 0.45 * a), at, 0.001, 0.06)
    return x * tail(t_(d), 0.2)


def gate(d=0.8):
    """문 쾅: 0.03초에 벌컥, 문짝이 덜컹덜컹"""
    x = zeros(d)
    q = t_(d - 0.03)
    put(x, boom(q, 82, 12, 3.2) * 0.7 + clack(q, 240, 1.1) + norm(bp(noise(q), 36, 7)) * np.exp(-q * 26) * 0.6, 0.03, 0.0015, 0.3)
    for k, at in enumerate((0.2, 0.31, 0.4, 0.47)):
        put(x, clack(t_(0.14), 330 + 25 * (k % 2), 0.4 - 0.08 * k), at, 0.001, 0.07)
    return x * tail(t_(d), 0.25)


def steps(d=2.0):
    """여럿이 우르르 달려옴: 점점 크고 가까워짐. 끝(1.85초)에 멈춰 섬"""
    x = zeros(d)
    for p in range(7):
        at = 0.02 + rs.uniform(0, 0.24)
        gap = rs.uniform(0.215, 0.26)
        f = rs.uniform(95, 150)
        while at < 1.82:
            g = 0.22 + 0.78 * (at / 1.85) ** 1.4
            q = t_(0.13)
            s = thud(q, f * rs.uniform(0.95, 1.05), 70, 30, 40) * 0.8 + norm(bp(noise(q), 40, 8)) * np.exp(-q * 55) * 0.55 + wood(q, f * 3.6, 44, 0.55)
            put(x, s * g * rs.uniform(0.6, 1), at, 0.002, 0.06)
            at += gap * rs.uniform(0.94, 1.06)
    t = t_(d)
    x += norm(bp(noise(t), 60, 20)) * (t / d) ** 1.6 * 0.12
    return x * tail(t, 0.14)


def jar(d=0.6):
    """장독 뚜껑 덜그럭: 0.02초부터 점점 빨리 여섯 번"""
    x = zeros(d)
    at = 0.02
    for k in range(6):
        q = t_(0.2)
        s = sum(a * tone(f, q) * np.exp(-q * r) for f, a, r in ((612, 0.6, 30), (1010, 0.4, 36), (1630, 0.26, 44), (2480, 0.12, 60)))
        put(x, (s + norm(bp(noise(q), 14, 4)) * np.exp(-q * 160) * 0.25) * (1 - 0.13 * k) * (1.0 if k % 2 == 0 else 0.8), at, 0.001, 0.09)
        at += 0.125 * 0.82 ** k
    return x * tail(t_(d), 0.15)


def drip(d=0.5):
    """물방울 똑: 0.03초, 뒤에 작은 울림"""
    x = plop(zeros(d), 0.03, 820, 1.0, 0.2, 1.0)
    plop(x, 0.14, 1250, 0.24, 0.12)
    return cave(x, (0.09, 0.19), 0.24, 8) * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 빨래 신공과 싸움

def spin(d=1.6):
    """빨래가 도는 바람: 휭휭 점점 빨라짐(0.1초부터 다섯 바퀴), 1.35초가 가장 빠름"""
    t = t_(d)
    ph = 2 * np.pi * np.cumsum(2.4 + 2.6 * t / d) / SR
    w = (0.5 - 0.5 * np.cos(ph)) ** 1.6
    x = (sweep(t, 380 * 2 ** (1.0 * w + 0.7 * t / d), 0.6) + 0.35 * sweep(t, 900 * 2 ** (0.8 * w), 0.5)) * (0.14 + 0.86 * w) * (0.5 + 0.5 * t / d)
    x += norm(bp(noise(t), 44, 14)) * w ** 3 * 0.18
    return x * np.clip(t / 0.1, 0, 1) * tail(t, 0.18)


def wave(d=1.4):
    """물바람 쏴아: 0.4초가 가장 크고 물보라가 흩어짐"""
    t = t_(d)
    env = np.clip(t / 0.38, 0, 1) ** 1.8 * np.exp(-np.clip(t - 0.42, 0, None) * 3.4)
    x = (sweep(t, 320 * 2 ** (2.0 * np.sin(np.pi * np.clip(t / 1.0, 0, 1))), 0.85) * 0.75 + norm(bp(noise(t), 20, 4)) * 0.4 * (0.6 + 0.4 * flutter(t, 800))) * env
    q = t_(0.6)
    put(x, boom(q, 72, 10) * 0.4, 0.36, 0.02, 0.3)
    for at in np.sort(rs.uniform(0.5, 1.2, 14)):
        plop(x, at, rs.uniform(600, 1500), rs.uniform(0.06, 0.16) * (1.5 - at), 0.1)
    return x * tail(t, 0.4)


def fly(d=1.4):
    """휘리릭 날아감: 0.05초에 튕겨 올라 음이 높아졌다가 멀어짐"""
    t = t_(d)
    u = t / d
    f = 420 * 2 ** (1.7 * np.sin(np.pi * np.clip(u * 0.72, 0, 1)))
    wob = 1 + 0.06 * np.sin(2 * np.pi * np.cumsum(13 - 5 * u) / SR)
    env = np.clip(t / 0.05, 0, 1) * (1 - u) ** 1.5
    x = (tone(f * wob, t) * 0.55 + 0.16 * tone(2 * f * wob, t)) * env + sweep(t, f * 1.6, 0.5) * env * (0.55 + 0.45 * np.sin(2 * np.pi * 11 * t) ** 2) * 0.5
    q = t_(0.25)
    return put(x, boom(q, 90, 20) * 0.5, 0.03, 0.003, 0.12) * tail(t, 0.3)


def star(d=0.9):
    """하늘 저 멀리 반짝: 0.02초 작게 뿅, 0.13초에 맑은 별"""
    x = zeros(d)
    q = t_(0.12)
    put(x, tone(700 * 2 ** (1.4 * np.clip(q / 0.08, 0, 1)), q) * np.exp(-q * 16) * 0.35, 0.02, 0.004, 0.05)
    for at, f, a in ((0.13, 2093.0, 0.55), (0.2, 2637.02, 0.34), (0.27, 3135.96, 0.2)):
        q = t_(d - at)
        put(x, bell(q, f, 5.5, a, GLASS) * (1 + 0.3 * np.sin(2 * np.pi * 8 * q)), at, 0.003, 0.35)
    return x * tail(t_(d), 0.4)


def slash(d=0.6):
    """내려치기 쐐액: 0.2초가 가장 크고 쇠처럼 여린 울림"""
    t = t_(d)
    env = np.clip(t / 0.19, 0, 1) ** 2.4 * np.exp(-np.clip(t - 0.2, 0, None) * 12)
    x = (sweep(t, 2600 * 2 ** (-1.9 * np.clip(t / 0.32, 0, 1)), 0.6) + 0.5 * sweep(t, 700 - 600 * t, 0.7)) * env
    q = t_(d - 0.2)
    put(x, (bell(q, 1567.98, 9, 0.2, GLASS) + bell(q, 2349.32, 11, 0.12, GLASS)), 0.2, 0.006, 0.25)
    return x * tail(t, 0.2)


def crack(d=2.0):
    """산이 쩍: 0.05초 크게 갈라지고, 0.3~1.6초 돌이 굴러 내림"""
    x = zeros(d)
    for at, a, f in ((0.05, 1.0, 190), (0.13, 0.65, 240), (0.24, 0.5, 170), (0.42, 0.35, 215)):
        q = t_(0.4)
        put(x, (norm(bp(noise(q), 24, 4)) * np.exp(-q * 30) + clack(q, f, 0.9)) * a, at, 0.0015, 0.2)
    q = t_(d - 0.05)
    s = boom(q, 52, 3.2, 3.6) * 0.75 + norm(bp(noise(q), 90, 16)) * np.exp(-q * 1.7) * np.clip(q / 0.25, 0, 1) * (0.55 + 0.45 * flutter(q, 1300)) * 0.6
    put(x, s, 0.05, 0.003, 0.7)
    for at in np.sort(rs.uniform(0.35, 1.6, 22)):
        q = t_(0.12)
        put(x, (thud(q, rs.uniform(120, 220), 60, 34, 40) + wood(q, rs.uniform(300, 700), 50, 0.5)) * rs.uniform(0.1, 0.34) * (1.9 - at), at, 0.002, 0.06)
    return cave(x, HILL, 0.2, 16) * tail(t_(d), 0.6)


def rumble(d=2.0):
    """땅 울림: 0.15초부터 우르르, 0.9초쯤 가장 크고 돌멩이가 달그락"""
    t = t_(d)
    env = bump(t, 0, d, 0.8)
    x = (norm(lp(noise(t), 170)) * 0.7 + norm(bp(noise(t), 90, 24)) * 0.55) * (0.6 + 0.4 * flutter(t, 1700)) * env
    x += hum(t, ((58, 0.3), (87, 0.25), (174, 0.16))) * env * (0.75 + 0.25 * np.sin(2 * np.pi * 9 * t))
    for at in np.sort(rs.uniform(0.3, 1.6, 20)):
        put(x, clack(t_(0.08), rs.uniform(480, 900), rs.uniform(0.08, 0.2)), at, 0.001, 0.04)
    return x * tail(t, 0.35)


def boom_(d=1.2):
    """콰앙: 0.02초, 가장 큰 충격. 산울림이 돌아옴"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = boom(q, 50, 4.8, 3.8) + norm(bp(noise(q), 44, 6)) * np.exp(-q * 13) * 0.95 + wood(q, 320, 15, 0.55) + tone(520 * 2 ** (-1.7 * np.clip(q / 0.16, 0, 1)), q) * np.exp(-q * 14) * 0.35
    put(x, s, 0.02, 0.002, 0.5)
    return cave(x, HILL, 0.24, 14) * tail(t_(d), 0.45)


def hit(d=0.5):
    """퍽: 0.02초, 통통한 만화 충격"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = boom(q, 90, 15, 3.0) + norm(bp(noise(q), 28, 5)) * np.exp(-q * 36) * 0.75 + tone(470 * 2 ** (-1.5 * np.clip(q / 0.11, 0, 1)), q) * np.exp(-q * 19) * 0.45
    return put(x, s, 0.02, 0.0015, 0.25) * tail(t_(d), 0.2)


def block(d=0.6):
    """탁 막음: 0.02초 마른 손바닥 소리, 바람이 양옆으로 갈라짐"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = clack(q, 520, 0.9) + norm(bp(noise(q), 18, 4)) * np.exp(-q * 60) * 0.9 + thud(q, 150, 80, 20, 40) * 0.6
    put(x, s, 0.02, 0.001, 0.2)
    q = t_(0.42)
    u = q / q[-1]
    place(x, sweep(q, 1500 * 2 ** (-1.2 * u), 0.8) * np.sin(np.pi * u ** 0.45) ** 1.6 * 0.3, 0.06)
    return x * tail(t_(d), 0.22)


def shake(d=2.0):
    """다리 덜덜: 무릎이 1초에 열두 번 달달달. 2초마다 놓으면 끊김 없이 이어짐"""
    x = zeros(d)
    for k in range(24):
        q = t_(0.07)
        s = clack(q, 540 if k % 2 == 0 else 455, 0.8) + thud(q, 160, 60, 44, 50) * 0.35
        put(x, s * (0.82 + 0.18 * np.sin(2 * np.pi * k / 12)) * rs.uniform(0.92, 1), 0.006 + k / 12, 0.001, 0.03)
    return x


# ---------------------------------------------------------------- 결투장

def drum(d=1.4):
    """큰 북 두둥: 0.02초 두, 0.2초에 크게 둥"""
    x = zeros(d)
    put(x, drumhit(0.5, 84, 0.6), 0.02, 0.002, 0.25)
    put(x, drumhit(d - 0.2, 72, 1.0), 0.2, 0.002, 0.6)
    return cave(x, HILL, 0.16, 14) * tail(t_(d), 0.5)


def gong(d=2.0):
    """징: 0.02초에 치고 0.15초쯤 활짝 퍼지며 음이 살짝 휨"""
    x = zeros(d)
    q = t_(d - 0.02)
    f0 = 176.0 * (1 + 0.035 * np.exp(-q * 3))
    s = zeros(d - 0.02)
    for r, a, k, up in ((1, 0.55, 1.3, 0), (1.47, 0.34, 1.6, 0.03), (2.09, 0.4, 1.8, 0.05), (2.74, 0.28, 2.2, 0.08), (3.46, 0.22, 2.6, 0.1), (4.31, 0.16, 3.2, 0.12), (5.83, 0.1, 4.2, 0.14)):
        g = np.clip(q / up, 0, 1) if up else 1
        s = s + a * tone(f0 * r, q) * np.exp(-q * k) * g * (1 + 0.12 * np.sin(2 * np.pi * (3.1 + r) * q))
    s += norm(bp(noise(q), 60, 16)) * np.exp(-q * 30) * 0.3
    put(x, s, 0.02, 0.003, 1.0)
    return x * tail(t_(d), 0.9)


def crowd(d=3.0):
    """관중의 술렁임: 목소리 없이 움직임과 바람 같은 소음, 멀리 박수 몇 번. 2.5초마다 놓으면 이어짐"""
    t = t_(d)
    x = norm(bp(noise(t), 62, 20)) * 0.5 * (0.75 + 0.25 * slow(t, 2)) + norm(bp(noise(t), 26, 10)) * 0.2 * (0.7 + 0.3 * slow(t, 3, 1.1))
    x *= 0.8 + 0.2 * flutter(t, 2600)
    for at in rs.uniform(0.02, d - 0.12, 60):
        q = t_(0.06)
        put(x, norm(bp(noise(q), rs.uniform(24, 40), 8)) * np.exp(-q * 90) * rs.uniform(0.08, 0.26), at, 0.001, 0.03)
    return x * swell(t, d)


def cheer(d=2.4):
    """박수와 북: 0.03초 북 둥, 박수가 확 일어남. 북은 0.03·0.6·1.17·1.45초"""
    x = zeros(d)
    t = t_(d)
    dens = lambda u: 0.35 + 0.65 * min(1, u / 0.35)
    for at in np.sort(rs.uniform(0.03, d - 0.12, 420)):
        q = t_(0.05)
        k = rs.uniform(16, 34)
        put(x, norm(bp(noise(q), k, k / 3.4)) * np.exp(-q * rs.uniform(90, 160)) * rs.uniform(0.14, 0.5) * dens(at), at, 0.0008, 0.02)
    x *= np.clip((d - t) / 0.7, 0, 1) ** 0.8
    for at, a in ((0.03, 0.6), (0.6, 0.48), (1.17, 0.45), (1.45, 0.65)):
        put(x, drumhit(0.6, 78, a), at, 0.002, 0.3)
    return x * tail(t, 0.4)


# ---------------------------------------------------------------- 편지와 분위기

def morn(d=1.0):
    """아침 종 댕: 0.02초, 맑고 작은 종"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = bell(q, 880, 4.2, 0.6, ((1, 1), (2.0, 0.3), (2.76, 0.16), (4.1, 0.06))) + wood(q, 1200, 90, 0.14)
    put(x, s, 0.02, 0.0015, 0.45)
    return x * tail(t_(d), 0.45)


LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
ITEMS = (
    ("kk_kick", kick, 0.48, 0.4, 0.13, "발차기 휙(4번 줄)"),
    ("kk_fall", fall, 0.6, 0.8, 0.38, "우당탕 넘어짐. 0.03초부터 부딪히고 0.38초에 엉덩방아"),
    ("kk_coin", coin, 0.45, 0.4, 0.015, "동전 톡. 세 닢이면 간격을 두고 세 번"),
    ("kk_wash", wash, 0.48, 1.6, 0.02, "빨래 비비기 쓱싹 네 번(0.39초 간격)"),
    ("kk_splash", splash, 0.52, 0.7, 0.03, "첨벙"),
    ("kk_bub", bub, 0.45, 0.8, 0.03, "거품 보글"),
    ("kk_chop", chop, 0.6, 0.5, 0.03, "장작 쩍. 0.22·0.29초에 두 쪽이 떨어짐"),
    ("kk_well", well, 0.48, 1.2, 0.62, "두레박 삐걱, 0.62초에 물이 찰랑"),
    ("kk_eat", eat, 0.45, 0.8, 0.02, "숟가락 달그락(0.02·0.17·0.42·0.53초)"),
    ("kk_gate", gate, 0.6, 0.8, 0.03, "문 쾅, 덜컹덜컹"),
    ("kk_steps", steps, 0.55, 2.0, 1.85, "여럿이 달려옴. 점점 커져 1.85초에 멈춤"),
    ("kk_jar", jar, 0.48, 0.6, 0.02, "장독 뚜껑 덜그럭"),
    ("kk_drip", drip, 0.45, 0.5, 0.03, "젖은 빨래의 물방울 똑"),
    ("kk_whoosh", jj.whoosh, 0.45, 0.6, 0.27, "장면 전환 휙"),
    ("kk_spin", spin, 0.52, 1.6, 1.35, "빨래가 도는 바람. 점점 빨라져 1.35초가 가장 빠름"),
    ("kk_wave", wave, 0.58, 1.4, 0.4, "물바람 쏴아"),
    ("kk_fly", fly, 0.5, 1.4, 0.05, "휘리릭 날아가 멀어짐"),
    ("kk_star", star, 0.45, 0.9, 0.13, "하늘 멀리 반짝 뿅"),
    ("kk_slash", slash, 0.55, 0.6, 0.2, "내려치기 쐐액"),
    ("kk_crack", crack, 0.62, 2.0, 0.05, "산이 쩍 갈라지고 돌이 굴러 내림"),
    ("kk_rumble", rumble, 0.52, 2.0, 0.9, "땅 울림. 0.9초쯤 가장 큼"),
    ("kk_boom", boom_, 0.65, 1.2, 0.02, "콰앙"),
    ("kk_hit", hit, 0.6, 0.5, 0.02, "퍽"),
    ("kk_block", block, 0.58, 0.6, 0.02, "주먹을 탁 막음"),
    ("kk_shake", shake, 0.42, 2.0, 0.01, "다리 덜덜. 2초마다 놓으면 이어짐"),
    ("kk_letter", jj.page, 0.42, 0.4, 0.15, "종이 사락"),
    ("kk_stamp", lambda: jj.stamp(0.3), 0.52, 0.3, 0.015, "호랑이 발 도장 쿵"),
    ("kk_drum", drum, 0.6, 1.4, 0.2, "큰 북 두둥. 0.2초가 큰 둥"),
    ("kk_gong", gong, 0.52, 2.0, 0.02, "징"),
    ("kk_crowd", crowd, 0.42, 3.0, None, "관중의 술렁임(목소리 없음). 2.5초마다 놓으면 이어짐"),
    ("kk_cheer", cheer, 0.55, 2.4, 0.03, "박수와 북(북은 0.03·0.6·1.17·1.45초)"),
    ("kk_night", jj.night, 0.4, 4.0, None, "밤 풀벌레. " + LOOP),
    ("kk_birds", jj.birds, 0.4, 4.0, None, "산새. " + LOOP),
    ("kk_wind", jj.wind_, 0.42, 4.0, None, "산바람. " + LOOP),
    ("kk_morn", morn, 0.45, 1.0, 0.02, "아침 종 댕"),
    ("kk_tear", jj.tear, 0.45, 0.7, 0.26, "눈물 톡. 0.26초에 닿음"),
    ("kk_warm", jj.warm, 0.48, 1.5, 0.1, "따뜻한 울림"),
    ("kk_comic", jj.comic, 0.45, 0.5, 0.01, "띠용"),
    ("kk_fail", jj.fail, 0.48, 0.8, 0.02, "실망한 두 음(0.02·0.3초)"),
    ("kk_pop", jj.pop, 0.48, 0.2, 0.01, "뽁"),
    ("kk_ding", jj.ding, 0.45, 0.5, 0.01, "띵"),
    ("kk_stinger", jj.stinger, 0.55, 1.2, 0.02, "긴장되는 짧은 현"),
    ("kk_truth", jj.truth, 0.5, 1.2, 0.36, "깨달음. 콩닥 뒤 0.36초에 맑은 음"),
    ("kk_rise", jj.rise, 0.55, 2.5, 2.35, "차오르는 긴장. 2.35초에 가장 크고 뚝"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        rs.seed(3890 + i)          # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        base.rs.seed(3890 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("kk sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
