"""36편 새 판(공포 미스터리) 추가 효과음 10개 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성)

fk_static, fk_radio_click, fk_radio_cut, fk_creak, fk_wetstep, fk_dread, fk_stinger, fk_off, fk_exhale, fk_musicbox
    python make_sfx_fk2.py <out_root>        (make_sfx_fk.py 와 같은 폴더에 두기) -> <out>/assets/sfx
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_sfx_fk as fk  # noqa: E402
from make_sfx_fk import (SR, att, base, bell, boom, bp, bump, cave, drive, edge, fade_out, flutter, grains, hp, lp, metal,  # noqa: E402
                         noise, norm, place, rs, save, scrape, slow, soft_saw, sweep, swell, t_, tail, thud, tone, wind, wood, zeros)


def radio(x):
    """작은 스피커를 지난 소리: 가운데 대역만"""
    return bp(x, 55, 7)


def crackle(x, t0, t1, cnt, amp):
    """전파가 튀는 치직"""
    for _ in range(cnt):
        L = rs.uniform(0.004, 0.03)
        q = t_(L)
        s = norm(bp(noise(q), 14, 3.2)) * np.clip(np.sin(np.pi * q / q[-1]), 0, 1) ** 0.7
        place(x, s * amp * rs.uniform(0.2, 1) ** 1.5, rs.uniform(t0, t1))
    return x


def static(d=4.0):
    """무전기 치지직: 물결치는 잡음 위로 치직, 먼 신호음이 희미하게 오르내림. 3.5초마다 이어짐"""
    t = t_(d)
    x = norm(bp(noise(t), 26, 5)) * 0.3 * (0.72 + 0.2 * slow(t, 2, 0.4) + 0.08 * slow(t, 5, 1.1))
    x += sweep(t, 1500 * 2 ** (0.5 * slow(t, 1, 0.8)), 0.35) * 0.2 * (0.6 + 0.4 * slow(t, 3, 2.0))
    ph = 2 * np.pi * np.cumsum(760 + 130 * slow(t, 1, 2.4) + 28 * slow(t, 4)) / SR
    x += np.sin(ph) * 0.045 * (0.5 + 0.5 * slow(t, 2, 1.9))
    crackle(x, 0.02, d - 0.05, 110, 0.55)
    for at in (0.55, 1.35, 1.95, 2.9):
        crackle(x, at, at + 0.16, 14, 0.75)
    x = np.tanh(x * 1.7) / 1.7
    return x * swell(t, d)


def radio_click(d=0.7):
    """무전기 켜짐: 0.02초 딸깍, 0.12~0.34초 삐, 뒤에 잡음이 살짝 열림"""
    x = zeros(d)
    for at, a in ((0.02, 1.0), (0.055, 0.5)):
        q = t_(0.08)
        place(x, (wood(q, 980, 90, 0.7) + metal(q, 1700, 90, 0.3) + thud(q, 210, 90, 60, 80) * 0.4) * fade_out(q, 0.03) * a, at)
    q = t_(0.22)
    place(x, radio(tone(1000, q) + 0.25 * tone(2000, q)) * np.clip(q / 0.006, 0, 1) * np.clip((0.22 - q) / 0.02, 0, 1) * 0.42, 0.12)
    q = t_(d - 0.1)
    s = norm(bp(noise(q), 26, 5)) * 0.3 * np.clip(q / 0.15, 0, 1) * np.exp(-np.clip(q - 0.25, 0, 9) * 6)
    place(x, s, 0.1)
    crackle(x, 0.3, 0.55, 14, 0.3)
    return x * tail(t_(d), 0.25)


def radio_cut(d=0.7):
    """치직 하고 뚝: 0.02초부터 거칠어지다 0.42초에 딱 끊기고 툭"""
    x = zeros(d)
    q = t_(0.4)
    u = q / 0.4
    s = norm(bp(noise(q), 24, 4)) * (0.35 + 0.65 * u) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * (13 * q + 22 * q ** 2)))) * 0.6
    s = lp(s, 3) + sweep(q, 1900 * 2 ** (-1.3 * u), 0.25) * 0.35 * u
    place(x, s * np.clip(q / 0.01, 0, 1) * np.clip((0.4 - q) / 0.004, 0, 1), 0.02)
    crackle(x, 0.03, 0.38, 30, 0.6)
    x[int(0.421 * SR):] = 0
    q = t_(0.2)
    place(x, (boom(q, 88, 26) * 0.8 + wood(q, 560, 60, 0.6)) * att(q, 0.0012) * fade_out(q, 0.08), 0.42)
    return x * tail(t_(d), 0.1)


def creak(d=1.8):
    """철문 끼이익: 0.05초부터 느리게 오르다 1.25초쯤 가장 높고, 끝에 낮게 툭. 넓은 방에 울림"""
    x = zeros(d)
    q = t_(1.5)
    u = q / 1.5
    wob = lp(norm(lp(noise(q), 2600)), 500)
    f = 118 * 2 ** (0.95 * u ** 1.4 + 0.12 * np.sin(2 * np.pi * 2.3 * q)) * (1 + 0.05 * wob)
    s = soft_saw(f, q, 34)
    y = norm(bp(s, 48, 18)) * 0.55 + norm(bp(s, 22, 10)) * 0.65 + norm(bp(s, 11, 6)) * 0.2
    y += (tone(f * 6.2, q) * 0.12 + tone(f * 8.9, q) * 0.06) * (0.4 + 0.6 * flutter(q, 1500))
    place(x, y * np.sin(np.pi * u ** 1.25) ** 0.8 * (0.45 + 0.55 * flutter(q, 1300)), 0.05)
    q = t_(0.3)
    place(x, (metal(q, 240, 18, 0.35) + thud(q, 95, 90, 20, 34) * 0.5 + wood(q, 330, 34, 0.25)) * att(q, 0.002) * fade_out(q, 0.12), 1.46)
    return cave(x, (0.14, 0.29, 0.45), 0.3, 11) * tail(t_(d), 0.25)


def wetstep(d=0.4):
    """젖은 맨발 찰박: 0.03초, 발바닥이 떨어지며 0.17초에 쩍"""
    x = zeros(d)
    q = t_(0.2)
    s = norm(bp(noise(q), 24, 5)) * np.exp(-q * 44) * 0.8 + thud(q, 135, 90, 30, 46) * 0.5 + tone(520 * np.exp(-q * 9) + 180, q) * np.exp(-q * 40) * 0.35
    place(x, s * att(q, 0.0025) * fade_out(q, 0.08), 0.03)
    for at, f, a in ((0.075, 900, 0.2), (0.11, 1250, 0.14), (0.17, 760, 0.34), (0.205, 1500, 0.12)):
        q = t_(0.05)
        u = q / q[-1]
        place(x, (tone(f * 2 ** (0.7 * u), q) * 0.6 + norm(bp(noise(q), 12, 4)) * 0.5) * np.sin(np.pi * u) ** 2 * a, at)
    return cave(x, (0.09,), 0.14, 10) * tail(t_(d), 0.12)


def dread(d=3.0):
    """아주 낮은 울림이 점점 커지다 2.9초에 뚝. 휴대폰에서도 느껴지게 어긋난 가운데 음이 함께 부풀음"""
    t = t_(d)
    u = t / 2.9
    x = np.zeros(len(t))
    for f, a in ((49.0, 0.5), (51.9, 0.35), (98.0, 0.3)):
        x += a * np.sin(2 * np.pi * f * t + f)
    x = drive(x, 2.2) * 0.6
    for f, a in ((196.0, 0.24), (207.7, 0.22), (293.7, 0.18), (311.1, 0.17), (466.2, 0.12), (493.9, 0.11)):
        x += a * np.sin(2 * np.pi * f * 2 ** (0.05 * u ** 2) * t + 2 * f) * np.clip(u, 0, 1) ** 0.8
    x += norm(bp(noise(t), 70, 14)) * 0.34 * u ** 2
    x *= 0.86 + 0.14 * np.sin(2 * np.pi * (2.2 * t + 0.9 * t ** 2))
    return x * np.clip(u, 0, 1) ** 1.9 * np.clip((2.9 - t) / 0.006, 0, 1)


def stinger(d=1.2):
    """소름 현 찌르기: 0.02초, 어긋난 현 여섯이 한꺼번에 긋고 떨며 사라짐. 고음은 눌러 날카롭지 않게"""
    x = zeros(d)
    q = t_(d - 0.02)
    trem = 0.72 + 0.28 * np.sin(2 * np.pi * 13 * q)
    s = np.zeros(len(q))
    for k, f in enumerate((233.1, 246.9, 349.2, 370.0, 523.3, 554.4)):
        v = 1 + 0.006 * np.sin(2 * np.pi * (5.2 + 0.3 * k) * q + k) + 0.03 * np.exp(-q * 22)
        s += soft_saw(f * v, q, 12) * (0.26 if k < 4 else 0.17)
    s = lp(s, 11) * trem * (0.35 + 0.65 * np.exp(-q * 5)) * np.exp(-q * 1.6)
    bow = norm(bp(noise(q), 26, 7)) * np.exp(-q * 26) * 0.35
    s = norm(s) * 0.85 + bow + boom(q, 58, 7, 3.2) * 0.65
    place(x, s * att(q, 0.006), 0.02)
    return cave(x, (0.13, 0.28), 0.22, 12) * tail(t_(d), 0.6)


def off(d=0.9):
    """등불 꺼짐: 0.03초 퍽, 찬바람이 훅 지나감"""
    x = zeros(d)
    q = t_(0.3)
    s = norm(bp(noise(q), 60, 9)) * np.exp(-q * 30) * 0.8 + drive(thud(q, 105, 120, 18, 30), 2.4) * 0.6 + tone(420 * np.exp(-q * 10) + 90, q) * np.exp(-q * 18) * 0.35
    place(x, s * att(q, 0.004) * fade_out(q, 0.12), 0.03)
    q = t_(d - 0.08)
    u = q / q[-1]
    place(x, (sweep(q, 520 * 2 ** (0.9 * np.sin(np.pi * u)), 0.55) * 0.55 + sweep(q, 1300 * 2 ** (-0.6 * u), 0.3) * 0.14) * np.sin(np.pi * u ** 0.62) ** 1.3, 0.08)
    return x * tail(t_(d), 0.3)


def exhale(d=1.4):
    """소리 없는 긴 숨: 목청 울림 없이 바람만. 0.35초쯤 가장 크고 길게 가늘어짐"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.25, 0, 1) ** 1.4 * np.clip((1 - u) / 0.75, 0, 1) ** 1.7
    x = sweep(t, 1250 * 2 ** (-1.0 * u), 0.8) * 0.8 + sweep(t, 2600 * 2 ** (-0.7 * u), 0.5) * 0.16 + norm(lp(noise(t), 50)) * 0.14
    return x * env * (0.88 + 0.12 * flutter(t, 1600))


