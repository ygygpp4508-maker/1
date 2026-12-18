# -*- coding: utf-8 -*-
"""6편 사이버 도시 확장을 엔진에 설치 (engine.patch 적용 + 왕국 확장 복사 뒤에 실행, 여러 번 실행해도 안전).

    python cyber_install.py <engine_root> <fonts_dir>

- render/: cyber_kit.py, cyber_props.py (kingdom_props 끝에 BUILDERS/SIZES 합치기), setlib/ 세트 8종
- render/sets.py: 룩 neon / neon_dawn / neon_day / neon_in / sewer / server 추가
- render/blender_render.py: avatar.json 의 "ghost"(불투명도) / "holo" -> 몸이 비쳐 보이는 재질
- assets/fonts/BlackHanSans-Regular.ttf (OFL): 세트/소품의 한글 간판 글씨
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng, fonts = sys.argv[1], sys.argv[2]
R = os.path.join(eng, "bounce", "render")

for f in ("cyber_kit.py", "cyber_props.py", "kingdom_props.py", "kingdom_golem.py"):
    shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))
os.makedirs(os.path.join(eng, "assets", "fonts"), exist_ok=True)
shutil.copy(os.path.join(fonts, "BlackHanSans-Regular.ttf"), os.path.join(eng, "assets", "fonts"))


def append_once(path, marker, code):
    """marker 부터 끝까지를 code 로 (다시 실행하면 새 내용으로 바꿈)."""
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# cyber_props", """# cyber_props (6편)
try:
    import cyber_props as _cp
    BUILDERS.update(_cp.BUILDERS)
    SIZES.update(_cp.SIZES)
except ImportError as _e:
    print("cyber_props:", _e)
