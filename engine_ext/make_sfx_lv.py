"""32편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

레벨이 거꾸로 내려가는 용사: lv_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_lv.py <out_root>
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
from make_sfx_cl import bump, drive, drops, noise, sweep, tail  # noqa: E402
from make_sfx_mu import flutter, grains, scrape, swell, wind, wood, zeros  # noqa: E402
from make_sfx_pk import groan  # noqa: E402
from make_sfx_kw import cave, crackle, metal  # noqa: E402

rs = cl.rs
# 이야기의 핵심 소리: 이 영상을 위해 지은 세 음 레-미-라 (짧고-짧고-길게). 내려갈 때는 같은 음을 뒤집어 라-미-레
UP = (587.33, 659.26, 880.0)
DOWN = UP[::-1]
RISE_AT = (0.02, 0.13, 0.25)
FALL_AT = (0.02, 0.15, 0.30)


def note(q, f, dec, a):
    """레벨 소리의 음색: 둥근 금빛 종"""
    return bell(q, f, dec, a, ((1, 1), (2.0, 0.3), (3.0, 0.12), (5.02, 0.03))) * att(q, 0.003)


def boom(q, f=52, dec=7, g=2.8):
    """휴대폰에서도 들리는 묵직한 쿵"""
    k = 1 + 0.6 * np.exp(-q * 30)
    mid = (tone(f * 5 * k, q) * 0.34 + tone(f * 7.6 * k, q) * 0.24 + tone(f * 11.3 * k, q) * 0.1) * np.exp(-q * dec * 1.7)
    return drive(thud(q, f, 130, dec, 24), g) * 0.55 + mid + norm(bp(noise(q), 34, 9)) * np.exp(-q * dec * 2.4) * 0.3


def rocks(x, t0, t1, cnt, flo, fhi, amp):
    """돌덩이가 부딪는 소리를 흩뿌림"""
    for _ in range(cnt):
        at = rs.uniform(t0, t1)
        q = t_(min(0.18, len(x) / SR - at))
        f = flo * (fhi / flo) ** rs.uniform()
        s = wood(q, f, rs.uniform(30, 55), 0.6) + norm(bp(noise(q), 26, 6)) * np.exp(-q * 45) * 0.6 + thud(q, f * 0.4, 60, 26, 40) * 0.5
        place(x, s * att(q, 0.002) * fade_out(q, 0.07) * amp * rs.uniform(0.35, 1), at)
    return x


# ---------------------------------------------------------------- 괴물

def stomp(d=0.6, f=50):
    """거인 발 쿵: 0.03초, 돌 알갱이가 잘게 튐"""
    x = zeros(d)
    q = t_(d - 0.03)
    place(x, (boom(q, f, 8) + norm(bp(noise(q), 60, 14)) * np.exp(-q * 20) * 0.55) * att(q, 0.003), 0.03)
    rocks(x, 0.07, max(0.3, d - 0.3), 7, 320, 900, 0.17)
    return x * tail(t_(d), 0.25)


def stomps(d=3.0):
    """쿵쿵쿵: 0.03초부터 0.5초 간격 여섯 걸음"""
    x = zeros(d)
    for k in range(6):
        place(x, norm(stomp(0.6, 50 if k % 2 == 0 else 56)) * (1 if k % 2 == 0 else 0.86), 0.5 * k)
    return x * tail(t_(d), 0.12)


def golem_roar(d=1.4):
    """돌 갈리는 으르렁: 0.5초 부근이 가장 큼. 목소리가 아니라 맷돌처럼 갈리는 돌"""
    t = t_(d)
    env = np.clip(t / 0.35, 0, 1) ** 1.2 * np.clip((d - t) / 0.75, 0, 1) ** 1.2
    f = 30 + 16 * bump(t, 0, d)
    grind = 0.35 + 0.65 * np.clip(0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR + 1.5 * norm(lp(noise(t), 2000))), 0, 1) ** 1.5
    x = (drive(bp(noise(t), 130, 24), 2.4) * 0.75 + sweep(t, 340 + 320 * bump(t, 0, d), 0.7) * 0.75 + norm(bp(noise(t), 16, 6)) * 0.16) * grind * env
    place(x, groan(1.1, 44, 58, 0.5), 0.12)
    return rocks(x, 0.15, 1.05, 11, 260, 700, 0.22) * tail(t, 0.3)


def crumble(d=1.8):
    """바위 무너짐: 0.05초 쩍, 우르르 쏟아져 0.95초에 가장 큰 덩이가 쿵"""
    t = t_(d)
    x = (norm(lp(noise(t), 70)) * 0.4 + norm(bp(noise(t), 70, 18)) * 0.42) * bump(t, 0, 1.5, 1.2) * (0.5 + 0.5 * flutter(t, 1800))
    q = t_(0.3)
    place(x, (wood(q, 420, 24, 0.7) + norm(bp(noise(q), 20, 4)) * np.exp(-q * 45) * 0.6) * fade_out(q, 0.12), 0.05)
    rocks(x, 0.12, 0.95, 26, 180, 750, 0.55)
    rocks(x, 0.95, 1.5, 9, 300, 1000, 0.28)
    q = t_(d - 0.95)
    place(x, boom(q, 48, 7) * att(q, 0.003) * 1.35, 0.95)
    grains(x, 0.3, 1.65, 60, 0.12, 12, 3)
    return x * tail(t, 0.35)


def toad(d=0.7):
    """꾸룩: 0.04초 꾸, 0.28초 루욱. 물주머니가 부풀었다 떨리는 소리"""
    x = zeros(d)
    for at, L, f0, f1, a in ((0.04, 0.2, 150, 205, 0.75), (0.28, 0.36, 128, 92, 1.0)):
        q = t_(L)
        u = q / L
        pulse = 0.25 + 0.75 * np.clip(np.sin(2 * np.pi * np.cumsum(34 - 9 * u) / SR), 0, 1) ** 0.8
        s = soft_saw(f0 * (f1 / f0) ** u, q, 14)
        s = norm(bp(s, 80, 32)) * 0.75 + norm(bp(s, 32, 14)) * 0.35
        place(x, s * pulse * np.sin(np.pi * u ** 0.7) ** 0.8 * a, at)
    drops(x, 0.3, 0.52, 5, 260, 520, 0.16, 0.05, 0.1, 0.7, 26)
    return x * tail(t_(d), 0.12)


def splash(d=0.8):
    """늪 철퍽: 0.04초에 걸쭉하게, 방울이 후두둑"""
    x = zeros(d)
    q = t_(d - 0.04)
    s = sweep(q, 1500 * np.exp(-q * 6) + 300, 0.9) * np.exp(-q * 7.5) * 0.9 + thud(q, 88, 110, 13, 22) * 0.6 + norm(lp(noise(q), 36)) * np.exp(-q * 9) * 0.35
    place(x, s * att(q, 0.006), 0.04)
    drops(x, 0.14, 0.62, 20, 240, 850, 0.3, 0.04, 0.11, 0.9, 26)
    return x * tail(t_(d), 0.3)


def flap(d=1.2):
    """큰 날개: 0.18초와 0.72초에 두 번 후웅"""
    x = zeros(d)
    for at, a in ((0.0, 1.0), (0.54, 0.9)):
        q = t_(0.6)
        u = q / 0.6
        env = np.clip(u / 0.3, 0, 1) ** 1.6 * np.clip((1 - u) / 0.7, 0, 1) ** 1.8
        s = sweep(q, 260 + 520 * np.exp(-((u - 0.3) / 0.2) ** 2), 0.8) * 0.9 + norm(lp(noise(q), 90)) * 0.45 + sweep(q, 2400, 0.7) * 0.1 * flutter(q, 700)
        place(x, s * env * a, at)
    return x * tail(t_(d), 0.12)


def screech(d=0.9):
    """얼음 새 울음: 0.05초부터 올라갔다 내려오는 유리 피리 같은 두 겹 소리. 날카로운 고음은 눌러 둠"""
    t = t_(d)
    u = np.clip((t - 0.04) / 0.78, 0, 1)
    f = 900 * 2 ** (0.62 * np.sin(np.pi * u ** 0.65)) * (1 + 0.022 * np.sin(2 * np.pi * 23 * t))
    env = np.sin(np.pi * u ** 0.55) ** 0.9
    x = (tone(f, t) * 0.55 + tone(f * 1.505, t) * 0.24 + tone(f * 2.01, t) * 0.1) * (0.72 + 0.28 * np.sin(2 * np.pi * 46 * t)) * env
    x += sweep(t, f * 1.2, 0.35) * env * 0.35
    return cave(lp(x, 5), (0.09, 0.19), 0.22, 9) * tail(t, 0.2)


def ice(d=0.9):
    """얼음 깨짐: 0.04초 쩍, 조각이 짤그랑"""
    x = zeros(d)
    q = t_(0.35)
    place(x, (wood(q, 760, 26, 0.7) + norm(bp(noise(q), 12, 3)) * np.exp(-q * 55) * 0.8 + thud(q, 150, 160, 20, 40) * 0.5) * fade_out(q, 0.12) * att(q, 0.0012), 0.04)
    for at in (0.1, 0.15, 0.23):
        q = t_(0.1)
        place(x, (wood(q, rs.uniform(900, 1500), 60, 0.45) + norm(bp(noise(q), 9, 3)) * np.exp(-q * 110) * 0.4) * fade_out(q, 0.05), at)
    for _ in range(15):
        at = 0.14 + 0.55 * rs.uniform() ** 1.4
        L = min(0.24, d - at)
        q = t_(L)
        place(x, bell(q, rs.uniform(1700, 3600), 22, rs.uniform(0.07, 0.2), ((1, 1), (1.53, 0.4))) * att(q, 0.0015) * fade_out(q, L * 0.5), at)
    return x * tail(t_(d), 0.3)


def chain(d=0.9):
    """쇠사슬 휘두름: 차르륵 돌아 0.5초에 가장 빠름, 0.68초 짤랑"""
    t = t_(d)
    x = sweep(t, 300 * 2 ** (1.6 * bump(t, 0.05, 0.85)), 0.8) * bump(t, 0.08, 0.82, 1.5) * 0.5
    at = 0.04
    while at < 0.72:
        q = t_(0.12)
        place(x, metal(q, rs.uniform(820, 1500), 42, 0.42 * (0.4 + 0.6 * np.sin(np.pi * at / 0.78))) * fade_out(q, 0.05), at)
        at += 0.055 - 0.028 * np.sin(np.pi * at / 0.8) + rs.uniform(-0.004, 0.004)
    q = t_(d - 0.68)
    place(x, (metal(q, 620, 20, 0.75) + thud(q, 120, 90, 22, 40) * 0.5) * fade_out(q, 0.12), 0.68)
    return x * tail(t, 0.12)


def unlock(d=0.7):
    """커다란 자물쇠: 0.04초 찰, 0.16초 철컥 하고 고리가 풀림"""
    x = zeros(d)
    q = t_(0.12)
    place(x, (metal(q, 900, 48, 0.5) + wood(q, 700, 60, 0.4)) * fade_out(q, 0.05), 0.04)
    q = t_(d - 0.16)
    place(x, metal(q, 392, 11, 0.9) + (thud(q, 98, 130, 16, 34) * 0.8 + wood(q, 310, 34, 0.6)) * att(q, 0.0015), 0.16)
    q = t_(0.2)
    place(x, metal(q, 640, 26, 0.3) * fade_out(q, 0.1), 0.33)
    return x * tail(t_(d), 0.25)


# ---------------------------------------------------------------- 싸움

def swing(d=0.4):
    """칼 휘두름: 0.15초 부근이 가장 큼"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.38, 0, 1) ** 2 * np.clip((1 - u) / 0.62, 0, 1) ** 1.7
    f = 600 * 2 ** (1.9 * np.exp(-((u - 0.4) / 0.22) ** 2))
    return (sweep(t, f, 0.45) + 0.2 * tone(f * 1.1, t) * np.clip(u / 0.4, 0, 1)) * env


