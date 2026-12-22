"""21편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 녹음 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

매일 아침 직업이 바뀌는 마을:
jb_bell(아침 종 땡땡, 오리지널 3음), jb_midnight_bell(자정 큰 종 깊게 3번), jb_card_fall(카드 살랑 내려옴), jb_card_ding(카드 멈춤 띵),
jb_card_king(왕 카드 짧은 팡파르), jb_tick(큰 시계 째깍 3초 반복용), jb_clock_stop(쇠 톱니 끼이익 멈춤 쿵), jb_gear_grind(톱니 갈림 2초),
jb_gear_turn(톱니 덜컥덜컥 3초 반복용), jb_clunk(철컥 맞물림), jb_hammer(망치 쇠 깡 2번), jb_broom(빗자루 쓱쓱 2번), jb_oil(기름 쪼르륵),
jb_climb(사다리 오르는 쿵쿵), jb_rush(여러 발소리 우르르 3초), jb_sheep_bell(양 목방울 딸랑), jb_sting(반전 띵), jb_whoosh(장면 전환 휙),
jb_sparkle(백지 카드 반짝 상승 화음), jb_cheer_bells(축하 작은 종들 2초)
    python make_sfx_jb.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
from make_sfx_cv import att, bell, bp, place  # noqa: E402

rs = np.random.RandomState(21)
LOOPS = ("jb_tick", "jb_gear_turn")

# 쇠막대·쇠판처럼 배음이 어긋난 울림
IRON = ((1, 1.0), (2.76, 0.55), (5.40, 0.3), (8.93, 0.14))
# 큰 청동 종: 웅(0.5)·본음·단3도·5도·옥타브
BRONZE = ((0.5, 0.45), (1.0, 0.8), (1.19, 0.4), (1.5, 0.35), (2.0, 1.0), (2.67, 0.45), (3.01, 0.4), (4.1, 0.25))


def blank(d):
    return np.zeros(int(d * SR))


def noise(q):
    return rs.randn(len(q))


def norm(x):
    return x / max(np.abs(x).max(), 1e-9)


def fade_out(q, L=0.12):
    return np.clip((q[-1] - q) / L, 0, 1) ** 2


def tone(f, q):
    return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, q.shape)) / SR)


def thud(q, f0=48, f1=110, dec=7.0, sweep=20):
    return tone(f0 + f1 * np.exp(-q * sweep), q) * np.exp(-q * dec)


def wrap(x, y, at):
    """반복용 소리: 끝을 넘어간 꼬리를 앞으로 돌려 붙여 이음매를 없앰"""
    i = (int(at * SR) + np.arange(len(y))) % len(x)
    np.add.at(x, i, y)
    return x


def ring(L, f, dec, amp=1.0, harm=IRON, a=0.0006):
    q = t_(L)
    return bell(q, f, dec, amp, harm) * att(q, a) * fade_out(q, min(0.12, L / 2))


def tap(L, k_lo, k_hi, dec, amp=1.0):
    """딱딱한 것이 부딪히는 짧은 노이즈"""
    q = t_(L)
    return norm(bp(noise(q), k_lo, k_hi)) * np.exp(-q * dec) * att(q, 0.0004) * fade_out(q, L / 3) * amp


def knock(L, f, dec, amp=1.0):
    """나무 통 울림"""
    q = t_(L)
    return (tone(f * (1 + 0.25 * np.exp(-q * 60)), q) + 0.45 * tone(f * 2.3, q) * np.exp(-q * dec)) \
        * np.exp(-q * dec) * att(q, 0.001) * fade_out(q, L / 3) * amp


# ---------------------------------------------------------------- 종

def morning_bell(d=2.8):
    """아침 종 땡땡: 오리지널 3음(도#-솔#-파#), 마지막 음이 길게 남음"""
    x = blank(d)
    for at, f, a in ((0.0, 554.4, 0.9), (0.42, 830.6, 0.85), (0.84, 740.0, 1.0)):
        L = d - at
        place(x, ring(L, f, 1.9, a, ((0.5, 0.25), (1, 1), (1.2, 0.18), (2.0, 0.45), (3.01, 0.16), (4.17, 0.07)), 0.0012), at)
        place(x, ring(L, f * 1.0025, 2.1, a * 0.35, ((1, 1), (2.0, 0.3)), 0.0012), at)
        place(x, tap(0.03, 6, 2, 160, 0.18 * a), at)
    return x * fade_out(t_(d), 0.7)


def midnight_bell(d=4.0):
    """자정 큰 종 깊게 3번: 청동 종 배음 + 나무 공이 쿵, 마지막 울림은 부드럽게 사라짐"""
    x = blank(d)
    for at, a in ((0.0, 0.9), (1.15, 0.95), (2.3, 1.0)):
        L = d - at
        place(x, ring(L, 164.8, 0.95, a, BRONZE, 0.003), at)
        place(x, ring(L, 165.5, 1.0, a * 0.4, BRONZE, 0.003), at)  # 살짝 어긋난 두 겹 -> 웅웅 맥놀이
        q = t_(0.4)
        place(x, thud(q, 60, 90, 12, 25) * fade_out(q) * 0.45 * a, at)
        place(x, tap(0.05, 20, 5, 90, 0.4 * a), at)
    return x * fade_out(t_(d), 1.1)


def cheer_bells(d=2.0):
    """축하 작은 종들: 5음계 작은 종이 여기저기서 겹쳐 울림"""
    x = blank(d)
    scale = np.array((1108.7, 1244.5, 1480.0, 1661.2, 1864.7, 2217.5, 2489.0))
    s = 0.0
    k = 0
    while s < 1.35:
        f = scale[(k * 3 + rs.randint(0, 2)) % len(scale)]
        place(x, ring(min(0.8, d - s), f, 5.0, rs.uniform(0.55, 1.0), ((1, 1), (2.0, 0.3), (2.92, 0.12)), 0.001), s)
        s += rs.uniform(0.07, 0.12)
        k += 1
    for f in (554.4, 740.0, 1108.7):
        place(x, ring(d - 0.02, f, 1.8, 0.5, ((1, 1), (2, 0.3)), 0.002), 0.02)
    return x * fade_out(t_(d), 0.55)


def sheep_bell(d=1.1):
    """양 목방울 딸랑: 작은 놋쇠 방울이 흔들리며 다섯 번, 점점 약하게"""
    x = blank(d)
    for at, a in ((0.0, 1.0), (0.13, 0.65), (0.29, 0.85), (0.44, 0.45), (0.63, 0.3)):
        f = 1240 * rs.uniform(0.985, 1.015)
        place(x, ring(min(0.45, d - at), f, 9, a, ((1, 1), (1.47, 0.6), (2.09, 0.45), (3.3, 0.2))), at)
        place(x, tap(0.02, 4, 1.8, 260, 0.25 * a), at)
    return x


# ---------------------------------------------------------------- 직업 카드

def card_fall(d=2.0):
    """카드 살랑 내려오는 휘리릭: 좌우로 흔들릴 때마다 바람이 부풀고, 얇은 판이 파르르. 2초(떨어지는 동작 길이)"""
    t = t_(d)
    n = noise(t)
    sway = np.abs(np.sin(2 * np.pi * 0.95 * t ** 1.05)) ** 1.6
    soft, bright = norm(bp(n, 22, 7)), norm(bp(n, 8, 2.6))
    env = att(t, 0.12) * (1 - 0.45 * t / d) * np.clip((d - t) / 0.3, 0, 1)
    flut = 0.72 + 0.28 * np.sin(2 * np.pi * np.cumsum(17 + 7 * sway) / SR)
    air = (soft * (1 - 0.6 * sway) + bright * 0.75 * sway) * (0.12 + 0.88 * sway) * flut
    glide = tone(980 - 210 * t + 50 * np.sin(2 * np.pi * 0.95 * t), t) * sway * 0.07
    return (air + glide) * env


def card_ding(d=1.3):
    """카드 멈출 때 맑은 띵"""
    x = blank(d)
    place(x, ring(d, 1480.0, 3.6, 1.0, ((1, 1), (2.0, 0.28), (3.0, 0.1)), 0.001), 0.0)
    place(x, ring(d - 0.05, 2217.5, 4.5, 0.4, ((1, 1), (2.0, 0.15)), 0.001), 0.05)
    return x * fade_out(t_(d), 0.35)


def brass(f, L, amp=1.0):
    """금관 합성: 세게 불수록 높은 배음이 열리는 톱니 배음 합 (3대 겹침)"""
    q = t_(L)
    env = att(q, 0.035) * (0.75 + 0.25 * np.exp(-q * 9)) * np.clip((L - q) / min(0.16, L / 3), 0, 1) ** 1.3
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.4 * q) * np.clip((q - 0.18) / 0.2, 0, 1)
    y = 0
    for det in (0.997, 1.0, 1.0035):
        ph = 2 * np.pi * np.cumsum(f * det * vib * (1 - 0.02 * np.exp(-q * 55))) / SR + rs.uniform(0, 6)
        for k in range(1, 13):
            if f * k < 9000:
                y = y + np.sin(k * ph) / k ** 0.8 * env ** (1 + 0.28 * k)
    return y * amp / 6


