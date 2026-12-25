"""36편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

밤마다 한 명이 가짜로 바뀌는 대피소: fk_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_fk.py <out_root>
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
from make_sfx_pk import groan  # noqa: E402
from make_sfx_kw import cave, clink, metal  # noqa: E402

rs = cl.rs
# 통조림 소리: 어디서나 같은 음(높은 라). 하나 집을 때, 줄줄이 사라질 때, 셀 때, 깨달을 때가 모두 이 음
CAN = 880.0
CHIME = ((1, 1), (2.0, 0.3), (3.01, 0.1))


def can_hit(q, a=1.0, f=CAN):
    """통조림 톡: 속이 찬 얇은 쇠통"""
    s = metal(q, f, 30, 0.6, ((1, 0.7), (1.83, 0.3), (2.74, 0.16))) + thud(q, 230, 120, 40, 60) * 0.5 + wood(q, 420, 55, 0.35)
    return s * a


def boom(q, f=52, dec=7, g=2.8):
    """휴대폰에서도 들리는 묵직한 쿵"""
    k = 1 + 0.6 * np.exp(-q * 30)
    mid = (tone(f * 5 * k, q) * 0.34 + tone(f * 7.6 * k, q) * 0.24 + tone(f * 11.3 * k, q) * 0.1) * np.exp(-q * dec * 1.7)
    return drive(thud(q, f, 130, dec, 24), g) * 0.55 + mid + norm(bp(noise(q), 34, 9)) * np.exp(-q * dec * 2.4) * 0.3


def hum(t, parts):
    """이어지는 울림: 3.5초 뒤 겹칠 때 크기가 변하지 않게 1/4 바퀴 어긋나게 맞춘 음들"""
    x = np.zeros(len(t))
    for f, a in parts:
        fr = (np.round(f * 3.5) + 0.25) / 3.5
        x += a * np.sin(2 * np.pi * fr * t + f)
    return x


def slow(t, k, ph=0.0):
    """3.5초마다 제자리로 돌아오는 느린 너울 -1~1"""
    return np.sin(2 * np.pi * k * t / 3.5 + ph)


def stones(x, t0, t1, cnt, amp, flo=240, fhi=620):
    """콘크리트 조각이 투둑"""
    for _ in range(cnt):
        q = t_(0.13)
        f = rs.uniform(flo, fhi)
        s = wood(q, f, 48, 0.6) + norm(bp(noise(q), 20, 5)) * np.exp(-q * 80) * 0.5 + thud(q, f * 0.4, 80, 40, 60) * 0.4
        place(x, s * att(q, 0.0015) * fade_out(q, 0.05) * amp * rs.uniform(0.3, 1), rs.uniform(t0, t1))
    return x


# ---------------------------------------------------------------- 배경 소리 (3.5초마다 이어 놓기)

def storm(d=4.0):
    """눈보라: 굵은 바람이 너울거리고 위로 휘잉, 눈 알갱이가 사각"""
    t = t_(d)
    x = wind(t, d, 380, 0.7, 0.75, 1) * 0.75 + wind(t, d, 1050, 0.55, 0.3, 2) * 0.38
    x += norm(bp(noise(t), 9, 3)) * 0.07 * (1 + 0.6 * slow(t, 2, 1.0)) + norm(lp(noise(t), 90)) * 0.22
    return x * swell(t, d)


def far_wind(d=4.0):
    """실내에서 듣는 먼 바람: 두꺼운 벽 너머 낮은 우우, 틈새에서 가는 휘파람"""
    t = t_(d)
    x = wind(t, d, 250, 0.4, 0.5, 1) * 0.7 + norm(lp(noise(t), 80)) * 0.2
    x += wind(t, d, 690, 0.25, 0.14, 2) * 0.2 * (0.6 + 0.4 * slow(t, 1, 2.2))
    return x * swell(t, d)


def stove(d=4.0):
    """난로 타닥: 낮게 이글거리는 불 위로 장작이 타닥"""
    t = t_(d)
    x = norm(lp(noise(t), 75)) * 0.2 * (0.8 + 0.2 * slow(t, 3)) + norm(bp(noise(t), 60, 20)) * 0.11
    grains(x, 0.0, d - 0.05, 60, 0.13, 12, 3, 0.002, 0.008)
    for at in np.sort(np.r_[0.12, 3.62, rs.uniform(0.3, 3.5, 17)]):
        q = t_(0.06)
        f = rs.uniform(900, 2200)
        s = norm(bp(noise(q), 14, 3)) * np.exp(-q * rs.uniform(150, 320)) + wood(q, f, 130, 0.6)
        a = rs.uniform(0.16, 0.6)
        place(x, s * att(q, 0.0008) * fade_out(q, 0.02) * a, at)
        if a > 0.42:
            place(x, s * att(q, 0.0008) * fade_out(q, 0.02) * a * 0.5, at + rs.uniform(0.04, 0.09))
    x = np.tanh(x * 2.6) / 2.6  # 장작 소리만 튀지 않게 살짝 눌러 불 소리도 들리게
    return x * swell(t, d)


def drone(d=4.0):
    """오싹한 낮은 울림: 어긋난 낮은 음들이 천천히 일렁임. 휴대폰에서도 들리게 가운데 음을 얹음"""
    t = t_(d)
    x = hum(t, ((73.4, 0.26), (110.0, 0.2), (146.8, 0.24))) * (0.85 + 0.15 * slow(t, 1))
    x += hum(t, ((220.0, 0.18), (233.1, 0.15), (349.2, 0.17))) * (0.7 + 0.3 * slow(t, 1, 1.7))
    x += hum(t, ((466.2, 0.12), (622.3, 0.08))) * (0.6 + 0.4 * slow(t, 2, 0.6))
    return (x + wind(t, d, 330, 0.3, 0.3, 1) * 0.16) * swell(t, d)


def lift(d=4.0):
    """승강기 내려가는 웅: 모터 웅웅, 줄이 도르래를 지나며 덜컹"""
    t = t_(d)
    x = hum(t, ((98.0, 0.22), (196.0, 0.22), (294.0, 0.17), (392.0, 0.14), (588.0, 0.07))) * (0.82 + 0.18 * slow(t, 14))
    x += norm(bp(noise(t), 40, 14)) * 0.12 + wind(t, d, 300, 0.12, 0.5, 1) * 0.16
    for k in range(4):
        for dt, a in ((0, 0.34), (0.11, 0.22)):
            q = t_(0.14)
            place(x, (wood(q, 310, 42, 0.8) + metal(q, 610, 44, 0.3) + thud(q, 130, 70, 32, 46) * 0.5) * fade_out(q, 0.06) * a, 0.42 + 0.875 * k + dt)
    return x * swell(t, d)


def spring(d=4.0):
    """봄 새소리: 여린 바람과 눈 녹은 물방울 위에 새 세 마리"""
    t = t_(d)
    x = wind(t, d, 480, 0.35, 0.7, 1) * 0.11 + norm(bp(noise(t), 13, 5)) * 0.018
    for at, f, n, up, gap, a in ((0.35, 2500, 3, 0.3, 0.13, 0.75), (1.1, 3100, 5, -0.18, 0.085, 0.42), (1.95, 2250, 2, 0.4, 0.17, 0.8), (2.65, 2850, 4, 0.22, 0.1, 0.6)):
        for k in range(n):
            q = t_(gap * 0.75)
            u = q / q[-1]
            s = tone(f * 2 ** (up * u + 0.06 * np.sin(4 * np.pi * u) + 0.03 * k), q) * np.sin(np.pi * u) ** 1.3 * a
            place(x, s, at + gap * k)
            place(x, lp(s, 9) * 0.22, at + gap * k + 0.15)
    for at, f in ((0.8, 1050), (1.72, 1240), (2.5, 980), (3.2, 1160)):
        q = t_(0.09)
        place(x, tone(f * (1 + 0.5 * q / q[-1]), q) * np.sin(np.pi * q / q[-1]) ** 2 * np.exp(-q * 14) * 0.3, at)
    return x * swell(t, d)


# ---------------------------------------------------------------- 수상함

def sting(d=0.8):
    """오싹 띵: 0.01초, 반음 어긋난 차가운 두 음과 낮은 쿵"""
    x = zeros(d)
    q = t_(d - 0.01)
    s = bell(q, 932.33, 4.6, 0.36, CHIME) + bell(q, 987.77, 5.0, 0.3, CHIME) + boom(q, 66, 9) * 0.6
    return place(x, s * att(q, 0.002), 0.01) * tail(t_(d), 0.4)


def low(d=1.0):
    """수상한 두 음: 0.02초 둥, 0.38초 반음 위 두웅"""
    x = zeros(d)
    for at, f, L, a in ((0.02, 146.83, 0.5, 0.85), (0.38, 155.56, 0.62, 1.0)):
        q = t_(L)
        s = lp(soft_saw(f, q, 12), 20) * 0.5 + tone(f * 2, q) * 0.3 + tone(f * 3, q) * 0.12 + wood(q, f * 2, 26, 0.3)
        place(x, s * att(q, 0.008) * np.exp(-q * 4.5) * fade_out(q, 0.2) * a, at)
    return cave(x, (0.09, 0.2), 0.2, 12) * tail(t_(d), 0.3)


def turn_all(d=0.6):
    """일곱 명이 한꺼번에 돌아보는 휙: 옷깃이 겹쳐 스치고 0.3초에 딱 멈춤, 차가운 한 음"""
    x = zeros(d)
    for k in range(7):
        L = rs.uniform(0.2, 0.25)
        q = t_(L)
        u = q / L
        s = sweep(q, rs.uniform(500, 900) * 2 ** (1.3 * u), 0.55) * u ** 1.5 * np.clip((1 - u) / 0.08, 0, 1)
        place(x, s * rs.uniform(0.2, 0.34), 0.3 - L + rs.uniform(-0.012, 0.012))
    q = t_(d - 0.3)
    s = boom(q, 78, 16) * 0.75 + wood(q, 340, 34, 0.45) + bell(q, 1108.7, 8, 0.16, CHIME)
    return place(x, s * att(q, 0.002), 0.3) * tail(t_(d), 0.2)


def heart(d=2.0):
    """심장: 쿵쿵, 쿵쿵 (1초 간격). 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for at, f, a in ((0.03, 70, 1.0), (0.29, 82, 0.7), (1.03, 70, 1.0), (1.29, 82, 0.7)):
        q = t_(0.36)
        s = drive(thud(q, f, 75, 12, 26), 3.2) * 0.42 + tone(f * 4.6 * (1 + 0.4 * np.exp(-q * 40)), q) * np.exp(-q * 20) * 0.46 + norm(bp(noise(q), 50, 18)) * np.exp(-q * 45) * 0.2
        place(x, s * att(q, 0.005) * fade_out(q, 0.16) * a, at)
    return x * tail(t_(d), 0.2)


