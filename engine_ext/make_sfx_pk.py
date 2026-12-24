"""28편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

해적왕의 보물 상자: pk_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_pk.py <out_root>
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

rs = cl.rs


# ---------------------------------------------------------------- 바다와 배

def sea(d=4.0):
    """배 옆구리 파도: 두 번 완만하게 철썩 + 낮은 물결. 겹쳐 잇는 3.5초마다 너울이 돌아옴"""
    t = t_(d)
    p = 0.5 - 0.5 * np.cos(2 * np.pi * 2 * t / (d - 0.5) + 0.6)
    x = sweep(t, 420 * 2 ** (1.2 * p), 0.9) * (0.3 + 0.7 * p ** 1.4)
    x += norm(lp(noise(t), 60)) * (0.22 + 0.16 * p) + norm(hp(noise(t), 6)) * p ** 3 * 0.1
    return drops(x, 0.5, 3.4, 16, 420, 1100, 0.07) * swell(t, d)


def cry(L, f0):
    """갈매기 한마디: 위로 꺾였다 길게 내려가는 소리"""
    q = t_(L)
    u = q / L
    f = f0 * (0.8 + 0.4 * np.sin(np.pi * np.clip(u * 1.3, 0, 1)) ** 0.7 - 0.12 * u) * (1 + 0.018 * np.sin(2 * np.pi * 24 * q))
    s = soft_saw(f, q, 7)
    return (norm(bp(s, 21, 5)) + 0.4 * tone(f, q)) * np.sin(np.pi * u ** 0.65) ** 1.1 * (0.86 + 0.14 * np.sin(2 * np.pi * 24 * q))


def gull(d=1.5):
    """갈매기: 길게 한 번, 짧게 두 번, 바다 위로 퍼짐"""
    x = zeros(d)
    for at, L, f0, a in ((0.02, 0.5, 1330, 1.0), (0.6, 0.27, 1240, 0.75), (0.93, 0.32, 1190, 0.6)):
        s = cry(L, f0)
        place(x, s * a, at)
        place(x, lp(s, 9) * a * 0.18, at + 0.15)
    return x * tail(t_(d), 0.2)


def groan(L, f0, f1, amp=1.0, r=1.0):
    """나무나 경첩이 비벼지며 끼익: 붙었다 미끄러지는 떨림을 나무 울림통에 통과시킴"""
    q = t_(L)
    u = q / L
    f = f0 * (f1 / f0) ** u * (1 + 0.035 * lp(norm(lp(noise(q), 1600)), 400))
    s = soft_saw(f, q, 30)
    y = norm(bp(s, 60, 22)) * 0.55 + norm(bp(s, 26, 11)) * 0.6 * r + norm(bp(s, 12, 6)) * 0.22 * r
    return y * np.sin(np.pi * u ** 0.8) ** 0.9 * (0.6 + 0.4 * flutter(q, 900)) * amp


def creak(d=1.0):
    """배 삐걱: 낮게 끼이, 이어서 살짝 높게 익"""
    x = zeros(d)
    place(x, groan(0.52, 88, 132, 0.9), 0.02)
    place(x, groan(0.36, 150, 112, 0.65), 0.56)
    q = t_(0.2)
    place(x, wood(q, 270, 30, 0.35) * fade_out(q, 0.1), 0.5)
    return x


def storm(d=4.0):
    """폭풍 치는 밤바다: 몰아치는 바람 + 굵은 비 + 낮게 우르릉대는 파도"""
    t = t_(d)
    p = 0.5 - 0.5 * np.cos(2 * np.pi * t / (d - 0.5) + 1.0)
    x = wind(t, d, 460, 0.8, 0.8, 1) * 0.75 + 0.22 * wind(t, d, 1300, 0.6, 0.3, 2)
    x += norm(lp(noise(t), 50)) * (0.35 + 0.3 * p) + norm(bp(noise(t), 20, 3)) * 0.2
    grains(x, 0.0, d - 0.05, 260, 0.2, 14, 3.5, 0.004, 0.012)
    return x * swell(t, d)


def thunder(d=2.0):
    """천둥: 0.05초에 쩍, 우르르 굴러감"""
    t = t_(d)
    x = zeros(d)
    q = t_(d - 0.05)
    crack = np.exp(-q * 20) + 0.4 * np.exp(-np.abs(q - 0.09) * 45) + 0.25 * np.exp(-np.abs(q - 0.2) * 40)
    place(x, norm(lp(noise(q), 5)) * att(q, 0.002) * crack * 0.8, 0.05)
    roll = 0.3 + 0.7 * flutter(q, 2400)
    place(x, drive(lp(noise(q), 85), 2.6) * roll * att(q, 0.02) * np.exp(-q * 1.7) * 0.75, 0.05)
    place(x, norm(bp(noise(q), 80, 24)) * roll * att(q, 0.03) * np.exp(-q * 2.2) * 0.5, 0.05)
    return x * tail(t, 0.8)


def cheer_bell(d=2.0):
    """출항 종: 배의 놋쇠 종 땡땡, 땡"""
    x = zeros(d)
    for at, a in ((0.02, 0.85), (0.3, 0.75), (0.8, 1.0)):
        q = t_(d - at)
        s = sum(g * np.sin(2 * np.pi * 784 * r * q) * np.exp(-q * dc)
                for r, g, dc in ((0.5, 0.16, 2.2), (1, 0.5, 2.8), (1.003, 0.25, 2.5), (1.5, 0.2, 4), (2.02, 0.28, 5), (2.74, 0.14, 8), (4.1, 0.07, 13)))
        s += norm(bp(noise(q), 12, 4)) * np.exp(-q * 150) * 0.16
        place(x, s * att(q, 0.0015) * a, at)
    return x * tail(t_(d), 0.8)


# ---------------------------------------------------------------- 부엌

def kitchen(d=4.0):
    """솥 보글보글: 둥근 거품이 고르게 + 낮은 장작불"""
    t = t_(d)
    x = norm(lp(noise(t), 48)) * (0.1 + 0.05 * flutter(t, 2500)) + norm(bp(noise(t), 40, 12)) * 0.06
    drops(x, 0.0, d - 0.14, 95, 210, 620, 0.42, 0.05, 0.12, 0.7, 26)
    drops(x, 0.0, d - 0.1, 45, 700, 1300, 0.13, 0.03, 0.06, 0.5, 45)
    for _ in range(9):
        q = t_(0.03)
        place(x, norm(bp(noise(q), 11, 3)) * np.exp(-q * 200) * att(q, 0.001) * fade_out(q, 0.01) * rs.uniform(0.1, 0.28), rs.uniform(0.5, 3.4))
    return x * swell(t, d)


def bucket(d=0.7):
    """물통: 0.04초에 나무통이 텅 놓이고 물이 찰랑"""
    x = zeros(d)
    q = t_(0.4)
    place(x, (wood(q, 262, 20, 0.8) + drive(thud(q, 105, 80, 18, 34), 1.7) * 0.35 * att(q, 0.0015)) * fade_out(q, 0.2), 0.04)
    q = t_(0.07)
    place(x, sum(g * np.sin(2 * np.pi * f * q) for f, g in ((1720, 0.12), (2610, 0.07))) * np.exp(-q * 50) * att(q, 0.001) * fade_out(q, 0.03), 0.045)
    q = t_(0.5)
    place(x, sweep(q, 900 + 500 * np.sin(2 * np.pi * 4 * q), 0.6) * bump(q, 0, 0.45, 1.3) * 0.2, 0.12)
    return drops(x, 0.14, 0.52, 12, 420, 1100, 0.32, 0.05, 0.1) * tail(t_(d), 0.15)


def bread(d=0.4):
    """빵 떼기: 겉이 바삭 갈라지고 0.2초에 폭신하게 톡 떨어짐"""
    x = zeros(d)
    place(x, scrape(0.22, 1300, 0.4, 0.8), 0.01)
    grains(x, 0.02, 0.2, 30, 0.42, 9, 2.6, 0.004, 0.012)
    q = t_(0.18)
    return place(x, (thud(q, 210, 90, 34, 40) * 0.6 + sweep(q, 900 - 1800 * q, 0.7) * np.exp(-q * 30) * 0.7) * att(q, 0.004) * fade_out(q, 0.08), 0.2)


# ---------------------------------------------------------------- 동굴과 다리

def drip(f):
    q = t_(0.16)
    return (tone(f * (1 + 0.5 * np.clip(q / 0.05, 0, 1)), q) + 0.18 * tone(f * 2.4, q)) * np.exp(-q * 34) * att(q, 0.0025) * fade_out(q, 0.06)


def cave(d=4.0):
    """동굴: 물방울이 메아리치고 바닥에 낮은 바람과 먼 물소리"""
    t = t_(d)
    x = wind(t, d, 330, 0.4, 0.5, 1) * 0.1 + norm(bp(noise(t), 55, 20)) * 0.06
    for at, f, a in ((0.5, 1080, 0.6), (1.25, 820, 0.45), (1.85, 1290, 0.55), (2.6, 930, 0.4)):
        s = drip(f)
        for k in range(5):
            place(x, (s if k == 0 else lp(s, 7 + 4 * k)) * a * 0.45 ** k, at + 0.18 * k + 0.012 * k * k)
    return x * swell(t, d)


def crack(L=0.3, f=620, a=1.0):
    """나무가 부러지는 뚝: 날카로운 갈라짐 + 짧은 나무 울림"""
    q = t_(L)
    s = norm(bp(noise(q), 10, 2.6)) * np.exp(-q * 85) * 0.7 + wood(q, f, 34, 0.8) + drive(thud(q, 130, 110, 28, 45), 1.8) * 0.35
    return s * att(q, 0.001) * fade_out(q, L * 0.4) * a


def snap(d=0.4):
    """널빤지 뚝: 결이 살짝 갈라지다 0.07초에 뚝"""
    x = zeros(d)
    for at in (0.01, 0.035, 0.052):
        q = t_(0.02)
        place(x, norm(bp(noise(q), 9, 3)) * np.exp(-q * 260) * att(q, 0.0008) * fade_out(q, 0.008) * 0.3, at)
    place(x, crack(d - 0.07), 0.07)
    return grains(x, 0.1, 0.26, 12, 0.18, 8, 2.5)


FALL = (0.03, 0.27, 0.48, 0.66, 0.81, 0.94, 1.06, 1.17, 1.28)


def fall(d=2.0):
    """널빤지 와르르: 뚝뚝 점점 빨리 이어지고 부딪히며 떨어져, 아래 물에 첨벙"""
    x = zeros(d)
    for k, at in enumerate(FALL):
        place(x, crack(0.26, (560, 480, 640, 430)[k % 4], 0.55 + 0.045 * k), at)
        for j in range(2):
            q = t_(0.15)
            place(x, wood(q, rs.uniform(300, 560), 34, rs.uniform(0.25, 0.45)) * fade_out(q, 0.07), at + rs.uniform(0.07, 0.24))
    for at, a in ((0.95, 0.25), (1.3, 0.38), (1.5, 0.3)):
        q = t_(min(0.5, d - at))
        place(x, sweep(q, 1500 * np.exp(-q * 5) + 420, 0.9) * att(q, 0.012) * np.exp(-q * 9) * fade_out(q, 0.2) * a, at)
    t = t_(d)
    x += norm(bp(noise(t), 70, 22)) * bump(t, 0.1, 1.8, 1.0) * 0.16
    return x * tail(t, 0.35)


def run_wood(d=2.0):
    """출렁다리 뛰기: 널빤지를 탕탕 (0.2초 간격 9걸음) + 밧줄 삐걱"""
    x = zeros(d)
    for k in range(9):
        q = t_(0.18)
        s = wood(q, (330, 372, 318, 390)[k % 4], 30, 0.7) + drive(thud(q, 112, 90, 26, 40), 1.7) * 0.32 + norm(bp(noise(q), 14, 4)) * np.exp(-q * 90) * 0.18
        place(x, s * att(q, 0.0015) * fade_out(q, 0.08) * rs.uniform(0.84, 1), 0.02 + 0.2 * k + rs.uniform(0, 0.008))
    for at, a in ((0.3, 0.16), (0.98, 0.18), (1.4, 0.13)):
        place(x, groan(0.32, 165, 205, a), at)
    return x * tail(t_(d), 0.1)


def step_stone(d=2.0):
    """돌바닥 발소리: 천천히 4걸음 (0.48초 간격), 넓은 방에 울림"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.2)
        s = (wood(q, 520 if k % 2 else 465, 52, 0.55) + thud(q, 135, 90, 28, 40) * 0.5 + norm(bp(noise(q), 13, 3.5)) * np.exp(-q * 70) * 0.3) * att(q, 0.0015) * fade_out(q, 0.09)
        at = 0.03 + 0.48 * k
        place(x, s * (1 if k % 2 == 0 else 0.87), at)
        for j in (1, 2, 3):
            place(x, lp(s, 6 + 6 * j) * 0.34 * 0.55 ** (j - 1), at + 0.085 * j)
        grains(x, at + 0.03, at + 0.1, 6, 0.1, 8, 2.5)
    return x * tail(t_(d), 0.2)