def card_king(d=2.0):
    """왕 카드 반짝 팡파르: 짧은 금관 빰-빰-빠암(오리지널) + 금빛 반짝"""
    x = blank(d)
    for at, L, ch in ((0.0, 0.17, (370.0, 554.4)), (0.18, 0.17, (415.3, 622.3)), (0.36, 1.25, (370.0, 466.2, 554.4, 740.0))):
        for f in ch:
            place(x, brass(f, L, 0.8 / len(ch) ** 0.5), at)
    q = t_(0.3)
    place(x, thud(q, 80, 90, 12, 25) * fade_out(q) * 0.4, 0.36)
    for k, f in enumerate((1480.0, 1864.7, 2217.5, 2960.0, 3729.3)):
        place(x, ring(0.9, f, 5, 0.22, ((1, 1), (2, 0.2)), 0.001), 0.4 + 0.07 * k)
    return x * fade_out(t_(d), 0.3)


def sparkle(d=2.4):
    """백지 카드 빛 반짝 상승 화음: 유리종 아르페지오가 올라가 부드러운 화음으로 열림"""
    x = blank(d)
    for k, f in enumerate((554.4, 740.0, 830.6, 1108.7, 1480.0, 1661.2, 2217.5)):
        place(x, ring(1.0, f, 3.8, 0.4, ((1, 1), (2.0, 0.22), (3.0, 0.07)), 0.003), 0.075 * k)
    at = 0.45
    q = t_(d - at)
    env = att(q, 0.25) * np.exp(-q * 0.9) * fade_out(q, 0.8)
    for f in (370.0, 554.4, 740.0, 830.6, 1108.7):
        place(x, (tone(f, q) + tone(f * 1.004, q) * 0.7) * env * 0.13, at)
    for _ in range(12):
        s = rs.uniform(0.5, 1.6)
        place(x, ring(0.4, rs.choice((2217.5, 2960.0, 3322.4, 4434.9)), 10, 0.1, ((1, 1),), 0.002), s)
    return x