def steps(d=2.4):
    """어둠 속 느린 발소리: 0.05·0.65·1.25·1.85초, 콘크리트에 터벅, 점점 가까이. 되울림"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.3)
        s = thud(q, 118 if k % 2 else 106, 100, 20, 36) * 0.6 + wood(q, 430 if k % 2 else 390, 36, 0.55) + norm(bp(noise(q), 26, 6)) * np.exp(-q * 42) * 0.45
        s = s * att(q, 0.002) * fade_out(q, 0.12)
        near = 0.45 + 0.55 * k / 3
        at = 0.05 + 0.6 * k
        place(x, (s * near + lp(s, 14) * (1 - near)) * near ** 0.6, at)
        grains(x, at + 0.07, at + 0.2, 9, 0.14 * near, 12, 3, 0.004, 0.012)
    return cave(x, (0.13, 0.27, 0.42), 0.32, 10) * tail(t_(d), 0.25)


# ---------------------------------------------------------------- 통조림과 세기

def can(d=0.3):
    """통조림 톡: 0.02초"""
    x = zeros(d)
    q = t_(d - 0.02)
    return place(x, can_hit(q), 0.02) * tail(t_(d), 0.14)


def canrow(d=1.6):
    """통조림 아홉 개가 하나씩 사라짐: 0.03초부터 0.165초 간격, 음이 조금씩 내려가 허전하게"""
    x = zeros(d)
    for k in range(9):
        L = min(0.24, d - 0.03 - 0.165 * k)
        q = t_(L)
        f = CAN * 2 ** (-k / 12)
        s = can_hit(q, 0.8, f)
        u = np.clip(q / 0.09, 0, 1)
        s += sweep(q, 1300 * 2 ** (1.2 * u), 0.5) * np.sin(np.pi * u) ** 1.2 * 0.2
        place(x, s * fade_out(q, 0.12), 0.03 + 0.165 * k)
    return x * tail(t_(d), 0.2)


def count(d=0.2):
    """세는 틱: 0.01초"""
    x = zeros(d)
    q = t_(d - 0.01)
    s = wood(q, CAN, 60, 0.7) + tone(CAN * 2, q) * np.exp(-q * 55) * 0.25
    return place(x, s * att(q, 0.001) * fade_out(q, 0.08), 0.01)


def chime(d=0.6):
    """여덟을 셀 때 맑은 종: 0.02초, 통조림과 같은 라"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = bell(q, CAN, 6, 0.6, CHIME) + bell(q, CAN * 1.5, 7.5, 0.22, CHIME)
    return place(x, s * att(q, 0.002), 0.02) * tail(t_(d), 0.3)