def torch(d=0.8):
    """횃불 확: 0.1초에 화르륵 타오르고 타닥"""
    t = t_(d)
    env = np.clip(t / 0.1, 0, 1) ** 1.5 * np.where(t < 0.1, 1, np.exp(-(t - 0.1) * 4.6))
    x = sweep(t, 330 * 2 ** (2.2 * bump(t, 0, 0.42)), 0.95) * env * (0.72 + 0.28 * flutter(t, 650))
    x += norm(lp(noise(t), 45)) * env * 0.35
    return grains(x, 0.16, 0.68, 14, 0.3, 10, 3, 0.003, 0.009) * tail(t, 0.3)


# ---------------------------------------------------------------- 상자와 쪽지

def chest(d=1.0):
    """상자 뚜껑: 0.03초에 걸쇠 철컥, 끼이익 들려 0.84초에 턱"""
    x = zeros(d)
    q = t_(0.12)
    place(x, (sum(g * np.sin(2 * np.pi * f * q) for f, g in ((980, 0.35), (1630, 0.25), (2480, 0.14))) * np.exp(-q * 55) + norm(bp(noise(q), 12, 3)) * np.exp(-q * 130) * 0.3) * att(q, 0.001) * fade_out(q, 0.05), 0.03)
    place(x, groan(0.66, 118, 265, 0.75, 1.3), 0.17)
    q = t_(0.16)
    return place(x, (wood(q, 230, 34, 0.75) + thud(q, 110, 80, 28, 38) * 0.35) * att(q, 0.002) * fade_out(q, 0.08), 0.84)


