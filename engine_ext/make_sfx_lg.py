"""43편(레벨 1만 뽑는 길드) 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

lg_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_lg.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_sfx_cl as cl  # noqa: E402
import make_sfx_hp as base  # noqa: E402
import make_sfx_jj as jj  # noqa: E402
import make_sfx_kk as kk  # noqa: E402
import make_sfx_vt as vt  # noqa: E402
import make_sfx_yr as yr  # noqa: E402
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
from make_sfx_cv import bell, bp, place  # noqa: E402
from make_sfx_hp import norm, soft_saw, thud, tone  # noqa: E402
from make_sfx_cl import bump, noise, sweep, tail  # noqa: E402
from make_sfx_mu import flutter, grains, swell, wind, wood, zeros  # noqa: E402
from make_sfx_kw import cave  # noqa: E402
from make_sfx_fk import boom  # noqa: E402
from make_sfx_jj import GLASS, SOFT, put, strings  # noqa: E402
from make_sfx_kk import clack, plop  # noqa: E402

rs = cl.rs
YARD = (0.07, 0.15, 0.26)          # 나무집 마당 울림
MOUNT = (0.21, 0.43, 0.68)         # 산에 부딪혀 돌아오는 메아리
G4, A4, B4, D5, E5, G5, A5, B5, D6, E6, G6 = (392.0, 440.0, 493.88, 587.33, 659.26, 783.99, 880.0, 987.77, 1174.66, 1318.51, 1567.98)
LEAF = (D6, G6)                    # 떡잎 두 장 = 두 음. 떡잎이 나오는 곳마다 같은 두 음


def leaves(x, at, a=0.5, gap=0.13, L=0.6):
    for k, f in enumerate(LEAF):
        q = t_(L)
        put(x, bell(q, f, 6.5, a * (1 - 0.1 * k), GLASS) + wood(q, 1100, 90, 0.12 * a), at + gap * k, 0.002, L * 0.55)


# ---------------------------------------------------------------- 길드

def stamp(d=0.5):
    """도장 쿵: 0.03초, 나무 책상이 울림"""
    x = zeros(d)
    q = t_(d - 0.03)
    put(x, jj.stamp1(q, 0.82) + boom(q, 84, 14, 3.0) * 0.5 + wood(q, 190, 20, 0.45), 0.03, 0.0012, 0.22)
    put(x, clack(t_(0.1), 460, 0.18), 0.17, 0.001, 0.05)
    return x * tail(t_(d), 0.18)


def pluck(q, f, k=7.0):
    """작은 나무 실로폰과 줄을 섞은 둥근 음"""
    return (tone(f, q) + 0.3 * tone(2 * f, q) * np.exp(-q * 6) + 0.12 * tone(3.93 * f, q) * np.exp(-q * 18)) * np.exp(-q * k) * 0.7 + wood(q, 900, 85, 0.2)


def ok(d=0.8):
    """합격: 0.02·0.13·0.24초 도 레 솔 느낌의 세 음이 밝게 오름"""
    x = zeros(d)
    for at, f, a in ((0.02, G5, 0.7), (0.13, B5, 0.75), (0.24, D6, 0.95)):
        put(x, (pluck(t_(d - at), f, 6) + bell(t_(d - at), f, 7, 0.2, GLASS)) * a, at, 0.002, 0.3)
    return cave(x, YARD, 0.12, 12) * tail(t_(d), 0.25)


def no(d=0.8):
    """탈락 뿌웅: 0.02초, 바람 빠진 나팔이 아래로 처짐"""
    x = zeros(d)
    q = t_(d - 0.03)
    u = q / q[-1]
    f = 185.0 * 2 ** (-0.62 * u ** 1.5) * (1 + 0.02 * np.sin(2 * np.pi * 9 * q) * u)
    s = lp(soft_saw(f, q, 16), 9) * (0.75 + 0.25 * np.sin(2 * np.pi * 27 * q)) + 0.35 * tone(2 * f, q)
    put(x, s * np.clip(1.1 - u, 0, 1) ** 0.6, 0.02, 0.014, 0.16)
    return x * tail(t_(d), 0.1)


def ding(d=1.2):
    """레벨업: 0.02초부터 0.07초 간격으로 다섯 음이 뛰어오르고 0.38초에 활짝"""
    x = zeros(d)
    for k, f in enumerate((G5, B5, D6, E6, G6)):
        at = 0.02 + 0.07 * k
        put(x, pluck(t_(0.4), f, 12) * 0.55 + bell(t_(0.4), f, 12, 0.25, GLASS), at, 0.0015, 0.2)
    q = t_(d - 0.38)
    for f, a in ((G4, 0.2), (D5, 0.22), (G5, 0.28), (B5, 0.22), (G6, 0.2)):
        put(x, bell(q, f, 3.6, a, SOFT), 0.38, 0.003, 0.5)
    for k in range(5):
        put(x, bell(t_(0.3), rs.choice([D6, E6, G6]) * 2, 11, 0.08, GLASS), 0.5 + 0.09 * k, 0.003, 0.15)
    return cave(x, YARD, 0.12, 10) * tail(t_(d), 0.4)


def num(d=0.3):
    """숫자 똑: 0.012초"""
    x = zeros(d)
    q = t_(d - 0.012)
    put(x, wood(q, 1050, 42, 0.8) + tone(1050 * 2 ** (0.12 * np.exp(-q * 60)), q) * np.exp(-q * 26) * 0.35, 0.012, 0.001, 0.12)
    return x * tail(t_(d), 0.1)


# ---------------------------------------------------------------- 발과 땅

def step1(L=0.26, f=220, a=1.0):
    """흙길 발소리 하나: 툭 하고 잔흙이 바스락"""
    x = zeros(L)
    q = t_(L)
    put(x, thud(q, 150, 90, 34, 40) * 0.42 + wood(q, 2 * f, 38, 0.5) + norm(bp(noise(q), 30, 8)) * np.exp(-q * 30) * 0.6, 0, 0.0015, 0.1)
    grains(x, 0.02, 0.13, 8, 0.12, 22, 6, 0.006, 0.02)
    return x * a


def step(d=0.3):
    """발소리 한 번: 0.02초"""
    x = zeros(d)
    place(x, step1(0.27), 0.02)
    return x * tail(t_(d), 0.1)


def run(d=1.6):
    """뛰기: 0.02초부터 0.19초마다 탁탁탁. 여덟 걸음"""
    x = zeros(d)
    for k in range(8):
        place(x, step1(0.2, (240, 275)[k % 2], (1.0, 0.86)[k % 2]), 0.02 + 0.19 * k)
    return x * tail(t_(d), 0.12)


def quake(d=1.8):
    """땅 울림: 0.04·0.62·1.2초 쿵, 쿵, 쿵. 뒤로 갈수록 크고 흙이 후두둑. 이어 쓸 때는 1.74초마다"""
    x = zeros(d)
    for k, at in enumerate((0.04, 0.62, 1.2)):
        q = t_(d - at)
        s = boom(q, 74, 8, 3.4) * 0.85 + thud(q, 130, 60, 16, 26) * 0.5 + norm(bp(noise(q), 60, 14)) * np.exp(-q * 13) * 0.55 + wood(q, 210, 18, 0.35)
        put(x, s * (0.7, 0.85, 1.0)[k], at, 0.003, 0.3)
        grains(x, at + 0.05, min(at + 0.45, d - 0.05), 16, 0.13, 22, 6, 0.006, 0.02)
    return cave(x, MOUNT, 0.12, 20) * tail(t_(d), 0.3)


# ---------------------------------------------------------------- 몽실이

def grow(d=1.4):
    """부우욱 커짐: 0.03초부터 풍선처럼 부풀며 낮아지고, 1.02초에 둥 하고 꽉 참"""
    x = zeros(d)
    q = t_(1.0)
    u = q / q[-1]
    f = 330 * 2 ** (-1.35 * u ** 0.9) * (1 + 0.035 * np.sin(2 * np.pi * (7 + 5 * u) * q))
    s = lp(soft_saw(f, q, 14), 10 + 8 * u.mean()) * 0.6 + tone(f, q) * 0.4 + 0.3 * tone(2 * f, q)
    s += sweep(q, 1300 * 2 ** (-1.6 * u), 0.7) * 0.35
    place(x, s * np.sin(np.pi / 2 * np.clip(u / 0.85, 0, 1)) ** 1.4 * np.clip((1 - u) / 0.05, 0, 1), 0.03)
    q = t_(d - 1.02)
    put(x, boom(q, 82, 9, 3.2) * 0.9 + thud(q, 140, 70, 18, 30) * 0.4 + norm(bp(noise(q), 50, 12)) * np.exp(-q * 18) * 0.4 + wood(q, 230, 22, 0.35), 1.02, 0.003, 0.2)
    return x * tail(t_(d), 0.2)


def shrink(d=1.2):
    """뾰로롱 작아짐: 0.02초부터 음이 재잘재잘 높아지고 0.92초에 뽁"""
    x = zeros(d)
    for k in range(11):
        at = 0.02 + 0.08 * k
        q = t_(0.13)
        f = 430 * 2 ** (0.19 * k)
        put(x, (tone(f * 2 ** (0.22 * np.clip(q / 0.07, 0, 1)), q) + 0.22 * tone(2.01 * f, q)) * np.exp(-q * 20) * (0.55 + 0.03 * k), at, 0.003, 0.06)
    plop(x, 0.92, 900, 1.0, 0.18)
    put(x, bell(t_(0.27), G6 * 1.5, 13, 0.16, GLASS), 0.94, 0.003, 0.15)
    return x * tail(t_(d), 0.14)


def poof(d=0.5):
    """퐁: 0.02초, 솜뭉치가 터지듯 폭신하게"""
    x = zeros(d)
    plop(x, 0.02, 420, 1.0, 0.18)
    q = t_(d - 0.03)
    put(x, (sweep(q, 1500 * np.exp(-q * 4) + 300, 0.9) * 0.6 + norm(bp(noise(q), 24, 7)) * 0.3) * np.exp(-q * 11), 0.03, 0.012, 0.2)
    return x * tail(t_(d), 0.16)


def squeak(d=0.5):
    """몽실이 뀨: 0.03초, 고무 인형처럼 말랑하게 휘어 오르는 합성음(목소리 아님)"""
    x = zeros(d)
    q = t_(0.36)
    u = q / q[-1]
    f = 760 * 2 ** (0.55 * np.sin(np.pi * u ** 0.8) + 0.18 * u) * (1 + 0.012 * np.sin(2 * np.pi * 19 * q))
    s = tone(f, q) + 0.35 * tone(2 * f, q) + 0.12 * tone(3 * f, q)
    put(x, s * np.sin(np.pi * u ** 0.7) ** 1.2 * 0.8, 0.03, 0.008, 0.08)
    return x * tail(t_(d), 0.1)


def tickle(d=0.8):
    """간질: 0.02초부터 깃털이 간질간질, 통통 튀는 작은 음"""
    x = zeros(d)
    for k in range(9):
        at = 0.02 + 0.078 * k
        q = t_(0.09)
        put(x, pluck(q, (B5, D6, A5, E6)[k % 4] * (1 + 0.02 * (k % 3)), 32) * (0.6 + 0.4 * (k % 2)), at, 0.002, 0.04)
        g = t_(0.06)
        place(x, norm(bp(noise(g), 12, 4)) * np.sin(np.pi * g / g[-1]) ** 2 * 0.16, at)
    return x * tail(t_(d), 0.12)


def munch(d=0.8):
    """냠냠: 0.03·0.28·0.52초, 말랑한 떡이 눌리고 쫀득하게 떨어짐(목소리 아님)"""
    x = zeros(d)
    for k, at in enumerate((0.03, 0.28, 0.52)):
        q = t_(0.18)
        u = q / q[-1]
        s = norm(bp(noise(q), 40, 12)) * np.sin(np.pi * u ** 0.7) ** 1.5 * 0.55 + tone((300 - 22 * k) * 2 ** (0.7 * np.sin(np.pi * u)), q) * np.sin(np.pi * u) ** 2 * 0.45
        put(x, s, at, 0.006, 0.06)
        plop(x, at + 0.13, 520 + 40 * k, 0.32, 0.08)
    return x * tail(t_(d), 0.08)


# ---------------------------------------------------------------- 용사와 바람

def fly(d=1.2):
    """휘이잉 날아감: 0.02초에 휙 떠서 음이 멀리 올라갔다 내려가며 작아짐"""
    x = zeros(d)
    q = t_(d - 0.02)
    u = q / q[-1]
    f = 620 * 2 ** (1.1 * np.sin(np.pi * u ** 0.75) - 0.5 * u)
    env = np.clip(q / 0.05, 0, 1) * (1 - u) ** 1.1
    place(x, (tone(f * (1 + 0.012 * np.sin(2 * np.pi * 8 * q)), q) * 0.42 + sweep(q, f * 1.3, 0.55) * 0.6) * env, 0.02)
    return x * tail(t_(d), 0.25)


def hay(d=0.6):
    """건초 풀썩: 0.04초, 폭신하게 꺼지고 지푸라기가 바스락"""
    x = zeros(d)
    q = t_(d - 0.04)
    put(x, thud(q, 105, 80, 17, 30) * 0.65 + norm(bp(noise(q), 20, 5)) * np.exp(-q * 15) * 0.8 + wood(q, 240, 30, 0.25), 0.04, 0.005, 0.25)
    grains(x, 0.05, 0.48, 60, 0.42, 9, 2.6, 0.003, 0.012)
    return x * tail(t_(d), 0.2)


def sword(d=0.6):
    """장난감 칼 챙: 0.015초, 맑고 가볍게. 0.1초에 한 번 튕김"""
    x = zeros(d)
    for at, f, a in ((0.015, 1450, 1.0), (0.1, 1720, 0.35)):
        q = t_(d - at)
        s = sum(g * tone(f * r, q) * np.exp(-q * k) for r, g, k in ((1, 0.4, 9), (1.51, 0.36, 11), (2.27, 0.26, 14), (3.14, 0.16, 19), (4.4, 0.08, 26)))
        put(x, (s + norm(bp(noise(q), 8, 2.4)) * np.exp(-q * 160) * 0.5) * a, at, 0.0007, 0.3)
    return x * tail(t_(d), 0.25)


def windy(d=4.0):
    """유채꽃 들판 바람: 포근하게 너울지고 풀이 사르르"""
    t = t_(d)
    x = wind(t, d, 460, 0.5, 0.8, 1) * 0.6 + wind(t, d, 2200, 0.35, 0.7, 2) * 0.15 + norm(lp(noise(t), 70)) * 0.1
    grains(x, 0.0, d - 0.05, 70, 0.06, 10, 3, 0.01, 0.03)
    return x * swell(t, d)


def bird(d=3.5):
    """새소리 느낌: 여린 들바람 위에 작은 새 셋. 3초마다 이어짐"""
    t = t_(d)
    x = wind(t, d, 620, 0.3, 0.7, 1) * 0.09
    for at, f, n, up, gap, a in ((0.45, 2950, 3, 0.3, 0.12, 0.6), (1.2, 2350, 5, -0.2, 0.085, 0.45), (1.85, 3300, 2, 0.5, 0.17, 0.5), (2.45, 2600, 4, 0.24, 0.1, 0.62)):
        for k in range(n):
            q = t_(gap * 0.78)
            u = q / q[-1]
            s = (tone(f * 2 ** (up * u + 0.06 * np.sin(3 * np.pi * u) + 0.03 * k), q) + 0.08 * tone(2 * f, q)) * np.sin(np.pi * u ** 0.8) ** 1.4 * a
            place(x, s, at + gap * k)
            place(x, lp(s, 9) * 0.18, at + gap * k + 0.13)
    return x * swell(t, d)


def crowd(d=1.5):
    """무리 술렁(목소리 아님): 옷자락과 발끌림이 두 번 물결침. 0.35초와 0.95초쯤 큼"""
    t = t_(d)
    env = 0.8 * np.exp(-((t - 0.35) / 0.2) ** 2) + np.exp(-((t - 0.95) / 0.24) ** 2)
    x = (sweep(t, 520 * 2 ** (0.7 * np.sin(2 * np.pi * 1.6 * t)), 0.9) * 0.6 + norm(bp(noise(t), 24, 8)) * 0.25) * env
    for at in np.sort(np.concatenate([rs.normal(0.38, 0.14, 13), rs.normal(0.98, 0.17, 17)])):
        if 0.03 < at < d - 0.2:
            q = t_(0.12)
            put(x, (thud(q, 150, 70, 34, 40) * 0.4 + norm(bp(noise(q), rs.uniform(18, 34), 7)) * np.sin(np.pi * q / q[-1]) ** 1.5) * rs.uniform(0.1, 0.28), at, 0.004, 0.05)
    return x * tail(t, 0.25)


def cloth(d=0.6):
    """보자기: 0.03초에 사락 풀리고 0.3초에 펄럭 펼쳐짐"""
    x = zeros(d)
    for at, L, f, a in ((0.02, 0.24, 900, 0.7), (0.26, 0.28, 620, 1.0)):
        q = t_(L)
        u = q / q[-1]
        s = sweep(q, f * 2 ** (0.8 * np.sin(np.pi * u)), 0.9) * 0.7 + norm(bp(noise(q), 26, 8)) * 0.4
        place(x, s * np.sin(np.pi * u ** 0.7) ** 1.5 * (0.65 + 0.35 * flutter(q, 500)) * a, at)
    return x * tail(t_(d), 0.12)


def torch(d=1.5):
    """횃불: 0.04초에 화륵 붙어 타닥타닥 탐"""
    x = zeros(d)
    q = t_(d - 0.04)
    env = np.clip(q / 0.1, 0, 1) ** 1.2 * (0.42 + 0.58 * np.exp(-np.clip(q - 0.1, 0, None) * 4))
    place(x, (sweep(q, 420 + 500 * env, 0.8) * 0.7 + norm(lp(noise(q), 55)) * 0.25) * env * (0.55 + 0.45 * flutter(q, 1300)), 0.04)
    return jj.crackle(x, 0.2, d - 0.2, 16, 0.34) * tail(t_(d), 0.35)


# ---------------------------------------------------------------- 마음

def leaf(d=0.8):
    """떡잎 반짝: 0.015초와 0.145초, 두 잎이 뿅뿅 벌어지는 두 음"""
    x = zeros(d)
    leaves(x, 0.015, 0.7, 0.13, 0.62)
    return x * tail(t_(d), 0.3)


def sad(d=0.9):
    """서운함: 0.03초와 0.33초, 나무 피리 같은 두 음이 힘없이 내려앉음"""
    x = zeros(d)
    for at, f, L, drop in ((0.03, B4, 0.3, 0.0), (0.33, G4, 0.55, 0.09)):
        q = t_(L)
        ff = f * 2 ** (-drop * (q / L) ** 2) * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * q) * np.clip(q / 0.2, 0, 1))
        put(x, (tone(ff, q) + 0.22 * tone(2 * ff, q) + 0.1 * tone(3 * ff, q) + norm(bp(noise(q), 30, 9)) * 0.03) * np.exp(-q * 2.4) * 0.7, at, 0.03, L * 0.45)
    return cave(x, YARD, 0.15, 14) * tail(t_(d), 0.2)


def think(d=0.8):
    """생각: 0.02·0.2초 톡톡, 0.42초에 아하 하고 살짝 올라감"""
    x = zeros(d)
    for at, f in ((0.02, 560), (0.2, 640)):
        put(x, wood(t_(0.18), f, 40, 0.8), at, 0.001, 0.08)
    for k, f in enumerate((E5, A5)):
        put(x, pluck(t_(0.36 - 0.08 * k), f, 9) * 0.75, 0.42 + 0.09 * k, 0.004, 0.18)
    return x * tail(t_(d), 0.14)


def truth(d=1.4):
    """반전: 0.03초 둥 하고 숨이 멎은 뒤, 0.42초에 떡잎의 두 음, 0.66초에 화음이 포근하게 열림"""
    x = zeros(d)
    q = t_(0.6)
    put(x, boom(q, 76, 7, 3.2) * 0.8 + tone(196 * (1 + 0.3 * np.exp(-q * 30)), q) * np.exp(-q * 10) * 0.3 + wood(q, 260, 26, 0.35), 0.03, 0.003, 0.25)
    leaves(x, 0.42, 0.42, 0.13, 0.7)
    q = t_(d - 0.66)
    env = np.clip(q / 0.2, 0, 1) ** 1.2 * np.exp(-q * 1.6)
    put(x, (strings(q, ((196.0, 0.13), (293.66, 0.12), (392.0, 0.1)), 20) + sum(a * tone(f, q) for f, a in ((B4, 0.14), (D5, 0.12), (G5, 0.08)))) * env, 0.66, 0.02, 0.4)
    return cave(x, MOUNT, 0.14, 14) * tail(t_(d), 0.4)


def warm(d=1.5):
    """따뜻한 울림: 사장조 화음 위에 0.1·0.36·0.62초 세 음"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4.2 * t + f)), t) for f, a in ((196.0, 0.16), (293.66, 0.17), (392.0, 0.16), (493.88, 0.13))) * bump(t, 0, d, 0.9)
    for at, f in ((0.1, D5), (0.36, G5), (0.62, B5)):
        put(x, bell(t_(d - at), f, 3.6, 0.27, SOFT), at, 0.008, 0.5)
    return x * tail(t, 0.6)


