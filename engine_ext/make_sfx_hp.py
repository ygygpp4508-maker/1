"""20편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 녹음 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

성적이 체력(HP)으로 보이는 학교:
hp_hit(체력 깎이는 피격음), hp_drop(막대 쭉 줄어드는 하강음), hp_zero(0 이 됐을 때 쿵), hp_tick(시험 시계 째깍 3초 반복용),
hp_bell(학교 종 땡땡, 오리지널 멜로디), hp_paper(종이 펄럭/넘김), hp_pencil(연필 사각), hp_beast_rise(괴물 깨어남 우르릉 3초),
hp_beast_roar(괴물 포효, 합성 저음), hp_claw(손톱 휘두름 쉭), hp_slash_hit(손톱 맞음 쾅), hp_nodamage(데미지 무효 띵),
hp_glass(막대 유리처럼 깨짐), hp_shrink(쪼그라드는 소리 2초), hp_crumple(종이 구겨짐), hp_paper_drop(종이 툭),
hp_infinity(무한대 반짝 상승 화음), hp_sting(반전 띵), hp_chalk(분필 탁탁), hp_whoosh(장면 전환 휙)
    python make_sfx_hp.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
from make_sfx_cv import att, bell, bp, place  # noqa: E402

rs = np.random.RandomState(20)
LOOPS = ("hp_tick",)


def fade_out(q, L=0.12):
    return np.clip((q[-1] - q) / L, 0, 1) ** 2


def norm(x):
    return x / max(np.abs(x).max(), 1e-9)


def tone(f, q):
    f = np.broadcast_to(f, q.shape)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def soft_square(f, q, k=6):
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, q.shape)) / SR
    return sum(np.sin((2 * i + 1) * ph) / (2 * i + 1) ** 1.3 for i in range(k))


def soft_saw(f, q, k=10):
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, q.shape)) / SR
    return sum(np.sin((i + 1) * ph) / (i + 1) ** 1.1 for i in range(k))


def thud(q, f0=48, f1=110, dec=7.0, sweep=20):
    return tone(f0 + f1 * np.exp(-q * sweep), q) * np.exp(-q * dec)


def shimmer(q, n=10, lo=3500, hi=8000, dmin=2.0, dmax=4.5):
    return sum(np.sin(2 * np.pi * rs.uniform(lo, hi) * q + rs.uniform(0, 6)) * np.exp(-q * rs.uniform(dmin, dmax))
               * (0.5 + 0.5 * np.sin(2 * np.pi * rs.uniform(5, 12) * q)) for _ in range(n)) / n


def rustle(x, t0, t1, cnt, amp=0.4, klo=4, khi=1.6, dmin=0.01, dmax=0.04):
    """종이 바스락 알갱이: 짧은 대역 노이즈 조각을 흩뿌림"""
    for _ in range(cnt):
        s = rs.uniform(t0, t1)
        L = rs.uniform(dmin, dmax)
        q = t_(L)
        g = bp(rs.randn(len(q)), klo, khi) * np.sin(np.pi * q / L) ** 2 * rs.uniform(0.3, 1.0)
        place(x, g * amp, s)
    return x


# ---------------------------------------------------------------- 체력 막대 (게임 시스템음)

def hit(d=0.45):
    """체력 깎이는 게임식 피격음: 짧은 퍽 + 네모파 두 음 아래로 뚝 + 작은 지직"""
    x = np.zeros(int(d * SR))
    q = t_(0.06)
    place(x, lp(rs.randn(len(q)), 5) * np.exp(-q * 70) * 0.7, 0.0)
    q = t_(0.3)
    f = 440 * np.exp(-q * 4.5)
    place(x, soft_square(f, q, 5) * att(q, 0.002) * np.exp(-q * 9) * fade_out(q, 0.1) * 0.55, 0.0)
    q = t_(0.2)
    place(x, soft_square(220 * np.exp(-q * 3), q, 5) * att(q, 0.002) * np.exp(-q * 14) * fade_out(q, 0.08) * 0.35, 0.05)
    q = t_(0.18)
    place(x, thud(q, 70, 120, 18, 35) * 0.6, 0.0)
    return lp(x, 2.5)


def drop(d=1.2):
    """막대 쭉 줄어드는 하강음: 미끄러지며 내려가는 네모파 + 빠른 계단 떨림(게임 막대 감소 느낌)"""
    t = t_(d)
    f = 880 * np.exp(-t * 1.9)
    steps = np.floor(t * 30) / 30
    fs = 880 * np.exp(-steps * 1.9)
    s = soft_square(fs, t, 4) * 0.5 + tone(f, t) * 0.3
    env = att(t, 0.01) * np.clip((d - t) / 0.35, 0, 1) ** 1.5
    trem = 0.75 + 0.25 * np.sin(2 * np.pi * 15 * t)
    return lp(s * env * trem, 2.5)


def zero(d=1.6):
    """HP 0 이 됐을 때 쿵: 깊은 쿵 + 낮게 꺼지는 네모파 + 어두운 울림"""
    x = np.zeros(int(d * SR))
    q = t_(d)
    place(x, thud(q, 36, 100, 3.8, 18) * 1.3 * att(q, 0.002), 0.0)
    place(x, lp(rs.randn(len(q)), 16) * np.exp(-q * 12) * 0.7, 0.0)
    q = t_(1.0)
    place(x, soft_square(110 * np.exp(-q * 0.8), q, 4) * att(q, 0.004) * np.exp(-q * 3.5) * fade_out(q, 0.3) * 0.3, 0.02)
    q = t_(d - 0.03)
    place(x, bell(q, 196, 2.2, 0.12, ((1, 1), (2.4, 0.3))) * att(q, 0.01), 0.03)
    return x


def tick(d=3.0):
    """시험 시계 째깍 3초 반복용: 0.5초마다 째(높음)·깍(낮음) 번갈아, 원형으로 이어짐"""
    x = np.zeros(int(d * SR))
    for k in range(6):
        at = 0.01 + 0.5 * k
        q = t_(0.2)
        f = 2300.0 if k % 2 == 0 else 1750.0
        clk = bp(rs.randn(len(q)), 3, 1.7) * np.exp(-q * 650)
        pip = tone(f, q) * np.exp(-q * 80) * 0.45 + tone(f * 2.03, q) * np.exp(-q * 140) * 0.12
        body = tone(f * 0.31, q) * np.exp(-q * 60) * 0.2
        place(x, (clk * 0.6 + pip + body) * att(q, 0.0004), at)
    return x


def nodamage(d=1.4):
    """데미지 무효 띵: 맑은 금속 반사음(높은 종 + 짧은 쨍) + 위로 살짝 튀는 꼬리"""
    x = np.zeros(int(d * SR))
    q = t_(d)
    place(x, bell(q, 1568.0, 3.2, 0.5, ((1, 1), (2.0, 0.3), (2.76, 0.18), (5.4, 0.06))) * att(q, 0.0008), 0.0)
    place(x, bell(q, 2349.3, 4.0, 0.25, ((1, 1), (2.0, 0.2))) * att(q, 0.0008), 0.0)
    q = t_(0.04)
    place(x, hp(rs.randn(len(q)), 2) * np.exp(-q * 250) * 0.5, 0.0)
    q = t_(0.5)
    place(x, tone(2093 + 900 * (1 - np.exp(-q * 8)), q) * att(q, 0.01) * np.exp(-q * 7) * fade_out(q, 0.15) * 0.12, 0.04)
    return x


def glass(d=1.8):
    """막대 유리처럼 깨짐: 쨍 하는 금 + 쏟아지는 조각 딸랑 + 짧은 쿵"""
    x = np.zeros(int(d * SR))
    q = t_(0.35)
    place(x, hp(rs.randn(len(q)), 2) * np.exp(-q * 40) * 0.9 + thud(q, 90, 110, 14, 30) * 0.45, 0.0)
    q = t_(d)
    place(x, bell(q, 2637.0, 3.4, 0.28, ((1, 1), (1.52, 0.55), (2.31, 0.35), (3.4, 0.15))) * att(q, 0.001), 0.0)
    for _ in range(60):
        s = rs.uniform(0.02, 1.15) ** 1.3
        q = t_(rs.uniform(0.12, 0.45))
        a = rs.uniform(0.08, 0.3) * np.exp(-s * 1.9)
        place(x, bell(q, rs.uniform(2600, 7800), rs.uniform(12, 26), a, ((1, 1), (1.73, 0.4))) * att(q, 0.0005), s)
    return x


def infinity(d=2.6):
    """무한대 반짝 상승 화음: 빠른 위로 아르페지오(종) + 넓게 열리는 금빛 화음 + 반짝 꼬리"""
    x = np.zeros(int(d * SR))
    q = t_(0.6)
    place(x, bp(rs.randn(len(q)), 8, 2.4) * (q / 0.6) ** 2 * 0.22, 0.0)
    for k, f in enumerate((440.0, 554.4, 659.3, 880.0, 1108.7, 1318.5, 1760.0)):
        q = t_(0.6)
        place(x, bell(q, f, 5.0, 0.3, ((1, 1), (2.0, 0.25), (3.0, 0.08))) * att(q, 0.003), 0.04 + 0.055 * k)
    at = 0.45
    q = t_(d - at)
    env = att(q, 0.05) * np.exp(-q * 1.1) * fade_out(q, 0.5)
    for f in (440.0, 554.4, 659.3, 880.0, 1108.7):
        place(x, (tone(f, q) + tone(f * 1.003, q) * 0.6 + soft_square(f, q, 3) * 0.12) * env * 0.12, at)
        place(x, bell(q, f * 2, 2.0, 0.1) * att(q, 0.003), at)
    q = t_(2.0)
    place(x, shimmer(q, 12, 4000, 8500, 1.5, 3.0) * 0.25 * att(q, 0.05), at + 0.05)
    return lp(x, 2.0)


def sting(d=2.8):
    """반전 띵: 거꾸로 빨려드는 숨 + 깊은 쿵 + 어긋난 종(단2도·삼전음) + 낮은 울림"""
    x = np.zeros(int(d * SR))
    q = t_(0.42)
    place(x, bp(rs.randn(len(q)), 12, 3.0) * (q / 0.42) ** 3 * 0.35, 0.0)
    q = t_(1.8)
    place(x, lp(thud(q, 42, 80, 3.0, 16) * att(q, 0.003), 20), 0.42)
    for k, f in enumerate((622.3, 659.3, 932.3)):
        q = t_(d - 0.44)
        place(x, bell(q, f, 1.7, 0.28) * att(q, 0.002), 0.42 + 0.018 * k)
    q = t_(d - 0.47)
    place(x, tone(98.0, q) * att(q, 0.1) * np.exp(-q * 1.2) * 0.2, 0.47)
    return x


# ---------------------------------------------------------------- 학교

def school_bell(d=3.2):
    """학교 종 땡땡: 오리지널 6음 멜로디(솔-미-라-솔 / 레-솔 높이), 맑은 차임 막대 소리"""
    x = np.zeros(int(d * SR))
    mel = ((0.0, 784.0), (0.32, 659.3), (0.64, 880.0), (0.96, 784.0), (1.44, 587.3), (1.76, 784.0))
    for at, f in mel:
        q = t_(d - at)
        ch = bell(q, f, 2.4, 0.45, ((1, 1), (2.0, 0.22), (3.0, 0.1), (4.16, 0.05))) * att(q, 0.0015)
        ch += bell(q, f * 1.002, 2.6, 0.15, ((1, 1),)) * att(q, 0.0015)
        place(x, ch, at)
    q = t_(d)
    return lp(x, 2.0) * np.clip((d - q) / 0.5, 0, 1)


def paper(d=0.7):
    """종이 펄럭/넘김: 휙 넘어가는 바람 + 종이 바스락 + 끝에 착"""
    x = np.zeros(int(d * SR))
    q = t_(0.4)
    sw = bp(rs.randn(len(q)), 6, 2.0) * np.sin(np.pi * q / 0.4) ** 2
    place(x, sw * 0.4, 0.02)
    rustle(x, 0.03, 0.38, 28, 0.35, 3, 1.4, 0.008, 0.03)
    q = t_(0.08)
    place(x, bp(rs.randn(len(q)), 5, 1.6) * np.exp(-q * 80) * 0.7, 0.4)
    return x


def pencil(d=1.2):
    """연필 사각: 흑연이 종이를 긁는 사각사각 4번(짧은 획) + 끝에 톡"""
    x = np.zeros(int(d * SR))
    for k, (at, L) in enumerate(((0.0, 0.16), (0.22, 0.12), (0.4, 0.2), (0.68, 0.14))):
        q = t_(L)
        grain = hp(rs.randn(len(q)), 3) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * rs.uniform(45, 70) * q)))
        env = np.sin(np.pi * q / L) ** 0.7
        place(x, bp(grain, 4, 1.4) * env * (0.55 + 0.1 * (k % 2)), at)
    q = t_(0.05)
    place(x, bp(rs.randn(len(q)), 4, 2) * np.exp(-q * 160) * 0.5 + tone(1400, q) * np.exp(-q * 120) * 0.2, 0.9)
    return x


def chalk(d=0.9):
    """분필 탁탁: 칠판에 분필 찍는 탁 두 번 + 짧은 긁힘"""
    x = np.zeros(int(d * SR))
    for at, a in ((0.0, 1.0), (0.26, 0.85)):
        q = t_(0.12)
        k = bp(rs.randn(len(q)), 3, 1.8) * np.exp(-q * 220) + tone(1150, q) * np.exp(-q * 90) * 0.35 \
            + tone(320, q) * np.exp(-q * 60) * 0.3
        place(x, k * a * att(q, 0.0004), at)
    q = t_(0.18)
    sc = bp(rs.randn(len(q)), 3.5, 1.5) * np.sin(np.pi * q / 0.18) * (0.7 + 0.3 * np.sin(2 * np.pi * 90 * q))
    place(x, sc * 0.3, 0.32)
    return x


def crumple(d=1.1):
    """종이 구겨짐: 촘촘한 바스락 알갱이가 몰렸다가 잦아듦 + 낮은 구김"""
    x = np.zeros(int(d * SR))
    rustle(x, 0.0, 0.85, 120, 0.45, 2.5, 1.3, 0.004, 0.02)
    rustle(x, 0.05, 0.7, 40, 0.3, 8, 3.0, 0.02, 0.06)
    t = t_(d)
    return x * att(t, 0.02) * np.clip((d - t) / 0.4, 0, 1)


def paper_drop(d=0.6):
    """종이 툭: 가벼운 종이 뭉치가 바닥에 툭 + 작은 바스락"""
    x = np.zeros(int(d * SR))
    q = t_(0.15)
    place(x, lp(rs.randn(len(q)), 6) * np.exp(-q * 45) * 0.8 + thud(q, 140, 120, 30, 40) * 0.4, 0.0)
    rustle(x, 0.02, 0.25, 12, 0.18, 3, 1.4, 0.006, 0.02)
    return x


# ---------------------------------------------------------------- 낙제 괴물

def beast_rise(d=3.0):
    """괴물 깨어남 우르릉 3초: 땅 밑 저음 우르릉 + 종이 더미가 들썩이는 바스락 + 끝에 쿵"""
    t = t_(d)
    n = rs.randn(len(t))
    env = att(t, 1.2) ** 1.5 * np.clip((d - t) / 0.4, 0, 1)
    rumble = norm(lp(n, 45)) * (0.75 + 0.25 * np.sin(2 * np.pi * 5.5 * t))
    sub = tone(30 + 14 * t / d, t)
    x = (rumble * 0.7 + sub * 0.4) * env
    rustle(x, 0.6, 2.6, 90, 0.22, 2.5, 1.3, 0.006, 0.03)
    q = t_(d - 2.45)
    place(x, thud(q, 34, 80, 6, 15) * att(q, 0.003) * 0.9 + lp(rs.randn(len(q)), 12) * np.exp(-q * 14) * 0.4, 2.45)
    return x


def beast_roar(d=2.4):
    """괴물 포효 (사람 목소리 아님): 낮은 톱니파 거친 떨림 + 공명 대역 노이즈 + 종이 떨리는 지직"""
    t = t_(d)
    env = att(t, 0.18) ** 1.3 * np.clip((d - t) / 0.9, 0, 1) ** 1.4
    f = 58 + 22 * np.sin(np.pi * np.clip(t / 1.2, 0, 1)) - 8 * t
    rough = 1 + 0.12 * lp(rs.randn(len(t)), 300) * 30
    saw = soft_saw(f * (1 + 0.02 * np.sin(2 * np.pi * 23 * t)), t, 14) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 31 * t)))
    saw = lp(saw * rough, 8)
    n = rs.randn(len(t))
    growl = norm(bp(n, 40, 12)) * 0.5 + norm(bp(n, 14, 6)) * 0.25
    x = norm(saw) * 0.8 + growl * (0.7 + 0.3 * np.abs(np.sin(2 * np.pi * 29 * t)))
    x = x * env + tone(36.0, t) * env * 0.35
    rustle(x, 0.15, d - 0.6, 70, 0.18, 2.5, 1.3, 0.004, 0.02)
    return x


def claw(d=0.5):
    """손톱 휘두름 쉭: 빠르게 지나가는 바람(대역이 위로 열렸다 닫힘)"""
    t = t_(d)
    n = rs.randn(len(t))
    u = np.clip(t / 0.32, 0, 1)
    env = np.sin(np.pi * u) ** 2 * (t < 0.32)
    lo, hi = norm(bp(n, 14, 4)), norm(bp(n, 4, 1.6))
    m = np.sin(np.pi * u)
    return (lo * (1 - m) + hi * m * 0.8) * env


def slash_hit(d=1.2):
    """손톱 맞음 쾅: 쉭 끝 + 큰 충격 + 종이 찢기는 지직 + 짧은 울림"""
    x = np.zeros(int(d * SR))
    q = t_(0.1)
    place(x, norm(bp(rs.randn(len(q)), 4, 1.6)) * (q / 0.1) ** 2 * 0.4, 0.0)
    at = 0.08
    q = t_(d - at)
    bang = thud(q, 45, 130, 5.5, 26) * 1.2 + lp(rs.randn(len(q)), 6) * np.exp(-q * 18) * 0.9 \
        + hp(rs.randn(len(q)), 2.5) * np.exp(-q * 50) * 0.5
    place(x, bang * att(q, 0.0008), at)
    rustle(x, at + 0.01, at + 0.3, 30, 0.3, 2.2, 1.2, 0.004, 0.015)
    return x


def shrink(d=2.0):
    """쪼그라드는 소리 2초: 위로 빠르게 미끄러지며 작아지는 음 + 바람 빠짐 + 종이 구김"""
    t = t_(d)
    f = 120 * np.exp(t * 1.9)
    env = att(t, 0.05) * (1 - t / d) ** 1.2 * np.clip((d - t) / 0.15, 0, 1)
    wob = 1 + 0.05 * np.sin(2 * np.pi * (6 + 10 * t) * t)
    s = soft_square(f * wob, t, 4) * 0.4 + tone(f * 0.5, t) * 0.3
    air = bp(rs.randn(len(t)), 10, 3) * (1 - t / d) * 0.25
    x = (lp(s, 2.5) + air) * env
    rustle(x, 0.1, 1.6, 50, 0.2, 2.5, 1.3, 0.004, 0.02)
    return x


def whoosh(d=0.7):
    """장면 전환 휙: 부드럽게 다가왔다 지나가는 바람 + 낮은 훅"""
    t = t_(d)
    n = rs.randn(len(t))
    u = t / d
    env = (u ** 1.6) * np.clip((1 - u) / 0.45, 0, 1) ** 1.2
    m = np.clip(u * 1.3, 0, 1)
    w = norm(bp(n, 24, 6)) * (1 - m) * 0.8 + norm(bp(n, 8, 2.2)) * m * 0.6
    return w * env + tone(80 + 60 * u, t) * env * 0.15


ITEMS = (
    ("hp_hit", hit, 0.55, 0.45, "체력 깎이는 게임식 피격음(퍽 + 네모파 뚝)"),
    ("hp_drop", drop, 0.45, 1.2, "체력 막대 쭉 줄어드는 하강음"),
    ("hp_zero", zero, 0.65, 1.6, "HP 0 이 됐을 때 쿵"),
    ("hp_tick", tick, 0.4, 3.0, "시험 시계 째깍(0.5초마다 째·깍), 3초 이어 붙여 반복 가능"),
    ("hp_bell", school_bell, 0.45, 3.2, "학교 종 땡땡(오리지널 6음 멜로디)"),
    ("hp_paper", paper, 0.45, 0.7, "시험지 펄럭/넘김(0.4초에 착)"),
    ("hp_pencil", pencil, 0.4, 1.2, "연필 사각사각 4획 + 톡"),
    ("hp_beast_rise", beast_rise, 0.65, 3.0, "괴물 깨어남 우르릉 3초(2.45초에 쿵)"),
    ("hp_beast_roar", beast_roar, 0.65, 2.4, "괴물 포효(합성 저음, 사람 목소리 아님)"),
    ("hp_claw", claw, 0.5, 0.5, "손톱 휘두름 쉭"),
    ("hp_slash_hit", slash_hit, 0.65, 1.2, "손톱 맞음 쾅(0.08초에 충격)"),
    ("hp_nodamage", nodamage, 0.5, 1.4, "데미지 무효 띵(맑은 반사음)"),
    ("hp_glass", glass, 0.55, 1.8, "체력 막대 유리처럼 깨짐"),
    ("hp_shrink", shrink, 0.5, 2.0, "괴물 쪼그라드는 소리 2초"),
    ("hp_crumple", crumple, 0.45, 1.1, "종이 구겨짐"),
    ("hp_paper_drop", paper_drop, 0.45, 0.6, "구겨진 종이 바닥에 툭"),
    ("hp_infinity", infinity, 0.5, 2.6, "HP ∞ 반짝 상승 화음"),
    ("hp_sting", sting, 0.55, 2.8, "반전 띵(0.42초에 쿵)"),
    ("hp_chalk", chalk, 0.45, 0.9, "분필 탁탁"),
    ("hp_whoosh", whoosh, 0.45, 0.7, "장면 전환 휙"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for name, fn, pk, _, _ in ITEMS:
        x = np.asarray(fn(), dtype=np.float64)
        x = x - x.mean()
        x = edge(x) if name not in LOOPS else x
        save(os.path.join(out, name + ".wav"), x, pk)
    print("hp sfx ok")


if __name__ == "__main__":
    main()
