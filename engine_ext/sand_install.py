# -*- coding: utf-8 -*-
"""7편 모래시계 마을 확장을 엔진에 설치 (cyber_install.py 다음에 실행, 여러 번 실행해도 안전).

    python sand_install.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("sand_kit.py", "sand_props.py"):
    shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("sand_") or f.startswith("giant_") or f.startswith("adobe_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# sand_props", """# sand_props (7편)
try:
    import sand_props as _sp
    BUILDERS.update(_sp.BUILDERS)
    SIZES.update(_sp.SIZES)
except ImportError as _e:
    print("sand_props:", _e)
""")

append_once(os.path.join(R, "sets.py"), "# sand looks", """# sand looks (7편, engine_ext/sand_install.py)
# 그림자 또렷하게: 해 각도 0.8도. 배경 흐림은 약하게 (코르소: 번짐 없이 깔끔하게).
LOOKS["sand_day"] = dict(      # 모래골 낮: 따뜻한 해, 살구빛 그림자
    exposure=0.05, sat=1.08, contrast=0.06, lift=(0.0, 0.0, 0.0),
    bloom=0.3, bloom_threshold=0.92, bloom_size=0.5,
    haze=dict(color="#f0d6b0", start=45.0, scale=120.0, max=0.55),
    dof=((18.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=3.2, elev=58.0, az=-30.0, color="#fff0d6", angle=0.8),
    ambient=dict(color="#c9b4e6", strength=0.6),
    sky=[(0.0, "#f6e2c2"), (0.08, "#e9c9a0"), (0.35, "#b98a64"), (1.0, "#5a3f2c")],
    clouds=[(0.5, "#e6c9a6"), (0.75, "#eed6b6")])
LOOKS["sand_dusk"] = dict(     # 해질녘: 낮은 주황 해, 긴 그림자
    exposure=0.05, sat=1.12, contrast=0.07, lift=(0.0, 0.0, 0.01),
    bloom=0.45, bloom_threshold=0.88, bloom_size=0.55,
    haze=dict(color="#e89a6a", start=90.0, scale=220.0, max=0.45),
    dof=((18.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=3.0, elev=14.0, az=-70.0, color="#ffb070", angle=0.8),
    ambient=dict(color="#8a74c8", strength=0.55),
    sky=[(0.0, "#ffc890"), (0.06, "#f09a6a"), (0.3, "#8a4f6a"), (1.0, "#2a1f3a")],
    clouds=[(0.5, "#c07a6a"), (0.75, "#f0b08a")])
LOOKS["sand_night"] = dict(    # 밤: 푸른 달빛 + 따뜻한 등불
    exposure=0.35, sat=1.08, contrast=0.08, lift=(0.0, 0.0, 0.012),
    bloom=0.55, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#1a2340", start=35.0, scale=90.0, max=0.65),
    dof=((18.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=1.1, elev=55.0, az=30.0, color="#b9c8ff", angle=0.8),
    ambient=dict(color="#3c4a8a", strength=0.5),
    sky=[(0.0, "#2a2440"), (0.1, "#1a1a32"), (0.4, "#0e1022"), (1.0, "#05060f")],
    clouds=[(0.5, "#141830"), (0.75, "#1e2440")], night=True)
LOOKS["sand_dawn"] = dict(     # 마지막 해돋이: 창가 아침 햇살, 금빛
    exposure=0.15, sat=1.12, contrast=0.05, lift=(0.01, 0.005, 0.0),
    bloom=0.55, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#ffd59a", start=45.0, scale=130.0, max=0.5),
    dof=((18.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=4.0, elev=22.0, az=-55.0, color="#ffd08a", angle=0.8),
    ambient=dict(color="#e0b8a0", strength=0.65),
    sky=[(0.0, "#fff2c8"), (0.06, "#ffd28a"), (0.3, "#f0a070"), (1.0, "#7a5a8a")],
    clouds=[(0.5, "#ffc8a0"), (0.75, "#fff0d8")])
LOOKS["giant_room"] = dict(    # 거인의 방: 어두운 방 + 노란 스탠드 불빛
    exposure=0.2, sat=1.05, contrast=0.08, lift=(0.0, 0.0, 0.01),
    bloom=0.45, bloom_threshold=0.88, bloom_size=0.6, haze=None,
    dof=((40.0, 0.0), (20.0, 0.6), (8.0, 1.2)),
    sun=dict(energy=0.0, elev=60.0, az=-20.0, color="#ffe2b0", angle=0.8, shadow=False),
    sky=[(0.0, "#2a2018"), (0.1, "#1e1712"), (1.0, "#0c0a08")], clouds=[(0.5, "#1e1712"), (0.75, "#241c16")],
    ambient=dict(color="#4a3c5a", strength=0.35), lights=1.0)
LOOKS["adobe_in"] = dict(      # 흙집 안: 창으로 드는 햇빛 + 화덕 불빛
    exposure=0.35, sat=1.05, contrast=0.04, lift=(0.012, 0.006, 0.0),
    bloom=0.4, bloom_threshold=0.88, bloom_size=0.5, haze=None,
    dof=((16.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=0.0, elev=40.0, az=-40.0, color="#ffe8c4", angle=0.8, shadow=False),
    sky=[(0.0, "#f6e2c2"), (0.3, "#e9c9a0"), (1.0, "#b98a64")], clouds=[(0.5, "#e9c9a0"), (0.75, "#f6e2c2")],
    ambient=dict(color="#e8c8a8", strength=0.7), lights=1.0)
""")
print("sand installed ->", eng)