def laugh(d=1.2):
    """통통 웃는 느낌(목소리 아님): 0.02초부터 나무통이 하하하 오르내리듯 세 무리"""
    x = zeros(d)
    for t0, f, n, gap, a in ((0.02, G4, 5, 0.1, 0.95), (0.3, D5, 6, 0.082, 0.6), (0.58, 329.63, 6, 0.096, 0.85)):
        for k in range(n):
            q = t_(0.15)
            g = f * 2 ** ((3 * np.sin(np.pi * k / (n - 1)) - 0.7 * k) / 12)
            put(x, (wood(q, g, 28, 0.7) + tone(g * 2 ** (0.32 * np.clip(q / 0.04, 0, 1)), q) * np.exp(-q * 25) * 0.55) * a * (1 - 0.1 * k), t0 + gap * k, 0.0015, 0.07)
    return x * tail(t_(d), 0.12)


# ---------------------------------------------------------------- 잔치

def drumhit(L, f, a):
    q = t_(L)
    return (boom(q, f, 12, 2.2) * 0.8 + wood(q, 2.6 * f, 22, 0.4) + norm(bp(noise(q), 34, 8)) * np.exp(-q * 34) * 0.4) * a


def drum(d=1.6):
    """잔치 북: 0.02초부터 덩 덕 쿵덕 느낌의 장단, 1.22초에 크게 덩"""
    x = zeros(d)
    for at, hi, a in ((0.02, 0, 1.0), (0.32, 1, 0.6), (0.47, 1, 0.5), (0.62, 0, 0.8), (0.92, 1, 0.65), (1.07, 1, 0.55), (1.22, 0, 1.0)):
        if hi:
            q = t_(0.2)
            put(x, (wood(q, 430, 38, 0.8) + norm(bp(noise(q), 16, 4)) * np.exp(-q * 60) * 0.45) * a, at, 0.001, 0.09)
        else:
            put(x, drumhit(min(0.42, d - at), 98, a), at, 0.002, 0.18)
    return cave(x, YARD, 0.12, 12) * tail(t_(d), 0.2)


