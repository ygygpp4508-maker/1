"""39편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

방패만 100개 든 기사: sd_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_sd.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_sfx_cl as cl  # noqa: E402
import make_sfx_hp as base  # noqa: E402
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
from make_sfx_cv import att, bell, bp, place  # noqa: E402
from make_sfx_hp import fade_out, norm, soft_saw, thud, tone  # noqa: E402
from make_sfx_cl import bump, drive, noise, sweep, tail  # noqa: E402
from make_sfx_mu import flutter, grains, scrape, swell, wind, wood, zeros  # noqa: E402
from make_sfx_kw import metal  # noqa: E402

rs = cl.rs


# ---------------------------------------------------------------- 도우미

def waterdrop(f, L=0.2):
    q = t_(L)
    return (tone(f * (1 + 0.6 * np.clip(q / 0.05, 0, 1)), q) + 0.2 * tone(f * 2.4, q)) * np.exp(-q * 28) * att(q, 0.0025) * fade_out(q, L * 0.4)


def echo(x, s, at, n, dl, g):
    """점점 먹먹해지는 메아리"""
    for k in range(n):
        place(x, (s if k == 0 else lp(s, 7 + 4 * k)) * g ** k, at + dl * k)
    return x


def chord(t, d, notes):
    return sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t + f)), t) for f, a in notes) * bump(t, 0, d, 0.9)


def chimes(x, d, notes, dec, dl=0.006):
    for at, f, a in notes:
        q = t_(d - at)
        place(x, bell(q, f, dec, a, ((1, 1), (2.0, 0.15), (3.0, 0.04))) * att(q, dl) * fade_out(q, 0.15), at)
    return x


def chirp(x, at, notes, a):
    for dt, f0, f1, L in notes:
        q = t_(L)
        u = q / L
        s = tone(f0 * (f1 / f0) ** u * (1 + 0.012 * np.sin(2 * np.pi * 34 * q)), q) * np.sin(np.pi * u ** 0.7) ** 1.4
        place(x, s * a, at + dt)
        place(x, lp(s, 9) * a * 0.25, at + dt + 0.11)


def synth(f, L, a=1.0, det=0.004):
    """살짝 어긋난 톱니파 두 줄을 부드럽게 거른 신스 음"""
    q = t_(L)
    return (norm(lp(soft_saw(f, q, 14) + soft_saw(f * (1 + det), q, 14), 9)) * 0.6 + tone(f, q) * 0.3) * a


def clack(q, f, a=1.0):
    """나무가 딱"""
    return (wood(q, f, 38, 0.9) + wood(q, f * 1.62, 52, 0.4) + norm(bp(noise(q), 16, 4)) * np.exp(-q * 130) * 0.4) * a


def drumhit(L, f=74.0, a=1.0):
    """큰 북: 가죽이 둥 울리고 채가 닿음"""
    q = t_(L)
    s = tone(f * (1 + 0.5 * np.exp(-q * 24)), q) * np.exp(-q * 5.2) + 0.5 * tone(f * 1.59, q) * np.exp(-q * 8)
    s += 0.85 * tone(f * 4.2, q) * np.exp(-q * 9) + 0.5 * tone(f * 6.1, q) * np.exp(-q * 15) + norm(bp(noise(q), 30, 7)) * np.exp(-q * 38) * 0.75
    return s * att(q, 0.002) * fade_out(q, L * 0.4) * a


def shield(L, f, a=1.0, ring=9.0, body=1.0):
    """쇠테 두른 나무 방패가 울림: 쇠 테두리 + 속 빈 나무"""
    q = t_(L)
    s = metal(q, f, ring, 0.75) + wood(q, f * 0.42, 20, 0.7 * body) + thud(q, f * 0.16, 80, 17, 34) * 0.4 * body
    return s * att(q, 0.001) * fade_out(q, L * 0.5) * a


# ---------------------------------------------------------------- 방패

def clang(d=0.7):
    """깡: 0.01초에 칼이 방패에 맞음"""
    return place(zeros(d), shield(d - 0.01, 980, 1.0, 7.5) + metal(t_(d - 0.01), 2130, 13, 0.25) * fade_out(t_(d - 0.01), 0.3), 0.01)


def clang2(d=0.9):
    """더 무거운 깡: 0.01초"""
    q = t_(d - 0.01)
    s = shield(d - 0.01, 610, 1.0, 5.5, 1.4) + metal(q, 1390, 9, 0.3) * fade_out(q, 0.4)
    return place(zeros(d), s + drive(thud(q, 95, 90, 11, 26), 2) * 0.35 * fade_out(q, 0.4), 0.01)


def block(d=0.7):
    """묵직하게 막음: 0.02초에 쿵 하고 쇠테가 짧게 떨림"""
    q = t_(d - 0.02)
    s = drive(thud(q, 88, 110, 10, 28), 2.4) * 0.5 + wood(q, 260, 15, 0.8) + metal(q, 470, 10, 0.45) + norm(bp(noise(q), 36, 9)) * np.exp(-q * 26) * 0.4
    return place(zeros(d), s * att(q, 0.0015) * fade_out(q, 0.35), 0.02)


def tapwood(d=0.3):
    """나무 방패를 톡: 0.01초"""
    q = t_(d - 0.01)
    return place(zeros(d), (wood(q, 540, 34, 0.9) + wood(q, 300, 26, 0.4)) * fade_out(q, 0.15), 0.01)


def grab(d=0.6):
    """방패를 집어 듦: 0.03초 바닥에서 드르륵, 0.3초에 척"""
    x = zeros(d)
    place(x, scrape(0.24, 900, 0.3, 0.6) + scrape(0.24, 380, 0.2, 0.5), 0.03)
    place(x, clack(t_(0.12), 420, 0.35) * fade_out(t_(0.12), 0.05), 0.05)
    place(x, shield(0.29, 720, 0.7, 19), 0.3)
    q = t_(0.12)
    return place(x, norm(bp(noise(q), 24, 7)) * np.exp(-q * 34) * 0.18 * fade_out(q, 0.05), 0.33) * tail(t_(d), 0.1)


def fan(d=1.2):
    """방패 100장이 좌르르: 0.02초부터 점점 빨라지다 0.95초에 척"""
    x = zeros(d)
    at, g, k = 0.02, 0.055, 0
    while at < 0.92:
        u = at / 0.92
        L = 0.13
        place(x, shield(L, 560 * 2 ** (1.1 * u) * (1 + 0.05 * (k % 3)), 0.3 + 0.25 * u, 34, 0.9), at)
        at += g
        g = max(0.019, g * 0.94)
        k += 1
    t = t_(d)
    x += sweep(t, 500 * 2 ** (2.2 * np.clip(t / 0.95, 0, 1)), 0.8) * bump(t, 0, 1.08, 1.5) * 0.16
    return place(x, shield(d - 0.95, 640, 1.0, 15, 1.3), 0.95) * tail(t, 0.1)


def fly(d=0.8):
    """방패가 튕겨 날아감: 0.02초 깡, 뒤로 빙글빙글 웅웅 멀어짐"""
    t = t_(d)
    u = np.clip((t - 0.04) / (d - 0.04), 0, 1)
    spin = 0.5 + 0.5 * np.sin(2 * np.pi * (15 * t - 3.5 * t ** 2))
    x = sweep(t, 700 * 2 ** (0.9 * spin - 0.6 * u), 0.6) * (0.25 + 0.75 * spin) * np.clip((t - 0.03) / 0.05, 0, 1) * (1 - u) ** 1.2 * 0.5
    return place(x, shield(0.5, 830, 0.85, 13), 0.02) * tail(t, 0.15)


def bend(d=0.7):
    """칼이 휘어지는 띠용: 0.01초 쇳소리 뒤 0.05초부터 출렁"""
    x = zeros(d)
    q = t_(0.3)
    place(x, metal(q, 1150, 20, 0.5) * fade_out(q, 0.15), 0.01)
    q = t_(d - 0.05)
    f = 420 * 2 ** (0.5 * np.sin(2 * np.pi * (11 * q + 2.5 * q ** 2)) * np.exp(-q * 3.2) - 0.35 * q)
    s = sum(a * tone(f * r, q) for r, a in ((1, 0.6), (2.02, 0.35), (3.05, 0.22), (5.1, 0.08)))
    return place(x, s * att(q, 0.01) * np.exp(-q * 4) * fade_out(q, 0.25), 0.05)


def snap(d=0.5):
    """창이 부러짐: 0.02초 뚝, 조각이 0.2·0.31초에 톡"""
    x = zeros(d)
    q = t_(0.25)
    s = clack(q, 680, 1.0) + wood(q, 390, 24, 0.6) + norm(bp(noise(q), 20, 4)) * np.exp(-q * 55) * 0.6 + thud(q, 150, 110, 24, 40) * 0.3
    place(x, s * att(q, 0.001) * fade_out(q, 0.12), 0.02)
    grains(x, 0.03, 0.12, 9, 0.3, 14, 3, 0.002, 0.006)
    for at, f, a in ((0.2, 920, 0.32), (0.31, 1080, 0.2)):
        place(x, clack(t_(0.11), f, a) * fade_out(t_(0.11), 0.06), at)
    return x


def dropsword(d=0.9):
    """칼이 돌바닥에 떨어짐: 0.02초 챙, 0.2·0.32·0.4초에 잘게 튐"""
    x = zeros(d)
    for at, f, a, k in ((0.02, 1240, 1.0, 9), (0.2, 1420, 0.5, 12), (0.32, 1310, 0.32, 14), (0.4, 1480, 0.2, 16), (0.455, 1400, 0.12, 18)):
        q = t_(min(0.55, d - at))
        place(x, (metal(q, f, k, 0.8) + clack(q, 760, 0.3)) * fade_out(q, 0.25) * a, at)
    return x * tail(t_(d), 0.25)


def carve(d=1.2):
    """나무 새기기: 사각 세 번(0.05·0.42·0.79초)"""
    x = zeros(d)
    for at, f, L in ((0.05, 1500, 0.24), (0.42, 1750, 0.2), (0.79, 1350, 0.28)):
        q = t_(L)
        s = scrape(L, f, 0.6, 0.55) * (0.55 + 0.45 * np.sin(2 * np.pi * 48 * q) ** 2) + wood(q, 620, 45, 0.28)
        place(x, s * fade_out(q, 0.06), at)
        grains(x, at + 0.05, at + L, 7, 0.16, 12, 3, 0.002, 0.006)
    return x * tail(t_(d), 0.08)


# ---------------------------------------------------------------- 병사와 대장

def charge(d=2.0):
    """여럿이 달려오는 발소리: 점점 가까워짐. 장비가 잘그락"""
    x = zeros(d)
    for m in range(11):
        at = rs.uniform(0, 0.2)
        g = rs.uniform(0.17, 0.205)
        f = rs.uniform(95, 150)
        w = rs.uniform(320, 520)
        while at < d - 0.17:
            q = t_(0.15)
            a = 0.25 + 0.75 * (at / d) ** 1.1
            place(x, (thud(q, f, 80, 27, 38) * 0.4 + wood(q, w, 50, 0.28) + norm(bp(noise(q), 26, 7)) * np.exp(-q * 46) * 0.2) * att(q, 0.002) * fade_out(q, 0.07) * a, at)
            if rs.uniform() < 0.16:
                place(x, metal(t_(0.1), rs.uniform(1300, 2100), 42, 0.1 * a) * fade_out(t_(0.1), 0.05), at + 0.05)
            at += g * rs.uniform(0.94, 1.06)
    t = t_(d)
    x += norm(bp(noise(t), 60, 14)) * 0.07 * (t / d)
    return x * np.clip(t / 0.05, 0, 1) * np.clip((d - t) / 0.18, 0, 1)


def horn(d=1.2):
    """돌격 뿔나팔 느낌(합성): 부 부우웅 (0.03, 0.3초)"""
    x = zeros(d)
    for at, L, f0 in ((0.03, 0.22, 196.0), (0.3, 0.88, 293.66)):
        q = t_(L)
        f = f0 * (0.94 + 0.06 * np.clip(q / 0.06, 0, 1)) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * q) * np.clip(q / 0.3, 0, 1))
        br = np.clip(q / 0.09, 0, 1)
        s = norm(lp(soft_saw(f, q, 16), 14)) * 0.45 + norm(bp(soft_saw(f, q, 18), 30, 7)) * 0.22 * br + tone(f, q) * 0.3
        place(x, s * att(q, 0.025) * fade_out(q, 0.07 if L < 0.5 else 0.4), at)
    y = x.copy()
    n = int(0.12 * SR)
    y[n:] += lp(x, 9)[:-n] * 0.22
    return y * tail(t_(d), 0.12)


def yawn(d=0.9):
    """하품 대신 우스운 두 음: 0.02초 올라갔다 0.3초부터 길게 내려감. 악기 소리, 목소리 아님"""
    x = zeros(d)
    q = t_(0.26)
    f = 330 * 2 ** (0.35 * q / 0.26)
    place(x, (norm(lp(soft_saw(f, q, 9), 14)) * 0.4 + tone(f, q) * 0.4) * att(q, 0.03) * fade_out(q, 0.06), 0.02)
    q = t_(0.6)
    f = 392 * 2 ** (-1.25 * (q / 0.6) ** 1.3) * (1 + 0.02 * np.sin(2 * np.pi * 6.5 * q))
    return place(x, (norm(lp(soft_saw(f, q, 9), 14)) * 0.4 + tone(f, q) * 0.4) * att(q, 0.03) * fade_out(q, 0.25), 0.28)


def water(d=1.4):
    """물 따르기: 쪼르르, 컵이 차며 음이 올라감"""
    t = t_(d)
    u = t / d
    e = np.clip(t / 0.1, 0, 1) * np.clip((d - 0.12 - t) / 0.2, 0, 1)
    x = norm(bp(noise(t), 16, 5)) * 0.09 * e + sweep(t, 600 * 2 ** (1.1 * u), 0.35) * 0.2 * e
    at = 0.05
    while at < d - 0.25:
        f = rs.uniform(480, 800) * 2 ** (0.8 * at / d)
        q = t_(0.07)
        place(x, tone(f * (1 + 0.7 * q / 0.07), q) * np.sin(np.pi * q / 0.07) ** 1.3 * rs.uniform(0.12, 0.42), at)
        at += rs.uniform(0.018, 0.045)
    place(x, waterdrop(1250, 0.16) * 0.4, d - 0.2)
    return x * tail(t, 0.04)


def gulp(d=0.5):
    """꿀꺽(합성): 큰 한입이 넘어감 (0.04초), 0.3초에 뽁"""
    x = zeros(d)
    q = t_(0.26)
    f = 150 * 2 ** (1.5 * np.clip(q / 0.2, 0, 1) ** 2)
    place(x, (drive(tone(f, q) + 0.3 * tone(2 * f, q), 1.8) * np.clip(np.sin(np.pi * q / q[-1]), 0, 1) ** 0.7 * 0.6 + norm(bp(noise(q), 12, 4)) * np.exp(-q * 30) * 0.15) * att(q, 0.005), 0.04)
    return place(x, waterdrop(620, 0.14) * 0.35, 0.3) * tail(t_(d), 0.1)


def steps(d=1.4):
    """살금살금: 여린 나무 발소리 네 번(0.03·0.38·0.73·1.08초)"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.2)
        s = wood(q, 330 if k % 2 else 290, 44, 0.6) + thud(q, 120, 50, 30, 36) * 0.3 + norm(bp(noise(q), 18, 5)) * np.exp(-q * 32) * 0.16
        place(x, s * att(q, 0.004) * fade_out(q, 0.1) * (1.0 if k % 2 == 0 else 0.8), 0.03 + 0.35 * k)
    return x