def chalk(d=0.8):
    """분필 쓱: 0.03초 톡, 긴 획 하나와 짧은 획 둘"""
    x = zeros(d)
    for at, L, f in ((0.03, 0.26, 1900), (0.38, 0.12, 2400), (0.56, 0.17, 2100)):
        q = t_(0.05)
        place(x, wood(q, 1200, 95, 0.5) * fade_out(q, 0.02), at)
        place(x, scrape(L, f, 0.5, 0.6), at + 0.008)
    return x * tail(t_(d), 0.06)


def page(d=0.8):
    """날이 넘어가는 소리: 종이 한 장이 넘어가 0.42초에 톡 내려앉음"""
    x = zeros(d)
    q = t_(0.4)
    u = q / 0.4
    place(x, sweep(q, 1100 * 2 ** (1.1 * np.sin(np.pi * u)), 0.7) * np.sin(np.pi * u ** 0.8) ** 1.3 * (0.55 + 0.45 * flutter(q, 300)) * 0.7, 0.03)
    grains(x, 0.05, 0.4, 24, 0.3, 14, 3.4, 0.006, 0.022)
    q = t_(0.2)
    place(x, (norm(bp(noise(q), 30, 7)) * np.exp(-q * 45) * 0.6 + wood(q, 380, 48, 0.4) + thud(q, 170, 60, 36, 50) * 0.4) * att(q, 0.003) * fade_out(q, 0.08), 0.42)
    return x * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 숨과 끈