def swing_big(d=0.8):
    """크게 휘두름: 0.32초 부근이 가장 큼, 낮고 두터움"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.4, 0, 1) ** 2.2 * np.clip((1 - u) / 0.6, 0, 1) ** 1.7
    g = np.exp(-((u - 0.42) / 0.22) ** 2)
    return (sweep(t, 260 * 2 ** (2.0 * g), 0.7) + 0.4 * sweep(t, 900 * 2 ** (1.1 * g), 0.5) + norm(lp(noise(t), 70)) * 0.4) * env


def hit(d=0.5):
    """타격: 0.02초 퍽"""
    x = zeros(d)
    q = t_(d - 0.02)
    place(x, (drive(thud(q, 84, 210, 15, 32), 2.6) * 0.62 + norm(bp(noise(q), 22, 4)) * np.exp(-q * 32) * 0.85 + wood(q, 420, 28, 0.55)) * att(q, 0.0015), 0.02)
    return x * tail(t_(d), 0.2)


def hit_big(d=1.0):
    """큰 타격: 0.03초 콰앙, 낮은 울림이 남음"""
    x = zeros(d)
    q = t_(d - 0.03)
    place(x, (boom(q, 50, 5, 3.2) + norm(bp(noise(q), 40, 5)) * np.exp(-q * 15) * 0.75 + norm(lp(noise(q), 40)) * np.exp(-q * 5) * 0.35 + metal(q, 330, 15, 0.22)) * att(q, 0.002), 0.03)
    rocks(x, 0.12, 0.55, 6, 300, 800, 0.14)
    return x * tail(t_(d), 0.45)


def armor(d=0.6):
    """갑옷 철컥: 0.03초, 0.12초에 묵직하게"""
    x = zeros(d)
    for at, f, dec, a in ((0.03, 740, 26, 0.6), (0.12, 520, 17, 1.0), (0.24, 1080, 28, 0.25)):
        q = t_(min(0.36, d - at))
        place(x, (metal(q, f, dec, a) + thud(q, 118, 100, 22, 36) * 0.5 * a) * fade_out(q, 0.14), at)
    return x * tail(t_(d), 0.18)


def drag(d=1.2):
    """검 끄는 소리: 돌바닥에 쇠 끝이 드르르륵. 0.05초부터"""
    t = t_(d)
    u = np.clip((t - 0.04) / 1.08, 0, 1)
    env = np.sin(np.pi * u ** 0.6) ** 0.8
    rate = 26 + 12 * np.sin(np.pi * u)
    rub = 0.3 + 0.7 * np.clip(np.sin(2 * np.pi * np.cumsum(rate) / SR + 1.2 * norm(lp(noise(t), 2400))), 0, 1) ** 1.4
    s = sweep(t, 1500 + 500 * np.sin(np.pi * u), 0.7) * 0.6 + norm(bp(noise(t), 40, 14)) * 0.45
    s += (tone(1130 + 40 * u, t) * 0.12 + tone(1790 + 60 * u, t) * 0.06) * flutter(t, 500)
    x = s * rub * env
    grains(x, 0.1, 1.0, 22, 0.16, 9, 3)
    return x * tail(t, 0.2)


def snap(d=0.8):
    """검 부러짐: 0.04초 쨍강, 0.34·0.52초 조각이 바닥에 땡그랑"""
    x = zeros(d)
    q = t_(0.62)
    s = metal(q, 1040, 9, 0.7) + norm(bp(noise(q), 9, 2.6)) * np.exp(-q * 70) * 0.7 + drive(thud(q, 120, 200, 20, 40), 2) * 0.55 + wood(q, 560, 34, 0.5)
    place(x, s * att(q, 0.001) * fade_out(q, 0.25), 0.04)
    for at, f, a in ((0.34, 1500, 0.4), (0.43, 1900, 0.22), (0.52, 1420, 0.26), (0.6, 1760, 0.14)):
        q = t_(min(0.22, d - at))
        place(x, metal(q, f, 20, a) * fade_out(q, 0.1), at)
    return x * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 레벨 (핵심 소리)

def leveldown(d=0.7):
    """레벨 내려감: 라-미-레 (0.02, 0.15, 0.30초). 레벨 올라감과 같은 음을 거꾸로, 끝이 살짝 처짐"""
    x = zeros(d)
    for k, (at, f) in enumerate(zip(FALL_AT, DOWN)):
        q = t_(d - at)
        g = f * (1 - (0.045 * np.clip((q - 0.08) / 0.3, 0, 1) if k == 2 else 0))
        s = (tone(g, q) + 0.32 * tone(2 * g, q) * np.exp(-q * 8) + 0.1 * tone(3 * g, q) * np.exp(-q * 14)) * np.exp(-q * (7 if k == 2 else 12)) * att(q, 0.003)
        place(x, s * (0.55, 0.6, 0.8)[k], at)
    q = t_(d - 0.30)
    place(x, thud(q, 147, 60, 11, 26) * att(q, 0.004) * 0.35, 0.30)
    return x * tail(t_(d), 0.25)


def levelup(d=0.8):
    """레벨 올라감 띠링: 레-미-라 (0.02, 0.13, 0.25초). 끝 음이 환하게 열리고 작은 반짝임"""
    x = zeros(d)
    for k, (at, f) in enumerate(zip(RISE_AT, UP)):
        q = t_(d - at)
        place(x, note(q, f, (11, 11, 4.2)[k], (0.5, 0.55, 0.85)[k]), at)
    q = t_(d - 0.25)
    place(x, (tone(440.0, q) * 0.2 + tone(1318.5, q) * 0.16) * att(q, 0.01) * np.exp(-q * 4.5), 0.25)
    for at, f in ((0.33, 1760.0), (0.42, 2349.3), (0.52, 2637.0)):
        q = t_(d - at)
        place(x, bell(q, f, 10, 0.12, ((1, 1),)) * att(q, 0.003), at)
    return x * tail(t_(d), 0.35)


def levelclimb(d=1.8):
    """차르륵 올라감: 숫자판이 넘어가며 레-미-라를 옥타브로 타고 올라 1.35초에 활짝"""
    x = zeros(d)
    ladder = [f * o for o in (0.5, 1, 2) for f in UP]
    n = 18
    for k in range(n):
        at = 0.02 + 1.27 * (k / n) ** 0.88
        q = t_(0.2)
        place(x, note(q, ladder[k * len(ladder) // n], 20, 0.42) * fade_out(q, 0.08), at)
        q = t_(0.05)
        place(x, (wood(q, 1150 + 30 * k, 90, 0.22)) * fade_out(q, 0.02), at)
    for f, a in ((587.33, 0.35), (880.0, 0.6), (1174.7, 0.42), (1760.0, 0.25)):
        q = t_(d - 1.35)
        place(x, note(q, f, 4.5, a), 1.35)
    t = t_(d)
    x += sweep(t, 700 * 2 ** (2 * t / d), 0.7) * bump(t, 0.1, 1.6, 2) * 0.12
    return x * tail(t, 0.35)


def tag(d=0.25):
    """숫자판 톡: 0.02초"""
    x = zeros(d)
    q = t_(d - 0.02)
    return place(x, (wood(q, 720, 42, 0.8) + bell(q, 880.0, 26, 0.35, ((1, 1), (2.0, 0.2))) * att(q, 0.002) + thud(q, 190, 60, 40, 60) * 0.3) * fade_out(q, 0.1), 0.02)


# ---------------------------------------------------------------- 빛

def mote(d=0.8):
    """작은 불빛 하나: 0.05초 반짝, 위로 사르르"""
    x = zeros(d)
    for at, f, a in ((0.05, 1174.7, 0.6), (0.14, 1318.5, 0.4), (0.24, 1760.0, 0.42)):
        q = t_(d - at)
        place(x, bell(q, f, 6.5, a, ((1, 1), (2.0, 0.14))) * att(q, 0.006), at)
    t = t_(d)
    x += sweep(t, 1500 * 2 ** (0.9 * t / d), 0.6) * bump(t, 0, d, 1.5) * 0.1
    return x * tail(t, 0.4)


def motes(d=3.0):
    """빛들이 모여듦: 드문드문 반짝이다 점점 촘촘하고 크게, 2.6초에 가득"""
    x = zeros(d)
    scale = [f * o for o in (1, 2) for f in UP] + [739.99, 1480.0]
    for k in range(46):
        at = 0.03 + 2.55 * (k / 46) ** 0.62
        q = t_(min(0.8, d - at))
        a = 0.14 + 0.3 * (at / 2.6) ** 1.4
        place(x, bell(q, scale[rs.randint(len(scale))], 7, a * rs.uniform(0.5, 1), ((1, 1), (2.0, 0.14))) * att(q, 0.006) * fade_out(q, 0.2), at)
    t = t_(d)
    r = np.clip(t / 2.6, 0, 1)
    pad = sum(a * tone(f * (1 + 0.002 * np.sin(2 * np.pi * 4.5 * t + f)), t) for f, a in ((293.66, 0.3), (440.0, 0.3), (587.33, 0.24), (880.0, 0.14)))
    x += pad * r ** 1.8 * 0.75 + sweep(t, 500 * 2 ** (1.8 * r), 0.8) * r ** 2 * 0.2
    return x * tail(t, 0.42)


def charge(d=2.2):
    """빛이 검에 차오름: 웅 하고 높아지다 2.0초에 꼭대기"""
    t = t_(d)
    r = np.clip(t / 2.0, 0, 1)
    k = 2 ** (1.0 * r ** 1.4)
    trem = 0.7 + 0.3 * np.sin(2 * np.pi * np.cumsum(6 + 14 * r) / SR)
    x = sum(a * lp(soft_saw(f * k, t, 6), 16) for f, a in ((146.83, 0.22), (220.0, 0.2), (293.66, 0.18), (440.0, 0.12))) * trem
    x = (x + sweep(t, 420 * 2 ** (2.6 * r), 0.7) * 0.35 + tone(587.33 * k, t) * 0.14) * (0.12 + 0.88 * r ** 1.6)
    for i in range(16):
        at = 0.15 + 1.75 * (i / 16) ** 0.8
        q = t_(0.28)
        place(x, note(q, UP[i % 3] * (2 if i > 6 else 1), 14, 0.1 + 0.012 * i) * fade_out(q, 0.1), at)
    return x * att(t, 0.05) * tail(t, 0.2)


def beam(d=1.6):
    """빛기둥: 0.12초에 화악 솟고 눈부신 화음이 남음"""
    t = t_(d)
    env = np.clip(t / 0.12, 0, 1) ** 2 * np.exp(-np.clip(t - 0.12, 0, 9) * 1.7)
    x = sweep(t, 500 * 2 ** (2.2 * np.clip(t / 0.3, 0, 1)), 0.9) * np.clip(t / 0.12, 0, 1) ** 2 * np.exp(-np.clip(t - 0.12, 0, 9) * 4) * 0.75
    v = 1 + 0.0025 * np.sin(2 * np.pi * 5 * t)
    x += sum(a * tone(f * v, t) for f, a in ((146.83, 0.3), (293.66, 0.3), (440.0, 0.26), (587.33, 0.24), (880.0, 0.2), (1318.5, 0.09))) * env * 0.8
    q = t_(d - 0.1)
    place(x, boom(q, 58, 6) * att(q, 0.006) * 0.55, 0.1)
    return x * tail(t, 0.6)


def blast(d=2.2):
    """마지막 일격: 0.12초 빨려들 듯 멈칫, 0.2초에 터짐. 환한 화음과 긴 울림"""
    t = t_(d)
    x = sweep(t, 600 * 2 ** (2 * np.clip(t / 0.18, 0, 1)), 0.7) * np.clip(t / 0.18, 0, 1) ** 3 * (t < 0.19) * 0.4
    q = t_(d - 0.2)
    s = boom(q, 44, 3.2, 3.4) * 1.0 + norm(bp(noise(q), 50, 5)) * np.exp(-q * 7) * 0.8 + norm(lp(noise(q), 45)) * np.exp(-q * 2.6) * 0.5
    s += sum(a * tone(f, q) * np.exp(-q * k) for f, a, k in ((293.66, 0.3, 2), (440.0, 0.28, 2), (587.33, 0.3, 2.2), (880.0, 0.26, 2.5), (1174.7, 0.14, 3), (1760.0, 0.08, 4)))
    place(x, s * att(q, 0.003), 0.2)
    for i in range(12):
        at = 0.5 + 1.1 * i / 12
        q = t_(0.4)
        place(x, bell(q, UP[i % 3] * 2, 9, 0.11 * (1 - i / 16), ((1, 1), (2.0, 0.1))) * att(q, 0.004) * fade_out(q, 0.15), at)
    return x * tail(t, 0.9)


# ---------------------------------------------------------------- 사람과 물건

def doors(d=2.0):
    """거대한 문 열림: 0.04초 덜컹, 끼이이익 울리다 1.62초에 쿠웅"""
    t = t_(d)
    x = zeros(d)
    q = t_(0.4)
    place(x, (boom(q, 66, 13) * 0.75 + wood(q, 250, 24, 0.5)) * att(q, 0.003) * fade_out(q, 0.15), 0.04)
    place(x, groan(1.4, 54, 92, 0.75), 0.18)
    place(x, groan(1.1, 118, 150, 0.22), 0.4)
    x += norm(bp(noise(t), 80, 24)) * bump(t, 0.1, 1.65, 0.8) * 0.3 * (0.5 + 0.5 * flutter(t, 1500))
    q = t_(d - 1.62)
    place(x, (boom(q, 50, 9) + norm(bp(noise(q), 40, 12)) * np.exp(-q * 20) * 0.4) * att(q, 0.003), 1.62)
    return cave(x, (0.09, 0.2, 0.33), 0.24, 12) * tail(t, 0.25)


def run_step(f, a, gr=1.0):
    q = t_(0.16)
    s = thud(q, f, 100, 30, 46) * 0.5 + wood(q, f * 4.2, 50, 0.42) + norm(bp(noise(q), 20, 5)) * np.exp(-q * 60) * 0.5 * gr
    return s * att(q, 0.002) * fade_out(q, 0.07) * a


def crowdrun(d=3.0):
    """여럿이 달려오는 발소리: 멀리서 다가와 2.4초쯤 가장 가까움 (말소리 없음)"""
    x = zeros(d)
    for _ in range(17):
        gap, at, f, a = rs.uniform(0.25, 0.33), rs.uniform(0, 0.3), rs.uniform(92, 160), rs.uniform(0.4, 1)
        while at < d - 0.18:
            place(x, run_step(f * rs.uniform(0.95, 1.05), a * rs.uniform(0.75, 1)), at)
            at += gap * rs.uniform(0.95, 1.05)
    t = t_(d)
    near = np.clip(t / 2.4, 0, 1)
    far = lp(x, 17)
    x = far * (1 - near) + x * near
    x = norm(x) + norm(lp(noise(t), 80)) * 0.16
    return x * (0.12 + 0.88 * near ** 1.5) * tail(t, 0.45)


def cheer_clap(d=3.0):
    """박수와 발 구름: 여럿이 짝짝짝, 0.5초마다 다 같이 쿵 (목소리 없음)"""
    x = zeros(d)
    for _ in range(20):
        gap, at, k, a = rs.uniform(0.2, 0.31), rs.uniform(0, 0.25), rs.uniform(9, 17), rs.uniform(0.25, 0.75)
        while at < d - 0.12:
            q = t_(0.09)
            c = norm(bp(noise(q), k * 2.2, k * 0.45)) * (np.exp(-q * 85) + 0.35 * np.exp(-np.abs(q - 0.011) * 260)) * att(q, 0.0012) * fade_out(q, 0.04)
            place(x, c * a * rs.uniform(0.7, 1), at)
            at += gap * rs.uniform(0.92, 1.08)
    x = norm(x) * 0.8
    for i in range(6):
        for _ in range(4):
            place(x, run_step(rs.uniform(76, 100), 0.42, 0.5), 0.04 + 0.5 * i + rs.uniform(0, 0.03))
    t = t_(d)
    return x * att(t, 0.12) * tail(t, 0.5)


def log(d=0.6):
    """통나무 번쩍: 0.04초 들썩, 휘익 올라가 0.36초 어깨에 텅"""
    x = zeros(d)
    q = t_(0.2)
    place(x, (wood(q, 210, 30, 0.5) + scrape(0.2, 700, 0.35)[:len(q)]) * fade_out(q, 0.08), 0.04)
    q = t_(0.3)
    place(x, sweep(q, 300 + 1500 * q / 0.3, 0.6) * np.sin(np.pi * q / 0.3) ** 1.6 * 0.4, 0.08)
    q = t_(d - 0.36)
    place(x, wood(q, 235, 17, 0.85) + thud(q, 104, 90, 20, 36) * att(q, 0.002) * 0.6, 0.36)
    return x * tail(t_(d), 0.12)


def steps(d=2.0):
    """풀밭 걸음: 0.5초 간격 4걸음, 사박사박. 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for k in range(4):
        at = 0.03 + 0.5 * k
        q = t_(0.2)
        place(x, (thud(q, 104 if k % 2 else 94, 70, 30, 44) * 0.4 + norm(bp(noise(q), 30, 9)) * np.exp(-q * 32) * 0.4) * att(q, 0.006) * fade_out(q, 0.08), at)
        grains(x, at, at + 0.15, 20, 0.34, 12, 3.4, 0.008, 0.026)
        place(x, scrape(0.17, 2100 + 250 * (k % 2), 0.22, 0.8), at + 0.03)
    return x * tail(t_(d), 0.1)


