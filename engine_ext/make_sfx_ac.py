"""27편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

재채기하면 1년이 지나가요: ac_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_ac.py <out_root>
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

rs = cl.rs


# ---------------------------------------------------------------- 재채기와 시간

def burst(L, bright=1.0):
    """바람 터짐 하나 (0초에 터짐): 둥근 퍽 + 확 퍼지는 바람. 목소리 성분 없음"""
    q = t_(L)
    x = sweep(q, (3400 * np.exp(-q * 9) + 700) * bright, 0.9) * np.exp(-q * 11) * 0.8
    x += drive(thud(q, 105, 210, 22, 38), 1.9) * 0.42
    x += norm(bp(noise(q), 9, 2.6)) * np.exp(-q * 42) * 0.35
    return x * att(q, 0.003) * fade_out(q, L * 0.4)


def achoo(d=0.6):
    """재채기 바람 터짐: 0.05초에 퍽, 바람이 확 퍼지고 작은 알갱이가 흩어짐"""
    x = zeros(d)
    q = t_(0.05)
    place(x, sweep(q, 900 + 30000 * q, 0.6) * (q / 0.05) ** 2 * fade_out(q, 0.008) * 0.14, 0.0)
    place(x, burst(d - 0.05), 0.05)
    return grains(x, 0.12, 0.46, 18, 0.14, 7, 2.5) * tail(t_(d), 0.15)


def chain_times(d=3.0, a=0.46, b=0.13):
    """점점 좁아지는 시각"""
    at, out = 0.04, []
    while at < d - 0.3:
        out.append(at)
        at += a + (b - a) * min(1, at / (d * 0.72))
    return out


CHAIN = chain_times()


def achoo_chain(d=3.0):
    """연속 터짐: 점점 빨라지고 높아지고 커짐"""
    x = zeros(d)
    n = len(CHAIN)
    for k, at in enumerate(CHAIN):
        u = k / (n - 1)
        place(x, burst(min(0.42, d - at), 0.85 + 0.45 * u) * (0.55 + 0.45 * u), at)
        q = t_(0.2)
        place(x, bell(q, 880 * 2 ** (u * 1.2), 18, 0.13, ((1, 1), (2.0, 0.2))) * att(q, 0.003) * fade_out(q, 0.1), at + 0.02)
    return x * tail(t_(d), 0.2)


def year(d=0.9):
    """1년이 휙: 바람이 0.38초에 스쳐 지나가고 반짝이 따라옴"""
    t = t_(d)
    env = np.clip(t / 0.38, 0, 1) ** 1.8 * np.where(t < 0.38, 1, np.exp(-np.clip(t - 0.38, 0, 9) * 6))
    x = sweep(t, 420 * 2 ** (2.7 * bump(t, 0, 0.76)), 0.7) * env * 0.85
    for k, f in enumerate((1396.9, 1760.0, 2093.0, 2793.8, 3520.0)):
        at = 0.3 + 0.05 * k
        q = t_(d - at)
        place(x, bell(q, f, 7, 0.24, ((1, 1), (2.0, 0.15))) * att(q, 0.002) * fade_out(q, 0.25), at)
    return x * tail(t, 0.2)


def rewind(d=1.8):
    """시간이 거꾸로: 종소리가 뒤집혀 차오르고 음이 되감기듯 내려가다 1.55초에 톡 멈춤"""
    t = t_(d)
    x = zeros(d)
    for k in range(9):
        q = t_(0.34)
        s = bell(q, (3136.0, 2637.0, 2349.3, 2093.0, 1760.0, 1568.0, 1318.5, 1174.7, 1046.5)[k], 11, 0.3, ((1, 1), (2.0, 0.2)))
        place(x, (s * fade_out(q, 0.12))[::-1] * fade_out(q, 0.012), 0.02 + 0.148 * k)
    u = np.clip(t / 1.5, 0, 1)
    env = np.sin(np.pi * u) ** 0.7
    x += sweep(t, 2600 * 2 ** (-2.4 * u), 0.5) * env * (0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(16 - 9 * u) / SR)) * 0.42
    x += tone(620 * 2 ** (-1.3 * u) * (1 + 0.02 * np.sin(2 * np.pi * 9 * t)), t) * env * 0.12
    q = t_(d - 1.55)
    place(x, (wood(q, 520, 34, 0.5) + bell(q, 1046.5, 12, 0.3, ((1, 1), (2.0, 0.2))) * att(q, 0.002)) * fade_out(q, 0.15), 1.55)
    return x


def grow(d=0.6):
    """키가 쑥: 늘어나는 고무 같은 음이 올라가 0.4초에 톡"""
    t = t_(d)
    u = np.clip(t / 0.4, 0, 1)
    f = 210 * 2 ** (1.7 * u ** 1.4) * (1 + 0.012 * np.sin(2 * np.pi * 24 * t))
    env = att(t, 0.02) * np.clip((0.46 - t) / 0.07, 0, 1)
    x = (tone(f, t) + 0.3 * tone(2 * f, t) + 0.12 * tone(3 * f, t)) * env * 0.6 + sweep(t, f * 3, 0.4) * env * 0.14
    q = t_(d - 0.4)
    return place(x, bell(q, 1396.9, 13, 0.42, ((1, 1), (2.0, 0.2))) * att(q, 0.002) * fade_out(q, 0.12), 0.4)


# ---------------------------------------------------------------- 민들레

def blow(d=1.0):
    """후 부는 바람: 부드럽게 길게 (목소리 아님)"""
    t = t_(d)
    env = np.clip(t / 0.12, 0, 1) ** 1.2 * np.clip((d - t) / 0.6, 0, 1) ** 1.3
    x = sweep(t, 1300 - 420 * t / d, 0.75) * env * (0.9 + 0.1 * flutter(t, 900)) * 0.75
    return x + norm(bp(noise(t), 30, 7)) * env * 0.16


def seed(d=1.2):
    """홀씨 둥실: 솜털 바람 위로 작은 종이 하늘하늘 떠오름"""
    t = t_(d)
    x = sweep(t, 2100 + 700 * np.sin(2 * np.pi * 1.4 * t), 0.4) * bump(t, 0, d, 1.2) * 0.13
    for k, (at, f) in enumerate(((0.04, 1318.5), (0.24, 1568.0), (0.4, 1480.0), (0.6, 1975.5), (0.78, 2349.3))):
        q = t_(d - at)
        place(x, tone(f * (1 + 0.004 * np.sin(2 * np.pi * 6 * q)), q) * np.exp(-q * 6.5) * att(q, 0.012) * fade_out(q, 0.25) * (0.34 - 0.03 * k), at)
    return x


def nose(d=0.4):
    """콧속으로 쏙: 짧게 빨려 들어가 0.24초에 뽁"""
    t = t_(d)
    u = np.clip(t / 0.24, 0, 1)
    env = u ** 1.8 * np.clip((0.26 - t) / 0.02, 0, 1)
    x = sweep(t, 900 * 2 ** (1.9 * u), 0.5) * env * 0.4 + tone(480 * 2 ** (1.5 * u), t) * env * 0.35
    q = t_(d - 0.24)
    return place(x, tone(1150 * np.exp(-q * 14) + 260, q) * np.exp(-q * 30) * att(q, 0.002) * fade_out(q, 0.07) * 0.9, 0.24)


# ---------------------------------------------------------------- 배경

def chirp(notes, L=0.085, gap=0.035):
    """새 한 마디: 휘어지는 짧은 휘파람 몇 개"""
    x = zeros((L + gap) * len(notes) + 0.02)
    for k, (f0, f1) in enumerate(notes):
        q = t_(L)
        u = q / q[-1]
        place(x, (tone(f0 * (f1 / f0) ** u, q) + 0.08 * tone(2 * f0 * (f1 / f0) ** u, q)) * np.sin(np.pi * u) ** 1.2, k * (L + gap))
    return x


def birds(d=4.0):
    """봄 새소리와 산들바람: 두 마리가 드문드문 주고받음"""
    t = t_(d)
    x = wind(t, d, 700, 0.5, 0.6, 1) * 0.13 + norm(lp(noise(t), 60)) * 0.04
    A = ((2700, 3400), (3500, 3000), (3000, 3700))
    B = ((4300, 3700), (4300, 3700), (4300, 3700), (4500, 3500))
    for at, n, a in ((0.55, A, 0.42), (1.35, B, 0.24), (2.05, A[:2], 0.36), (2.75, B[:3], 0.26)):
        s = chirp(n)
        place(x, s * a, at)
        place(x, lp(s, 6) * a * 0.22, at + 0.12)
    return x * swell(t, d)


def class_amb(d=4.0):
    """교실의 부드러운 잡음: 방 울림 + 옷깃·연필·공책 스치는 소리 (말소리 아님)"""
    t = t_(d)
    x = norm(bp(noise(t), 44, 13)) * (0.2 + 0.1 * flutter(t, 4200)) + norm(lp(noise(t), 70)) * 0.12
    for _ in range(12):
        L = rs.uniform(0.18, 0.4)
        place(x, lp(scrape(L, rs.uniform(1200, 2400), rs.uniform(0.08, 0.2), 0.6), 6), rs.uniform(0.05, d - 0.5))
    for k in range(9):  # 연필 사각
        place(x, scrape(0.07, 2800, 0.09, 0.4), 1.1 + 0.1 * k + rs.uniform(0, 0.02))
    q = t_(0.14)
    place(x, lp(wood(q, 360, 40, 0.3), 7) * fade_out(q, 0.06), 2.8)
    return x * swell(t, d)


def bees(d=4.0):
    """봄꽃 거리: 꿀벌 두 마리가 가까워졌다 멀어지는 붕붕 + 산들바람"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    x = wind(t, d, 800, 0.4, 0.6, 1) * 0.1
    for f, k, ph, a in ((205, 1, 0.3, 0.5), (262, 1, 3.2, 0.36)):
        near = (0.5 + 0.5 * np.sin(k * p + ph)) ** 1.6
        g = f * (1 + 0.05 * np.sin(k * p + ph + 1.2) + 0.012 * np.sin(2 * np.pi * 7.3 * t))
        s = soft_saw(g, t, 14)
        x += norm(bp(s, 50, 11)) * (0.12 + 0.88 * near) * (0.85 + 0.15 * np.sin(2 * np.pi * 23 * t)) * a
    return x * swell(t, d)