def knee(d=0.5):
    """무릎 툭: 0.02초, 갑옷이 짧게 잘그락"""
    x = zeros(d)
    q = t_(0.3)
    place(x, (drive(thud(q, 105, 80, 17, 32), 2) * 0.45 + wood(q, 370, 24, 0.85) + norm(bp(noise(q), 30, 8)) * np.exp(-q * 30) * 0.4) * att(q, 0.003) * fade_out(q, 0.15), 0.02)
    for at, f, a in ((0.04, 1100, 0.22), (0.13, 1350, 0.12)):
        place(x, metal(t_(0.18), f, 24, a) * fade_out(t_(0.18), 0.1), at)
    return x * tail(t_(d), 0.12)


def slump(d=0.6):
    """털썩: 0.03초에 주저앉고 0.17초에 한 번 더"""
    x = zeros(d)
    for at, f, a in ((0.03, 92, 1.0), (0.17, 120, 0.45)):
        q = t_(0.34)
        place(x, (drive(thud(q, f, 70, 14, 28), 2) * 0.45 + wood(q, f * 4.2, 22, 0.9) + norm(bp(noise(q), 34, 8)) * np.exp(-q * 20) * 0.6) * att(q, 0.004) * fade_out(q, 0.2) * a, at)
    return x * tail(t_(d), 0.12)