def sting(d=2.4):
    """반전 띵: 짧게 빨려드는 숨 뒤 0.3초에 낮은 쿵과 어두운 종"""
    x = blank(d)
    q = t_(0.3)
    place(x, norm(bp(noise(q), 14, 3.5)) * (q / 0.3) ** 3 * np.clip((0.3 - q) / 0.012, 0, 1) * 0.35, 0.0)
    q = t_(1.2)
    place(x, thud(q, 52, 95, 4, 18) * att(q, 0.003) * fade_out(q, 0.3), 0.3)
    for f, a in ((554.4, 0.4), (587.3, 0.3), (830.6, 0.35), (277.2, 0.3)):
        place(x, ring(d - 0.3, f, 1.6, a, a=0.002, harm=((1, 1), (2.0, 0.3), (3.01, 0.12))), 0.3)
    return x * fade_out(t_(d), 0.6)


def whoosh(d=0.6):
    """장면 전환 휙"""
    t = t_(d)
    n = noise(t)
    u = t / d
    env = np.sin(np.pi * u ** 0.8) ** 2.2
    m = np.sin(np.pi * u ** 0.8)
    return (norm(bp(n, 26, 7)) * (1 - 0.7 * m) + norm(bp(n, 9, 2.6)) * 0.8 * m) * env + tone(110 + 90 * m, t) * env * 0.12


# ---------------------------------------------------------------- 시계탑

def tick(d=3.0):
    """큰 시계 째깍 3초 반복용: 0.5초마다 쇠 걸쇠 '째' / 낮은 '깍', 탑 안 나무 울림"""
    x = blank(d)
    for k in range(6):
        at = 0.02 + 0.5 * k
        hi = k % 2 == 0
        wrap(x, tap(0.03, 5, 1.8, 260, 0.6), at)
        wrap(x, ring(0.22, 1320.0 if hi else 980.0, 26, 0.45), at)
        wrap(x, knock(0.25, 250.0 if hi else 190.0, 26, 0.7), at + 0.004)
        wrap(x, tap(0.02, 6, 2.2, 300, 0.2), at + 0.045)  # 걸쇠가 되튀는 잔소리
    return x


