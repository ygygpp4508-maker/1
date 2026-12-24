"""22편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 녹음 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

모두가 비웃은 내 스킬은 '청소', 그런데 보스가 얼룩이었다: cl_*.wav (이름·길이·용도는 아래 ITEMS)
    python make_sfx_cl.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_sfx_hp as base  # noqa: E402
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
from make_sfx_cv import att, bell, bp, place  # noqa: E402
from make_sfx_hp import fade_out, norm, shimmer, soft_saw, soft_square, thud, tone  # noqa: E402

rs = np.random.RandomState(22)


# ---------------------------------------------------------------- 도구

def noise(q):
    return rs.randn(len(q))


def sweep(q, freq, width=0.55, bands=14, lo=80, hi=12000):
    """중심 주파수가 시간에 따라 매끄럽게 움직이는 대역 노이즈. freq: 시간별 Hz(배열), width: 대역 폭(옥타브 감각)"""
    n = len(q)
    m = 1 << int(np.ceil(np.log2(n + 4096)))
    X = np.fft.rfft(rs.randn(n), m)
    lf = np.log2(np.maximum(np.fft.rfftfreq(m, 1 / SR), 1.0))
    cs = np.linspace(np.log2(lo), np.log2(hi), bands)
    step = cs[1] - cs[0]
    target = np.log2(np.broadcast_to(freq, (n,)))
    out = np.zeros(n)
    for c in cs:
        b = np.fft.irfft(X * np.exp(-0.5 * ((lf - c) / (step * 0.6)) ** 2), m)[:n]
        out += b / max(b.std(), 1e-9) * np.exp(-0.5 * ((target - c) / width) ** 2)
    return norm(out)


def drop_(f, L=0.09, rise=0.6, dec=30):
    """물방울/거품 하나: 음이 살짝 올라가며 꺼지는 사인"""
    q = t_(L)
    return tone(f * (1 + rise * q / L), q) * att(q, 0.003) * np.exp(-q * dec) * fade_out(q, L * 0.4)


def drops(x, t0, t1, cnt, flo, fhi, amp, Llo=0.04, Lhi=0.1, rise=0.6, dec=30):
    for _ in range(cnt):
        f = flo * (fhi / flo) ** rs.uniform()
        place(x, drop_(f, rs.uniform(Llo, Lhi), rise, dec) * amp * rs.uniform(0.3, 1), rs.uniform(t0, t1))
    return x


def drive(x, g):
    """저음을 살짝 눌러 배음을 만듦 (휴대폰 스피커에서도 들리게)"""
    return np.tanh(norm(x) * g) / np.tanh(g)


def tail(t, L):
    return np.clip((t[-1] - t) / L, 0, 1) ** 1.5


def bump(t, a, b, p=1.0):
    """a~b 구간의 둥근 봉우리"""
    u = np.clip((t - a) / (b - a), 0, 1)
    return np.sin(np.pi * u) ** p


def sparkle(x, t0, t1, cnt, notes, amp, dec=6.0):
    """시간에 흩뿌린 맑은 작은 종 (음계 안의 음만 써서 불협 없음)"""
    for k in range(cnt):
        at = t0 + (t1 - t0) * (k + rs.uniform(0, 0.8)) / cnt
        q = t_(min(0.9, len(x) / SR - at))
        if len(q) < 480:
            continue
        place(x, bell(q, notes[rs.randint(len(notes))], dec, amp * rs.uniform(0.4, 1), ((1, 1), (2.0, 0.2)))
              * att(q, 0.002) * fade_out(q, 0.15), at)
    return x


PENTA = (2093.0, 2349.3, 2637.0, 3136.0, 3520.0, 4186.0)


# ---------------------------------------------------------------- 청소

def wipe(d=0.4):
    """쓱: 젖은 걸레가 한 번 지나가는 맑은 마찰음"""
    t = t_(d)
    u = t / d
    x = sweep(t, 1500 * 2 ** (1.7 * u)) * bump(t, 0, d * 0.93, 1.5)
    x += sweep(t, 500 + 300 * u) * bump(t, 0, d * 0.8, 1.5) * 0.35
    return drops(x, 0.12, 0.3, 3, 900, 1800, 0.12)


def wipe_big(d=1.0):
    """크게 쓱 + 반짝: 넓게 밀고 지나간 뒤 0.5초부터 맑은 반짝"""
    t = t_(d)
    x = sweep(t, 700 * 2 ** (2.9 * np.clip(t / 0.55, 0, 1))) * bump(t, 0, 0.62, 1.2)
    x += sweep(t, 260 + 300 * t) * bump(t, 0, 0.5, 1.4) * 0.5
    drops(x, 0.2, 0.5, 6, 700, 1900, 0.14)
    for k, f in enumerate((2093.0, 2637.0, 3136.0)):
        q = t_(d - 0.48 - 0.05 * k)
        place(x, bell(q, f, 5.0, 0.22, ((1, 1), (2.0, 0.2))) * att(q, 0.002) * fade_out(q, 0.2), 0.48 + 0.05 * k)
    return x


def squeak(d=0.42):
    """뽀득: 깨끗한 면을 문지르는 짧은 두 번의 고무 마찰음"""
    x = np.zeros(int(d * SR))
    for at, L, f0, f1, a in ((0.0, 0.15, 820, 1250, 0.8), (0.18, 0.2, 980, 1650, 1.0)):
        q = t_(L)
        u = q / L
        f = (f0 + (f1 - f0) * u ** 1.5) * (1 + 0.025 * np.sin(2 * np.pi * 55 * q))
        s = soft_saw(f, q, 6) * (0.75 + 0.25 * np.sin(2 * np.pi * 70 * q))
        place(x, (lp(s, 4) * 0.6 + bp(noise(q), 8, 3) * 0.12) * np.sin(np.pi * u) ** 0.8 * a, at)
    return x


def splash(d=1.0):
    """물 철퍽: 낮은 철퍽 + 퍼지는 물보라 + 떨어지는 방울"""
    x = np.zeros(int(d * SR))
    q = t_(d)
    place(x, sweep(q, 2600 * np.exp(-q * 3.5) + 500, 0.8) * att(q, 0.006) * np.exp(-q * 7), 0.0)
    place(x, thud(q, 90, 160, 14, 25) * att(q, 0.002) * 0.6, 0.0)
    return drops(x, 0.08, 0.75, 22, 500, 2200, 0.28) * tail(q, 0.25)


def mop_drop(d=0.5):
    """대걸레 짚는 툭: 나무 자루의 톡 + 젖은 걸레의 푹"""
    x = np.zeros(int(d * SR))
    q = t_(d)
    x += thud(q, 105, 90, 20, 40) * att(q, 0.001) * 0.8
    x += (tone(410, q) * np.exp(-q * 38) * 0.4 + tone(985, q) * np.exp(-q * 60) * 0.2) * att(q, 0.001)
    x += lp(noise(q), 9) * np.exp(-q * 35) * 0.45 * att(q, 0.001)
    return x * tail(q, 0.2)


# ---------------------------------------------------------------- 먹물과 보스

def ink_bubble(d=2.0):
    """먹물 부글: 크고 느린 거품이 뽀글뽀글"""
    t = t_(d)
    x = lp(noise(t), 60) * bump(t, 0, d, 0.5)
    x = norm(x) * 0.14
    drops(x, 0.03, d - 0.3, 26, 130, 420, 0.7, 0.09, 0.2, 0.9, 14)
    drops(x, 0.1, d - 0.25, 14, 420, 800, 0.25, 0.05, 0.1, 0.7, 25)
    return x * tail(t, 0.25)


def ink_spread(d=1.5):
    """번지는 소리: 축축하게 스며 퍼지는 스르륵 + 낮은 불안한 음"""
    t = t_(d)
    u = t / d
    env = att(t, 0.25) * tail(t, 0.5)
    x = sweep(t, 350 * 2 ** (1.6 * u), 0.7) * (0.75 + 0.25 * np.sin(2 * np.pi * (5 + 5 * u) * t)) * 0.7
    x += drive(tone(92 - 22 * u, t) + 0.6 * tone(97.5 - 22 * u, t), 1.8) * 0.45
    return drops(x * env, 0.15, 1.2, 14, 220, 620, 0.25, 0.06, 0.14, 0.8, 20)


def boss_rise(d=3.0):
    """먹물왕이 솟아오름: 점점 커지는 우르릉 + 부글거림 + 2.4초에 쿵"""
    t = t_(d)
    u = t / d
    env = np.clip(t / 2.3, 0, 1) ** 1.4 * tail(t, 0.6)
    x = drive(lp(noise(t), 55) * (0.75 + 0.25 * np.sin(2 * np.pi * 6 * t)), 2.2) * 0.6
    x += drive(tone(38 + 26 * u, t) + 0.5 * tone(76 + 53 * u, t), 2.5) * 0.45
    x += sweep(t, 260 + 520 * u, 0.7) * 0.6
    x = x * env
    drops(x, 0.3, 2.3, 30, 120, 420, 0.3, 0.1, 0.2, 0.9, 14)
    q = t_(d - 2.4)
    place(x, (drive(thud(q, 42, 110, 5, 16), 2.2) + lp(noise(q), 9) * np.exp(-q * 14) * 0.5)
          * att(q, 0.003) * tail(q, 0.3) * 0.9, 2.4)
    return x


def boss_roar(d=2.4):
    """먹물왕 포효 (합성 저음, 사람 목소리 아님): 젖은 저음 울부짖음"""
    t = t_(d)
    env = att(t, 0.22) ** 1.4 * tail(t, 0.95)
    f = 52 + 30 * bump(t, 0, 1.7) - 5 * t
    s = soft_saw(f * (1 + 0.025 * np.sin(2 * np.pi * 19 * t)), t, 18) + 0.7 * soft_saw(f * 1.493, t, 12)
    s = s * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 13.5 * t)))
    body = drive(lp(s, 16), 2.4) * 0.7 + norm(bp(s, 60, 14)) * 0.35
    air = sweep(t, 260 + 420 * bump(t, 0, 1.9), 0.6) * (0.65 + 0.35 * np.sin(2 * np.pi * 27 * t)) * 0.45
    return drops((body + air) * env, 0.3, 1.7, 16, 140, 380, 0.22, 0.08, 0.18, 0.8, 16)


def boss_grow(d=1.2):
    """부풀어 커짐: 고무처럼 위로 부푸는 저음 + 0.85초에 퉁"""
    t = t_(d)
    u = np.clip(t / 0.85, 0, 1)
    f = 60 * 2 ** (1.5 * u ** 1.4) * (1 + 0.04 * np.sin(2 * np.pi * 11 * t))
    env = att(t, 0.06) * (0.35 + 0.65 * u) * np.clip((0.95 - t) / 0.12, 0, 1)
    x = drive(tone(f, t) + 0.5 * tone(f * 2, t) + 0.25 * tone(f * 3, t), 1.8) * env * 0.7
    x += soft_saw(f * 3, t, 5) * env * 0.22
    x += sweep(t, 420 * 2 ** (1.8 * u), 0.6) * env * 0.6
    q = t_(d - 0.85)
    place(x, drive(thud(q, 62, 130, 9, 22), 2.0) * att(q, 0.003) * tail(q, 0.2), 0.85)
    return x


def boss_punch(d=1.5):
    """주먹 쾅: 0.12초에 큰 충격 + 물 튀김 + 잔해 우르르"""
    x = np.zeros(int(d * SR))
    q = t_(0.13)
    place(x, sweep(q, 300 + 5000 * q) * (q / 0.13) ** 2 * 0.35 * fade_out(q, 0.01), 0.0)
    q = t_(d - 0.12)
    place(x, drive(thud(q, 44, 150, 5.5, 22), 4.0) * att(q, 0.001) * 0.9, 0.12)
    place(x, lp(noise(q), 5) * np.exp(-q * 17) * att(q, 0.001) * 0.5, 0.12)
    place(x, sweep(q, 1500 * np.exp(-q * 2.5) + 380, 0.8) * np.exp(-q * 5) * att(q, 0.002) * 1.5, 0.12)
    place(x, norm(lp(noise(q), 40)) * np.exp(-q * 3.2) * att(q, 0.02) * 0.35, 0.12)
    drops(x, 0.2, 0.9, 16, 260, 1000, 0.2)
    return x * tail(t_(d), 0.4)


def boss_wash(d=3.0):
    """물처럼 씻겨 내려감: 어두운 물이 맑은 물로 바뀌며 쏴아 흘러내림 + 끝에 잔잔한 방울과 반짝"""
    t = t_(d)
    u = t / d
    env = att(t, 0.12) * (0.55 + 0.45 * bump(t, 0, 2.0)) * np.clip((d - t) / 1.5, 0, 1) ** 1.3
    x = sweep(t, 450 * 2 ** (2.6 * np.clip(u * 1.3, 0, 1)), 0.9) * env
    x += sweep(t, 900 - 550 * u, 0.6) * env * 0.5
    x += drive(tone(88 * np.exp(-t * 0.35), t), 1.6) * np.exp(-t * 1.6) * att(t, 0.05) * 0.4
    drops(x, 0.1, 2.0, 60, 350, 1800, 0.22)
    drops(x, 1.9, 2.8, 9, 800, 2000, 0.2)
    sparkle(x, 1.3, 2.6, 9, PENTA, 0.13)
    return x * tail(t, 0.3)


def vanish(d=0.6):
    """사라짐 뿅: 맑게 위로 톡 튀는 음 + 작은 반짝"""
    x = np.zeros(int(d * SR))
    q = t_(0.2)
    f = 420 * 2 ** (2.1 * (q / 0.2) ** 0.8)
    place(x, (tone(f, q) + 0.2 * tone(2 * f, q)) * att(q, 0.004) * np.clip((0.2 - q) / 0.08, 0, 1) * 0.8, 0.0)
    for at, f0 in ((0.13, 2637.0), (0.18, 3520.0)):
        q = t_(d - at)
        place(x, bell(q, f0, 8, 0.25, ((1, 1), (2.0, 0.2))) * att(q, 0.002) * fade_out(q, 0.15), at)
    return x


def refill(d=1.5):
    """다시 차오름: 병에 물이 차듯 음이 올라가는 꿀렁꿀렁 + 어두운 저음"""
    t = t_(d)
    u = t / d
    x = drive(tone(55 + 45 * u, t) + 0.5 * tone(110 + 90 * u, t), 2.0) * 0.3
    x += sweep(t, 260 * 2 ** (1.7 * u), 0.45) * (0.6 + 0.4 * np.sin(2 * np.pi * (6 + 4 * u) * t)) * 0.45
    x = x * att(t, 0.15) * (0.4 + 0.6 * u)
    for k in range(13):
        at = 0.05 + 1.2 * (k / 13) ** 0.9
        place(x, drop_(170 * 2 ** (1.6 * at / d), 0.13, 0.8, 16) * (0.45 + 0.35 * at / d), at)
    return x * tail(t, 0.2)


# ---------------------------------------------------------------- 스킬과 하늘

def bolt(d=1.6):
    """번개 쾅: 찢는 지직 + 0.06초에 쾅 + 멀어지는 우르릉"""
    x = np.zeros(int(d * SR))
    for _ in range(26):
        at = rs.uniform(0, 1) ** 1.6 * 0.35
        q = t_(rs.uniform(0.004, 0.02))
        place(x, hp(noise(q), 6) * np.sin(np.pi * q / q[-1]) * rs.uniform(0.15, 0.45) * (1 - at * 2), at)
    q = t_(d - 0.06)
    place(x, lp(noise(q), 3) * np.exp(-q * 20) * att(q, 0.0008) * 0.5, 0.06)
    place(x, drive(thud(q, 48, 170, 5, 28), 2.6) * att(q, 0.001) * 0.9, 0.06)
    place(x, sweep(q, 2600 * np.exp(-q * 3) + 420, 0.9) * np.exp(-q * 6) * att(q, 0.001) * 0.9, 0.06)
    roll = 0.6 + 0.4 * np.sin(2 * np.pi * 3.7 * q + 1) * np.sin(2 * np.pi * 5.9 * q)
    place(x, norm(lp(noise(q), 34)) * roll * np.exp(-q * 2.4) * att(q, 0.03) * 0.5, 0.06)
    return x * tail(t_(d), 0.45)


def fire(d=1.2):
    """화르륵: 확 붙는 불길 + 일렁임 + 탁탁 불티"""
    t = t_(d)
    flick = 0.7 + 0.3 * norm(lp(noise(t), 1800))
    env = att(t, 0.07) * np.exp(-t * 2.2) * tail(t, 0.35)
    x = (sweep(t, 420 + 1300 * bump(t, 0, 0.5), 0.9) * 0.9 + norm(lp(noise(t), 60)) * 0.4) * env * flick
    for _ in range(16):
        q = t_(rs.uniform(0.004, 0.012))
        place(x, bp(noise(q), 5, 1.8) * np.sin(np.pi * q / q[-1]) * rs.uniform(0.08, 0.25), rs.uniform(0.12, 0.85))
    return x


def ice(d=1.1):
    """얼음 쨍: 유리 같은 맑은 쨍 + 잘게 얼어붙는 짜작"""
    x = np.zeros(int(d * SR))
    q = t_(d)
    for f, a, k in ((1864.7, 0.5, 5), (2793.8, 0.4, 6), (4186.0, 0.2, 8), (5587.7, 0.1, 10)):
        x += bell(q, f, k, a, ((1, 1), (2.71, 0.15))) * att(q, 0.001)
    x += hp(noise(q), 3) * np.exp(-q * 90) * 0.3 * att(q, 0.0008)
    x += thud(q, 180, 160, 22, 40) * 0.3
    for k in range(18):
        r = t_(rs.uniform(0.005, 0.015))
        place(x, tone(rs.uniform(2600, 5600), r) * np.sin(np.pi * r / r[-1]) ** 2 * rs.uniform(0.05, 0.2), 0.03 + 0.4 * rs.uniform() ** 1.3)
    return x * tail(q, 0.35)


def sky_tear(d=2.0):
    """하늘 찢어짐: 두꺼운 천이 길게 찢기듯 갈라지는 소리 + 깊은 울림"""
    t = t_(d)
    u = np.clip(t / 1.45, 0, 1)
    env = att(t, 0.08) * (0.45 + 0.55 * u) * np.clip((1.6 - t) / 0.18, 0, 1)
    x = sweep(t, 600 * 2 ** (2.3 * u), 0.7) * env * 0.8
    at = 0.03
    while at < 1.5:
        q = t_(rs.uniform(0.008, 0.022))
        k = 700 * 2 ** (2.0 * at / 1.5 + rs.uniform(-0.4, 0.4))
        g = bp(noise(q), 0.443 * SR / k * 1.8, 0.443 * SR / k / 1.8)
        place(x, norm(g) * np.sin(np.pi * q / q[-1]) * rs.uniform(0.2, 0.6) * (0.5 + 0.5 * at / 1.5), at)
        at += rs.uniform(0.008, 0.026)
    low = drive(tone(70 - 18 * t / d, t) + 0.6 * tone(104 - 27 * t / d, t), 2.4)
    x += low * att(t, 0.4) * tail(t, 0.7) * 0.45
    q = t_(d - 1.45)
    place(x, drive(thud(q, 50, 120, 6, 20), 2.2) * att(q, 0.003) * tail(q, 0.3) * 0.7, 1.45)
    return x


def step_light(k):
    """빛 발판 딩 (k=0~3, 도·미·솔·높은도로 올라감): 톡 딛는 느낌 + 맑은 종"""
    f = (1046.5, 1318.5, 1568.0, 2093.0)[k]

    def fn(d=0.9):
        q = t_(d)
        x = bell(q, f, 4.5, 0.6, ((1, 1), (2.0, 0.28), (3.01, 0.1))) * att(q, 0.002)
        x += bell(q, f * 1.5, 6, 0.18, ((1, 1),)) * att(q, 0.02)
        x += thud(q, 190, 90, 28, 40) * 0.25
        return x * tail(q, 0.35)
    return fn


def core(d=1.3):
    """한 점 발견 띵: 또렷하고 단단한 높은 한 음 + 가는 여운"""
    q = t_(d)
    x = bell(q, 2349.3, 3.4, 0.6, ((1, 1), (2.0, 0.22), (2.99, 0.08))) * att(q, 0.001)
    x += bell(q, 1174.7, 3.0, 0.3, ((1, 1),)) * att(q, 0.003)
    x += hp(noise(q), 3) * np.exp(-q * 260) * 0.2
    return x * tail(q, 0.45)


def stars(d=2.5):
    """별 쏟아짐: 높은 데서 내려오며 흩어지는 맑은 종 + 포근한 화음"""
    t = t_(d)
    x = np.zeros(len(t))
    scale = (4186.0, 3520.0, 3136.0, 2637.0, 2349.3, 2093.0, 1760.0, 1568.0, 1318.5, 1174.7, 1046.5)
    for k in range(34):
        u = k / 34
        i = int(np.clip(round(u * 10 + rs.uniform(-1.6, 1.6)), 0, 10))
        at = 1.75 * u + rs.uniform(0, 0.04)
        q = t_(min(0.75, d - at))
        place(x, bell(q, scale[i], 5.5, rs.uniform(0.15, 0.38), ((1, 1), (2.0, 0.18))) * att(q, 0.002) * fade_out(q, 0.2), at)
    for f, a in ((523.25, 0.14), (659.26, 0.1), (783.99, 0.1)):
        x += tone(f, t) * a * bump(t, 0.1, d, 1.2)
    x += sweep(t, 7500 - 1800 * t, 0.4) * bump(t, 0, 2.0, 1.5) * 0.06
    return x * tail(t, 0.6)


def awaken(d=1.5):
    """각성석 울림: 둥글게 부풀었다 퍼지는 돌종 울림 + 위로 반짝"""
    t = t_(d)
    env = att(t, 0.12) ** 1.3 * np.exp(-t * 1.2) * tail(t, 0.6)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 5 * t)), t)
            for f, a in ((261.6, 0.45), (392.0, 0.35), (523.25, 0.3), (787.0, 0.16), (1046.5, 0.12))) * env
    x += thud(t, 98, 60, 6, 20) * att(t, 0.004) * 0.35
    return sparkle(x, 0.2, 0.85, 7, PENTA, 0.14, 5)


def card(d=0.55):
    """스킬 카드 뜸: 짧은 휙 + 두 음 딩"""
    t = t_(d)
    x = sweep(t, 900 + 6000 * t) * bump(t, 0, 0.17, 1.5) * 0.3
    for at, f in ((0.08, 1318.5), (0.16, 1975.5)):
        q = t_(d - at)
        place(x, bell(q, f, 9, 0.5, ((1, 1), (2.0, 0.25))) * att(q, 0.002) * fade_out(q, 0.18), at)
    return x


def fail(d=0.7):
    """시시한 삑: 힘없이 처지는 장난감 같은 삐익"""
    x = np.zeros(int(d * SR))
    q = t_(0.13)
    place(x, soft_square(740, q, 4) * att(q, 0.006) * np.clip((0.13 - q) / 0.03, 0, 1) * 0.6, 0.0)
    q = t_(0.48)
    f = 560 * np.exp(-q * 1.5) * (1 + 0.03 * np.sin(2 * np.pi * 9 * q))
    place(x, soft_square(f, q, 4) * att(q, 0.008) * np.clip((0.48 - q) / 0.3, 0, 1) * 0.6, 0.18)
    return lp(x, 6)


def flush(d=2.0):
    """변기 물 내림 (개그): 달칵 + 쏴아 + 1.35초부터 꼬르륵"""
    x = np.zeros(int(d * SR))
    q = t_(0.06)
    place(x, (bp(noise(q), 8, 3) * 0.5 + tone(620, q) * 0.4) * np.exp(-q * 80) * fade_out(q, 0.03), 0.0)
    q = t_(d - 0.08)
    env = att(q, 0.15) * np.clip((1.6 - q) / 0.9, 0, 1) ** 1.2
    swirl = 0.78 + 0.22 * np.sin(2 * np.pi * (3 * q + 2.2 * q ** 2))
    place(x, sweep(q, 1900 * np.exp(-q * 0.9) + 250, 0.95) * env * swirl * 0.8, 0.08)
    for k in range(9):
        at = 1.3 + 0.055 * k
        place(x, drop_(330 - 17 * k, 0.09, 0.9, 16) * (0.55 - 0.03 * k), at)
    return x * tail(t_(d), 0.2)


def sting(d=2.4):
    """반전 띵: 맑은 종 두 음이 겹치며 멈칫 + 낮은 받침음"""
    t = t_(d)
    x = bell(t, 880.0, 2.0, 0.5, ((1, 1), (2.0, 0.3), (3.01, 0.14), (4.2, 0.05))) * att(t, 0.001)
    q = t_(d - 0.14)
    place(x, bell(q, 1318.5, 2.2, 0.38, ((1, 1), (2.0, 0.22))) * att(q, 0.001), 0.14)
    x += drive(thud(t, 73.4, 70, 2.2, 20), 1.8) * att(t, 0.004) * 0.35
    x += shimmer(t, 8, 3000, 6000) * att(t, 0.2) * 0.12
    return x * tail(t, 0.9)


def whoosh(d=0.6):
    """장면 전환 휙: 다가왔다 지나가는 부드러운 바람"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.55, 0, 1) ** 1.8 * np.clip((1 - u) / 0.45, 0, 1) ** 1.3
    return sweep(t, 380 * 2 ** (3.0 * bump(t, 0, d * 1.1)), 0.7) * env