def cheer(d=2.4):
    """목소리 없는 환호: 박수가 와르르 + 북 둥 둥 두둥(0.05·0.45·0.85·1.05초)"""
    x = zeros(d)
    t = t_(d)
    for _ in range(190):
        q = t_(0.05)
        at = rs.uniform(0.02, d - 0.35)
        place(x, norm(bp(noise(q), 26, rs.uniform(5, 9))) * np.exp(-q * 95) * att(q, 0.001) * rs.uniform(0.14, 0.5) * bump(np.array([at]), -0.25, d - 0.1, 0.7)[0], at)
    for at, a in ((0.05, 0.6), (0.45, 0.6), (0.85, 0.5), (1.05, 0.7), (1.45, 0.5), (1.65, 0.45)):
        place(x, drumhit(0.5, 92, a * 0.38), at)
    return x * np.clip((d - t) / 0.5, 0, 1)


# ---------------------------------------------------------------- 대포

def boom(d=1.4):
    """콰앙: 0.02초, 휴대폰에서도 들리게 배음을 얹음"""
    q = t_(d - 0.02)
    f = 58 + 90 * np.exp(-q * 12)
    s = drive(tone(f, q) + 0.45 * tone(2 * f, q) + 0.45 * tone(3 * f, q) + 0.35 * tone(5 * f, q), 2.6) * np.exp(-q * 3.6) * 0.5
    s += norm(bp(noise(q), 60, 6)) * np.exp(-q * 9) * 0.6 + norm(lp(noise(q), 40)) * np.exp(-q * 3) * 0.3 + wood(q, 310, 9, 0.4)
    x = place(zeros(d), s * att(q, 0.003) * fade_out(q, 0.6), 0.02)
    grains(x, 0.2, 0.9, 30, 0.1, 14, 4, 0.004, 0.012)
    return x * tail(t_(d), 0.4)


