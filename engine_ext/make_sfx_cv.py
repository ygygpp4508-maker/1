"""17편 효과음 (numpy 로 직접 합성, 녹음 샘플 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

cv_door_chime(편의점 문 열림 딩동), cv_beep_scan(바코드 삑), cv_register(포스 결제음), cv_rain_tap(유리창 빗방울 2초 반복용),
cv_kettle_pour(온수 붓기), cv_cctv_rewind(되감기 지직), cv_tick(째깍 1회), cv_fridge_hum_short(냉장고 웅 1.5초),
cv_door_creak(냉장 창고 문 끼익), cv_heartbeat(쿵쿵 2회), cv_silent_alarm(딸깍 + 낮은 펄스), cv_siren_far(멀리서 다가오는 사이렌 4초),
cv_glass_tap(유리 두드림), cv_highlight(형광펜 쓱), cv_reveal_sting(추리 결론 띵), cv_footstep_tile(타일 발소리 1회)
    python make_sfx_cv.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402

rs = np.random.RandomState(17)


def att(t, a):
    return np.minimum(1, t / a)


def bell(t, f, dec, amp=1.0, harm=((1, 1.0), (2.0, 0.35), (3.01, 0.18), (4.2, 0.08))):
    return amp * sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dec * (1 + 0.6 * k)) for k, (r, a) in enumerate(harm))


def place(x, y, at):
    s = int(at * SR)
    e = min(len(x), s + len(y))
    x[s:e] += y[:e - s]
    return x


def bp(x, k_lo, k_hi):
    """k_lo 보다 높고 k_hi 보다 낮은 대역 (lp 의 k 감각: 차단 ~0.44*SR/k)"""
    return lp(hp(x, k_lo), k_hi)


def door_chime(d=1.9):
    """편의점 문 딩동: 두 음 차임 (가상의 가게 차임, 특정 브랜드 멜로디 아님)"""
    x = np.zeros(int(d * SR))
    for at, f in ((0.0, 1318.5), (0.32, 1046.5)):
        q = t_(1.5)
        place(x, bell(q, f, 2.6, 0.6, ((1, 1), (2.0, 0.25), (3.0, 0.1), (4.07, 0.05))) * att(q, 0.003), at)
    return x


def beep_scan(d=0.22):
    t = t_(d)
    env = att(t, 0.004) * np.clip((0.15 - t) / 0.02, 0, 1)
    tone = np.sin(2 * np.pi * 2400 * t) + 0.25 * np.sin(2 * np.pi * 4800 * t)
    return lp(tone * env, 3)


def register(d=1.0):
    """포스 결제음: 짧은 두 번 삑 + 서랍 딸깍"""
    x = np.zeros(int(d * SR))
    for at, f in ((0.0, 1760), (0.12, 2217)):
        q = t_(0.09)
        place(x, np.sin(2 * np.pi * f * q) * att(q, 0.003) * np.clip((0.09 - q) / 0.015, 0, 1) * 0.5, at)
    q = t_(0.35)
    clk = bp(rs.randn(len(q)), 8, 3) * np.exp(-q * 120) * 0.15 + np.sin(2 * np.pi * 180 * q) * np.exp(-q * 30) * 0.5
    place(x, clk * att(q, 0.001), 0.38)
    q = t_(0.3)
    place(x, bp(rs.randn(len(q)), 30, 4) * np.exp(-q * 25) * 0.25, 0.42)
    return x


def rain_tap(d=2.0):
    """유리창 빗방울 톡톡, 2초 반복용 (끝과 처음이 이어지도록 원형 배치)"""
    n = int(d * SR)
    x = np.zeros(n)
    for _ in range(70):
        s = rs.randint(0, n)
        L = int(0.05 * SR)
        q = t_(0.05)
        f = rs.uniform(1800, 4200)
        drop = (np.sin(2 * np.pi * f * q) * 0.6 + bp(rs.randn(L), 10, 4) * 0.35) * np.exp(-q * rs.uniform(90, 160)) * att(q, 0.0007)
        drop *= rs.uniform(0.25, 1.0)
        idx = (s + np.arange(L)) % n
        x[idx] += drop
    # 바닥 빗소리: 길이 n 그대로 원형 FFT 필터 -> 끝과 처음이 그대로 이어짐
    B = np.fft.rfft(rs.randn(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    B *= (1 / np.sqrt(1 + (f / 9000) ** 8)) * (1 - 1 / np.sqrt(1 + (f / 3500) ** 8))
    x += np.fft.irfft(B, n) * 0.05
    return x


def kettle_pour(d=2.4):
    """온수 붓기: 물줄기 쏴 + 컵에 차오르며 음높이 올라가는 공명"""
    t = t_(d)
    n = rs.randn(len(t))
    env = att(t, 0.12) * np.clip((d - t) / 0.35, 0, 1)
    stream = bp(n, 32, 5) * 0.9 + bp(n, 6, 3) * 0.12
    f = 420 + 520 * (t / d) ** 0.8
    ph = 2 * np.pi * np.cumsum(f) / SR
    fill = np.sin(ph) * (0.5 + 0.5 * lp(np.abs(n), 400) * 2.2) * 0.18
    bub = np.zeros(len(t))
    for _ in range(90):
        s = rs.uniform(0.05, d - 0.2)
        q = t_(0.04)
        fb = rs.uniform(500, 1400) * (1 + s / d * 0.6)
        place(bub, np.sin(2 * np.pi * np.cumsum(fb * (1 + q * 8)) / SR) * np.exp(-q * 110) * rs.uniform(0.05, 0.18), s)
    return (stream + fill + bub) * env


def cctv_rewind(d=1.6):
    """되감기 지직: 빨라지는 테이프 지저귐 + 지직 노이즈"""
    t = t_(d)
    f = 300 + 2200 * (t / d) ** 1.4
    chirp = np.sin(2 * np.pi * np.cumsum(f) / SR + 3 * np.sin(2 * np.pi * 37 * t))
    am = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * (14 + 30 * t / d) * t))
    hiss = bp(rs.randn(len(t)), 6, 2.5) * 0.25
    crack = np.zeros(len(t))
    for _ in range(40):
        s = int(rs.uniform(0, d - 0.01) * SR)
        e = int(rs.uniform(0.002, 0.008) * SR)
        crack[s:s + e] += rs.randn(e) * rs.uniform(0.3, 0.9)
    env = att(t, 0.03) * np.clip((d - t) / 0.08, 0, 1)
    return (lp(chirp * am, 2) * 0.35 + hiss + crack * 0.5) * env


def tick(d=0.18):
    t = t_(d)
    return (bell(t, 3200, 70, 0.6, ((1, 1), (1.73, 0.5), (2.9, 0.3))) + hp(rs.randn(len(t)), 2) * np.exp(-t * 400) * 0.6) * att(t, 0.0005)


def fridge_hum_short(d=1.5):
    t = t_(d)
    hum = sum(a * np.sin(2 * np.pi * f * t + rs.uniform(0, 6)) for f, a in ((60, 1.0), (120, 0.6), (180, 0.3), (240, 0.15)))
    hum *= 1 + 0.08 * np.sin(2 * np.pi * 0.9 * t)
    air = bp(rs.randn(len(t)), 30, 8) * 0.25
    env = att(t, 0.25) * np.clip((d - t) / 0.35, 0, 1)
    return (hum * 0.4 + air) * env


def door_creak(d=1.5):
    """끼익: 마찰 펄스열 (주기가 흔들리며 바뀜) + 끝에 묵직한 닫힘 아님(열림)"""
    t = t_(d)
    f0 = 95 + 70 * np.sin(np.pi * t / d) + 18 * lp(rs.randn(len(t)), 2000) * 20
    ph = np.cumsum(f0) / SR
    pulses = (np.mod(ph, 1.0) < 0.06).astype(float)
    x = pulses * (0.6 + 0.4 * lp(rs.randn(len(t)), 900) * 30)
    x = bp(x, 40, 3)  # 나무/금속 문 공명대
    res = np.zeros(len(t))
    for fr, a in ((820, 1.0), (1450, 0.6), (2300, 0.35)):
        k = np.exp(-t_(0.05) * 80) * np.sin(2 * np.pi * fr * t_(0.05)) * a
        res += np.convolve(pulses, k)[:len(t)]
    env = att(t, 0.06) * np.clip((d - t) / 0.25, 0, 1)
    return (x * 0.6 + lp(res, 2) * 0.15) * env


def heartbeat(d=1.5):
    x = np.zeros(int(d * SR))
    for beat in (0.0, 0.75):
        for at, a in ((0.0, 1.0), (0.2, 0.7)):
            q = t_(0.4)
            f = 55 + 35 * np.exp(-q * 30)
            thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q * 14) * att(q, 0.006)
            place(x, lp(thump, 20) * a, beat + at)
    return x


def silent_alarm(d=2.4):
    """작은 딸깍 + 낮은 펄스 3번 (긴장)"""
    x = np.zeros(int(d * SR))
    q = t_(0.12)
    place(x, (bp(rs.randn(len(q)), 8, 3) * np.exp(-q * 250) * 0.25 + np.sin(2 * np.pi * 2600 * q) * np.exp(-q * 120) * 0.3), 0.0)
    for k in range(3):
        q = t_(0.5)
        p = (np.sin(2 * np.pi * 110 * q) + 0.4 * np.sin(2 * np.pi * 220 * q)) * np.sin(np.pi * np.clip(q / 0.45, 0, 1)) ** 2
        place(x, p * 0.55 * (1 - 0.15 * k), 0.3 + 0.62 * k)
    return x


def siren_far(d=4.0):
    """멀리서 다가오는 사이렌: 두 음 왕복(오르내림 사이렌, 합성) + 점점 커지고 밝아짐 + 도플러 살짝"""
    t = t_(d)
    sweep = 0.5 - 0.5 * np.cos(2 * np.pi * t / 1.3)
    f = (640 + 340 * sweep) * (1 + 0.015 * t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    near = (t / d) ** 1.6
    far = lp(tone, 14)
    close = lp(tone, 4)
    y = far * (1 - near) + close * near
    # 멀리 울리는 잔향 느낌: 짧은 반사 몇 개
    for dl, a in ((0.045, 0.35), (0.11, 0.22), (0.19, 0.12)):
        s = int(dl * SR)
        y[s:] += y[:-s] * a * (1 - near[s:] * 0.6)
    env = (0.08 + 0.92 * near) * att(t, 0.4) * np.clip((d - t) / 0.3, 0, 1)
    return y * env


def glass_tap(d=0.9):
    """유리 두드림 똑똑 두 번"""
    x = np.zeros(int(d * SR))
    for at in (0.0, 0.22):
        q = t_(0.5)
        ring = bell(q, 2150, 12, 0.5, ((1, 1), (2.41, 0.5), (3.9, 0.3), (5.6, 0.15)))
        knock = lp(rs.randn(len(q)), 4) * np.exp(-q * 180) + np.sin(2 * np.pi * 240 * q) * np.exp(-q * 60) * 0.6
        place(x, (ring * 0.5 + knock) * att(q, 0.0008), at)
    return x


def highlight(d=0.55):
    """형광펜 쓱: 대역 노이즈, 빠르게 올라갔다 내려감 + 종이 마찰"""
    t = t_(d)
    n = rs.randn(len(t))
    env = np.sin(np.pi * np.clip(t / 0.42, 0, 1)) ** 1.2
    swish = bp(n, 9, 2.2) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t))
    return swish * env


def reveal_sting(d=2.6):
    """추리 결론 띵: 낮은 쿵 + 밝은 벨 화음 + 반짝 꼬리"""
    x = np.zeros(int(d * SR))
    q = t_(1.2)
    place(x, lp(np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-q * 20)) / SR) * np.exp(-q * 4.5) * att(q, 0.004), 20) * 0.9, 0.0)
    for k, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0)):
        q = t_(2.4)
        place(x, bell(q, f, 1.6, 0.32) * att(q, 0.002), 0.01 * k)
    q = t_(1.6)
    sh = sum(np.sin(2 * np.pi * rs.uniform(3000, 6500) * q + rs.uniform(0, 6)) * np.exp(-q * rs.uniform(3, 7)) for _ in range(10))
    place(x, sh * 0.035 * att(q, 0.05), 0.08)
    return x


def footstep_tile(d=0.35):
    t = t_(d)
    heel = lp(rs.randn(len(t)), 6) * np.exp(-t * 70) + np.sin(2 * np.pi * 150 * t) * np.exp(-t * 45) * 0.5
    click = hp(rs.randn(len(t)), 2) * np.exp(-t * 300) * 0.35
    toe = np.zeros(len(t))
    place(toe, lp(rs.randn(int(0.1 * SR)), 5) * np.exp(-t_(0.1) * 90) * 0.4, 0.07)
    return (heel + click + toe) * att(t, 0.0008)


ITEMS = (
    ("cv_door_chime", door_chime, 0.5, "편의점 문 열림 딩동(두 음 차임)"),
    ("cv_beep_scan", beep_scan, 0.4, "바코드 스캔 삑"),
    ("cv_register", register, 0.45, "포스 결제음(삑삑 + 서랍 딸깍)"),
    ("cv_rain_tap", rain_tap, 0.35, "유리창 빗방울 톡톡, 2초 이어 붙여 반복 가능"),
    ("cv_kettle_pour", kettle_pour, 0.45, "온수기에서 컵라면에 물 붓기"),
    ("cv_cctv_rewind", cctv_rewind, 0.45, "CCTV 되감기 지직"),
    ("cv_tick", tick, 0.4, "시계/타이머 째깍 1회"),
    ("cv_fridge_hum_short", fridge_hum_short, 0.4, "냉장고 웅(냉장 창고 장면 바닥음)"),
    ("cv_door_creak", door_creak, 0.5, "냉장 창고 문 끼익"),
    ("cv_heartbeat", heartbeat, 0.6, "긴장 심장 쿵쿵 2회"),
    ("cv_silent_alarm", silent_alarm, 0.5, "비상벨 누름 딸깍 + 낮은 펄스 3번"),
    ("cv_siren_far", siren_far, 0.5, "멀리서 다가오는 사이렌(점점 커짐)"),
    ("cv_glass_tap", glass_tap, 0.5, "유리 두드림 똑똑"),
    ("cv_highlight", highlight, 0.4, "영수증에 형광펜 쓱"),
    ("cv_reveal_sting", reveal_sting, 0.55, "추리 결론 띵(쿵 + 벨 화음 + 반짝)"),
    ("cv_footstep_tile", footstep_tile, 0.5, "타일 바닥 발소리 1회"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for name, fn, pk, _ in ITEMS:
        x = np.asarray(fn(), dtype=np.float64)
        x = x - x.mean()
        x = edge(x) if name != "cv_rain_tap" else x  # 반복용은 페이드 없이 원형 이음
        save(os.path.join(out, name + ".wav"), x, pk)
    print("cv sfx ok")


if __name__ == "__main__":
    main()