def wind_sunset(d=4.0):
    """노을 언덕 바람: 낮고 포근한 바람 + 풀잎 사락"""
    t = t_(d)
    x = wind(t, d, 420, 0.6, 0.7, 1) + 0.16 * wind(t, d, 2300, 0.4, 0.5, 2) + norm(lp(noise(t), 75)) * 0.3
    return x * swell(t, d)


def empty(d=1.5):
    """텅 빈 울림: 낮은 톡 하나가 빈 방에 번짐"""
    x = zeros(d)
    q = t_(0.4)
    s = (wood(q, 300, 20, 0.7) + thud(q, 120, 60, 16, 30) * 0.35 * att(q, 0.003)) * fade_out(q, 0.2)
    for k in range(6):
        place(x, (s if k == 0 else lp(s, 6 + 5 * k)) * 0.6 ** k, 0.02 + 0.15 * k)
    t = t_(d)
    x += (tone(293.66, t) * 0.12 + tone(440.0 * (1 + 0.002 * np.sin(2 * np.pi * 3 * t)), t) * 0.1) * bump(t, 0.02, d, 1.0)
    return x * tail(t, 0.6)


# ---------------------------------------------------------------- 몸짓과 물건

def calendar(d=0.8):
    """달력 휘리릭: 종이 여러 장이 점점 빠르게 넘어가 0.62초에 탁"""
    x = zeros(d)
    at = 0.01
    k = 0
    while at < 0.56:
        L = 0.085 - 0.03 * at
        place(x, scrape(L, 2300 + 140 * k, 0.42 + 0.03 * k, 0.7), at)
        q = t_(0.03)
        place(x, norm(bp(noise(q), 9, 3)) * np.exp(-q * 150) * att(q, 0.001) * fade_out(q, 0.01) * 0.3, at)
        at += 0.075 - 0.055 * at
        k += 1
    q = t_(0.17)
    return place(x, (norm(bp(noise(q), 12, 3)) * np.exp(-q * 60) * 0.6 + wood(q, 520, 50, 0.4)) * att(q, 0.0015) * fade_out(q, 0.07), 0.62)