def run(d=1.5):
    """풀밭 달리기: 0.25초 간격 6걸음. 1.5초마다 놓으면 이어짐"""
    x = zeros(d)
    for k in range(6):
        at = 0.02 + 0.25 * k
        place(x, run_step(116 if k % 2 else 102, 1 if k % 2 == 0 else 0.86), at)
        grains(x, at, at + 0.09, 10, 0.26, 12, 3.4, 0.008, 0.022)
        place(x, scrape(0.12, 1700, 0.16, 0.8), at + 0.04)
    return x * tail(t_(d), 0.08)


def crown(d=1.2):
    """돌 왕관: 0.04초 떨어져 텅, 0.3초 한 번 더, 데구루루 구르다 멈춤"""
    x = zeros(d)
    for at, a in ((0.04, 1.0), (0.3, 0.5), (0.45, 0.28)):
        q = t_(0.3)
        place(x, (wood(q, 430, 22, 0.7) + metal(q, 610, 22, 0.35) + thud(q, 120, 110, 20, 36) * 0.6) * fade_out(q, 0.12) * a, at)
    at, gap, k = 0.56, 0.05, 0
    while at < 1.04:
        q = t_(0.09)
        place(x, (wood(q, 520 + 60 * (k % 2), 50, 0.34) + norm(bp(noise(q), 24, 7)) * np.exp(-q * 60) * 0.12) * fade_out(q, 0.04) * (1 - 0.6 * k / 9), at)
        at, gap, k = at + gap, gap * 1.1, k + 1
    return cave(x, (0.08, 0.17), 0.2, 12) * tail(t_(d), 0.15)