def crinkle(x, t0, t1, cnt, amp):
    """종이 바스락: 짧고 얇은 꺾임이 불규칙하게"""
    for _ in range(cnt):
        q = t_(rs.uniform(0.004, 0.018))
        s = norm(bp(noise(q), rs.uniform(7, 14), 2.4)) * np.exp(-q * 190) * att(q, 0.0008) * fade_out(q, 0.003)
        place(x, s * amp * rs.uniform(0.2, 1) ** 1.6, rs.uniform(t0, t1))
    return x


def paper(d=0.6):
    """쪽지 펴기: 바스락 펴서 0.4초에 팽팽하게 탁"""
    x = zeros(d)
    place(x, scrape(0.2, 2100, 0.3, 0.8), 0.02)
    place(x, scrape(0.2, 2500, 0.34, 0.8), 0.21)
    crinkle(x, 0.02, 0.4, 32, 0.5)
    q = t_(0.15)
    return place(x, (norm(bp(noise(q), 15, 3)) * np.exp(-q * 65) * 0.6 + thud(q, 230, 90, 45, 45) * 0.25) * att(q, 0.002) * fade_out(q, 0.07), 0.4)


def crumple(d=0.6):
    """쪽지 구김: 와작 움켜쥐고 더 꾹"""
    t = t_(d)
    env = bump(t, 0, 0.34, 0.8) + 0.7 * bump(t, 0.28, 0.58, 1.0)
    x = sweep(t, 1900 + 600 * env, 0.8) * env * (0.35 + 0.65 * flutter(t, 170)) * 0.42
    crinkle(x, 0.01, 0.3, 60, 0.8)
    return crinkle(x, 0.3, 0.52, 34, 0.55) * tail(t, 0.08)