def run(d=2.0):
    """길 뛰기: 운동화로 보도를 타닥타닥 (0.19초 간격 10걸음)"""
    x = zeros(d)
    for k in range(10):
        q = t_(0.16)
        s = thud(q, 128 if k % 2 else 150, 100, 30, 42) * 0.55 + wood(q, 420 if k % 2 else 470, 60, 0.28) + norm(bp(noise(q), 14, 3)) * np.exp(-q * 55) * 0.34
        place(x, s * att(q, 0.0015) * fade_out(q, 0.07) * rs.uniform(0.84, 1), 0.02 + 0.19 * k + rs.uniform(0, 0.008))
    return x * tail(t_(d), 0.08)


def mirror(d=1.0):
    """거울 띠잉: 유리를 튕긴 듯 살짝 휘는 맑은 음"""
    t = t_(d)
    f = 1244.5 * (1 + 0.03 * np.exp(-t * 14))
    x = sum(a * tone(f * r, t) * np.exp(-t * k) for r, a, k in ((1, 0.5, 4), (1.004, 0.3, 3.6), (2.32, 0.2, 7), (3.87, 0.1, 11)))
    return (x + norm(bp(noise(t), 9, 2.5)) * np.exp(-t * 160) * 0.2) * att(t, 0.0015) * tail(t, 0.45)