# ---------------------------------------------------------------- 슬라임

def boing(q, f0, f1, wob=9, a=1.0):
    """말랑한 튕김: 음이 미끄러지며 떨림"""
    L = q[-1]
    f = f0 * (f1 / f0) ** np.clip(q / L * 1.3, 0, 1) * (1 + 0.07 * np.sin(2 * np.pi * wob * q) * np.exp(-q * 6))
    return (tone(f, q) + 0.25 * tone(2 * f, q) + 0.07 * tone(3 * f, q)) * a


def slime(d=0.35):
    """말랑: 0.02초"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = boing(q, 330, 470, 13) * np.exp(-q * 11) * att(q, 0.008) * 0.75 + sweep(q, 900 - 1300 * q, 0.6) * np.exp(-q * 22) * att(q, 0.004) * 0.3
    return place(x, s, 0.02) * tail(t_(d), 0.15)


def slime_hop(d=0.6):
    """통통: 0.02초와 0.3초에 두 번"""
    x = zeros(d)
    for at, f, a in ((0.02, 300, 0.9), (0.30, 350, 1.0)):
        q = t_(0.27)
        place(x, (boing(q, f, f * 1.75, 10) * np.exp(-q * 13) * 0.8 + thud(q, 140, 80, 30, 44) * 0.35) * att(q, 0.005) * fade_out(q, 0.1) * a, at)
    return x


def slime_leap(d=0.7):
    """폴짝 슝: 0.05초 꾸욱, 0.18초에 튀어 올라 슝"""
    x = zeros(d)
    q = t_(0.14)
    place(x, boing(q, 300, 210, 8, 0.45) * np.sin(np.pi * q / 0.14) ** 1.2, 0.04)
    q = t_(d - 0.18)
    u = q / q[-1]
    place(x, boing(q, 330, 1050, 9, 0.7) * np.exp(-q * 5) * att(q, 0.005) + sweep(q, 700 * 2 ** (1.8 * u), 0.6) * np.sin(np.pi * u ** 0.6) ** 1.4 * 0.45, 0.18)
    return x * tail(t_(d), 0.25)


def plop(d=0.5):
    """철푸덕: 0.03초, 납작하게 퍼지며 푸르르"""
    x = zeros(d)
    q = t_(d - 0.03)
    s = thud(q, 120, 150, 18, 30) * 0.75 + sweep(q, 1100 * np.exp(-q * 9) + 260, 0.8) * np.exp(-q * 15) * 0.7
    s += boing(q, 260, 170, 15) * np.exp(-q * 9) * (0.6 + 0.4 * np.sin(2 * np.pi * 19 * q)) * 0.4
    return place(x, s * att(q, 0.003), 0.03) * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 배경 소리 (3.5초마다 이어 놓기)

def field_wind(d=4.0):
    """들바람: 억새가 스치는 부드러운 바람"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    x = wind(t, d, 420, 0.5, 0.7, 1) + norm(lp(noise(t), 70)) * 0.2
    x += norm(bp(noise(t), 11, 4)) * 0.11 * (0.55 + 0.45 * np.sin(2 * p + 1))
    return x * swell(t, d)