def scrape(t, f, rough, gate):
    """쇠끼리 긁힘: 불규칙하게 떨리는 삐걱 음 + 거친 쇳가루 노이즈"""
    jit = 1 + 0.025 * norm(lp(noise(t), 900)) + 0.012 * np.sin(2 * np.pi * 7.3 * t)
    ph = 2 * np.pi * np.cumsum(f * jit) / SR
    s = np.sin(ph) + 0.6 * np.sin(2.03 * ph + 1) + 0.4 * np.sin(3.11 * ph) + 0.2 * np.sin(4.7 * ph)
    chat = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * np.cumsum(np.broadcast_to(rough, t.shape)) / SR))
    chat = lp(chat, 60)
    return (s * 0.32 + norm(bp(noise(t), 9, 2.4)) * 0.6) * chat * gate


def clock_stop(d=2.2):
    """쇠 톱니 끼이익 멈춤 쿵: 도는 소리가 느려지며 끼이익 -> 1.25초에 쿵, 쇠 울림이 남음"""
    x = blank(d)
    for at in (0.0, 0.17, 0.4, 0.72):
        place(x, tap(0.04, 8, 2.5, 140, 0.4), at)
        place(x, knock(0.2, 210, 26, 0.4), at)
    L = 1.2
    q = t_(L)
    f = 1050 * np.exp(-q * 0.75)
    gate = att(q, 0.25) * np.clip((L - q) / 0.05, 0, 1)
    place(x, lp(scrape(q, f, 60 - 34 * q / L, gate), 3) * 0.95, 0.06)
    at = 1.25
    q = t_(0.9)
    place(x, thud(q, 55, 120, 6, 22) * att(q, 0.001) * fade_out(q, 0.3) * 1.0, at)
    place(x, tap(0.12, 30, 4, 45, 0.7), at)
    place(x, ring(d - at, 311.1, 3.6, 0.6), at)
    return x


def gear_grind(d=2.0):
    """톱니 안 맞아 갈리는 소리: 세 번 물리려다 드르륵 미끄러짐"""
    x = blank(d)
    for at, L, f in ((0.0, 0.6, 760), (0.66, 0.55, 700), (1.26, 0.7, 820)):
        q = t_(L)
        gate = att(q, 0.03) * np.clip((L - q) / 0.12, 0, 1) * (0.7 + 0.3 * q / L)
        place(x, lp(scrape(q, f * (1 + 0.18 * q / L), 34 + 14 * q / L, gate), 3) * 0.75, at)
        for k in range(int(L * 20)):  # 이빨이 하나씩 튕김
            s = at + k / 20 + rs.uniform(0, 0.012)
            place(x, ring(0.09, rs.uniform(520, 680), 50, 0.3), s)
            place(x, tap(0.02, 7, 2.4, 260, 0.28), s)
        place(x, knock(0.2, 150, 22, 0.6), at)
    return x * np.clip((d - t_(d)) / 0.1, 0, 1)


def gear_turn(d=3.0):
    """톱니 돌아가는 덜컥덜컥 3초 반복용: 0.25초마다 이빨 하나, 네 번째마다 묵직하게 + 낮게 구르는 소리"""
    x = blank(d)
    n = len(x)
    # 바탕 구르는 소리: 주파수 영역에서 만든 노이즈라 3초마다 정확히 이어짐
    fr = np.fft.rfftfreq(n, 1 / SR)
    mag = np.exp(-((np.log(np.maximum(fr, 1) / 170)) / 0.55) ** 2)
    roll = norm(np.fft.irfft(mag * np.exp(1j * rs.uniform(0, 2 * np.pi, len(fr))), n))
    t = t_(d)
    x += roll * 0.16 * (0.75 + 0.25 * np.cos(2 * np.pi * 4 * t))
    for k in range(12):
        at = 0.02 + 0.25 * k
        big = k % 4 == 0
        a = 1.0 if big else rs.uniform(0.5, 0.62)
        wrap(x, knock(0.26, 175 if big else 235, 22, 0.6 * a), at)
        wrap(x, tap(0.035, 9, 2.4, 150, 0.65 * a), at)
        wrap(x, ring(0.2, 610 if big else 720, 24, 0.42 * a), at)
        wrap(x, tap(0.025, 8, 3, 220, 0.22 * a), at + 0.085)
    return x


