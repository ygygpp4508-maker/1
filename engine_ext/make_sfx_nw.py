"""25편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

하루 먼저 오는 신문: nw_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_nw.py <out_root>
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
from make_sfx_cl import bump, drive, drops, noise, sparkle, sweep, tail  # noqa: E402
from make_sfx_mu import flutter, grains, scrape, swell, wood, zeros  # noqa: E402

rs = cl.rs


# ---------------------------------------------------------------- 도구

def crinkle(x, t0, t1, cnt, amp):
    """종이 바스락: 짧고 밝은 조각"""
    return grains(x, t0, t1, cnt, amp, 6, 1.8, 0.004, 0.018)


def hit(q, f, f1, dec, a=1.0, g=1.8):
    """묵직한 충돌: 배음을 더해 휴대폰에서도 들림"""
    low = drive(thud(q, f, f1, dec, 30), g) * 0.62
    knock = tone(f * 3.4 * (1 + 0.4 * np.exp(-q * 60)), q) * np.exp(-q * dec * 1.5) * 0.4 + norm(bp(noise(q), 48, 9)) * np.exp(-q * (dec + 25)) * 0.42
    return (low + knock) * att(q, 0.002) * a


def metal(q, f, dec=30, a=1.0):
    """쇠 부품이 부딪히는 짧은 울림"""
    s = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * dec * (1 + 0.4 * k)) for k, (r, g) in enumerate(((1, 0.6), (1.73, 0.4), (2.71, 0.28), (4.1, 0.14))))
    return (s + bp(noise(q), 12, 3) * np.exp(-q * 120) * 0.25) * att(q, 0.001) * a


def stone(q, f, a=1.0):
    """돌덩이가 부딪힘"""
    s = hit(q, f, 90, 20, 0.7) + norm(bp(noise(q), 40, 7)) * np.exp(-q * 38) * att(q, 0.001) * 0.6
    return s * fade_out(q, 0.08) * a


# ---------------------------------------------------------------- 신문과 종이

def paper(d=0.6):
    """신문 펼치기: 촤락, 0.2초에 활짝"""
    t = t_(d)
    x = scrape(0.36, 2700, 0.6, 0.9)
    y = zeros(d)
    place(y, x, 0.02)
    q = t_(0.2)
    place(y, (thud(q, 190, 120, 34, 40) * 0.35 + norm(bp(noise(q), 14, 3)) * np.exp(-q * 42) * 0.7) * att(q, 0.003), 0.2)
    crinkle(y, 0.03, 0.46, 46, 0.45)
    return y * tail(t, 0.15)


def thud_paper(d=0.3):
    """신문이 문 앞에 툭"""
    x = zeros(d)
    q = t_(d - 0.01)
    place(x, hit(q, 120, 90, 26, 0.6) + norm(bp(noise(q), 20, 4)) * np.exp(-q * 55) * att(q, 0.002) * 0.6, 0.01)
    crinkle(x, 0.03, 0.18, 14, 0.25)
    return x * tail(t_(d), 0.12)


def tear(d=0.7):
    """종이 북 찢기: 섬유가 빠르게 뜯기며 음이 올라감"""
    t = t_(d)
    u = np.clip((t - 0.02) / 0.56, 0, 1)
    env = att(t, 0.03) * np.clip((0.6 - t) / 0.07, 0, 1) * (0.55 + 0.45 * u)
    x = sweep(t, 1500 * 2 ** (1.3 * u), 0.85) * env * (0.45 + 0.55 * flutter(t, 130))
    for k in range(70):
        at = 0.03 + 0.54 * (k + rs.uniform(0, 0.9)) / 70
        q = t_(rs.uniform(0.004, 0.011))
        place(x, norm(bp(noise(q), 8, 2)) * np.sin(np.pi * q / q[-1]) ** 2 * rs.uniform(0.2, 0.6), at)
    return x * tail(t, 0.1)


def morph(d=1.2):
    """신문 글자가 스르륵 바뀜: 활자가 차례로 뒤집히는 사사삭 + 묘한 울림"""
    t = t_(d)
    x = sweep(t, 1100 * 2 ** (1.2 * bump(t, 0, d)), 0.6) * bump(t, 0, 1.1, 1.3) * 0.25
    for k in range(14):
        q = t_(0.05)
        place(x, wood(q, 760 * 2 ** (0.05 * k), 80, 0.26 + 0.12 * np.sin(np.pi * k / 13)) * fade_out(q, 0.02), 0.06 + 0.062 * k)
    for f, a in ((415.3, 0.2), (440.0, 0.16), (622.3, 0.12)):
        x += tone(f * (1 - 0.06 * t / d), t) * bump(t, 0.05, d, 1.4) * a
    return x * tail(t, 0.35)


def copy(d=2.0):
    """복사기 착착: 0.5초마다 한 장씩 (겹침 없이 2.0초마다 이어 놓기)"""
    t = t_(d)
    x = norm(bp(noise(t), 60, 14)) * 0.06
    x += sum(a * np.sin(2 * np.pi * f * t) for f, a in ((120, 0.05), (240, 0.04), (360, 0.02)))
    x *= 0.5 - 0.5 * np.cos(2 * np.pi * 2 * t)  # 0.5초마다 웅, 이음매에서 0
    for k in range(4):
        at = 0.02 + 0.5 * k
        place(x, scrape(0.2, 2100, 0.42, 0.6), at)
        q = t_(0.12)
        place(x, (wood(q, 330, 50, 0.6) + norm(bp(noise(q), 12, 3)) * np.exp(-q * 70) * 0.35) * fade_out(q, 0.05), at + 0.2)
        place(x, metal(q, 900, 70, 0.18) * fade_out(q, 0.05), at + 0.31)
    return x


def throw(d=0.4):
    """종이 휙 던지기"""
    t = t_(d)
    x = sweep(t, 700 * 2 ** (2.0 * bump(t, 0, d * 0.9)), 0.6) * bump(t, 0, d, 1.5)
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * 34 * t)
    return crinkle(x, 0.05, 0.28, 12, 0.18)


def soft(d=0.6):
    """신문 더미에 폭 떨어짐"""
    t = t_(d)
    x = hit(t, 82, 70, 11, 0.55, 2.2) * fade_out(t, 0.3)
    x += norm(lp(noise(t), 14)) * att(t, 0.012) * np.exp(-t * 11) * 0.5
    crinkle(x, 0.04, 0.42, 34, 0.24)
    return x * tail(t, 0.25)


# ---------------------------------------------------------------- 새벽과 거리

def bird(d=2.0):
    """새벽 새: 짹짹, 조금 떨어져 삐리릿 (전부 합성)"""
    x = zeros(d)
    for at, L, f0, f1, a in ((0.05, 0.09, 3300, 4300, 0.9), (0.2, 0.09, 3300, 4400, 1.0), (0.36, 0.13, 4100, 3000, 0.8),
                             (1.0, 0.07, 3700, 4500, 0.55), (1.1, 0.07, 3700, 4500, 0.6), (1.2, 0.07, 3700, 4500, 0.6), (1.32, 0.18, 4400, 3300, 0.55)):
        q = t_(L)
        u = q / L
        s = tone((f0 + (f1 - f0) * u) * (1 + 0.012 * np.sin(2 * np.pi * 45 * q)), q) * np.sin(np.pi * u) ** 1.2 * a
        for k, dl in enumerate((0.0, 0.11, 0.23)):  # 골목 메아리
            place(x, s * (1.0, 0.16, 0.07)[k], at + dl)
    t = t_(d)
    return (x + norm(lp(noise(t), 40)) * 0.02 * bump(t, 0, d, 0.5)) * tail(t, 0.3)


def step(d=2.0):
    """돌길 발소리: 또각보다 부드러운 운동화 4걸음 (0.5초 간격)"""
    x = zeros(d)
    for k in range(4):
        at, a = 0.03 + 0.5 * k, 1 - 0.15 * (k % 2)
        q = t_(0.18)
        place(x, (hit(q, 140 - 12 * (k % 2), 80, 34, 0.55) + wood(q, 620, 90, 0.2) + norm(bp(noise(q), 18, 4)) * np.exp(-q * 70) * 0.3) * fade_out(q, 0.08) * a, at)
        grains(x, at + 0.05, at + 0.13, 8, 0.12)
    return x * tail(t_(d), 0.1)


def run(d=2.0):
    """돌길 뛰기: 탁탁탁 0.25초 간격 8걸음 (2.0초마다 이어 놓기)"""
    x = zeros(d)
    for k in range(8):
        at = 0.02 + 0.25 * k
        q = t_(0.15)
        place(x, (hit(q, 150 if k % 2 else 172, 100, 34, 0.7) + wood(q, 560 + 50 * (k % 2), 80, 0.25) + norm(bp(noise(q), 18, 4)) * np.exp(-q * 60) * 0.4) * fade_out(q, 0.06), at)
        place(x, scrape(0.1, 1900, 0.13, 0.7), at + 0.08)
    return x * tail(t_(d), 0.06)


def stampede(d=2.5):
    """우르르 뛰기: 수십 명의 발이 뒤섞이고 땅이 둥둥"""
    t = t_(d)
    env = np.clip(t / 0.35, 0, 1) * np.clip((d - t) / 0.7, 0, 1) ** 1.2
    x = drive(lp(noise(t), 100), 2.0) * 0.22 * (0.5 + 0.5 * flutter(t, 3000))
    for _ in range(105):
        q = t_(0.13)
        s = hit(q, rs.uniform(95, 190), 90, 34, 0.5) + norm(bp(noise(q), 22, 5)) * np.exp(-q * 55) * 0.3
        place(x, s * fade_out(q, 0.05) * rs.uniform(0.25, 0.9), rs.uniform(0.0, d - 0.14))
    return x * env


def crowd(d=3.0):
    """웅성거림 느낌: 여러 대역 잡음이 제각각 일렁임 (말소리·목소리 아님)"""
    t = t_(d)
    x = norm(lp(noise(t), 60)) * 0.2
    for _ in range(16):
        f = rs.uniform(220, 1100)
        k = 0.443 * SR / f
        x += norm(bp(noise(t), k * 1.35, k / 1.35)) * flutter(t, rs.uniform(2600, 5200)) ** 1.6 * rs.uniform(0.1, 0.22)
    return x * swell(t, d, 0.5)


def lunchbell(d=1.2):
    """급식 종: 딩동댕, 우리만의 세 음"""
    x = zeros(d)
    for at, f in ((0.0, 784.0), (0.2, 987.8), (0.4, 1318.5)):
        q = t_(d - at)
        place(x, bell(q, f, 4.2, 0.5, ((1, 1), (2.0, 0.3), (3.01, 0.12))) * att(q, 0.002), at)
    return x * tail(t_(d), 0.45)


# ---------------------------------------------------------------- 비와 우산, 이불

def rain(d=4.0):
    """소나기: 쏴아 + 돌바닥에 튀는 굵은 방울"""
    t = t_(d)
    x = norm(bp(noise(t), 20, 2.6)) * 0.4 + norm(lp(noise(t), 34)) * 0.14
    grains(x, 0.0, d - 0.05, 520, 0.28, 11, 2.8, 0.003, 0.009)
    drops(x, 0.0, d - 0.15, 90, 800, 2200, 0.13, 0.03, 0.06, 0.4, 50)
    return x * swell(t, d)


def umbrella(d=0.4):
    """우산 펴기: 스윽 밀어 올려 0.13초에 팡"""
    x = zeros(d)
    place(x, scrape(0.14, 1500, 0.3, 0.5), 0.0)
    q = t_(d - 0.13)
    place(x, hit(q, 165, 150, 22, 0.8) + norm(bp(noise(q), 26, 4)) * att(q, 0.002) * np.exp(-q * 24) * 0.6, 0.13)
    q = t_(0.1)
    place(x, metal(q, 1500, 60, 0.2) * fade_out(q, 0.04), 0.14)
    return x * tail(t_(d), 0.15)


def blanket(d=0.5):
    """이불 펄럭: 0.15초에 크게 휘날림"""
    t = t_(d)
    env = np.clip(t / 0.15, 0, 1) ** 1.4 * np.where(t < 0.15, 1, np.exp(-(t - 0.15) * 9))
    x = sweep(t, 330 * 2 ** (1.6 * bump(t, 0, 0.4)), 1.0) * env * (0.7 + 0.3 * np.sin(2 * np.pi * 19 * t))
    q = t_(d - 0.13)
    place(x, hit(q, 110, 70, 20, 0.35), 0.13)
    return x * tail(t, 0.2)


def drip(d=3.0):
    """지하 물방울: 24편 동굴 물방울과 음높이·간격을 다르게, 넓은 방 메아리"""
    x = zeros(d)
    for at, f, a in ((0.05, 980, 1.0), (1.3, 1240, 0.7), (2.05, 820, 0.8)):
        q = t_(0.15)
        s = (tone(f * (1 + 0.6 * np.clip(q / 0.045, 0, 1)), q) + 0.18 * tone(f * 2.6, q)) * np.exp(-q * 36) * att(q, 0.0025) * fade_out(q, 0.06)
        for k in range(5):
            if at + 0.21 * k < d - 0.16:
                place(x, (s if k == 0 else lp(s, 8 + 5 * k)) * a * 0.42 ** k, at + 0.21 * k)
    t = t_(d)
    return (x + norm(lp(noise(t), 100)) * 0.025 * bump(t, 0, d, 0.6)) * tail(t, 0.5)


# ---------------------------------------------------------------- 비둘기

def coo(d=0.8):
    """비둘기 구구: 낮고 둥근 소리 세 마디, 가운데가 김 (합성)"""
    x = zeros(d)
    for at, L, f, a in ((0.02, 0.13, 400, 0.6), (0.19, 0.32, 455, 1.0), (0.56, 0.18, 395, 0.7)):
        q = t_(L)
        u = q / L
        g = f * (1 + 0.1 * np.sin(np.pi * u)) * (1 + 0.012 * np.sin(2 * np.pi * 24 * q))
        s = tone(g, q) + 0.28 * tone(2 * g, q) + 0.1 * tone(3 * g, q)
        place(x, (s * (0.72 + 0.28 * np.sin(2 * np.pi * 24 * q)) + norm(bp(noise(q), 45, 18)) * 0.08) * np.sin(np.pi * u ** 0.8) ** 1.1 * a, at)
    return x


def flap(d=0.8):
    """날갯짓: 푸드덕 7번"""
    x = zeros(d)
    for k in range(7):
        q = t_(0.1)
        u = q / q[-1]
        s = sweep(q, 1300 - 700 * u, 0.9) * np.sin(np.pi * u ** 0.6) ** 1.5 + hit(q, 170, 60, 40, 0.3) * fade_out(q, 0.05)
        place(x, s * (1 - 0.08 * k), 0.01 + 0.1 * k)
    return x * tail(t_(d), 0.15)


def splat(d=0.5):
    """철퍽, 코믹: 0.03초에 맞고 찌익 퍼짐"""
    x = zeros(d)
    q = t_(d - 0.03)
    place(x, hit(q, 130, 330, 18, 0.75, 2.4), 0.03)
    place(x, sweep(q, 1900 * np.exp(-q * 9) + 330, 0.8) * att(q, 0.003) * np.exp(-q * 13) * 0.9, 0.03)
    q = t_(0.2)
    place(x, tone(300 + 420 * (q / 0.2) ** 1.5, q) * np.sin(np.pi * q / 0.2) ** 1.5 * 0.28, 0.14)
    drops(x, 0.12, 0.36, 9, 500, 1300, 0.3)
    return x * tail(t_(d), 0.15)


def silence(d=1.5):
    """정적 뒤 바람: 앞 0.35초는 거의 조용, 휑한 바람이 지나감"""
    t = t_(d)
    e = bump(t, 0.3, d, 1.5)
    x = sweep(t, 520 * 2 ** (0.7 * np.sin(np.pi * np.clip((t - 0.3) / 1.1, 0, 1))), 0.35) * e
    return (x + norm(lp(noise(t), 45)) * e * 0.3 + norm(lp(noise(t), 30)) * 0.012) * tail(t, 0.3)


# ---------------------------------------------------------------- 시계탑

def tick(d=4.0):
    """큰 시계 째깍: 0.5초마다 (이음매 간격 3.5초 = 7번, 겹치는 끝 0.5초는 비움)"""
    x = zeros(d)
    for k in range(7):
        q = t_(0.3)
        f = 520 if k % 2 == 0 else 430
        s = wood(q, f, 42, 0.7) + metal(q, f * 3.1, 34, 0.22) + hit(q, 105, 70, 28, 0.35)
        s *= fade_out(q, 0.12) * (1 if k % 2 == 0 else 0.82)
        place(x, s, 0.02 + 0.5 * k)
        place(x, lp(s, 12) * 0.2, 0.15 + 0.5 * k)
    return x


def tower_bell(d=2.5):
    """시계탑 종: 댕, 깊고 큰 울림"""
    t = t_(d)
    x = zeros(d)
    for r, a, dec in ((0.5, 0.5, 0.9), (1, 0.6, 1.2), (1.19, 0.4, 1.5), (1.5, 0.28, 1.9), (2.0, 0.42, 2.1), (2.66, 0.2, 3.0), (3.01, 0.16, 3.6), (4.1, 0.1, 5.0)):
        x += a * np.sin(2 * np.pi * 311.1 * r * t) * np.exp(-t * dec) * (1 + 0.12 * np.sin(2 * np.pi * (0.9 + r) * t))
    x = x * att(t, 0.002)
    q = t_(0.12)
    place(x, metal(q, 1150, 50, 0.5) * fade_out(q, 0.05), 0.0)
    return x * tail(t, 1.0)


def crack(d=0.9):
    """돌에 금: 0.02초에 쩍, 이어 빠지직 번짐"""
    x = zeros(d)
    for at, a in ((0.02, 1.0), (0.2, 0.5), (0.31, 0.42), (0.47, 0.55)):
        q = t_(min(0.24, d - at))
        place(x, stone(q, rs.uniform(120, 170), a) + norm(bp(noise(q), 9, 2.5)) * np.exp(-q * 130) * att(q, 0.0008) * a * 0.7, at)
    for _ in range(34):
        q = t_(0.02)
        place(x, wood(q, rs.uniform(900, 2400), 200, rs.uniform(0.1, 0.35)) * fade_out(q, 0.008), rs.uniform(0.05, 0.68))
    return x * tail(t_(d), 0.25)


def rumble(d=3.0):
    """땅울림: 우우웅 떨리고 잔돌이 또르르"""
    t = t_(d)
    x = drive(lp(noise(t), 110), 3.0) * 0.6 + norm(bp(noise(t), 110, 34)) * 0.35
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 9 * t + 1.5 * np.sin(2 * np.pi * 0.7 * t))
    for _ in range(30):
        q = t_(0.05)
        place(x, wood(q, rs.uniform(500, 1300), 90, rs.uniform(0.05, 0.2)) * fade_out(q, 0.02), rs.uniform(0.3, 2.6))
    return x * swell(t, d, 0.6)


def collapse(d=3.5):
    """탑 무너짐: 0.1초부터 층층이 쿵, 1.5초에 가장 큰 충돌, 먼지가 쏴아 가라앉음"""
    t = t_(d)
    x = (drive(lp(noise(t), 75), 2.6) + norm(bp(noise(t), 70, 12)) * 0.7) * np.clip(t / 0.4, 0, 1) * np.exp(-np.clip(t - 1.6, 0, 9) * 1.7) * 0.5
    for at, a in ((0.1, 0.6), (0.45, 0.65), (0.8, 0.75), (1.12, 0.8), (1.5, 1.25)):
        q = t_(0.9)
        place(x, (hit(q, 62, 110, 6, 0.75, 2.8) + norm(lp(noise(q), 7)) * att(q, 0.003) * np.exp(-q * 9) * 0.65) * fade_out(q, 0.35) * a, at)
    for _ in range(75):
        q = t_(0.16)
        at = rs.uniform(0.15, 2.7)
        place(x, stone(q, rs.uniform(110, 260), rs.uniform(0.12, 0.45) * (1 if at < 1.8 else 0.5)), at)
    x += sweep(t, 1500 * np.exp(-np.clip(t - 1.5, 0, 9) * 0.8) + 250, 0.9) * bump(t, 1.4, d, 1.0) * np.exp(-np.clip(t - 1.6, 0, 9) * 0.9) * 0.4
    return x * tail(t, 1.0)


def fall(d=1.0):
    """떨어지는 휙: 바람이 거세지며 음이 내려감"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.7, 0, 1) ** 1.3 * np.clip((1 - u) / 0.27, 0, 1) ** 1.3
    x = sweep(t, 2400 * 2 ** (-2.3 * u), 0.6) * env
    return x + (tone(900 * 2 ** (-1.6 * u), t) * 0.3 + tone(450 * 2 ** (-1.6 * u), t) * 0.15) * env