def icewind(d=4.0):
    """얼음 고개 바람: 휘이잉 우는 찬 바람 + 드문 얼음 반짝임"""
    t = t_(d)
    x = wind(t, d, 680, 0.6, 0.45, 1) * 0.75 + wind(t, d, 1150, 0.5, 0.14, 1) * 0.35 + norm(lp(noise(t), 60)) * 0.2
    for at, f in ((0.8, 2093.0), (1.7, 2637.0), (2.6, 2349.3), (3.0, 1975.5)):
        q = t_(0.6)
        place(x, bell(q, f, 8, 0.07, ((1, 1), (1.51, 0.3))) * att(q, 0.004) * fade_out(q, 0.2), at)
    return x * swell(t, d)


def swamp(d=4.0):
    """늪: 낮은 공기 + 보글 올라오는 거품 + 풀벌레"""
    t = t_(d)
    x = norm(lp(noise(t), 80)) * 0.3 + norm(bp(noise(t), 50, 18)) * 0.12
    drops(x, 0.1, d - 0.3, 26, 150, 420, 0.36, 0.07, 0.16, 0.8, 20)
    for off, f, a in ((0.0, 2350, 0.05), (0.45, 2010, 0.04)):
        rate = 24
        chirp = np.clip(np.sin(2 * np.pi * rate * t), 0, 1) ** 2 * np.clip(np.sin(2 * np.pi * (t + off) / 0.7), 0, 1)
        x += tone(f, t) * chirp * a
    return x * swell(t, d)