def boom2(d=1.0):
    """먼 대포: 0.03초 퉁, 산에 되울림"""
    q = t_(0.6)
    f = 78 + 50 * np.exp(-q * 14)
    s = (drive(tone(f, q) + 0.5 * tone(3 * f, q) + 0.4 * tone(5 * f, q), 2) * np.exp(-q * 8) * 0.5 + norm(bp(noise(q), 60, 16)) * np.exp(-q * 11) * 0.4) * att(q, 0.008) * fade_out(q, 0.3)
    return echo(zeros(d), s, 0.03, 3, 0.2, 0.4) * tail(t_(d), 0.3)


def ball(d=1.0):
    """대포알이 날아오는 휘익: 0.85초까지 가까워짐. 음은 천천히 내려감"""
    t = t_(d)
    u = np.clip(t / 0.85, 0, 1)
    e = (0.1 + 0.9 * u ** 2) * np.clip(t / 0.08, 0, 1) * np.clip((d - t) / 0.14, 0, 1) ** 2
    f = 1250 * 2 ** (-0.95 * u ** 1.4) * (1 + 0.006 * np.sin(2 * np.pi * 9 * t))
    return (tone(f, t) * 0.24 + tone(1.5 * f, t) * 0.05 + sweep(t, f * 1.1, 0.5) * 0.4 + norm(bp(noise(t), 40, 12)) * 0.12 * u ** 2) * e