# ---------------------------------------------------------------- 물건과 기계

def shutter(d=0.35):
    """찰칵: 0.02초 거울, 0.1초 셔터막"""
    x = zeros(d)
    for at, f, a in ((0.02, 1700, 0.8), (0.1, 1250, 1.0)):
        q = t_(0.1)
        place(x, (metal(q, f, 85, 0.6) + norm(bp(noise(q), 9, 2.4)) * np.exp(-q * 110) * att(q, 0.001) * 0.8 + hit(q, 240, 100, 60, 0.3)) * fade_out(q, 0.04) * a, at)
    q = t_(0.12)
    place(x, scrape(0.12, 3000, 0.1, 0.4), 0.17)
    return x


def glass(d=0.3):
    """창문 톡"""
    x = zeros(d)
    q = t_(d - 0.01)
    s = sum(a * np.sin(2 * np.pi * f * q) * np.exp(-q * dec) for f, a, dec in ((1480, 0.5, 38), (2310, 0.35, 45), (3720, 0.2, 60)))
    place(x, (s + hit(q, 260, 100, 45, 0.35) + norm(bp(noise(q), 10, 3)) * np.exp(-q * 160) * 0.3) * att(q, 0.001), 0.01)
    return x * tail(t_(d), 0.12)


def press(d=4.0):
    """낡은 인쇄기: 0.5초 박자로 철컥·쿵, 톱니 도르륵 (3.5초마다 놓으면 박자가 이어짐)"""
    t = t_(d)
    x = norm(lp(noise(t), 55)) * 0.12 + norm(bp(noise(t), 40, 12)) * 0.06
    x += sum(a * np.sin(2 * np.pi * f * t) for f, a in ((94, 0.09), (188, 0.07), (282, 0.04)))  # 0.5초 정수배 주기라 이음매가 맞음
    x *= swell(t, d)
    for k in range(7):
        at = 0.03 + 0.5 * k
        q = t_(0.3)
        place(x, (hit(q, 88, 90, 18, 0.7, 2.2) + metal(q, 310, 26, 0.45)) * fade_out(q, 0.12), at)
        q = t_(0.16)
        place(x, metal(q, 720 + 60 * (k % 2), 48, 0.4) * fade_out(q, 0.06), at + 0.25)
        place(x, scrape(0.18, 1300, 0.16, 0.6), at + 0.29)
        for j in range(8):
            q = t_(0.03)
            place(x, wood(q, 1050 + 90 * (j % 2), 130, 0.09) * fade_out(q, 0.012), at + 0.0625 * j)
    return x