def puff(d, f0, f1, p, body):
    """입김 바람: 목청 울림 없이 바람만"""
    t = t_(d)
    u = t / d
    env = np.clip(u / p, 0, 1) ** 1.3 * np.clip((1 - u) / (1 - p), 0, 1) ** 1.8
    x = sweep(t, f0 * (f1 / f0) ** u, 0.9) * 0.8 + norm(bp(noise(t), 24, 5)) * 0.2 + norm(lp(noise(t), 45)) * body
    return x * env * (0.9 + 0.1 * flutter(t, 1200))


def breath(d=0.7):
    """하아: 넓고 따뜻한 바람, 0.2초쯤 가장 큼 (목소리 아님)"""
    return puff(d, 1100, 620, 0.28, 0.18)


def blow(d=0.7):
    """호: 좁고 부드러운 바람, 0.25초쯤 가장 큼 (목소리 아님)"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.36, 0, 1) ** 1.2 * np.clip((1 - u) / 0.64, 0, 1) ** 1.6
    return (sweep(t, 700 - 180 * u, 0.32) * 0.9 + sweep(t, 2100 - 400 * u, 0.5) * 0.22) * env


def rope(d=0.4):
    """끈 조이기: 0.03초 스륵, 0.2초에 꽉"""
    x = zeros(d)
    place(x, scrape(0.17, 1300, 0.6, 0.7), 0.03)
    q = t_(0.19)
    place(x, (wood(q, 430, 48, 0.6) + thud(q, 170, 110, 36, 50) * 0.5 + norm(bp(noise(q), 20, 5)) * np.exp(-q * 70) * 0.5) * att(q, 0.002) * fade_out(q, 0.08), 0.2)
    return x * tail(t_(d), 0.1)


def bow(d=0.7):
    """나비매듭 반짝: 0.02초 사락, 0.14·0.24·0.34초 예쁜데 어딘가 이상한 세 음"""
    x = zeros(d)
    place(x, scrape(0.13, 2100, 0.28, 0.7), 0.02)
    for at, f, a in ((0.14, 1174.7, 0.4), (0.24, 1480.0, 0.4), (0.34, 1864.7, 0.36)):
        q = t_(d - at)
        place(x, bell(q, f, 8, a, CHIME) * att(q, 0.002), at)
    return x * tail(t_(d), 0.25)


# ---------------------------------------------------------------- 문과 달리기

def run(d=1.4):
    """뛰는 발소리: 0.233초 간격 6걸음, 콘크리트 복도. 1.4초마다 놓으면 이어짐"""
    x = zeros(d)
    for k in range(6):
        at = 0.02 + d / 6 * k
        q = t_(0.17)
        s = thud(q, 126 if k % 2 else 112, 110, 28, 44) * 0.55 + wood(q, 480 if k % 2 else 430, 46, 0.6) + norm(bp(noise(q), 20, 5)) * np.exp(-q * 60) * 0.55
        s = s * att(q, 0.0018) * fade_out(q, 0.07) * (1 if k % 2 == 0 else 0.87)
        place(x, s, at)
        place(x, lp(s, 12) * 0.24, at + 0.08)
    return x * tail(t_(d), 0.05)


def lock(d=0.7):
    """철문 철컥: 0.03초 빗장이 밀리고 0.24초에 철컥"""
    x = zeros(d)
    q = t_(0.18)
    place(x, scrape(0.18, 1500, 0.4, 0.5) + metal(q, 700, 34, 0.3) * fade_out(q, 0.08), 0.03)
    q = t_(d - 0.24)
    s = metal(q, 430, 13, 0.8) + metal(q, 1130, 28, 0.35) + boom(q, 92, 16) * 0.6 + wood(q, 300, 34, 0.4)
    place(x, s * att(q, 0.0012), 0.24)
    q = t_(0.2)
    place(x, metal(q, 820, 34, 0.3) * fade_out(q, 0.08), 0.31)
    return x * tail(t_(d), 0.3)


def knock(d=1.0):
    """철문 똑똑똑: 0.03·0.27·0.51초, 두꺼운 철판이 텅"""
    x = zeros(d)
    for at, a in ((0.03, 0.9), (0.27, 0.85), (0.51, 1.0)):
        q = t_(min(0.45, d - at))
        s = metal(q, 265, 15, 0.7, ((1, 0.6), (1.62, 0.5), (2.41, 0.35), (3.9, 0.16))) + thud(q, 128, 110, 22, 40) * 0.6 + wood(q, 520, 48, 0.4)
        place(x, s * att(q, 0.0015) * fade_out(q, 0.18) * a, at)
    return cave(x, (0.1, 0.21), 0.2, 12) * tail(t_(d), 0.3)


def door(d=1.4):
    """돌문 드르륵: 0.03초 덜컹, 돌이 갈리며 열려 1.12초에 쿵"""
    x = zeros(d)
    q = t_(0.25)
    place(x, (boom(q, 84, 15) * 0.6 + wood(q, 260, 30, 0.4)) * att(q, 0.002) * fade_out(q, 0.1), 0.03)
    q = t_(1.05)
    u = q / q[-1]
    rat = 0.35 + 0.65 * np.clip(np.sin(2 * np.pi * (17 * q + 2.5 * u ** 2)), 0, 1) ** 1.5
    s = norm(bp(noise(q), 90, 16)) * 0.6 + sweep(q, 420 + 160 * u, 0.6) * 0.55 + lp(soft_saw(62 * (1 + 0.1 * u), q, 14), 22) * 0.3
    place(x, s * rat * np.sin(np.pi * np.clip(u, 0, 1) ** 0.8) ** 0.6, 0.09)
    stones(x, 0.2, 1.05, 10, 0.2)
    q = t_(d - 1.12)
    place(x, (boom(q, 72, 14) * 0.9 + wood(q, 230, 26, 0.5)) * att(q, 0.002), 1.12)
    return x * tail(t_(d), 0.18)


# ---------------------------------------------------------------- 무너짐

def crack(d=1.0):
    """콘크리트 쩍: 0.03초, 금이 짜작짜작 달려감"""
    x = zeros(d)
    for at, a in ((0.03, 1.0), (0.055, 0.6), (0.13, 0.55), (0.19, 0.42), (0.23, 0.5), (0.34, 0.3), (0.41, 0.24)):
        q = t_(0.25)
        f = rs.uniform(420, 760)
        s = norm(bp(noise(q), 22, 3)) * np.exp(-q * 70) * 0.9 + wood(q, f, 40, 0.6)
        place(x, s * att(q, 0.0008) * fade_out(q, 0.1) * a, at)
    q = t_(0.8)
    place(x, boom(q, 60, 9, 3.2) * att(q, 0.002) * fade_out(q, 0.3) * 0.75, 0.03)
    stones(x, 0.3, 0.8, 9, 0.2)
    return cave(x, (0.1, 0.22), 0.2, 10) * tail(t_(d), 0.35)


def slab(d=1.2):
    """천장 판 쿵: 0.04초, 콘크리트가 무겁게 내려앉고 조각이 투둑"""
    x = zeros(d)
    q = t_(1.0)
    s = boom(q, 46, 6, 3.6) * 0.95 + wood(q, 190, 13, 0.6) + norm(bp(noise(q), 50, 6)) * np.exp(-q * 13) * 0.8
    place(x, s * att(q, 0.002) * fade_out(q, 0.4), 0.04)
    stones(x, 0.18, 0.85, 16, 0.3)
    return cave(x, (0.12, 0.26, 0.4), 0.26, 12) * tail(t_(d), 0.45)


def dust(d=1.2):
    """천장 가루 부스스: 0.04초부터 모래와 잔돌이 흘러내림"""
    x = zeros(d)
    q = t_(d - 0.04)
    s = sweep(q, 2100 * np.exp(-q * 0.7), 0.8) * att(q, 0.06) * np.exp(-q * 3.0) * (0.55 + 0.45 * flutter(q, 260)) * 0.5
    place(x, s, 0.04)
    grains(x, 0.05, 1.0, 110, 0.32, 14, 3, 0.003, 0.012)
    stones(x, 0.08, 0.75, 6, 0.24, 500, 900)
    return x * tail(t_(d), 0.4)


def rumble(d=2.4):
    """위에서 멀리 무너지는 소리: 0.1·0.55·0.95·1.4초 먹먹한 쿵, 땅이 우르르"""
    x = zeros(d)
    t = t_(d)
    r = norm(lp(noise(t), 100)) * 0.5 + norm(bp(noise(t), 110, 34)) * 0.45
    x += r * bump(t, 0, d, 0.8) * (0.55 + 0.45 * flutter(t, 2600))
    for at, a in ((0.1, 0.8), (0.55, 1.0), (0.95, 0.75), (1.4, 0.55)):
        q = t_(0.8)
        s = lp(boom(q, rs.uniform(52, 64), 8, 3.4), 26) + tone(270, q) * np.exp(-q * 16) * 0.2
        place(x, s * att(q, 0.012) * fade_out(q, 0.35) * a, at)
    return cave(x, (0.16, 0.33), 0.25, 24) * tail(t, 0.8)


def ding(d=0.9):
    """승강기 도착 딩: 0.02초, 둥근 놋쇠 종"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = bell(q, 1046.5, 4.2, 0.7, ((1, 1), (2.0, 0.3), (2.76, 0.16), (4.1, 0.05))) + wood(q, 700, 60, 0.15)
    return place(x, s * att(q, 0.0015), 0.02) * tail(t_(d), 0.4)