def bounce(d=0.6):
    """대포알이 통 튕김: 0.02초 텅, 뒤로 뿅 솟음"""
    x = zeros(d)
    place(x, shield(0.4, 520, 0.8, 12, 1.2), 0.02)
    q = t_(0.42)
    f = 240 * 2 ** (1.7 * (q / 0.42) ** 0.7)
    return place(x, (tone(f, q) + 0.25 * tone(2 * f, q)) * att(q, 0.01) * np.exp(-q * 6) * fade_out(q, 0.2) * 0.5, 0.06)


def whoosh(d=0.6):
    """휙: 0.25초 부근이 가장 큼"""
    t = t_(d)
    u = t / d
    e = np.clip(u / 0.42, 0, 1) ** 1.8 * np.clip((1 - u) / 0.58, 0, 1) ** 1.8
    return (sweep(t, 420 * 2 ** (2.0 * np.sin(np.pi * np.clip(u * 1.1, 0, 1))), 0.6) + 0.25 * sweep(t, 350 + 200 * u, 0.5)) * e


# ---------------------------------------------------------------- 배경 (이어 쓰기)

def fire(d=4.0):
    """모닥불 타닥타닥: 부드러운 불길 + 드문 타닥. 3.5초마다 놓으면 이어짐"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    x = (norm(bp(noise(t), 60, 14)) * 0.12 + norm(bp(noise(t), 24, 8)) * 0.04) * (0.85 + 0.15 * np.sin(2 * p))
    for _ in range(30):
        q = t_(rs.uniform(0.02, 0.05))
        f = rs.uniform(700, 1900)
        place(x, (wood(q, f, 90, 0.8) + norm(bp(noise(q), 14, 4)) * np.exp(-q * 190) * 0.4) * fade_out(q, 0.015) * rs.uniform(0.1, 0.5) ** 1.3, rs.uniform(0.05, d - 0.1))
    return x * swell(t, d)


def burn(d=3.0):
    """마을이 타는 소리: 굵은 불길이 일렁이고 타닥. 2.5초마다 놓으면 이어짐"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    e = 0.8 + 0.2 * np.sin(3 * p) * np.sin(p + 0.5)
    x = (norm(bp(noise(t), 80, 16)) * 0.3 + norm(bp(noise(t), 22, 6)) * 0.12) * e * (0.8 + 0.2 * flutter(t, 1400))
    for _ in range(34):
        q = t_(rs.uniform(0.025, 0.06))
        place(x, (wood(q, rs.uniform(420, 1300), 70, 0.8) + norm(bp(noise(q), 16, 4)) * np.exp(-q * 150) * 0.4) * fade_out(q, 0.02) * rs.uniform(0.12, 0.5), rs.uniform(0.05, d - 0.1))
    return x * swell(t, d)