def button(d=0.5):
    """단추 꾹: 0.08초에 철컥 걸리고 웅 켜짐"""
    x = zeros(d)
    place(x, scrape(0.08, 900, 0.15, 0.5), 0.0)
    q = t_(d - 0.08)
    place(x, hit(q, 135, 110, 22, 0.75, 2.0) + metal(q, 620, 34, 0.5), 0.08)
    place(x, (tone(330, q) + 0.4 * tone(660, q)) * att(q, 0.05) * np.exp(-q * 7) * 0.22, 0.08)
    return x * tail(t_(d), 0.2)


def send(d=1.6):
    """시간으로 보내는 맑은 상승음: 종이 차례로 오르고 1.05초에 반짝 사라짐"""
    t = t_(d)
    u = np.clip(t / 1.05, 0, 1)
    x = sweep(t, 500 * 2 ** (3.2 * u), 0.5) * u ** 1.6 * np.exp(-np.clip(t - 1.05, 0, 9) * 9) * 0.28
    x += (tone(392 * 2 ** u, t) + 0.5 * tone(588 * 2 ** u, t)) * u ** 1.2 * np.exp(-np.clip(t - 1.05, 0, 9) * 8) * 0.16
    for k, f in enumerate((784.0, 987.8, 1174.7, 1568.0, 1975.5, 2349.3, 3136.0)):
        at = 0.02 + 0.17 * k
        q = t_(d - at)
        place(x, bell(q, f, 5, 0.3, ((1, 1), (2.0, 0.16))) * att(q, 0.003), at)
    return sparkle(x, 1.05, 1.35, 5, (2349.3, 3136.0, 3951.1), 0.12, 8) * tail(t, 0.5)