def clunk(d=0.9):
    """철컥 맞물림: 철(가벼운 걸림) - 컥(0.11초, 묵직하게 들어맞음) + 짧은 쇠 울림"""
    x = blank(d)
    place(x, tap(0.03, 5, 1.8, 200, 0.5), 0.0)
    place(x, ring(0.12, 1150, 40, 0.4), 0.0)
    at = 0.11
    q = t_(0.4)
    place(x, thud(q, 75, 130, 13, 35) * att(q, 0.0008) * fade_out(q) * 0.85, at)
    place(x, tap(0.06, 12, 2.5, 90, 0.8), at)
    place(x, ring(d - at, 392.0, 7.5, 0.6), at)
    place(x, knock(0.25, 190, 20, 0.5), at)
    return x


# ---------------------------------------------------------------- 마을 일

def hammer(d=1.3):
    """망치 쇠 깡 2번 (0초, 0.5초)"""
    x = blank(d)
    for at, a, f in ((0.0, 0.88, 905.0), (0.5, 1.0, 922.0)):
        place(x, ring(d - at, f, 6.5, a * 0.7), at)
        place(x, ring(d - at, f * 1.52, 9, a * 0.3), at)
        place(x, tap(0.03, 6, 1.6, 200, a * 0.8), at)
        q = t_(0.18)
        place(x, thud(q, 110, 120, 24, 40) * fade_out(q, 0.06) * 0.6 * a, at)
    return x


def broom(d=1.3):
    """빗자루 쓱쓱 2번: 굵은 솔이 돌바닥을 쓸고 지나감"""
    x = blank(d)
    for at, L, a in ((0.0, 0.5, 1.0), (0.62, 0.55, 0.9)):
        q = t_(L)
        u = q / L
        n = noise(q)
        env = np.sin(np.pi * u ** 0.75) ** 1.4
        body = norm(bp(n, 12, 4)) * (1 - u) + norm(bp(n, 7, 2.4)) * (0.35 + 0.65 * u)
        grit = 0.72 + 0.28 * norm(lp(noise(q), 260))
        place(x, body * env * grit * a, at)
        for _ in range(26):  # 솔 끝이 돌 틈에 걸리는 작은 알갱이
            s = at + L * rs.beta(2.2, 2.2)
            place(x, tap(0.012, 5, 1.8, 300, rs.uniform(0.05, 0.2) * a), s)
    return x


def oil(d=1.6):
    """기름 쪼르륵: 음이 올라가는 물방울이 촘촘히 이어지다 끝에 똑, 똑"""
    x = blank(d)
    s = 0.0
    while s < 1.0:
        u = s
        L = rs.uniform(0.035, 0.07)
        q = t_(L)
        f0 = rs.uniform(430, 760) * (1 + 0.45 * u)
        g = tone(f0 * (1 + 7 * q), q) * np.sin(np.pi * q / L) ** 1.5
        place(x, g * rs.uniform(0.4, 0.9) * min(1, 0.4 + s * 5), s)
        s += rs.uniform(0.018, 0.04)
    q = t_(1.05)
    place(x, norm(bp(noise(q), 30, 9)) * np.sin(np.pi * q / 1.05) ** 0.8 * 0.16, 0.0)
    for at, f, a in ((1.16, 640, 0.75), (1.36, 760, 0.55)):
        q = t_(0.1)
        place(x, tone(f * (1 + 6 * q), q) * np.exp(-q * 38) * att(q, 0.003) * fade_out(q, 0.04) * a, at)
    return np.tanh(x * 1.3)  # 방울이 겹쳐 튀는 꼭대기를 부드럽게


def climb(d=1.8):
    """사다리 오르는 쿵쿵: 나무 가로대 디딤 5번 + 살짝 삐걱"""
    x = blank(d)
    for k in range(5):
        at = 0.02 + 0.33 * k + rs.uniform(-0.012, 0.012) * (k > 0)
        a = 1.0 if k % 2 == 0 else 0.8
        place(x, knock(0.28, 175 + 9 * k, 19, 0.75 * a), at)
        place(x, knock(0.17, 410 + 20 * k, 28, 0.6 * a), at)
        place(x, tap(0.05, 24, 5, 80, 0.6 * a), at)
        place(x, tap(0.03, 12, 4, 130, 0.18), at + 0.13)  # 손이 다음 칸 잡는 소리
        if k in (1, 3):
            q = t_(0.13)
            cr = tone(330 + 260 * q / 0.13 + 18 * np.sin(2 * np.pi * 44 * q), q) * np.sin(np.pi * q / 0.13) ** 2
            place(x, cr * 0.09, at + 0.07)
    return x


