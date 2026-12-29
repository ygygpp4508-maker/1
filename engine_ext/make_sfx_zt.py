"""42편(답을 다 아는데 0점 맞는 아이) 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

zt_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_zt.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_sfx_cl as cl  # noqa: E402
import make_sfx_hp as base  # noqa: E402
import make_sfx_jj as jj  # noqa: E402
import make_sfx_vt as vt  # noqa: E402
import make_sfx_yr as yr  # noqa: E402
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
from make_sfx_cv import bell, bp, place  # noqa: E402
from make_sfx_hp import norm, soft_saw, thud, tone  # noqa: E402
from make_sfx_cl import bump, noise, sweep, tail  # noqa: E402
from make_sfx_mu import flutter, grains, swell, wind, wood, zeros  # noqa: E402
from make_sfx_kw import cave  # noqa: E402
from make_sfx_fk import boom, slow  # noqa: E402
from make_sfx_jj import GLASS, SOFT, put, strings  # noqa: E402
from make_sfx_kk import clack, plop  # noqa: E402

rs = cl.rs
HALL = (0.12, 0.25, 0.4)           # 높은 돌탑 울림
# 다장조 다섯 음: 편지의 다섯 글자(zt_pop1~5). 같은 다섯 음이 zt_code 와 zt_end 에서 돌아옴
FIVE = (523.25, 587.33, 659.26, 783.99, 880.0)
STAR = 2093.0                      # 누나의 별: 늘 같은 음


# ---------------------------------------------------------------- 채점과 시험지

def stamp(d=0.4):
    """도장 쿵: 0.03초, 책상이 울림"""
    x = zeros(d)
    q = t_(d - 0.03)
    put(x, jj.stamp1(q, 0.9) + boom(q, 78, 15, 3.0) * 0.5, 0.03, 0.0012, 0.18)
    return x * tail(t_(d), 0.14)


def slash(d=0.4):
    """빨간 빗금 쓱: 0.03초부터 그어져 0.2초에 끝"""
    x = zeros(d)
    q = t_(0.2)
    u = q / q[-1]
    s = sweep(q, 1500 * 2 ** (1.0 * u), 0.6) * 0.7 + norm(bp(noise(q), 11, 3.4)) * 0.5
    place(x, s * u ** 0.5 * np.clip((1 - u) / 0.16, 0, 1) * (0.7 + 0.3 * flutter(q, 200)), 0.02)
    put(x, wood(t_(0.09), 760, 70, 0.4), 0.205, 0.001, 0.04)
    return x * tail(t_(d), 0.12)


def starnote(x, at, a=0.6, L=0.38):
    q = t_(L)
    put(x, bell(q, STAR, 10, a, GLASS) + 0.35 * tone(STAR * 1.5, q) * np.exp(-q * 16) * a + wood(q, 1300, 90, 0.25 * a), at, 0.0015, L * 0.5)


def star(d=0.4):
    """별 톡: 0.015초. 누나의 표시, 늘 같은 음(높은 도)"""
    x = zeros(d)
    starnote(x, 0.015, 0.7, 0.37)
    return x * tail(t_(d), 0.15)


def pencil(d=1.2):
    """사각사각: 0.03초부터 짧은 획 일곱"""
    x = zeros(d)
    for k, (at, L) in enumerate(((0.03, 0.11), (0.17, 0.09), (0.3, 0.16), (0.52, 0.1), (0.65, 0.09), (0.78, 0.17), (1.0, 0.12))):
        q = t_(L)
        u = q / q[-1]
        s = norm(bp(noise(q), 11, 3.4)) * (0.55 + 0.45 * flutter(q, 160)) + sweep(q, 2400 * 2 ** ((0.4, -0.3)[k % 2] * u), 0.5) * 0.4
        place(x, s * np.sin(np.pi * u ** 0.7) ** 1.3 * rs.uniform(0.75, 1), at)
        put(x, wood(t_(0.05), 960, 95, 0.22), at, 0.001, 0.025)
    return x * tail(t_(d), 0.08)


def paper(d=0.6):
    """종이 펄럭: 0.12초와 0.32초에 두 번 나부낌"""
    x = zeros(d)
    for at, L, f, a in ((0.02, 0.22, 900, 1.0), (0.24, 0.24, 1200, 0.75)):
        q = t_(L)
        u = q / q[-1]
        s = sweep(q, f * 2 ** (0.9 * np.sin(np.pi * u)), 0.9) * (0.5 + 0.5 * np.sin(2 * np.pi * 26 * q) ** 2) + norm(bp(noise(q), 22, 6)) * 0.35
        place(x, s * np.sin(np.pi * u ** 0.8) ** 1.5 * a, at)
    grains(x, 0.05, 0.5, 26, 0.3, 14, 3.4, 0.005, 0.016)
    return x * tail(t_(d), 0.12)


def letter(d=0.6):
    """편지: 0.03초 사락 펼쳐지고 0.24초에 맑은 음 하나"""
    x = zeros(d)
    place(x, jj.page(0.4) * 0.8, 0.0)
    for f, a in ((783.99, 0.34), (1174.66, 0.2)):
        put(x, bell(t_(d - 0.24), f, 6, a, GLASS), 0.24, 0.006, 0.25)
    return x * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 다섯 글자와 암호

def popnote(q, f, a=1.0):
    """글자 하나가 통 튀어나옴: 둥근 음이 살짝 미끄러져 오름"""
    ff = f * 2 ** (-0.5 * np.exp(-q * 70))
    return ((tone(ff, q) + 0.25 * tone(2 * ff, q)) * np.exp(-q * 13) * 0.8 + bell(q, 2 * f, 16, 0.22, GLASS) + wood(q, 700, 80, 0.3)) * a


def pop(k):
    def f(d=0.3):
        x = zeros(d)
        put(x, popnote(t_(d - 0.012), FIVE[k]), 0.012, 0.002, 0.16)
        return x * tail(t_(d), 0.1)
    return f


def code(d=1.4):
    """암호 풀림: 0.03초부터 0.1초마다 자물쇠 톱니처럼 톡톡 다섯 음이 맞물리고 0.66초에 활짝"""
    x = zeros(d)
    for k, f in enumerate(FIVE):
        at = 0.03 + 0.11 * k
        put(x, popnote(t_(0.22), f, 0.6) + vt.snap(0.22, 1500 + 90 * k, 90, 0.25), at, 0.001, 0.12)
    q = t_(d - 0.66)
    s = sum(bell(q, f, 3.6, a, SOFT) for f, a in ((261.63, 0.3), (523.25, 0.32), (659.26, 0.26), (783.99, 0.24), (1046.5, 0.22)))
    put(x, s + clack(q, 520, 0.25), 0.66, 0.004, 0.5)
    starnote(x, 0.84, 0.32, 0.5)
    return cave(x, HALL, 0.16, 10) * tail(t_(d), 0.45)


# ---------------------------------------------------------------- 승강기와 문

def ding(d=0.8):
    """승강기 띵: 0.01초"""
    x = zeros(d)
    q = t_(d - 0.01)
    put(x, bell(q, 1318.51, 4.6, 0.6, GLASS) + bell(q, 1975.53, 6, 0.2, GLASS) + wood(q, 1000, 90, 0.12), 0.01, 0.002, 0.4)
    return cave(x, HALL, 0.14, 8) * tail(t_(d), 0.3)


def lift_go(d=1.8):
    """승강기 올라감: 음이 차츰 오르며 부드럽게 우웅, 0.05초 덜컹, 금빛 반짝임"""
    t = t_(d)
    u = t / d
    f = 98 * 2 ** (1.0 * u)
    env = np.clip(t / 0.25, 0, 1) * np.clip((d - t) / 0.5, 0, 1)
    x = (lp(soft_saw(f, t, 12), 14) * 0.5 + tone(2 * f, t) * 0.32 + tone(3 * f, t) * 0.18) * env * (0.85 + 0.15 * np.sin(2 * np.pi * 11 * t))
    x += sweep(t, 500 * 2 ** (1.6 * u), 0.7) * env * 0.2
    put(x, clack(t_(0.2), 300, 0.7) + thud(t_(0.2), 110, 70, 22, 40) * 0.5, 0.05, 0.002, 0.1)
    for k, fq in enumerate(FIVE):
        put(x, bell(t_(0.5), 2 * fq, 8, 0.13, GLASS), 0.4 + 0.22 * k, 0.004, 0.25)
    return x * tail(t, 0.4)


def door(d=0.9):
    """문 스르륵: 0.03초부터 미끄러져 0.72초에 툭 멎음"""
    x = zeros(d)
    q = t_(0.7)
    u = q / q[-1]
    s = sweep(q, 520 * 2 ** (0.6 * np.sin(np.pi * u)), 0.7) * 0.7 + norm(bp(noise(q), 40, 14)) * 0.25 * (0.6 + 0.4 * flutter(q, 700))
    s += tone(196 * (1 + 0.06 * np.sin(np.pi * u)), q) * 0.12
    place(x, s * np.sin(np.pi * u ** 0.8) ** 0.9, 0.02)
    put(x, clack(t_(0.17), 340, 0.75) + thud(t_(0.17), 130, 70, 26, 40) * 0.4, 0.72, 0.002, 0.08)
    return x * tail(t_(d), 0.1)


def open_(d=1.4):
    """큰 둥근 문 열림: 0.03초 걸쇠 철컥, 0.18초부터 무겁게 돌아가 0.85초에 쿵, 따뜻한 빛"""
    x = zeros(d)
    put(x, vt.snap(0.2, 900, 40, 0.7) + clack(t_(0.2), 420, 0.5), 0.03, 0.001, 0.1)
    q = t_(0.7)
    u = q / q[-1]
    s = sweep(q, 300 + 260 * u, 0.7) * 0.5 + lp(soft_saw(82 * (1 + 0.25 * u), q, 14), 16) * 0.35 * (0.7 + 0.3 * np.sin(2 * np.pi * 17 * q))
    place(x, s * np.sin(np.pi * u ** 0.7) ** 1.1, 0.16)
    q = t_(d - 0.85)
    put(x, boom(q, 86, 11, 3.0) * 0.6 + vt.steel(q, 330, 1.3) * 0.35 + clack(q, 300, 0.5), 0.85, 0.002, 0.3)
    q = t_(d - 0.4)
    env = np.sin(np.pi * np.clip(q / q[-1], 0, 1)) ** 1.2
    place(x, sum(a * tone(f, q) for f, a in ((261.63, 0.1), (392.0, 0.1), (523.25, 0.09), (659.26, 0.07))) * env, 0.4)
    return cave(x, HALL, 0.18, 10) * tail(t_(d), 0.35)


# ---------------------------------------------------------------- 하늘과 생각

def wind_(d=4.0):
    """구름 위 바람: 높고 가벼움, 먼 풍경이 아주 여리게"""
    t = t_(d)
    x = wind(t, d, 620, 0.45, 0.8, 1) * 0.55 + wind(t, d, 1900, 0.35, 0.6, 2) * 0.14 + norm(lp(noise(t), 70)) * 0.08
    for at, f, a in ((0.9, 1567.98, 0.045), (2.2, 2093.0, 0.04), (2.75, 1760.0, 0.03)):
        put(x, bell(t_(0.7), f, 6, a, GLASS), at, 0.02, 0.4)
    return x * swell(t, d)


def think(d=0.8):
    """생각: 0.02·0.17·0.32초 톡톡톡, 0.5초에 궁금하게 올라감"""
    x = zeros(d)
    for k, at in enumerate((0.02, 0.17, 0.32)):
        put(x, wood(t_(0.16), 620 + 50 * k, 44, 0.75), at, 0.001, 0.07)
    q = t_(0.3)
    f = 587.33 * 2 ** (0.32 * np.clip(q / 0.14, 0, 1) ** 1.4)
    put(x, (tone(f, q) + 0.25 * tone(2 * f, q)) * np.exp(-q * 9) * 0.6, 0.5, 0.008, 0.15)
    return x * tail(t_(d), 0.12)


def tick(d=2.0):
    """째깍: 0.02초부터 0.5초마다 째·깍·째·깍"""
    return vt.tick(4.0)[:int(d * SR)]


def alarm(d=0.7):
    """들킴: 0.015초에 화들짝 튀어 오르고 0.16초에 긴장한 두 음이 떨림"""
    x = zeros(d)
    q = t_(0.2)
    put(x, clack(q, 520, 0.8) + tone(500 * 2 ** (1.1 * np.clip(q / 0.09, 0, 1)), q) * np.exp(-q * 14) * 0.5, 0.015, 0.0015, 0.08)
    q = t_(d - 0.16)
    s = strings(q, ((622.25, 0.24), (880.0, 0.2), (311.13, 0.2)), 11) * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * q) ** 2)
    put(x, s * np.exp(-q * 4.2), 0.16, 0.008, 0.25)
    return x * tail(t_(d), 0.2)


def truth(d=1.4):
    """반전: 0.03초 둥 하고 숨이 멎은 뒤, 0.4초에 누나의 별 음, 0.6초에 화음이 밝게 열림"""
    x = zeros(d)
    q = t_(0.6)
    put(x, boom(q, 72, 7, 3.2) * 0.8 + tone(293.66 * (1 + 0.3 * np.exp(-q * 30)), q) * np.exp(-q * 11) * 0.3 + wood(q, 270, 26, 0.35), 0.03, 0.003, 0.25)
    starnote(x, 0.4, 0.5, 0.6)
    q = t_(d - 0.6)
    env = np.clip(q / 0.18, 0, 1) ** 1.2 * np.exp(-q * 1.7)
    put(x, (strings(q, ((220.0, 0.14), (261.63, 0.14), (392.0, 0.1)), 20) + sum(a * tone(f, q) for f, a in ((523.25, 0.14), (659.26, 0.12)))) * env, 0.6, 0.02, 0.4)
    return cave(x, HALL, 0.2, 9) * tail(t_(d), 0.45)


# ---------------------------------------------------------------- 기계

def gear(x, at, f, a):
    """톱니 하나 딸깍"""
    q = t_(0.09)
    put(x, wood(q, f, 60, 0.7 * a) + vt.steel(q, f * 1.9, 5) * 0.22 * a, at, 0.001, 0.045)


def machine(d=4.0):
    """기계 웅웅: 둥근 주전자 같은 낮은 웅웅과 김 새는 숨에 톱니가 0.25초마다 딸깍. 3.5초 주기로 이어짐"""
    t = t_(d)
    P = 2 * np.pi / 3.5
    x = lp(soft_saw(385 / 3.5 * (1 + 0.004 * np.sin(4 * P * t)), t, 16), 11) * 0.3 * (0.8 + 0.2 * np.sin(4 * P * t))
    rum = norm(bp(noise(t), 90, 26)) * (0.65 + 0.35 * np.sin(14 * P * t))
    x += norm(rum) * 0.13 + norm(bp(noise(t), 26, 9)) * 0.05 * (0.5 + 0.5 * np.sin(2 * P * t)) ** 2
    y = zeros(d)
    for k in range(16):
        at = 0.02 + 0.25 * k
        if at < d - 0.1:
            gear(y, at, (520, 640, 560, 720)[k % 2 + 2 * (k % 14 // 7)], 0.7 if k % 2 == 0 else 0.48)
            put(y, norm(bp(noise(t_(0.05)), 18, 5)) * np.exp(-t_(0.05) * 110) * 0.3, at + 0.03, 0.001, 0.02)
    return (x + y) * swell(t, d) ** 2         # 되풀이되는 소리라 제곱 페이드로 이어야 크기가 고름


def quiet(d=1.2):
    """기계 멈칫: 웅웅이 느려지며 처지고 0.62초에 딸깍, 정적 뒤 0.95초에 작게 끽"""
    t = t_(d)
    u = np.clip(t / 0.62, 0, 1)
    f = 165 * 2 ** (-1.1 * u ** 1.6)
    x = (tone(f, t) * 0.4 + tone(2 * f, t) * 0.34 + tone(3 * f, t) * 0.2 + lp(soft_saw(f, t, 12), 18) * 0.25) * np.clip((0.64 - t) / 0.12, 0, 1) * np.clip(t / 0.02, 0, 1)
    for at in (0.05, 0.15, 0.28, 0.45):
        gear(x, at, 600 - 300 * at, 0.6)
    put(x, clack(t_(0.18), 360, 0.9), 0.62, 0.001, 0.09)
    q = t_(0.14)
    put(x, tone(980 * 2 ** (0.25 * np.sin(np.pi * q / q[-1])), q) * np.sin(np.pi * q / q[-1]) ** 1.5 * 0.22, 0.95, 0.01, 0.05)
    return x * tail(t, 0.12)


def brass(q, fs, a=1.0, br=9):
    s = sum(lp(soft_saw(f * (1 + 0.003 * np.sin(2 * np.pi * 5.5 * q) * np.clip(q / 0.3, 0, 1)), q, 12), br) for f in fs) / len(fs) ** 0.7
    return s * (0.55 + 0.45 * np.clip(q / 0.05, 0, 1)) * a


def horn(d=0.7):
    """기계 나팔 뿌우: 0.02초, 바보스럽게 살짝 꺾이는 한 음"""
    x = zeros(d)
    q = t_(d - 0.02)
    f = 233.08 * 2 ** (-0.28 * np.exp(-q * 16) + 0.05 * np.sin(2 * np.pi * 6 * q) * np.clip(q / 0.3, 0, 1) - 0.25 * np.clip((q - 0.46) / 0.2, 0, 1) ** 1.5)
    s = lp(soft_saw(f, q, 14), 8) + 0.5 * lp(soft_saw(2 * f, q, 8), 7) + 0.3 * tone(f, q)
    put(x, s * np.clip(1.15 - q / 0.7, 0, 1), 0.02, 0.018, 0.16)
    return x * tail(t_(d), 0.12)


def steam(d=0.9):
    """김 치이익: 0.1초쯤 가장 큼, 뚜껑이 달각"""
    x = vt.steam(d)
    for at in (0.05, 0.2, 0.33):
        put(x, clack(t_(0.08), 700, 0.22), at, 0.001, 0.04)
    return x


# ---------------------------------------------------------------- 고구마와 무리

def sweet(d=0.4):
    """고구마 통: 0.02초, 속이 빈 통 소리가 둥글게 튀어 오름. 0.2초에 작게 한 번 더"""
    x = zeros(d)
    for at, f0, a in ((0.02, 300, 1.0), (0.2, 430, 0.42)):
        q = t_(0.2)
        f = f0 * 2 ** (0.9 * np.clip(q / 0.05, 0, 1))
        put(x, (tone(f, q) * np.exp(-q * 18) * 0.8 + 0.25 * tone(2 * f, q) * np.exp(-q * 26) + wood(q, 520, 60, 0.35)) * a, at, 0.0015, 0.09)
    return x * tail(t_(d), 0.1)


def clap(d=1.6):
    """무리 박수: 0.02초부터 와르르, 0.9초부터 잦아듦. 손바닥 사이의 공기가 저마다 1000~3200Hz 에서 짧게 울림"""
    x = zeros(d + 0.4)
    q = t_(0.06)
    for i in range(90):
        at, f = rs.uniform(0, d), 1000 * 3.2 ** rs.uniform(0, 1)
        nz = noise(q)
        r = np.exp(-q * f * rs.uniform(0.8, 1.6)) * np.sin(2 * np.pi * f * q)
        s = norm(np.convolve(nz * np.exp(-q * 400), r)[:len(q)]) + 0.6 * norm(bp(nz, 14, 4)) * np.exp(-q * 220)
        put(x, s * (rs.uniform(0.45, 0.75) if i < 14 else rs.uniform(0.12, 0.4)), at if i else 0.02, 0.0004, 0.03)
    q = t_(0.7)                                # 광장의 번짐
    ir = lp(noise(q) * np.exp(-q * 10), 4)
    n = len(x) + len(q)
    wet = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir / np.sqrt((ir ** 2).sum()), n), n)[:len(x)]
    t = t_(d)
    return (x + 0.6 * wet)[:len(t)] * np.clip((d - t) / 0.75, 0, 1) ** 0.8 * tail(t, 0.15)


def laugh(d=1.2):
    """무리가 웃는 느낌(목소리 아님): 나무통과 방울이 통통통 오르내림. 0.02초부터"""
    x = zeros(d)
    for t0, f, n, gap, a in ((0.02, 392.0, 6, 0.095, 0.9), (0.2, 523.25, 6, 0.085, 0.6), (0.52, 329.63, 6, 0.1, 0.8)):
        for k in range(n):
            q = t_(0.15)
            g = f * 2 ** ((2.5 * np.sin(np.pi * k / (n - 1)) - k * 0.6) / 12)
            s = wood(q, g, 30, 0.7) + tone(g * 2 ** (0.3 * np.clip(q / 0.04, 0, 1)), q) * np.exp(-q * 26) * 0.5
            put(x, s * a * (1 - 0.1 * k), t0 + gap * k, 0.0015, 0.07)
    return x * tail(t_(d), 0.15)


def run(d=1.6):
    """아이들 발소리: 0.02초부터 여럿이 타다다닥 달려 나옴"""
    x = zeros(d)
    for _ in range(6):
        at, gap, f, a = rs.uniform(0.0, 0.22), rs.uniform(0.15, 0.2), rs.uniform(260, 420), rs.uniform(0.45, 1)
        k = 0
        while at < d - 0.16:
            q = t_(0.13)
            s = wood(q, f * (1, 1.12)[k % 2], 40, 0.7) + thud(q, 140, 80, 32, 50) * 0.45 + norm(bp(noise(q), 24, 7)) * np.exp(-q * 90) * 0.25
            put(x, s * a * np.sin(np.pi * np.clip((at + 0.25) / (d + 0.2), 0, 1)) ** 0.7, at + 0.02, 0.0015, 0.06)
            at += gap * rs.uniform(0.93, 1.07)
            k += 1
    return cave(x, HALL, 0.12, 12) * tail(t_(d), 0.25)


def fanfare(d=1.6):
    """임금님 나팔: 0.02·0.2·0.32·0.44초 빰 빠바밤, 0.62초에 활짝 (직접 지은 다섯 음, 다장조)"""
    x = zeros(d)
    G, C, E, G2 = 392.0, 523.25, 659.26, 783.99
    for at, L, fs, a in ((0.02, 0.17, (G / 2, G), 0.8), (0.2, 0.11, (G / 2, G), 0.65), (0.32, 0.11, (C / 2, C), 0.72), (0.44, 0.17, (E / 2, E), 0.85), (0.62, 0.94, (C / 2, G, C, G2), 1.0)):
        q = t_(L)
        put(x, (brass(q, fs) + thud(q, 110, 60, 14, 30) * 0.25) * np.exp(-q * 1.3) * a, at, 0.012, L * 0.4)
    return cave(x, HALL, 0.18, 12) * tail(t_(d), 0.4)


def end(d=1.6):
    """마무리 차임: 다섯 글자의 음이 거꾸로 내려와(0.02초부터) 0.62초에 다장조로 앉고 0.95초에 별 톡"""
    x = zeros(d)
    for k, f in enumerate(FIVE[::-1][:4]):
        put(x, bell(t_(0.7), 2 * f, 6, 0.34, GLASS), 0.02 + 0.14 * k, 0.003, 0.35)
    q = t_(d - 0.62)
    for f, a in ((261.63, 0.24), (392.0, 0.2), (523.25, 0.26), (659.26, 0.16), (1046.5, 0.16)):
        put(x, bell(q, f, 3.2, a, SOFT), 0.62, 0.006, 0.5)
    starnote(x, 0.95, 0.4, 0.55)
    return cave(x, HALL, 0.15, 8) * tail(t_(d), 0.45)


LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
ITEMS = (
    ("zt_stamp", stamp, 0.62, 0.4, 0.03, "0점 도장 쿵"),
    ("zt_slash", slash, 0.48, 0.4, 0.03, "빨간 빗금 쓱. 0.2초에 끝나니 별(zt_star)을 바로 이어 붙이기 좋음"),
    ("zt_star", star, 0.5, 0.4, 0.015, "누나의 별 톡. 늘 같은 음(높은 도)"),
    ("zt_pencil", pencil, 0.42, 1.2, 0.03, "연필 사각사각"),
    ("zt_paper", paper, 0.45, 0.6, 0.12, "시험지 펄럭"),
    ("zt_lift_ding", ding, 0.5, 0.8, 0.01, "승강기 띵"),
    ("zt_lift_go", lift_go, 0.5, 1.8, 0.05, "승강기 올라감. 음이 차츰 오름"),
    ("zt_door", door, 0.48, 0.9, 0.72, "승강기 문 스르륵. 0.72초에 툭 멎음"),
    ("zt_clap", clap, 0.5, 1.6, 0.02, "무리 박수"),
    ("zt_wind", wind_, 0.42, 4.0, None, "구름 위 바람. " + LOOP),
    ("zt_letter", letter, 0.45, 0.6, 0.03, "편지가 펼쳐짐. 0.24초에 맑은 음"),
    ("zt_pop1", pop(0), 0.52, 0.3, 0.012, "글자 '만' (도)"),
    ("zt_pop2", pop(1), 0.52, 0.3, 0.012, "글자 '점' (레)"),
    ("zt_pop3", pop(2), 0.52, 0.3, 0.012, "글자 '맞' (미)"),
    ("zt_pop4", pop(3), 0.52, 0.3, 0.012, "글자 '지' (솔)"),
    ("zt_pop5", pop(4), 0.52, 0.3, 0.012, "글자 '마' (라)"),
    ("zt_truth", truth, 0.58, 1.4, 0.03, "반전. 0.03초 둥, 0.4초 별 음, 0.6초에 화음이 열림"),
    ("zt_think", think, 0.45, 0.8, 0.02, "생각. 톡톡톡 뒤 0.5초에 궁금하게 올라감"),
    ("zt_tick", tick, 0.45, 2.0, 0.02, "째깍(0.5초 간격 네 번). 2초마다 겹치지 않게 놓으면 이어짐"),
    ("zt_alarm", alarm, 0.55, 0.7, 0.015, "들킴"),
    ("zt_machine", machine, 0.45, 4.0, None, "기계 웅웅과 톱니. " + LOOP),
    ("zt_quiet", quiet, 0.5, 1.2, 0.62, "기계 멈칫. 웅웅이 처지다 0.62초 딸깍, 0.95초에 작게 끽"),
    ("zt_horn", horn, 0.52, 0.7, 0.02, "기계 나팔 뿌우"),
    ("zt_boing", jj.comic, 0.48, 0.5, 0.01, "띠용"),
    ("zt_sweet", sweet, 0.55, 0.4, 0.02, "고구마·수박 통"),
    ("zt_gasp", yr.gasp, 0.45, 0.8, 0.25, "무리 술렁(바람과 옷자락, 목소리 아님)"),
    ("zt_laugh", laugh, 0.5, 1.2, 0.02, "무리 웃는 느낌의 통통 소리(목소리 아님)"),
    ("zt_steam", steam, 0.45, 0.9, 0.1, "기계 김 치이익"),
    ("zt_open", open_, 0.58, 1.4, 0.85, "기계 배의 큰 문 열림. 0.03초 철컥, 0.85초에 활짝 쿵"),
    ("zt_run", run, 0.52, 1.6, 0.02, "아이들이 달려 나오는 발소리"),
    ("zt_heart", yr.heart, 0.52, 1.0, 0.03, "두근(0.03·0.27초)"),
    ("zt_warm", jj.warm, 0.48, 1.5, 0.1, "따뜻한 울림"),
    ("zt_code", code, 0.52, 1.4, 0.03, "암호 풀림. 다섯 음이 0.11초마다 맞물리고 0.66초에 활짝"),
    ("zt_ask", vt.ask, 0.45, 0.5, 0.17, "물음표. 0.17초에 갸웃 올라감"),
    ("zt_ex", vt.ex, 0.5, 0.5, 0.01, "느낌표 팟"),
    ("zt_whoosh", jj.whoosh, 0.45, 0.6, 0.27, "장면 전환 휙"),
    ("zt_fanfare", fanfare, 0.55, 1.6, 0.02, "임금님 나팔. 0.62초에 활짝"),
    ("zt_stomp", yr.stomp, 0.6, 0.5, 0.02, "발 구름 쿵"),
    ("zt_silence", vt.silence, 0.42, 3.0, None, "숨 멎는 낮은 울림"),
    ("zt_end", end, 0.52, 1.6, 0.02, "마무리 차임. 0.95초에 별 톡"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        rs.seed(4210 + i)          # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        base.rs.seed(4210 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("zt sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