def night(d=4.0):
    """풀벌레 밤: 옅은 바람 + 귀뚜라미 둘이 번갈아. 3.5초 주기에 맞음"""
    t = t_(d)
    x = wind(t, d, 380, 0.4, 0.6, 1) * 0.12
    for f, r, per, ph, a in ((3300, 22, 0.875, 0.1, 0.11), (2750, 18, 1.75, 0.6, 0.09)):
        for k in range(int(d / per) + 1):
            at = ph + per * k
            L = 0.42 if per < 1 else 0.7
            if at + L > d:
                continue
            q = t_(L)
            place(x, np.sin(2 * np.pi * f * q) * np.clip(np.sin(2 * np.pi * r * q), 0, 1) ** 1.5 * np.clip(np.sin(np.pi * q / L), 0, 1) * a, at)
    return x * swell(t, d)


def windy(d=4.0):
    """골짜기 바람. 3.5초마다 놓으면 이어짐"""
    t = t_(d)
    return (wind(t, d, 520, 0.7, 0.6, 1) * 0.5 + wind(t, d, 1100, 0.5, 0.45, 2) * 0.16) * swell(t, d)


def birds(d=4.0):
    """맑은 낮 새소리: 산들바람 + 새 세 마리"""
    t = t_(d)
    x = wind(t, d, 900, 0.5, 0.6, 2) * 0.07
    for at, n, a in ((0.6, ((0, 2600, 3300, 0.08), (0.12, 3300, 2700, 0.1), (0.26, 2900, 3600, 0.08)), 0.3), (1.55, tuple((0.075 * k, 4000 + 60 * k, 3500, 0.05) for k in range(5)), 0.2), (2.55, ((0, 3100, 2500, 0.12), (0.18, 3100, 2500, 0.12)), 0.28), (3.05, ((0, 3700, 4300, 0.06), (0.1, 3700, 4300, 0.06)), 0.16)):
        chirp(x, at, n, a)
    return x * swell(t, d)


# ---------------------------------------------------------------- 웃긴 소리·신호음

def fail(d=0.8):
    """실망한 두 음: 뿌 우웅 (0.02, 0.28초), 둘째 음이 처짐"""
    x = zeros(d)
    q = t_(0.22)
    place(x, (synth(311.13, 0.22, 0.6) + tone(311.13, q) * 0.3) * att(q, 0.012) * fade_out(q, 0.08), 0.02)
    q = t_(0.5)
    f = 246.94 * 2 ** (-0.22 * np.clip((q - 0.12) / 0.36, 0, 1)) * (1 + 0.012 * np.sin(2 * np.pi * 7 * q))
    return place(x, (norm(lp(soft_saw(f, q, 12), 9)) * 0.6 + tone(f, q) * 0.35) * att(q, 0.015) * np.clip((0.5 - q) / 0.3, 0, 1), 0.28)


def comic(d=0.5):
    """띠용: 용수철이 튕김"""
    t = t_(d)
    f = 300 * 2 ** (0.9 * np.clip(t / 0.05, 0, 1)) * (1 + 0.16 * np.sin(2 * np.pi * 17 * t) * np.exp(-t * 4))
    return (tone(f, t) + 0.4 * tone(2 * f, t) + 0.2 * tone(3 * f, t)) * att(t, 0.003) * np.exp(-t * 6) * tail(t, 0.16)


def pop(d=0.2):
    """뽁: 0.01초"""
    q = t_(d - 0.01)
    f = 430 * 2 ** (1.1 * np.clip(q / 0.05, 0, 1))
    return place(zeros(d), (tone(f, q) + 0.2 * tone(2 * f, q)) * att(q, 0.002) * np.exp(-q * 30) * fade_out(q, 0.08), 0.01)


def ding(d=0.5):
    """딩: 0.01초, 맑은 작은 종"""
    q = t_(d - 0.01)
    return place(zeros(d), bell(q, 1318.5, 8, 0.5, ((1, 1), (2.0, 0.25), (3.01, 0.1))) * att(q, 0.002) * fade_out(q, 0.25), 0.01)


# ---------------------------------------------------------------- 마음

def memory(d=1.4):
    """회상으로 들어감: 음이 물결치며 내려가고 유리 음이 거꾸로 떨어짐"""
    t = t_(d)
    x = sweep(t, 2400 * 2 ** (-1.8 * t / d), 0.7) * bump(t, 0, d, 1.2) * 0.2
    x += chord(t, d, ((233.08, 0.16), (277.18, 0.14), (349.23, 0.12)))
    for k, f in enumerate((1396.9, 1244.5, 1108.7, 932.33, 830.61, 698.46)):
        q = t_(min(0.6, d - 0.05 - 0.14 * k))
        place(x, tone(f * (1 + 0.012 * np.sin(2 * np.pi * 5 * q)), q) * np.exp(-q * 6) * att(q, 0.02) * fade_out(q, 0.2) * 0.22, 0.05 + 0.14 * k)
    return x * tail(t, 0.45)