def kick(d=0.4):
    """상자 뻥: 0.03초에 둔하고 큰 나무통 소리"""
    x = zeros(d)
    q = t_(0.03)
    place(x, sweep(q, 900 + 30000 * q, 0.6) * (q / 0.03) ** 2 * fade_out(q, 0.006) * 0.14, 0.0)
    q = t_(d - 0.03)
    s = drive(thud(q, 92, 170, 15, 34), 2.6) * 0.3 + wood(q, 330, 20, 0.85) + norm(bp(noise(q), 24, 4)) * np.exp(-q * 45) * 0.6
    place(x, s * att(q, 0.0015), 0.03)
    return x * tail(t_(d), 0.16)


def trap(d=0.7):
    """바닥이 덜컹: 0.03초 빗장 철컥, 0.16초에 덜컹 열리고 빈 구멍이 웅"""
    x = zeros(d)
    q = t_(0.12)
    place(x, (sum(g * np.sin(2 * np.pi * f * q) for f, g in ((760, 0.4), (1290, 0.28), (2050, 0.15))) * np.exp(-q * 48) + norm(bp(noise(q), 12, 3)) * np.exp(-q * 120) * 0.3) * att(q, 0.001) * fade_out(q, 0.05), 0.03)
    for at, f, a in ((0.16, 205, 1.0), (0.29, 262, 0.5)):
        q = t_(d - at)
        place(x, (drive(thud(q, 74, 120, 11, 26), 2.4) * 0.36 + wood(q, f * 1.35, 17, 0.85)) * att(q, 0.002) * a, at)
    q = t_(d - 0.16)
    place(x, sweep(q, 520 * 2 ** (-1.0 * q / q[-1]), 0.6) * bump(q, 0, q[-1], 1.0) * 0.26, 0.16)
    return x * tail(t_(d), 0.25)