def tug(d=0.4):
    """옷 톡톡: 천을 두 번 살짝 당김"""
    x = zeros(d)
    for at, a in ((0.02, 0.85), (0.19, 1.0)):
        q = t_(0.17)
        place(x, (thud(q, 170, 90, 34, 40) * 0.45 + sweep(q, 1300 - 2500 * q, 0.7) * np.exp(-q * 32) * 0.6) * att(q, 0.004) * fade_out(q, 0.07) * a, at)
    return x


def bell_(d=0.6):
    """강아지 방울: 딸랑딸랑"""
    x = zeros(d)
    for k, (at, a) in enumerate(((0.01, 1.0), (0.09, 0.6), (0.2, 0.85), (0.29, 0.5))):
        q = t_(d - at)
        s = sum(g * np.sin(2 * np.pi * f * (1 + 0.006 * (k % 2)) * q) * np.exp(-q * dc) for f, g, dc in ((2890, 0.5, 15), (4130, 0.35, 19), (5620, 0.2, 26)))
        place(x, s * att(q, 0.0015) * fade_out(q, 0.2) * a, at)
    return x


def bark(d=0.35):
    """강아지 멍: 작은 개의 짧은 한마디 (전부 합성)"""
    t = t_(d)
    u = np.clip(t / 0.2, 0, 1)
    f = 340 + 260 * np.sin(np.pi * u ** 0.7) ** 1.2 - 60 * u
    s = soft_saw(f * (1 + 0.03 * np.sin(2 * np.pi * 61 * t)), t, 16)
    env = att(t, 0.008) * np.clip((0.23 - t) / 0.13, 0, 1) ** 1.2
    x = norm(bp(s, 32, 13)) * 0.7 + norm(bp(s, 13, 7)) * 0.35 + norm(bp(noise(t), 24, 7)) * 0.16
    y = x * env
    return place(y, lp(x * env, 14) * 0.18, 0.09)