def musicbox(d=2.5):
    """어긋난 오르골 다섯 음: 0.05 0.45 0.85 1.3 1.85초(점점 느려짐), 음마다 살짝 어긋나고 마지막은 반음 처짐"""
    x = zeros(d)
    for at, f, c, a in ((0.05, 1174.7, 0, 0.8), (0.45, 1396.9, 14, 0.75), (0.85, 1760.0, -18, 0.8), (1.3, 1661.2, 22, 0.72), (1.85, 1108.7, -45, 0.85)):
        f *= 2 ** (c / 1200)
        q = t_(min(1.3, d - at))
        s = bell(q, f, 4.6, 0.55, ((1, 1), (2.01, 0.16), (5.4, 0.06))) + bell(q, f * 1.0065, 5.2, 0.22, ((1, 1),))
        place(x, s * att(q, 0.0015) * fade_out(q, 0.3) * a, at)
        q = t_(0.03)
        place(x, wood(q, 2100, 160, 0.12) * fade_out(q, 0.01), at)
    return cave(x, (0.12, 0.26), 0.16, 9) * tail(t_(d), 0.6)


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
ITEMS = (
    ("fk_static", static, 0.42, 4.0, None, "무전기 치지직. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("fk_radio_click", radio_click, 0.5, 0.7, 0.02, "무전기 켜짐. 0.02초 딸깍, 0.12초 삐"),
    ("fk_radio_cut", radio_cut, 0.55, 0.7, 0.42, "치직 하고 0.42초에 뚝 끊김"),
    ("fk_creak", creak, 0.52, 1.8, 0.05, "철문 끼이익. 0.05초부터 1.55초까지"),
    ("fk_wetstep", wetstep, 0.5, 0.4, 0.03, "젖은 맨발 찰박 한 걸음"),
    ("fk_dread", dread, 0.6, 3.0, 2.9, "낮은 울림이 커지다 2.9초에 뚝. 끊긴 뒤 바로 정적"),
    ("fk_stinger", stinger, 0.6, 1.2, 0.02, "소름 돋는 현 찌르기"),
    ("fk_off", off, 0.55, 0.9, 0.03, "등불 꺼지는 퍽과 바람"),
    ("fk_exhale", exhale, 0.4, 1.4, 0.35, "소리 없는 긴 숨(바람만, 목소리 아님)"),
    ("fk_musicbox", musicbox, 0.45, 2.5, 0.05, "어긋난 오르골 다섯 음(0.05·0.45·0.85·1.3·1.85초)"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        rs.seed(36200 + i)
        base.rs.seed(36200 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("fk2 sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