""")

append_once(os.path.join(R, "sets.py"), "# cyber looks", """# cyber looks (6편, engine_ext/cyber_install.py)
LOOKS["neon"] = dict(          # 2099 네온 밤: 자홍-남색 하늘, 보랏빛 그림자, 강한 블룸
    exposure=0.15, sat=1.12, contrast=0.06, lift=(0.0, 0.0, 0.01),
    bloom=0.7, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#2a1648", start=40.0, scale=90.0, max=0.8),
    dof=((18.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=1.6, elev=55.0, az=30.0, color="#c9c6ff", angle=0.8),
    ambient=dict(color="#5a4cc0", strength=0.55),
    sky=[(0.0, "#ff4fa3"), (0.035, "#8a2a8a"), (0.14, "#2c1856"), (0.5, "#0e0c28"), (1.0, "#05060f")],
    clouds=[(0.5, "#24163e"), (0.75, "#3a2458")])
LOOKS["neon_dawn"] = dict(     # 새벽 해돋이: 분홍-주황 하늘, 따뜻한 낮은 해
    exposure=0.1, sat=1.1, contrast=0.04, lift=(0.01, 0.0, 0.0),
    bloom=0.5, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#f2a3a0", start=50.0, scale=140.0, max=0.7),
    dof=((18.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=3.0, elev=12.0, az=-60.0, color="#ffc48a", angle=0.8),
    ambient=dict(color="#b48ad8", strength=0.6),
    sky=[(0.0, "#ffd28a"), (0.05, "#ff9a7a"), (0.2, "#e2709a"), (0.55, "#6a5ab8"), (1.0, "#2d3a7e")],
    clouds=[(0.5, "#e8a0b0"), (0.75, "#ffd9c0")])
LOOKS["neon_day"] = dict(      # 흐린 미래 낮 (학교): 차가운 회청색
    exposure=0.1, sat=1.0, contrast=0.04, lift=(0.0, 0.0, 0.01),
    bloom=0.4, bloom_threshold=0.9, bloom_size=0.5,
    haze=dict(color="#b8c6dc", start=50.0, scale=150.0, max=0.7),
    dof=((18.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=2.2, elev=48.0, az=-35.0, color="#f2f4ff", angle=0.8),
    ambient=dict(color="#a7b4e0", strength=0.65),
    sky=[(0.0, "#dfe6f2"), (0.06, "#bcc8e0"), (0.3, "#8a9cc6"), (1.0, "#5a6aa0")],
    clouds=[(0.5, "#c0c8da"), (0.75, "#e6eaf2")])
LOOKS["neon_in"] = dict(       # 캡슐 원룸: 차가운 흰빛 + 청록 라인
    exposure=-0.1, sat=1.05, contrast=0.06, lift=(0.0, 0.005, 0.01),
    bloom=0.5, bloom_threshold=0.88, bloom_size=0.5, haze=None,
    dof=((18.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=0.0, elev=60.0, az=-20.0, color="#eef6ff", angle=6.0, shadow=False),
    sky=[(0.0, "#1a1440"), (0.1, "#100c2a"), (1.0, "#05060f")], clouds=[(0.5, "#0e0c22"), (0.75, "#16122e")], ambient=dict(color="#dde8ff", strength=0.6), lights=1.0)
LOOKS["sewer"] = dict(         # 지하 배수로: 어둡고 초록빛
    exposure=0.7, sat=1.05, contrast=0.04, lift=(0.0, 0.012, 0.008),
    bloom=0.6, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#0c1f18", start=30.0, scale=60.0, max=0.5),
    dof=((18.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=0.0, elev=60.0, az=-20.0, color="#d8fff0", angle=6.0, shadow=False),
    ambient=dict(color="#4a8a70", strength=0.9), lights=1.0, night=True)
LOOKS["server"] = dict(        # 타워 서버실/로비/펜트하우스: 푸른 서버 불빛
    exposure=0.2, sat=1.08, contrast=0.06, lift=(0.0, 0.0, 0.015),
    bloom=0.65, bloom_threshold=0.85, bloom_size=0.6, haze=None,
    dof=((18.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=0.0, elev=60.0, az=-20.0, color="#dfe8ff", angle=6.0, shadow=False),
    sky=[(0.0, "#1a1440"), (0.1, "#100c2a"), (1.0, "#05060f")], clouds=[(0.5, "#0e0c22"), (0.75, "#16122e")], ambient=dict(color="#4a5ab0", strength=0.6), lights=1.0)
""")

BR = os.path.join(R, "blender_render.py")
t = open(BR, encoding="utf8").read()
if "_cy_ghost" not in t:
    anchor = "    rig = rbx_import.import_avatar(adir, name)\n"
    assert anchor in t
    t = t.replace(anchor, anchor + "    _cy_ghost(rig)\n")
    head = "# ------------------------------------------------------------------ set\n"
    assert head in t
    t = t.replace(head, '''def _cy_ghost(rig):
    """engine_ext (6편): avatar.json "ghost" = 불투명도 0~1 -> 몸이 그만큼 비쳐 보임 (투명 + 청록 빛). "holo" = 홀로그램."""
    gh = rig["data"].get("ghost")
    if gh is None:
        return
    holo = bool(rig["data"].get("holo"))
    for ob in rig["collection"].objects:
        if ob.type != "MESH":
            continue
        ob.visible_shadow = gh > 0.5 and not holo
        for slot in ob.material_slots:
            m = slot.material
            if m is None or m.get("cy_ghost"):
                continue
            m["cy_ghost"] = 1
            nt = m.node_tree
            out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
            if not out.inputs["Surface"].links:
                continue
            src = out.inputs["Surface"].links[0].from_socket
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (0.25, 0.85, 1.0, 1.0)
            em.inputs["Strength"].default_value = (1.4 if holo else 0.5) * (1.0 - gh) + (0.6 if holo else 0.0)
            add = nt.nodes.new("ShaderNodeAddShader")
            nt.links.new(tr.outputs[0], add.inputs[0])
            nt.links.new(em.outputs[0], add.inputs[1])
            mix = nt.nodes.new("ShaderNodeMixShader")
            mix.inputs[0].default_value = gh
            nt.links.new(add.outputs[0], mix.inputs[1])
            nt.links.new(src, mix.inputs[2])
            nt.links.new(mix.outputs[0], out.inputs["Surface"])
            for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
                try:
                    setattr(m, attr, val)
                    break
                except Exception:
                    continue
            try:
                m.use_transparency_overlap = False
            except Exception:
                pass


''' + head)
    open(BR, "w", encoding="utf8").write(t)
print("cyber installed ->", eng)