# ---------------------------------------------------------------- 물

def slide(d=2.0):
    """물에 쓸려 감: 콸콸 휩쓸며 음이 미끄러져 내려가 멀어짐"""
    t = t_(d)
    u = t / d
    env = np.clip(t / 0.14, 0, 1) ** 1.3 * np.clip((1 - u) / 0.6, 0, 1) ** 1.1
    x = sweep(t, 1900 * 2 ** (-1.7 * u + 0.25 * np.sin(2 * np.pi * 2.6 * t)), 0.95) * env * (0.75 + 0.25 * flutter(t, 900))
    x += norm(lp(noise(t), 40)) * env * 0.35
    drops(x, 0.1, 1.6, 60, 320, 1000, 0.24, 0.05, 0.11, 0.8, 24)
    return x * tail(t, 0.4)


def splash(d=0.8):
    """첨벙: 0.03초에 물을 치고 물방울이 후두둑"""
    x = zeros(d)
    q = t_(d - 0.03)
    place(x, sweep(q, 2800 * np.exp(-q * 5) + 520, 0.95) * att(q, 0.004) * np.exp(-q * 7.5) * 0.85, 0.03)
    place(x, drive(thud(q, 98, 190, 14, 26), 2.0) * att(q, 0.003) * 0.42, 0.03)
    q = t_(d - 0.15)
    place(x, sweep(q, 3000 - 1600 * q, 0.8) * att(q, 0.04) * np.exp(-q * 8) * 0.32, 0.15)
    return drops(x, 0.16, 0.62, 22, 600, 2000, 0.25) * tail(t_(d), 0.25)


# ---------------------------------------------------------------- 빛과 마음