# 이름, 함수, 피크, 길이(초), 용도
ITEMS = (
    ("cl_wipe", wipe, 0.5, 0.4, "쓱. 맑은 걸레질 한 번"),
    ("cl_wipe_big", wipe_big, 0.55, 1.0, "크게 쓱(0~0.6초) + 반짝(0.48초부터). 주먹·보스 닦는 결정타"),
    ("cl_squeak", squeak, 0.42, 0.42, "뽀득. 깨끗하게 닦인 자리"),
    ("cl_splash", splash, 0.55, 1.0, "물 철퍽"),
    ("cl_mop_drop", mop_drop, 0.55, 0.5, "대걸레 짚는 툭"),
    ("cl_ink_bubble", ink_bubble, 0.45, 2.0, "먹물 부글부글"),
    ("cl_ink_spread", ink_spread, 0.45, 1.5, "먹물·발자국이 번지는 소리"),
    ("cl_boss_rise", boss_rise, 0.65, 3.0, "보스 솟아오름 우르릉(2.4초에 쿵)"),
    ("cl_boss_roar", boss_roar, 0.65, 2.4, "보스 포효(합성 저음, 사람 목소리 아님)"),
    ("cl_boss_grow", boss_grow, 0.6, 1.2, "보스가 부풀어 커짐(0.85초에 퉁)"),
    ("cl_boss_punch", boss_punch, 0.65, 1.5, "보스 주먹 쾅(0.12초에 충격)"),
    ("cl_boss_wash", boss_wash, 0.55, 3.0, "보스가 물처럼 씻겨 내려감(1.3초부터 반짝)"),
    ("cl_vanish", vanish, 0.5, 0.6, "주먹·팔·다리 사라짐 뿅"),
    ("cl_refill", refill, 0.5, 1.5, "지운 자리에 먹물이 다시 차오름"),
    ("cl_bolt", bolt, 0.65, 1.6, "번개 쾅(0.06초에 충격)"),
    ("cl_fire", fire, 0.55, 1.2, "불꽃 화르륵"),
    ("cl_ice", ice, 0.5, 1.1, "얼음 쨍"),
    ("cl_sky_tear", sky_tear, 0.6, 2.0, "하늘 찢어짐(1.45초에 쿵)"),
    ("cl_step_light1", step_light(0), 0.45, 0.9, "빛 발판 딩 1(도, 가장 낮음)"),
    ("cl_step_light2", step_light(1), 0.45, 0.9, "빛 발판 딩 2(미)"),
    ("cl_step_light3", step_light(2), 0.45, 0.9, "빛 발판 딩 3(솔)"),
    ("cl_step_light4", step_light(3), 0.45, 0.9, "빛 발판 딩 4(높은 도)"),
    ("cl_core", core, 0.5, 1.3, "가슴의 한 점 발견 띵"),
    ("cl_stars", stars, 0.5, 2.5, "별 쏟아짐"),
    ("cl_awaken", awaken, 0.5, 1.5, "각성석 울림"),
    ("cl_card", card, 0.45, 0.55, "스킬 카드·등급 판 뜸"),
    ("cl_fail", fail, 0.4, 0.7, "시시한 삑('청소' 카드 개그)"),
    ("cl_flush", flush, 0.5, 2.0, "변기 물 내림(1.3초부터 꼬르륵)"),
    ("cl_sting", sting, 0.5, 2.4, "반전 띵"),
    ("cl_whoosh", whoosh, 0.45, 0.6, "장면 전환 휙(0.33초가 가장 큼)"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, _, _) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(2200 + i)
        base.rs.seed(2200 + i)
        x = np.asarray(fn(), dtype=np.float64)
        # 18Hz 아래의 치우침만 제거 (평균을 빼면 앞뒤 끝이 0 에서 떨어짐)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("cl sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