def birds(d=4.0):
    """마을 새소리: 여린 바람 위에 멀고 가까운 새 세 마리"""
    t = t_(d)
    x = wind(t, d, 380, 0.4, 0.7, 1) * 0.14 + norm(bp(noise(t), 14, 5)) * 0.02
    for at, f, n, up, a in ((0.35, 2500, 3, 0.25, 0.8), (1.0, 3100, 2, -0.3, 0.45), (1.55, 2250, 4, 0.18, 0.6), (2.35, 2750, 3, -0.2, 0.75), (3.0, 3000, 3, 0.3, 0.4)):
        for k in range(n):
            q = t_(0.085)
            u = q / q[-1]
            s = tone(f * 2 ** (up * u + 0.08 * np.sin(3 * np.pi * u) + 0.05 * k), q) * np.sin(np.pi * u) ** 1.4 * a
            place(x, s, at + 0.12 * k)
            place(x, lp(s, 9) * 0.22, at + 0.12 * k + 0.13)
    return x * swell(t, d)


def hall(d=4.0):
    """마왕성 큰 방 울림: 낮고 텅 빈 공기가 천천히 숨 쉼"""
    t = t_(d)
    x = wind(t, d, 210, 0.3, 0.5, 1) * 0.6 + norm(lp(noise(t), 90)) * 0.35 + 0.1 * wind(t, d, 820, 0.4, 0.3, 2)
    for f, a in ((73.4, 0.14), (146.8, 0.12), (220.0, 0.07), (311.1, 0.04)):
        fr = (np.round(f * 3.5) + 0.25) / 3.5  # 3.5초 뒤 겹칠 때 크기가 변하지 않게 1/4 바퀴 어긋나게
        x += a * np.sin(2 * np.pi * fr * t + f)
    return x * swell(t, d)