def firework(d=1.4):
    """불꽃놀이: 0.02초부터 피유웅 올라가 0.5초에 펑, 반짝이가 쏟아짐"""
    x = zeros(d)
    q = t_(0.46)
    u = q / q[-1]
    place(x, (tone(700 * 2 ** (1.3 * u), q) * 0.3 + sweep(q, 1500 * 2 ** (0.9 * u), 0.5) * 0.3) * np.sin(np.pi * u ** 0.8) ** 1.2, 0.02)
    q = t_(d - 0.5)
    put(x, boom(q, 96, 11, 2.8) * 0.75 + norm(bp(noise(q), 40, 8)) * np.exp(-q * 15) * 0.6 + wood(q, 260, 24, 0.3), 0.5, 0.002, 0.3)
    for at in np.sort(0.58 + 0.62 * rs.beta(1.2, 1.9, 34)):
        g = t_(0.1)
        put(x, norm(bp(noise(g), 9, 2.4)) * np.exp(-g * 130) * rs.uniform(0.1, 0.3) + bell(g, rs.choice([D6, G6, B5]) * 2, 34, 0.09, GLASS), at, 0.0008, 0.04)
    return cave(x, MOUNT, 0.1, 18) * tail(t_(d), 0.3)


def end(d=1.6):
    """마무리 차임: 0.02·0.17·0.32초 세 음이 내려오고 0.52초에 사장조로 앉은 뒤, 0.92초에 떡잎의 두 음"""
    x = zeros(d)
    for at, f in ((0.02, E6), (0.17, B5), (0.32, A5)):
        put(x, bell(t_(0.7), f, 6, 0.42, GLASS), at, 0.003, 0.35)
    q = t_(d - 0.52)
    for f, a in ((196.0, 0.22), (293.66, 0.2), (G4, 0.24), (B4, 0.18), (G5, 0.2)):
        put(x, bell(q, f, 3.0, a, SOFT), 0.52, 0.006, 0.5)
    leaves(x, 0.92, 0.36, 0.13, 0.52)
    return cave(x, YARD, 0.14, 10) * tail(t_(d), 0.4)


LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
LOOP3 = "이어 쓸 때 3초마다 놓기(0.5초 겹침)"
# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
ITEMS = (
    ("lg_stamp", stamp, 0.62, 0.5, 0.03, "합격·탈락 도장 쿵"),
    ("lg_ok", ok, 0.5, 0.8, 0.02, "합격. 0.24초에 가장 밝은 음"),
    ("lg_no", no, 0.52, 0.8, 0.02, "탈락 뿌웅. 바람 빠진 나팔이 처짐"),
    ("lg_ding", ding, 0.52, 1.2, 0.02, "레벨업. 0.38초에 활짝(숫자가 바뀌는 순간)"),
    ("lg_num", num, 0.48, 0.3, 0.012, "숫자 똑"),
    ("lg_whoosh", jj.whoosh, 0.45, 0.6, 0.27, "장면 전환 휙"),
    ("lg_step", step, 0.5, 0.3, 0.02, "흙길 발소리 한 번"),
    ("lg_run", run, 0.52, 1.6, 0.02, "뛰기. 0.19초 간격 여덟 걸음"),
    ("lg_quake", quake, 0.62, 1.8, 0.04, "땅 울림. 0.04·0.62·1.2초 쿵, 점점 커짐"),
    ("lg_grow", grow, 0.6, 1.4, 1.02, "몽실이가 부우욱 커짐. 1.02초에 둥 하고 꽉 참"),
    ("lg_shrink", shrink, 0.5, 1.2, 0.92, "뾰로롱 작아짐. 0.92초에 뽁"),
    ("lg_poof", poof, 0.5, 0.5, 0.02, "퐁"),
    ("lg_boing", jj.comic, 0.48, 0.5, 0.01, "띠용"),
    ("lg_fly", fly, 0.48, 1.2, 0.02, "용사가 휘이잉 날아감. lg_hay 를 이어 붙이기 좋음"),
    ("lg_hay", hay, 0.52, 0.6, 0.04, "건초 더미에 풀썩"),
    ("lg_sword", sword, 0.48, 0.6, 0.015, "장난감 칼 챙"),
    ("lg_tickle", tickle, 0.45, 0.8, 0.02, "간질간질"),
    ("lg_wind", windy, 0.42, 4.0, None, "들판 바람. " + LOOP),
    ("lg_bird", bird, 0.42, 3.5, None, "들판의 작은 새 셋. " + LOOP3),
    ("lg_cricket", lambda: jj.night(3.5), 0.4, 3.5, None, "밤벌레와 먼 바람. " + LOOP3),
    ("lg_crowd", crowd, 0.45, 1.5, 0.35, "무리 술렁(옷자락과 발끌림, 목소리 아님). 0.95초에 한 번 더"),
    ("lg_cloth", cloth, 0.45, 0.6, 0.03, "보자기를 풀고 0.3초에 펼침"),
    ("lg_munch", munch, 0.48, 0.8, 0.03, "콩떡 냠냠(0.03·0.28·0.52초, 목소리 아님)"),
    ("lg_squeak", squeak, 0.45, 0.5, 0.03, "몽실이 뀨(고무 인형 같은 합성음)"),
    ("lg_sad", sad, 0.45, 0.9, 0.03, "서운함. 두 음이 내려앉음"),
    ("lg_think", think, 0.45, 0.8, 0.02, "생각. 0.42초에 아하"),
    ("lg_truth", truth, 0.58, 1.4, 0.03, "반전. 0.03초 둥, 0.42초 떡잎의 두 음, 0.66초에 화음이 열림"),
    ("lg_heart", yr.heart, 0.52, 1.0, 0.03, "두근(0.03·0.27초)"),
    ("lg_warm", warm, 0.48, 1.5, 0.1, "따뜻한 울림"),
    ("lg_torch", torch, 0.48, 1.5, 0.04, "횃불이 화륵 붙어 탐"),
    ("lg_leaf", leaf, 0.48, 0.8, 0.015, "떡잎 반짝. 두 잎 = 두 음"),
    ("lg_ask", vt.ask, 0.45, 0.5, 0.17, "물음표. 0.17초에 갸웃 올라감"),
    ("lg_ex", vt.ex, 0.5, 0.5, 0.01, "느낌표 팟"),
    ("lg_laugh", laugh, 0.5, 1.2, 0.02, "통통 웃는 느낌(목소리 아님)"),
    ("lg_drum", drum, 0.58, 1.6, 0.02, "잔치 북 장단. 1.22초에 크게 덩"),
    ("lg_firework", firework, 0.55, 1.4, 0.5, "불꽃놀이. 0.5초에 펑"),
    ("lg_silence", vt.silence, 0.42, 3.0, None, "숨 멎는 낮은 울림"),
    ("lg_end", end, 0.52, 1.6, 0.02, "마무리 차임. 0.92초에 떡잎의 두 음"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        rs.seed(4310 + i)          # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        base.rs.seed(4310 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("lg sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