def gold(d=2.0):
    """황금 드러남: 낮은 화음이 차오르며 맑은 종이 차례로 번져 0.62초에 환하게"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4.5 * t + f)), t) for f, a in ((293.66, 0.22), (440.0, 0.2), (587.33, 0.16), (739.99, 0.1)))
    x *= np.clip(t / 0.62, 0, 1) ** 1.5 * np.where(t < 0.62, 1, np.exp(-(t - 0.62) * 1.5))
    for k, f in enumerate((1174.7, 1480.0, 1760.0, 2349.3, 2960.0)):
        at = 0.14 + 0.12 * k
        q = t_(d - at)
        place(x, bell(q, f, 3.0 + 0.4 * k, 0.24 + 0.02 * k, ((1, 1), (2.0, 0.18), (3.0, 0.05))) * att(q, 0.003), at)
    for k in range(9):
        at = 0.75 + 0.1 * k
        q = t_(min(0.35, d - at))
        place(x, tone((3520.0, 4698.6, 3951.1, 5274.0)[k % 4], q) * np.exp(-q * 16) * att(q, 0.003) * fade_out(q, 0.12) * 0.075, at)
    return x * tail(t, 0.8)


def hat(d=0.4):
    """모자: 천이 사륵 스치고 0.18초에 폭 얹힘"""
    x = zeros(d)
    place(x, scrape(0.2, 1500, 0.38, 0.8), 0.0)
    q = t_(d - 0.18)
    s = thud(q, 165, 90, 26, 36) * 0.5 + sweep(q, 1000 - 2000 * q, 0.7) * np.exp(-q * 26) * 0.55
    return place(x, s * att(q, 0.004), 0.18) * tail(t_(d), 0.12)


def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위로 부드러운 세 음"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t)), t) for f, a in ((261.63, 0.26), (329.63, 0.22), (392.0, 0.22), (523.25, 0.13))) * bump(t, 0, d, 0.9)
    for k, (at, f) in enumerate(((0.08, 1046.5), (0.3, 1318.5), (0.52, 1568.0))):
        q = t_(d - at)
        place(x, bell(q, f, 4, 0.27, ((1, 1), (2.0, 0.14))) * att(q, 0.006), at)
    return x * tail(t, 0.6)


def truth(d=1.5):
    """진실: 낮은 현이 살짝 떨리며 열리고 0.45초에 맑은 한 음"""
    t = t_(d)
    v = 1 + 0.003 * np.sin(2 * np.pi * 5 * t) * np.clip(t / 0.5, 0, 1)
    x = sum(a * lp(soft_saw(f * v, t, 8), 26) for f, a in ((220.0, 0.2), (329.63, 0.15), (440.0 * 1.002, 0.1))) * bump(t, 0, d, 0.9)
    for at, f, a in ((0.45, 987.77, 0.5), (0.62, 1318.5, 0.26)):
        q = t_(d - at)
        place(x, bell(q, f, 3.4, a, ((1, 1), (2.0, 0.2), (3.0, 0.06))) * att(q, 0.003), at)
    return x * tail(t, 0.6)


def sting(d=1.0):
    """반전 띵: 낮은 쿵 위로 맑은 두 음이 겹쳐 멈칫"""
    t = t_(d)
    x = bell(t, 880.0, 4, 0.5, ((1, 1), (2.0, 0.26), (3.01, 0.1))) * att(t, 0.0015)
    q = t_(d - 0.12)
    place(x, bell(q, 1244.5, 4.2, 0.42, ((1, 1), (2.0, 0.2))) * att(q, 0.0015), 0.12)
    x += drive(thud(t, 92, 70, 6, 20), 1.9) * att(t, 0.004) * 0.34
    return x * tail(t, 0.45)


def heart(d=2.0):
    """심장: 쿵쿵, 쿵쿵 (1초 간격)"""
    x = zeros(d)
    for at, f, a in ((0.03, 74, 1.0), (0.3, 86, 0.7), (1.03, 74, 1.0), (1.3, 86, 0.7)):
        q = t_(0.36)
        s = drive(thud(q, f, 70, 12, 26), 3.2) * 0.45 + tone(f * 4.6 * (1 + 0.4 * np.exp(-q * 40)), q) * np.exp(-q * 20) * 0.42 + norm(bp(noise(q), 50, 18)) * np.exp(-q * 45) * 0.2
        place(x, s * att(q, 0.005) * fade_out(q, 0.16) * a, at)
    return x * tail(t_(d), 0.2)


def whoosh(d=0.6):
    """장면 전환 휙"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.48, 0, 1) ** 1.8 * np.clip((1 - u) / 0.52, 0, 1) ** 1.4
    return (sweep(t, 430 * 2 ** (2.4 * bump(t, 0, d)), 0.75) + 0.25 * sweep(t, 260 + 240 * u, 0.5)) * env