def fire(d=4.0):
    """촛대 불: 작고 낮게 펄럭, 가끔 타닥"""
    t = t_(d)
    x = norm(lp(noise(t), 48)) * (0.14 + 0.24 * flutter(t, 3200) ** 1.5) + norm(bp(noise(t), 28, 9)) * 0.12 * (0.4 + 0.6 * flutter(t, 2000))
    crackle(x, d, 9, 0.24)
    return x * swell(t, d)


# ---------------------------------------------------------------- 마음과 전환

def heart(d=2.0):
    """심장: 쿵쿵, 쿵쿵 (1초 간격). 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for at, f, a in ((0.03, 70, 1.0), (0.29, 82, 0.7), (1.03, 70, 1.0), (1.29, 82, 0.7)):
        q = t_(0.36)
        s = drive(thud(q, f, 75, 12, 26), 3.2) * 0.45 + tone(f * 4.4 * (1 + 0.4 * np.exp(-q * 40)), q) * np.exp(-q * 20) * 0.42 + norm(bp(noise(q), 50, 18)) * np.exp(-q * 45) * 0.2
        place(x, s * att(q, 0.005) * fade_out(q, 0.16) * a, at)
    return x * tail(t_(d), 0.2)


def dark(d=1.6):
    """마왕 등장: 0.06초 낮은 쿠웅, 어긋난 낮은 음이 으스스하게 남음"""
    t = t_(d)
    q = t_(d - 0.06)
    x = zeros(d)
    s = boom(q, 42, 3.4, 3) * att(q, 0.004) * 0.9
    v = 1 + 0.004 * np.sin(2 * np.pi * 3.2 * q)
    s += sum(a * lp(soft_saw(f * v, q, 9), 20) for f, a in ((73.42, 0.3), (77.78, 0.22), (110.0, 0.24), (155.56, 0.2), (311.13, 0.14), (440.0, 0.07))) * att(q, 0.05) * np.exp(-q * 1.5)
    place(x, s + norm(bp(noise(q), 70, 20)) * np.exp(-q * 3) * att(q, 0.02) * 0.3, 0.06)
    return x * tail(t, 0.6)


def shadow(d=1.4):
    """그림자 덮침: 어둠이 밀려와 0.95초에 덮고 먹먹해짐"""
    t = t_(d)
    r = np.clip(t / 0.95, 0, 1)
    env = np.where(t < 0.95, r ** 1.8, np.exp(-np.clip(t - 0.95, 0, 9) * 6))
    x = sweep(t, 900 * 2 ** (-2.4 * r), 0.9) * env * 0.7 + norm(lp(noise(t), 60)) * env * 0.5
    x += sum(a * lp(soft_saw(f * 2 ** (-0.35 * r), t, 8), 28) for f, a in ((146.8, 0.24), (155.6, 0.2), (220.0, 0.12))) * env
    q = t_(d - 0.95)
    place(x, boom(q, 46, 8) * att(q, 0.004) * 0.6, 0.95)
    return x * tail(t, 0.3)


def comic(d=0.4):
    """익살 뾰옹: 0초에 올라갔다 0.2초에 삐끗"""
    x = zeros(d)
    q = t_(d)
    f = 420 * 2 ** (0.9 * np.sin(np.pi * np.clip(q / 0.26, 0, 1)) - 0.5 * np.clip((q - 0.2) / 0.15, 0, 1))
    return place(x, (tone(f, q) + 0.3 * tone(2 * f, q) + 0.1 * tone(3 * f, q)) * att(q, 0.004) * np.exp(-q * 6.5) * fade_out(q, 0.14), 0.0)


def sting(d=0.8):
    """놀람 띵: 0초 두 음이 함께, 0.1초에 높은 음, 아래에 낮은 쿵"""
    t = t_(d)
    x = (bell(t, 880.0, 4.8, 0.42, ((1, 1), (2.0, 0.26), (3.01, 0.1))) + bell(t, 1244.5, 5.2, 0.28, ((1, 1), (2.0, 0.2)))) * att(t, 0.0015)
    q = t_(d - 0.1)
    place(x, bell(q, 1760.0, 6, 0.26, ((1, 1),)) * att(q, 0.0015), 0.1)
    x += drive(thud(t, 98, 80, 7, 20), 1.9) * att(t, 0.004) * 0.34
    return x * tail(t, 0.4)


def whoosh(d=0.5):
    """장면 전환 휙: 0.22초 부근이 가장 큼"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.44, 0, 1) ** 1.8 * np.clip((1 - u) / 0.56, 0, 1) ** 1.4
    return (sweep(t, 460 * 2 ** (2.3 * bump(t, 0, d)), 0.7) + 0.3 * sweep(t, 280 + 240 * u, 0.5)) * env


def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위로 레벨 소리와 같은 세 음이 천천히"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t)), t) for f, a in ((146.83, 0.14), (293.66, 0.24), (369.99, 0.2), (440.0, 0.2))) * bump(t, 0, d, 0.9)
    for at, f in zip((0.08, 0.3, 0.55), UP):
        q = t_(d - at)
        place(x, bell(q, f, 3.8, 0.3, ((1, 1), (2.0, 0.14))) * att(q, 0.006), at)
    return x * tail(t, 0.6)