def truth(d=1.2):
    """진실: 0.03초 낮은 울림, 0.35초에 두 음이 조용히 열림"""
    t = t_(d)
    x = chord(t, d, ((196.0, 0.22), (293.66, 0.18), (392.0, 0.12)))
    q = t_(0.6)
    place(x, drive(thud(q, 98, 40, 8, 20), 1.8) * att(q, 0.01) * fade_out(q, 0.3) * 0.25, 0.03)
    return chimes(x, d, ((0.35, 1174.7, 0.4), (0.36, 783.99, 0.28), (0.6, 1480.0, 0.2)), 4.2, 0.004) * tail(t, 0.5)


def stinger(d=1.2):
    """둥! 긴장 한 방: 0.02초 큰북과 낮은 현"""
    x = zeros(d)
    q = t_(d - 0.02)
    for f, a in ((110.0, 0.24), (164.81, 0.22), (233.08, 0.26), (329.63, 0.26), (466.16, 0.26)):
        place(x, synth(f, d - 0.02, a) * att(q, 0.008) * np.exp(-q * 3.4) * fade_out(q, 0.5), 0.02)
    return place(x, drumhit(0.9, 70, 0.55), 0.02) * tail(t_(d), 0.45)


def tear(d=0.7):
    """눈물방울 똑: 0.05초"""
    q = t_(0.36)
    s = waterdrop(930, 0.36) + bell(q, 1864.7, 12, 0.14, ((1, 1),)) * att(q, 0.004) * fade_out(q, 0.15)
    return echo(zeros(d), s, 0.05, 4, 0.12, 0.42) * tail(t_(d), 0.25)