def lick(d=1.0):
    """할짝할짝: 촉촉하고 짧은 소리 네 번"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.15)
        u = q / q[-1]
        s = sweep(q, 1100 + 1500 * u, 0.5) * np.sin(np.pi * u ** 0.8) ** 1.5 * 0.5
        s += tone(420 * 2 ** (1.1 * u), q) * np.sin(np.pi * u) ** 2 * 0.22
        place(x, s, 0.02 + 0.235 * k)
        q = t_(0.05)
        place(x, tone(900 + 9000 * q, q) * np.sin(np.pi * q / q[-1]) ** 2 * 0.24, 0.13 + 0.235 * k)
    return x


def leash(d=0.8):
    """목줄 쇠고리 달그락: 작은 고리가 흔들리다 잦아듦"""
    x = zeros(d)
    for k, at in enumerate((0.02, 0.11, 0.17, 0.3, 0.41, 0.55)):
        q = t_(min(0.24, d - at))
        f = (2150, 1820, 2480, 1960, 2280, 1890)[k]
        s = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * 34 * (1 + 0.35 * j)) for j, (r, g) in enumerate(((1, 0.5), (1.53, 0.35), (2.37, 0.25), (3.1, 0.12))))
        place(x, (s + norm(bp(noise(q), 9, 3)) * np.exp(-q * 170) * 0.2) * att(q, 0.001) * fade_out(q, 0.1) * 0.82 ** k, at)
    return x


def note(d=0.6):
    """공책 넘김: 한 장이 사르륵 넘어가 0.4초에 톡 내려앉음"""
    x = zeros(d)
    place(x, scrape(0.4, 1900, 0.55, 0.8), 0.01)
    grains(x, 0.05, 0.36, 22, 0.2, 6, 2)
    q = t_(0.18)
    return place(x, (norm(bp(noise(q), 18, 4)) * np.exp(-q * 48) * 0.4 + thud(q, 190, 70, 36, 40) * 0.3) * att(q, 0.003) * fade_out(q, 0.08), 0.4)


def paw(d=0.4):
    """발자국 꾹: 말랑하게 눌리는 소리"""
    t = t_(d)
    x = thud(t, 150, 130, 15, 24) * att(t, 0.006) * 0.3 + tone(460 * 2 ** (-0.7 * np.clip(t / 0.2, 0, 1)), t) * bump(t, 0, 0.26, 1.2) * 0.42
    return (x + sweep(t, 900 - 1200 * t, 0.6) * bump(t, 0, 0.2, 1.4) * 0.34) * tail(t, 0.15)


def hug(d=0.5):
    """포옥: 폭신한 천이 눌리며 따뜻한 음이 살짝"""
    t = t_(d)
    x = sweep(t, 620 + 300 * bump(t, 0, 0.3), 0.8) * bump(t, 0, 0.36, 1.1) * 0.5 + thud(t, 125, 70, 14, 22) * att(t, 0.012) * 0.45
    for f, a in ((392.0, 0.16), (493.88, 0.13), (587.33, 0.1)):
        x += tone(f, t) * a * bump(t, 0.05, d, 1.0)
    return x * tail(t, 0.18)


# ---------------------------------------------------------------- 마음과 전환

def letter(d=2.0):
    """편지 울림: 오르골 같은 네 음이 천천히 번짐"""
    t = t_(d)
    x = sum(a * tone(f, t) for f, a in ((220.0, 0.12), (329.63, 0.1))) * bump(t, 0, d, 0.9)
    for at, f, a in ((0.03, 659.26, 0.4), (0.4, 987.77, 0.34), (0.78, 880.0, 0.32), (1.16, 1318.5, 0.26)):
        q = t_(d - at)
        place(x, bell(q, f, 3.2, a, ((1, 1), (2.0, 0.2), (3.0, 0.06))) * att(q, 0.005) * fade_out(q, 0.5), at)
    return x * tail(t, 0.7)


def warm(d=1.5):
    """따뜻한 반짝: 포근한 화음 위로 작은 종이 차례로 올라감"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t)), t)
            for f, a in ((311.13, 0.28), (392.0, 0.22), (466.16, 0.22), (622.25, 0.12))) * bump(t, 0, d, 0.9)
    for k, f in enumerate((1244.5, 1568.0, 1864.7, 2489.0)):
        q = t_(d - 0.1 - 0.12 * k)
        place(x, bell(q, f, 4.5, 0.27, ((1, 1), (2.0, 0.15))) * att(q, 0.003), 0.1 + 0.12 * k)
    return x * tail(t, 0.6)


def sting(d=1.0):
    """반전 띵: 맑은 두 음이 겹쳐 멈칫, 짧게"""
    t = t_(d)
    x = bell(t, 932.33, 4, 0.5, ((1, 1), (2.0, 0.26), (3.01, 0.1))) * att(t, 0.001)
    q = t_(d - 0.13)
    place(x, bell(q, 1318.5, 4.2, 0.44, ((1, 1), (2.0, 0.2))) * att(q, 0.001), 0.13)
    x += drive(thud(t, 87.3, 60, 5, 20), 1.8) * att(t, 0.004) * 0.32
    return x * tail(t, 0.45)


def pop(d=0.3):
    """판 뿅"""
    t = t_(d)
    f = 440 * 2 ** (1.45 * np.clip(t / 0.065, 0, 1) ** 0.7)
    return (tone(f, t) + 0.2 * tone(2 * f, t)) * att(t, 0.004) * np.exp(-np.clip(t - 0.05, 0, 1) * 19) * tail(t, 0.12)