# ---------------------------------------------------------------- 봄과 재회

def dig(d=1.4):
    """삽질: 0.04초 눈에 푹, 0.62초 휙 던져 0.95초에 털썩"""
    x = zeros(d)
    q = t_(0.42)
    s = norm(bp(noise(q), 30, 5)) * att(q, 0.006) * np.exp(-q * 12) * (0.5 + 0.5 * flutter(q, 160)) * 0.9 + metal(q, 820, 30, 0.2) + thud(q, 140, 80, 26, 40) * 0.4
    place(x, s * fade_out(q, 0.15), 0.04)
    grains(x, 0.06, 0.4, 40, 0.3, 14, 3, 0.004, 0.014)
    q = t_(0.3)
    u = q / q[-1]
    place(x, sweep(q, 700 * 2 ** (1.2 * u), 0.6) * np.sin(np.pi * u) ** 1.4 * 0.4, 0.6)
    q = t_(0.4)
    place(x, (norm(bp(noise(q), 50, 9)) * np.exp(-q * 20) * 0.65 + thud(q, 110, 70, 20, 34) * 0.4) * att(q, 0.006) * fade_out(q, 0.15), 0.95)
    grains(x, 0.97, 1.25, 22, 0.18, 14, 3, 0.004, 0.014)
    return x * tail(t_(d), 0.2)