def rush(d=3.0):
    """여러 발소리 우르르 (사람 목소리 없음): 여덟 명이 저마다 다른 박자로 돌바닥을 뛰어 다가왔다 지나감"""
    x = blank(d)
    for p in range(8):
        step = rs.uniform(0.25, 0.33)
        s = rs.uniform(0.0, step)
        f = rs.uniform(130, 220)
        amp = rs.uniform(0.55, 1.0)
        dull = rs.uniform(7, 14)
        while s < d - 0.2:
            a = amp * rs.uniform(0.75, 1.0) * np.sin(np.pi * (0.12 + 0.8 * s / d)) ** 1.2
            place(x, knock(0.13, f * rs.uniform(0.94, 1.06), 38, 0.42 * a), s)
            place(x, tap(0.05, 30, dull * 0.7, 75, 0.8 * a), s)
            place(x, tap(0.03, 9, 3, 130, 0.24 * a), s + 0.045)
            s += step * rs.uniform(0.95, 1.05)
    t = t_(d)
    x += norm(bp(noise(t), 70, 22)) * np.sin(np.pi * t / d) ** 2 * 0.22
    return x * att(t, 0.15) * np.clip((d - t) / 0.7, 0, 1)


ITEMS = (
    ("jb_bell", morning_bell, 0.5, "아침 종 땡땡(오리지널 3음: 0, 0.42, 0.84초)"),
    ("jb_midnight_bell", midnight_bell, 0.65, "자정 큰 종 깊게 3번(0, 1.15, 2.3초)"),
    ("jb_card_fall", card_fall, 0.4, "직업 카드 살랑 내려오는 휘리릭(카드 동작 2초와 같은 길이)"),
    ("jb_card_ding", card_ding, 0.45, "카드가 머리 위에 멈출 때 맑은 띵"),
    ("jb_card_king", card_king, 0.55, "왕 카드 짧은 금관 팡파르(0.36초에 큰 화음)"),
    ("jb_tick", tick, 0.4, "큰 시계 째깍(0.5초마다 째·깍), 이어 붙여 반복"),
    ("jb_clock_stop", clock_stop, 0.65, "시계 멈춤: 끼이익 후 1.25초에 쿵"),
    ("jb_gear_grind", gear_grind, 0.5, "톱니가 안 맞아 갈리는 드르륵 3번"),
    ("jb_gear_turn", gear_turn, 0.45, "톱니 돌아가는 덜컥덜컥(0.25초마다), 이어 붙여 반복"),
    ("jb_clunk", clunk, 0.65, "철컥 맞물림(0.11초에 '컥')"),
    ("jb_hammer", hammer, 0.5, "망치로 쇠 깡 2번(0, 0.5초)"),
    ("jb_broom", broom, 0.4, "빗자루 쓱쓱 2번(0, 0.62초)"),
    ("jb_oil", oil, 0.4, "기름 쪼르륵 + 끝에 똑똑"),
    ("jb_climb", climb, 0.5, "나무 사다리 오르는 쿵쿵 5번(약 0.33초 간격)"),
    ("jb_rush", rush, 0.55, "여러 사람 발소리 우르르(목소리 없음)"),
    ("jb_sheep_bell", sheep_bell, 0.4, "양 목방울 딸랑"),
    ("jb_sting", sting, 0.55, "반전 띵(0.3초에 쿵)"),
    ("jb_whoosh", whoosh, 0.45, "장면 전환 휙"),
    ("jb_sparkle", sparkle, 0.45, "백지 카드 빛 반짝 상승 화음"),
    ("jb_cheer_bells", cheer_bells, 0.45, "축하 작은 종들"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for name, fn, pk, _ in ITEMS:
        x = np.asarray(fn(), dtype=np.float64)
        x = x - x.mean()
        x = edge(x, a=0.001) if name not in LOOPS else x
        save(os.path.join(out, name + ".wav"), x, pk)
    print("jb sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