def whoosh(d=0.6):
    """장면 전환 휙"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.48, 0, 1) ** 1.8 * np.clip((1 - u) / 0.52, 0, 1) ** 1.4
    return (sweep(t, 460 * 2 ** (2.5 * bump(t, 0, d)), 0.7) + 0.25 * sweep(t, 270 + 220 * u, 0.5)) * env


def comic(d=0.4):
    """뿅: 두 번 통 튀어 오름"""
    x = zeros(d)
    for at, f0, a in ((0.0, 420, 0.8), (0.13, 560, 1.0)):
        q = t_(min(0.25, d - at))
        f = f0 * 2 ** (1.0 * np.clip(q / 0.07, 0, 1) ** 0.8)
        place(x, (tone(f, q) + 0.2 * tone(2 * f, q)) * att(q, 0.004) * np.exp(-q * 13) * fade_out(q, 0.1) * a, at)
    return x


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
ITEMS = (
    ("ac_achoo", achoo, 0.6, 0.6, 0.05, "재채기 바람 터짐(목소리 아님). 내레이션 '에취'의 '취'에 0.05초를 맞춤"),
    ("ac_achoo_chain", achoo_chain, 0.62, 3.0, 0.04, "점점 빨라지는 연속 터짐(%d번)" % len(CHAIN)),
    ("ac_year", year, 0.5, 0.9, 0.38, "1년이 휙. 0.38초에 바람이 스치고 반짝"),
    ("ac_blow", blow, 0.45, 1.0, 0.12, "민들레를 후 부는 바람(목소리 아님)"),
    ("ac_seed", seed, 0.42, 1.2, 0.04, "홀씨 둥실"),
    ("ac_nose", nose, 0.48, 0.4, 0.24, "콧속으로 쏙. 0.24초에 뽁"),
    ("ac_birds", birds, 0.42, 4.0, None, "봄 새소리와 바람. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("ac_class_amb", class_amb, 0.4, 4.0, None, "교실 부드러운 잡음(말소리 아님). 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("ac_calendar", calendar, 0.48, 0.8, 0.62, "달력 종이 휘리릭. 0.62초에 탁"),
    ("ac_grow", grow, 0.48, 0.6, 0.4, "키가 쑥. 0.4초에 톡"),
    ("ac_empty", empty, 0.45, 1.5, 0.02, "텅 빈 울림, 빈자리"),
    ("ac_run", run, 0.5, 2.0, 0.02, "길 뛰기(0.19초 간격 10걸음)"),
    ("ac_bees", bees, 0.42, 4.0, None, "봄꽃 거리 붕붕. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("ac_mirror", mirror, 0.48, 1.0, 0.0, "거울 띠잉"),
    ("ac_tug", tug, 0.42, 0.4, 0.02, "옷 톡톡(둘째 0.19초)"),
    ("ac_bell", bell_, 0.42, 0.6, 0.01, "강아지 방울 딸랑딸랑"),
    ("ac_bark", bark, 0.5, 0.35, 0.02, "강아지 멍(합성음)"),
    ("ac_lick", lick, 0.42, 1.0, 0.08, "할짝할짝(0.235초 간격 4번)"),
    ("ac_leash", leash, 0.42, 0.8, 0.02, "목줄 쇠고리 달그락"),
    ("ac_note", note, 0.42, 0.6, 0.4, "공책 넘김. 0.4초에 내려앉음"),
    ("ac_letter", letter, 0.45, 2.0, 0.03, "편지 읽는 잔잔한 울림"),
    ("ac_paw", paw, 0.48, 0.4, 0.02, "발자국 꾹"),
    ("ac_wind_sunset", wind_sunset, 0.42, 4.0, None, "노을 언덕 바람. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("ac_rewind", rewind, 0.52, 1.8, 1.55, "시간이 거꾸로. 1.55초에 톡 멈춤"),
    ("ac_warm", warm, 0.48, 1.5, 0.1, "따뜻한 반짝"),
    ("ac_hug", hug, 0.45, 0.5, 0.05, "포옥 안음"),
    ("ac_sting", sting, 0.5, 1.0, 0.0, "반전 띵(0.13초에 둘째 음)"),
    ("ac_pop", pop, 0.45, 0.3, 0.05, "판 뿅"),
    ("ac_whoosh", whoosh, 0.45, 0.6, 0.29, "장면 전환 휙(0.29초 부근이 가장 큼)"),
    ("ac_comic", comic, 0.45, 0.4, 0.13, "익살 뿅(0·0.13초 두 번)"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(2700 + i)
        base.rs.seed(2700 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("ac sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