def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위로 세 음(0.08·0.3·0.52초)"""
    t = t_(d)
    x = chord(t, d, ((261.63, 0.26), (329.63, 0.22), (392.0, 0.22), (587.33, 0.1)))
    return chimes(x, d, ((0.08, 1046.5, 0.26), (0.3, 1174.7, 0.24), (0.52, 1568.0, 0.24)), 4) * tail(t, 0.6)


def rise(d=2.5):
    """점점 차오름: 북이 촘촘해지고 화음이 커지다 2.3초에 가장 큼"""
    t = t_(d)
    u = np.clip(t / 2.3, 0, 1)
    x = sum(a * norm(lp(soft_saw(f, t, 12), 13)) for f, a in ((130.81, 0.18), (196.0, 0.18), (261.63, 0.16), (392.0, 0.13)))
    x = (x + sweep(t, 420 * 2 ** (3.0 * u), 0.8) * 0.2) * (0.05 + 0.95 * u ** 1.8)
    at, g = 0.2, 0.3
    while at < 2.3:
        place(x, drumhit(0.3, 100, 0.1 + 0.3 * (at / 2.3) ** 1.5), at)
        at += g
        g = max(0.07, g * 0.87)
    return x * np.clip((d - t - 0.02) / 0.17, 0, 1) ** 1.4


def hero(d=1.6):
    """북과 금관 느낌(직접 지음): 둥 둥 빠암, 0.5초에 활짝"""
    x = zeros(d)
    for at, a in ((0.02, 0.45), (0.26, 0.45), (0.5, 0.7)):
        place(x, drumhit(0.8, 78, a), at)
    for at, f, L in ((0.02, 392.0, 0.2), (0.26, 440.0, 0.2)):
        q = t_(L)
        place(x, (synth(f, L, 0.45) + synth(f / 2, L, 0.3)) * att(q, 0.012) * fade_out(q, 0.06), at)
    L = d - 0.5
    q = t_(L)
    for f, a in ((587.33, 0.36), (440.0, 0.3), (369.99, 0.28), (293.66, 0.28), (146.83, 0.24)):
        place(x, synth(f, L, a) * att(q, 0.015) * np.exp(-q * 1.9) * fade_out(q, 0.5), 0.5)
    return x * tail(t_(d), 0.4)


def heart(d=1.6):
    """심장 두근 두 번(0.03·0.83초). 0.8초 간격이라 1.6초마다 놓으면 이어짐"""
    x = zeros(d)
    for at in (0.03, 0.83):
        for dt, f, a in ((0, 74, 1.0), (0.2, 92, 0.7)):
            q = t_(0.3)
            s = drive(thud(q, f, 60, 15, 26), 2.6) * 0.5 + (tone(f * 4, q) * 0.5 + tone(f * 6, q) * 0.3) * np.exp(-q * 24)
            place(x, s * att(q, 0.006) * fade_out(q, 0.15) * a, at + dt)
    return x


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("sd_clang", clang, 0.55, 0.7, 0.01, "깡. 칼이 방패에 맞음"),
    ("sd_clang2", clang2, 0.6, 0.9, 0.01, "더 무거운 깡"),
    ("sd_bend", bend, 0.5, 0.7, 0.05, "칼이 휘어지는 띠용. 0.01초에 쇳소리, 0.05초부터 출렁"),
    ("sd_snap", snap, 0.55, 0.5, 0.02, "창 부러짐"),
    ("sd_charge", charge, 0.52, 2.0, None, "여럿이 달려오는 발소리. 점점 가까워짐"),
    ("sd_horn", horn, 0.52, 1.2, 0.3, "돌격 뿔나팔 느낌. 0.03초 짧게, 0.3초부터 길게"),
    ("sd_yawn", yawn, 0.45, 0.9, 0.28, "하품에 쓰는 우스운 두 음(악기 소리). 0.28초부터 내려감"),
    ("sd_water", water, 0.45, 1.4, None, "물 따르기"),
    ("sd_gulp", gulp, 0.5, 0.5, 0.04, "꿀꺽"),
    ("sd_drop", dropsword, 0.52, 0.9, 0.02, "칼이 돌바닥에 떨어짐"),
    ("sd_fail", fail, 0.48, 0.8, 0.02, "실망한 두 음(0.02·0.28초)"),
    ("sd_comic", comic, 0.48, 0.5, 0.0, "띠용"),
    ("sd_pop", pop, 0.45, 0.2, 0.01, "뽁"),
    ("sd_ding", ding, 0.45, 0.5, 0.01, "딩"),
    ("sd_fire", fire, 0.42, 4.0, None, "모닥불 타닥. " + LOOP),
    ("sd_night", night, 0.4, 4.0, None, "풀벌레 밤. " + LOOP),
    ("sd_burn", burn, 0.5, 3.0, None, "불타는 소리. 이어 쓸 때 2.5초마다 놓기(0.5초 겹침)"),
    ("sd_wind", windy, 0.42, 4.0, None, "골짜기 바람. " + LOOP),
    ("sd_birds", birds, 0.4, 4.0, None, "맑은 낮 새소리. " + LOOP),
    ("sd_steps", steps, 0.42, 1.4, 0.03, "살금살금 네 걸음(0.03초부터 0.35초마다)"),
    ("sd_wood", tapwood, 0.45, 0.3, 0.01, "나무 방패를 톡"),
    ("sd_carve", carve, 0.45, 1.2, 0.05, "나무 새기기 세 번(0.05·0.42·0.79초)"),
    ("sd_memory", memory, 0.45, 1.4, None, "회상으로 들어감"),
    ("sd_truth", truth, 0.48, 1.2, 0.35, "진실. 0.35초에 열림"),
    ("sd_stinger", stinger, 0.58, 1.2, 0.02, "긴장 한 방"),
    ("sd_boom", boom, 0.65, 1.4, 0.02, "콰앙"),
    ("sd_boom2", boom2, 0.5, 1.0, 0.03, "먼 대포"),
    ("sd_ball", ball, 0.48, 1.0, 0.85, "대포알이 날아오는 휘익. 0.85초가 가장 가까움(여기에 sd_block·sd_boom)"),
    ("sd_fan", fan, 0.55, 1.2, 0.95, "방패 100장이 좌르르. 0.95초에 척"),
    ("sd_fly", fly, 0.52, 0.8, 0.02, "방패가 튕겨 날아감"),
    ("sd_block", block, 0.6, 0.7, 0.02, "묵직하게 막음"),
    ("sd_bounce", bounce, 0.52, 0.6, 0.02, "대포알이 통 튕김"),
    ("sd_knee", knee, 0.5, 0.5, 0.02, "무릎 툭"),
    ("sd_tear", tear, 0.42, 0.7, 0.05, "눈물방울 똑"),
    ("sd_warm", warm, 0.46, 1.5, 0.08, "따뜻한 울림"),
    ("sd_rise", rise, 0.55, 2.5, 2.3, "점점 차오름. 2.3초에 가장 큼"),
    ("sd_hero", hero, 0.58, 1.6, 0.5, "북과 금관 느낌(직접 지음). 0.5초에 활짝"),
    ("sd_grab", grab, 0.48, 0.6, 0.3, "방패 집어 드는 소리. 0.3초에 척"),
    ("sd_cheer", cheer, 0.5, 2.4, 0.05, "박수와 북(목소리 없음)"),
    ("sd_slump", slump, 0.52, 0.6, 0.03, "털썩"),
    ("sd_whoosh", whoosh, 0.48, 0.6, 0.25, "휙. 0.25초 부근이 가장 큼"),
    ("sd_heart", heart, 0.52, 1.6, 0.03, "심장 두근 두 번(0.03·0.83초). 1.6초마다 놓으면 이어짐"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(3900 + i)
        base.rs.seed(3900 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("sd sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