def feast(d=1.4):
    """그릇 달그락: 잔치 식탁 (말소리 없음)"""
    x = zeros(d)
    for at in np.r_[0.03, np.linspace(0.12, 1.12, 11) + rs.uniform(-0.035, 0.035, 11)]:
        q = t_(0.24)
        f, a = rs.uniform(1150, 2100), rs.uniform(0.2, 0.55)
        place(x, clink(0.24, f, a, 22) if rs.uniform() < 0.65 else metal(q, f * 0.7, 30, a * 0.7) * fade_out(q, 0.1), at)
    for at in (0.3, 0.78):
        q = t_(0.16)
        place(x, (wood(q, 300, 40, 0.45) + thud(q, 140, 70, 34, 50) * 0.3) * fade_out(q, 0.07), at)
    return x * tail(t_(d), 0.25)


def warm(d=1.5):
    """따뜻한 울림: 포근한 라장조 화음, 0.1·0.4·0.7초에 종. 끝 음이 통조림 소리와 같음"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t)), t) for f, a in ((220.0, 0.18), (277.18, 0.18), (329.63, 0.2), (440.0, 0.14))) * bump(t, 0, d, 0.9)
    for at, f in ((0.1, 554.37), (0.4, 659.26), (0.7, CAN)):
        q = t_(d - at)
        place(x, bell(q, f, 3.6, 0.3, CHIME) * att(q, 0.008), at)
    return x * tail(t, 0.6)


def truth(d=1.5):
    """깨달음: 0.05·0.2초 통조림 톡톡, 현이 열리고 0.45초에 맑은 라, 0.75초에 한 음 더"""
    t = t_(d)
    x = sum(a * lp(soft_saw(f, t, 8), 26) for f, a in ((220.0, 0.2), (329.63, 0.16), (440.9, 0.12))) * bump(t, 0.1, d, 0.9)
    for at in (0.05, 0.2):
        q = t_(0.24)
        place(x, can_hit(q, 0.4) * fade_out(q, 0.12), at)
    for at, f, a in ((0.45, CAN, 0.55), (0.75, CAN * 1.5, 0.4)):
        q = t_(d - at)
        place(x, bell(q, f, 3.6, a, CHIME) * att(q, 0.003), at)
    return x * tail(t, 0.55)


def tear(d=0.6):
    """눈물 또르르: 0.05초 여린 음이 미끄러져 0.3초에 톡"""
    x = zeros(d)
    q = t_(0.26)
    u = q / q[-1]
    place(x, tone(1568 * 2 ** (-0.35 * u), q) * np.sin(np.pi * u ** 0.7) ** 1.2 * 0.35, 0.04)
    q = t_(d - 0.3)
    place(x, bell(q, 1318.5, 10, 0.6, ((1, 1), (2.0, 0.2))) * att(q, 0.003) + tone(700 * (1 + 0.8 * q), q) * np.exp(-q * 30) * att(q, 0.003) * 0.3, 0.3)
    return x * tail(t_(d), 0.2)


def comic(d=0.4):
    """익살 띠용: 0.01초"""
    x = zeros(d)
    q = t_(d - 0.01)
    f = 270 * (1 + 0.5 * np.exp(-q * 10)) * (1 + 0.1 * np.sin(2 * np.pi * 19 * q))
    return place(x, (tone(f, q) + 0.4 * tone(2 * f, q) + 0.2 * tone(3 * f, q) + 0.08 * tone(5 * f, q)) * att(q, 0.003) * np.exp(-q * 7.5), 0.01) * tail(t_(d), 0.16)


def pop(d=0.4):
    """뽁: 0.02초"""
    x = zeros(d)
    q = t_(d - 0.02)
    f = 420 * 2 ** (1.1 * np.clip(q / 0.05, 0, 1))
    s = tone(f, q) * np.exp(-q * 26) * 0.8 + tone(2 * f, q) * np.exp(-q * 36) * 0.2 + norm(bp(noise(q), 12, 4)) * np.exp(-q * 180) * 0.3
    return place(x, s * att(q, 0.0015), 0.02) * tail(t_(d), 0.2)


def glint(d=0.7):
    """반짝: 0.02초부터 여린 세 음"""
    x = zeros(d)
    for at, f, a in ((0.02, 1760, 0.5), (0.09, 2217.5, 0.4), (0.17, 2637, 0.4)):
        q = t_(d - at)
        place(x, bell(q, f, 7.5, a, ((1, 1), (2.0, 0.15))) * att(q, 0.002), at)
    return x * tail(t_(d), 0.35)


def whoosh(d=0.5):
    """장면 전환 휙: 0.22초 부근이 가장 큼"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.44, 0, 1) ** 1.8 * np.clip((1 - u) / 0.56, 0, 1) ** 1.4
    return (sweep(t, 500 * 2 ** (2.1 * bump(t, 0, d)), 0.65) + 0.25 * sweep(t, 300 + 260 * u, 0.5)) * env


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("fk_storm", storm, 0.5, 4.0, None, "눈보라. " + LOOP),
    ("fk_wind", far_wind, 0.42, 4.0, None, "실내에서 듣는 먼 바람. " + LOOP),
    ("fk_stove", stove, 0.42, 4.0, None, "난로 타닥. " + LOOP),
    ("fk_drone", drone, 0.42, 4.0, None, "오싹한 낮은 울림. " + LOOP),
    ("fk_sting", sting, 0.55, 0.8, 0.01, "오싹 띵(반음 어긋난 두 음)"),
    ("fk_low", low, 0.5, 1.0, 0.02, "수상한 두 음(0.02·0.38초)"),
    ("fk_can", can, 0.5, 0.3, 0.02, "통조림 톡. 이 영상의 열쇠 음(높은 라)"),
    ("fk_canrow", canrow, 0.52, 1.6, 0.03, "통조림 아홉 개가 0.03초부터 0.165초(4프레임) 간격으로 사라짐"),
    ("fk_chalk", chalk, 0.45, 0.8, 0.03, "분필 쓱"),
    ("fk_breath", breath, 0.42, 0.7, 0.2, "하아 입김 바람(목소리 아님)"),
    ("fk_heart", heart, 0.55, 2.0, 0.03, "심장 쿵쿵(1초 간격 두 번). 2초마다 놓으면 이어짐"),
    ("fk_rope", rope, 0.48, 0.4, 0.2, "끈 조이기. 0.2초에 꽉"),
    ("fk_bow", bow, 0.45, 0.7, 0.14, "나비매듭 반짝. 예쁜데 어딘가 이상한 세 음"),
    ("fk_turn", turn_all, 0.58, 0.6, 0.3, "일곱 명이 한꺼번에 돌아봄. 0.3초에 딱 멈춤"),
    ("fk_run", run, 0.52, 1.4, 0.02, "뛰는 발소리(0.233초 간격 6걸음). 1.4초마다 놓으면 이어짐"),
    ("fk_lock", lock, 0.58, 0.7, 0.24, "철문 철컥. 0.24초에 잠김"),
    ("fk_knock", knock, 0.55, 1.0, 0.03, "철문 똑똑똑(0.03·0.27·0.51초)"),
    ("fk_count", count, 0.45, 0.2, 0.01, "세는 틱"),
    ("fk_truth", truth, 0.5, 1.5, 0.45, "깨달음. 통조림 톡톡 뒤 0.45초에 맑은 라"),
    ("fk_crack", crack, 0.62, 1.0, 0.03, "콘크리트 쩍"),
    ("fk_door", door, 0.55, 1.4, 0.03, "돌문 드르륵. 1.12초에 다 열려 쿵"),
    ("fk_steps", steps, 0.5, 2.4, 0.05, "어둠 속 느린 발소리(0.05·0.65·1.25·1.85초), 점점 가까이"),
    ("fk_slab", slab, 0.65, 1.2, 0.04, "천장 판 쿵"),
    ("fk_dust", dust, 0.42, 1.2, 0.04, "천장 가루 부스스"),
    ("fk_lift", lift, 0.42, 4.0, None, "승강기 내려가는 웅. " + LOOP),
    ("fk_ding", ding, 0.5, 0.9, 0.02, "승강기 도착 딩"),
    ("fk_rumble", rumble, 0.55, 2.4, 0.55, "위에서 멀리 무너지는 소리. 0.55초가 가장 큼"),
    ("fk_warm", warm, 0.48, 1.5, 0.1, "따뜻한 울림. 끝 음이 통조림 소리와 같음"),
    ("fk_spring", spring, 0.4, 4.0, None, "봄 새소리와 눈 녹은 물방울. " + LOOP),
    ("fk_dig", dig, 0.5, 1.4, 0.04, "삽질. 0.04초 푹, 0.95초 털썩"),
    ("fk_chime", chime, 0.48, 0.6, 0.02, "여덟을 셀 때 맑은 종. 여덟 번 놓아도 부담 없는 크기"),
    ("fk_feast", feast, 0.48, 1.4, 0.03, "그릇 달그락"),
    ("fk_comic", comic, 0.45, 0.4, 0.01, "익살 띠용"),
    ("fk_pop", pop, 0.48, 0.4, 0.02, "뽁"),
    ("fk_page", page, 0.45, 0.8, 0.42, "날이 넘어감. 0.42초에 종이가 내려앉음"),
    ("fk_glint", glint, 0.42, 0.7, 0.02, "반짝"),
    ("fk_whoosh", whoosh, 0.45, 0.5, 0.22, "장면 전환 휙"),
    ("fk_tear", tear, 0.42, 0.6, 0.3, "눈물 또르르. 0.3초에 톡"),
    ("fk_blow", blow, 0.42, 0.7, 0.25, "호 입김 바람(목소리 아님)"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(3660 + i)
        base.rs.seed(3660 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("fk sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