def truth(d=1.5):
    """깨달음: 부드러운 현이 열리고 0.4초에 맑은 음, 0.7초에 더 높은 음"""
    t = t_(d)
    v = 1 + 0.003 * np.sin(2 * np.pi * 5 * t) * np.clip(t / 0.5, 0, 1)
    x = sum(a * lp(soft_saw(f * v, t, 8), 26) for f, a in ((196.0, 0.2), (293.66, 0.16), (440.0 * 1.002, 0.12))) * bump(t, 0, d, 0.9)
    for at, f, a in ((0.4, 880.0, 0.5), (0.7, 1174.7, 0.36)):
        q = t_(d - at)
        place(x, bell(q, f, 3.4, a, ((1, 1), (2.0, 0.2), (3.0, 0.06))) * att(q, 0.003), at)
    return x * tail(t, 0.6)


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("lv_leveldown", leveldown, 0.55, 0.7, 0.02, "레벨 내려감. 라-미-레(0.02·0.15·0.30초), 숫자가 바뀌는 순간을 0.30초에"),
    ("lv_levelup", levelup, 0.58, 0.8, 0.02, "레벨 올라감 띠링. 같은 음을 뒤집은 레-미-라(0.02·0.13·0.25초), 숫자가 바뀌는 순간을 0.25초에"),
    ("lv_levelclimb", levelclimb, 0.55, 1.8, 1.35, "차르륵 올라감. 0.02초부터 넘어가고 1.35초에 활짝"),
    ("lv_tag", tag, 0.45, 0.25, 0.02, "숫자판 톡"),
    ("lv_stomp", stomp, 0.62, 0.6, 0.03, "거인 발 쿵"),
    ("lv_stomps", stomps, 0.6, 3.0, 0.03, "쿵쿵쿵(0.5초 간격 여섯 걸음). 3초마다 놓으면 이어짐"),
    ("lv_golem_roar", golem_roar, 0.6, 1.4, 0.5, "돌 갈리는 으르렁. 0.5초 부근이 가장 큼"),
    ("lv_crumble", crumble, 0.62, 1.8, 0.95, "바위 무너짐. 0.05초 쩍, 0.95초 가장 큰 쿵"),
    ("lv_toad", toad, 0.5, 0.7, 0.28, "늪 두꺼비 꾸룩(0.04·0.28초)"),
    ("lv_splash", splash, 0.55, 0.8, 0.04, "늪 철퍽"),
    ("lv_flap", flap, 0.5, 1.2, 0.18, "큰 날개(0.18·0.72초 두 번)"),
    ("lv_screech", screech, 0.45, 0.9, 0.05, "얼음 새 울음"),
    ("lv_ice", ice, 0.55, 0.9, 0.04, "얼음 깨짐"),
    ("lv_chain", chain, 0.52, 0.9, 0.68, "쇠사슬 휘두름. 0.04초부터 차르륵, 0.68초 짤랑"),
    ("lv_unlock", unlock, 0.58, 0.7, 0.16, "커다란 자물쇠 철컥. 0.16초에 풀림"),
    ("lv_swing", swing, 0.48, 0.4, 0.15, "칼 휘두름"),
    ("lv_swing_big", swing_big, 0.55, 0.8, 0.32, "크게 휘두름"),
    ("lv_hit", hit, 0.6, 0.5, 0.02, "타격 퍽"),
    ("lv_hit_big", hit_big, 0.65, 1.0, 0.03, "큰 타격 콰앙"),
    ("lv_mote", mote, 0.42, 0.8, 0.05, "작은 불빛 반짝"),
    ("lv_motes", motes, 0.52, 3.0, 2.6, "빛들이 모여듦. 2.6초에 가득"),
    ("lv_charge", charge, 0.58, 2.2, 2.0, "빛이 검에 차오름. 2.0초가 꼭대기"),
    ("lv_beam", beam, 0.58, 1.6, 0.12, "빛기둥 솟음"),
    ("lv_blast", blast, 0.65, 2.2, 0.2, "마지막 일격. 0.2초에 터짐"),
    ("lv_snap", snap, 0.6, 0.8, 0.04, "검 부러짐. 0.34·0.52초 조각이 떨어짐"),
    ("lv_doors", doors, 0.62, 2.0, 0.04, "거대한 문 열림. 0.04초 덜컹, 1.62초 쿠웅"),
    ("lv_crowdrun", crowdrun, 0.55, 3.0, None, "여러 사람이 달려오는 발소리. 2.4초쯤 가장 가까움(말소리 없음)"),
    ("lv_cheer_clap", cheer_clap, 0.52, 3.0, 0.04, "박수와 발 구름(목소리 없음)"),
    ("lv_slime", slime, 0.45, 0.35, 0.02, "슬라임 말랑"),
    ("lv_slime_hop", slime_hop, 0.48, 0.6, 0.02, "슬라임 통통(0.02·0.30초 두 번)"),
    ("lv_slime_leap", slime_leap, 0.5, 0.7, 0.18, "슬라임 폴짝 슝. 0.18초에 튀어 오름"),
    ("lv_plop", plop, 0.52, 0.5, 0.03, "철푸덕"),
    ("lv_armor", armor, 0.52, 0.6, 0.12, "갑옷 철컥. 0.12초가 묵직한 소리"),
    ("lv_drag", drag, 0.48, 1.2, 0.05, "검 끄는 소리"),
    ("lv_log", log, 0.55, 0.6, 0.36, "통나무 번쩍. 0.36초 어깨에 텅"),
    ("lv_wind", field_wind, 0.42, 4.0, None, "들바람. " + LOOP),
    ("lv_icewind", icewind, 0.45, 4.0, None, "얼음 고개 바람. " + LOOP),
    ("lv_swamp", swamp, 0.42, 4.0, None, "늪. " + LOOP),
    ("lv_birds", birds, 0.4, 4.0, None, "마을 새소리. " + LOOP),
    ("lv_hall", hall, 0.42, 4.0, None, "큰 방 울림. " + LOOP),
    ("lv_fire", fire, 0.4, 4.0, None, "촛대 불. " + LOOP),
    ("lv_heart", heart, 0.55, 2.0, 0.03, "심장 쿵쿵(1초 간격 두 번). 2초마다 놓으면 이어짐"),
    ("lv_dark", dark, 0.6, 1.6, 0.06, "마왕 등장 낮은 울림"),
    ("lv_shadow", shadow, 0.55, 1.4, 0.95, "그림자 덮침. 0.95초에 덮임"),
    ("lv_crown", crown, 0.55, 1.2, 0.04, "왕관 떨어져 구름. 0.56초부터 데구루루"),
    ("lv_comic", comic, 0.45, 0.4, 0.0, "익살 뾰옹"),
    ("lv_sting", sting, 0.52, 0.8, 0.0, "놀람 띵"),
    ("lv_whoosh", whoosh, 0.45, 0.5, 0.22, "장면 전환 휙"),
    ("lv_warm", warm, 0.48, 1.5, 0.08, "따뜻한 울림. 레벨 소리와 같은 세 음"),
    ("lv_truth", truth, 0.48, 1.5, 0.4, "깨달음. 0.4초에 맑은 음"),
    ("lv_steps", steps, 0.45, 2.0, 0.03, "풀밭 걸음(0.5초 간격 4걸음). 2초마다 놓으면 이어짐"),
    ("lv_run", run, 0.5, 1.5, 0.02, "풀밭 달리기(0.25초 간격 6걸음). 1.5초마다 놓으면 이어짐"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(3200 + i)
        base.rs.seed(3200 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("lv sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