# ---------------------------------------------------------------- 마음과 전환

def truth(d=1.5):
    """진실: 아래에서 위로 열리는 맑은 화음"""
    x = zeros(d)
    for k, f in enumerate((349.23, 523.25, 659.26, 880.0, 1318.5)):
        q = t_(d - 0.07 * k)
        place(x, bell(q, f, 2.0, 0.32 - 0.03 * k, ((1, 1), (2.0, 0.2), (3.0, 0.06))) * att(q, 0.007), 0.07 * k)
    return sparkle(x, 0.4, 0.95, 4, (1760.0, 2637.0, 3520.0), 0.09, 5) * tail(t_(d), 0.8)


def warm(d=1.5):
    """따뜻한 반짝"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t)), t) for f, a in ((261.63, 0.3), (329.63, 0.22), (392.0, 0.22), (523.25, 0.12))) * bump(t, 0, d, 0.9)
    for k, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0)):
        q = t_(d - 0.1 - 0.13 * k)
        place(x, bell(q, f, 4.5, 0.27, ((1, 1), (2.0, 0.15))) * att(q, 0.003), 0.1 + 0.13 * k)
    return x * tail(t, 0.6)


def sting(d=1.8):
    """반전 띵: 두 음이 어긋나 멈칫"""
    t = t_(d)
    x = bell(t, 783.99, 2.3, 0.5, ((1, 1), (2.0, 0.28), (3.01, 0.1))) * att(t, 0.001)
    q = t_(d - 0.2)
    place(x, bell(q, 1108.7, 2.4, 0.42, ((1, 1), (2.0, 0.2))) * att(q, 0.001), 0.2)
    x += drive(thud(t, 65.4, 60, 2.8, 20), 1.8) * att(t, 0.004) * 0.35
    return x * tail(t, 0.8)


def pop(d=0.3):
    """뿅"""
    t = t_(d)
    f = 470 * 2 ** (1.4 * np.clip(t / 0.06, 0, 1) ** 0.7)
    return (tone(f, t) + 0.2 * tone(2 * f, t)) * att(t, 0.004) * np.exp(-np.clip(t - 0.05, 0, 1) * 20) * tail(t, 0.12)


def whoosh(d=0.6):
    """장면 전환 휙"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.45, 0, 1) ** 1.8 * np.clip((1 - u) / 0.55, 0, 1) ** 1.4
    return crinkle(sweep(t, 420 * 2 ** (2.6 * bump(t, 0, d)), 0.75) * env, 0.12, 0.42, 14, 0.12)