def comic(d=0.4):
    """익살 뾰용: 용수철처럼 통 튀어 떨림"""
    t = t_(d)
    f = 380 * 2 ** (1.1 * np.clip(t / 0.09, 0, 1) ** 0.8) * (1 + 0.13 * np.sin(2 * np.pi * 17 * t) * np.exp(-t * 5))
    return (tone(f, t) + 0.25 * tone(2 * f, t) + 0.08 * tone(3 * f, t)) * att(t, 0.004) * np.exp(-t * 7) * tail(t, 0.15)


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("pk_sea", sea, 0.42, 4.0, None, "배 옆 잔잔한 파도. " + LOOP),
    ("pk_gull", gull, 0.45, 1.5, 0.1, "갈매기(합성음), 길게 한 번·짧게 두 번"),
    ("pk_creak", creak, 0.42, 1.0, 0.02, "배 삐걱"),
    ("pk_kitchen", kitchen, 0.42, 4.0, None, "수프 솥 보글보글. " + LOOP),
    ("pk_bucket", bucket, 0.5, 0.7, 0.04, "물통 텅 내려놓고 찰랑"),
    ("pk_bread", bread, 0.45, 0.4, 0.2, "빵 떼기. 0.2초에 떨어짐"),
    ("pk_cave", cave, 0.42, 4.0, None, "동굴 물방울과 메아리. " + LOOP),
    ("pk_snap", snap, 0.58, 0.4, 0.07, "널빤지 뚝. 13번 '뚝, 뚝'에 두 번 놓기"),
    ("pk_fall", fall, 0.6, 2.0, 0.03, "널빤지 와르르. 0.03초부터 점점 빨라져 1.28초가 마지막 뚝, 끝에 물소리"),
    ("pk_run_wood", run_wood, 0.5, 2.0, 0.02, "출렁다리 뛰기(0.2초 간격 9걸음)"),
    ("pk_chest", chest, 0.5, 1.0, 0.84, "상자 뚜껑. 0.03초 걸쇠, 0.17초부터 끼익, 0.84초에 턱"),
    ("pk_paper", paper, 0.45, 0.6, 0.4, "쪽지 펴기. 0.4초에 탁"),
    ("pk_crumple", crumple, 0.48, 0.6, 0.02, "쪽지 구김"),
    ("pk_kick", kick, 0.62, 0.4, 0.03, "상자 걷어차기 뻥"),
    ("pk_trap", trap, 0.6, 0.7, 0.16, "바닥 덜컹. 0.03초 빗장, 0.16초에 열림"),
    ("pk_slide", slide, 0.52, 2.0, 0.14, "물에 쓸려 감, 끝으로 갈수록 멀어짐"),
    ("pk_splash", splash, 0.55, 0.8, 0.03, "첨벙"),
    ("pk_step_stone", step_stone, 0.45, 2.0, 0.03, "돌바닥 발소리(0.48초 간격 4걸음)"),
    ("pk_torch", torch, 0.52, 0.8, 0.1, "횃불 확"),
    ("pk_gold", gold, 0.52, 2.0, 0.62, "황금이 드러나는 맑은 울림. 0.62초에 가장 환함"),
    ("pk_hat", hat, 0.45, 0.4, 0.18, "모자 폭 씌움"),
    ("pk_storm", storm, 0.5, 4.0, None, "폭풍 치는 밤바다. " + LOOP),
    ("pk_thunder", thunder, 0.62, 2.0, 0.05, "천둥"),
    ("pk_warm", warm, 0.48, 1.5, 0.08, "따뜻한 울림"),
    ("pk_truth", truth, 0.48, 1.5, 0.45, "진실이 드러남. 0.45초에 맑은 음"),
    ("pk_sting", sting, 0.52, 1.0, 0.0, "반전 띵(0.12초에 둘째 음)"),
    ("pk_heart", heart, 0.55, 2.0, 0.03, "심장 쿵쿵(1초 간격 두 번). 2초마다 놓으면 이어짐"),
    ("pk_whoosh", whoosh, 0.45, 0.6, 0.29, "장면 전환 휙(0.29초 부근이 가장 큼)"),
    ("pk_comic", comic, 0.45, 0.4, 0.0, "익살 뾰용"),
    ("pk_cheer_bell", cheer_bell, 0.52, 2.0, 0.02, "출항 종 땡땡, 땡(0.02·0.3·0.8초)"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(2800 + i)
        base.rs.seed(2800 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("pk sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