L4 = "이어 쓸 때 3.5초마다 놓기"
# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
ITEMS = (
    ("nw_paper", paper, 0.48, 0.6, 0.2, "신문 펼치기 촤락"),
    ("nw_thud", thud_paper, 0.55, 0.3, 0.01, "신문이 문 앞에 툭"),
    ("nw_tear", tear, 0.5, 0.7, 0.03, "종이 북 찢기(0.6초에 다 찢어짐)"),
    ("nw_morph", morph, 0.45, 1.2, 0.06, "글자가 스르륵 바뀜(0.06~0.87초에 하나씩 뒤집힘)"),
    ("nw_bird", bird, 0.4, 2.0, 0.05, "새벽 새(둘째 무리 1.0초)"),
    ("nw_step", step, 0.42, 2.0, 0.03, "돌길 발소리(0.5초 간격 4걸음)"),
    ("nw_run", run, 0.48, 2.0, 0.02, "뛰는 소리(0.25초 간격 8걸음). 이어 쓸 때 2.0초마다"),
    ("nw_rain", rain, 0.45, 4.0, None, "소나기. " + L4 + "(0.5초 겹침)"),
    ("nw_umbrella", umbrella, 0.52, 0.4, 0.13, "우산 펴기 팡"),
    ("nw_lunchbell", lunchbell, 0.48, 1.2, 0.0, "급식 종 딩동댕(0·0.2·0.4초)"),
    ("nw_crowd", crowd, 0.42, 3.0, None, "웅성거리는 느낌의 잡음(말소리 아님). 이어 쓸 때 2.5초마다"),
    ("nw_copy", copy, 0.48, 2.0, 0.22, "복사기 착착(0.22·0.72·1.22·1.72초에 한 장씩). 이어 쓸 때 2.0초마다"),
    ("nw_throw", throw, 0.45, 0.4, 0.2, "종이 휙 던지기"),
    ("nw_glass", glass, 0.48, 0.3, 0.01, "창문 톡"),
    ("nw_coo", coo, 0.45, 0.8, 0.02, "비둘기 구구(합성음, 가장 큰 마디 0.19초)"),
    ("nw_flap", flap, 0.48, 0.8, 0.02, "날갯짓 푸드덕"),
    ("nw_splat", splat, 0.62, 0.5, 0.03, "철퍽, 코믹"),
    ("nw_silence", silence, 0.4, 1.5, 0.85, "정적 뒤 바람(0.3초부터 불어옴)"),
    ("nw_stampede", stampede, 0.6, 2.5, 0.35, "우르르 뛰기(0.35초에 다 커짐)"),
    ("nw_tick", tick, 0.48, 4.0, 0.02, "큰 시계 째깍(0.5초 간격 7번). " + L4),
    ("nw_bell", tower_bell, 0.6, 2.5, 0.0, "시계탑 종 댕"),
    ("nw_crack", crack, 0.6, 0.9, 0.02, "돌 금 가는 소리"),
    ("nw_rumble", rumble, 0.55, 3.0, None, "땅울림. 이어 쓸 때 2.4초마다(0.6초 겹침)"),
    ("nw_collapse", collapse, 0.65, 3.5, 1.5, "탑 무너짐(0.1초부터 층층이, 1.5초에 가장 큼)"),
    ("nw_shutter", shutter, 0.52, 0.35, 0.1, "카메라 찰칵(0.02초 찰, 0.1초 칵)"),
    ("nw_fall", fall, 0.5, 1.0, 0.7, "떨어지는 휙(0.7초 부근이 가장 큼)"),
    ("nw_soft", soft, 0.52, 0.6, 0.01, "신문 더미에 폭"),
    ("nw_drip", drip, 0.42, 3.0, 0.05, "지하 물방울(0.05·1.3·2.05초, 메아리)"),
    ("nw_press", press, 0.55, 4.0, 0.03, "낡은 인쇄기(0.5초 박자). " + L4 + "(박자 이어짐)"),
    ("nw_button", button, 0.58, 0.5, 0.08, "단추 꾹, 철컥"),
    ("nw_send", send, 0.5, 1.6, 1.05, "시간으로 보내는 맑은 상승음(1.05초에 사라짐)"),
    ("nw_blanket", blanket, 0.48, 0.5, 0.15, "이불 펄럭"),
    ("nw_truth", truth, 0.5, 1.5, 0.0, "진실 맑은 울림"),
    ("nw_warm", warm, 0.48, 1.5, 0.1, "따뜻한 반짝"),
    ("nw_sting", sting, 0.5, 1.8, 0.0, "반전 띵(0.2초에 둘째 음)"),
    ("nw_pop", pop, 0.45, 0.3, 0.05, "뿅"),
    ("nw_whoosh", whoosh, 0.45, 0.6, 0.27, "장면 전환 휙(0.27초 부근이 가장 큼)"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(2500 + i)
        base.rs.seed(2500 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("nw sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
