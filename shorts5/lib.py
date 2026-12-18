# 5편 블록 스타일 씬 라이브러리 (전부 자체 제작: 캐릭터·세트·표정 텍스처)
import bpy, math, random, os
from mathutils import Vector, Euler
from PIL import Image, ImageDraw, ImageFont

D = bpy.data
HERE = os.path.dirname(os.path.abspath(__file__))
TEX = "/tmp/s5tex"
os.makedirs(TEX, exist_ok=True)
FONT = os.path.join(HERE, "fonts", "BlackHanSans-Regular.ttf")
FONT2 = os.path.join(HERE, "fonts", "Jua-Regular.ttf")
R = math.radians


# ---------------------------------------------------------------- scene
def reset(res=(540, 960), samples=8):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    try:
        s.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        s.cycles.denoising_prefilter = "ACCURATE"
        s.cycles.denoising_quality = "HIGH"
    except Exception:
        pass
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.02
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 1
    s.cycles.transparent_max_bounces = 8
    s.render.resolution_x, s.render.resolution_y = res
    s.render.film_transparent = False
    try:
        s.view_settings.view_transform = "AgX"
        s.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    s.render.image_settings.file_format = "PNG"
    _MATS.clear()
    global _CUBE
    _CUBE = None
    return s


_MATS = {}


def mat(color, rough=0.65, emit=0.0, metal=0.0, name=None, alpha=1.0, ecol=None):
    key = name or (tuple(round(c, 3) for c in color), rough, emit, metal, alpha, ecol)
    if key in _MATS:
        return _MATS[key]
    m = D.materials.new(str(name or "m%d" % len(_MATS)))
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    c = tuple(color) + (1,) if len(color) == 3 else tuple(color)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (tuple(ecol) + (1,)) if ecol else c
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    _MATS[key] = m
    return m


def hexc(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x ** 2.2 for x in c)  # sRGB -> linear


def img_mat(path, emit=0.0, alpha=True, interp="Linear", rough=0.7):
    m = D.materials.new(os.path.basename(path))
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = D.images.load(path, check_existing=True)
    t.interpolation = interp
    t.extension = "CLIP"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if emit:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = D.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    if parent:
        o.parent = parent
    return o


_CUBE = None


def _cube_mesh():
    global _CUBE
    if _CUBE is None:
        import bmesh
        me = D.meshes.new("unitcube")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        # UVs per face (0..1 each face) so textures map to any face
        uv = bm.loops.layers.uv.new()
        for f in bm.faces:
            n = f.normal
            for l in f.loops:
                co = l.vert.co
                if abs(n.z) > 0.5:
                    u, v = co.x + .5, co.y + .5
                elif abs(n.y) > 0.5:
                    u, v = (co.x + .5) if n.y < 0 else (.5 - co.x), co.z + .5
                else:
                    u, v = (co.y + .5) if n.x > 0 else (.5 - co.y), co.z + .5
                l[uv].uv = (u, v)
        bm.to_mesh(me)
        bm.free()
        _CUBE = me
    return _CUBE


def box(size, loc, m, parent=None, rot=(0, 0, 0), bevel=0.0, name="b"):
    me = _cube_mesh().copy()
    sx, sy, sz = size
    for v in me.vertices:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    o = D.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    if m:
        me.materials.append(m)
    if parent:
        o.parent = parent
    if bevel:
        bm = o.modifiers.new("bv", "BEVEL")
        bm.width = bevel
        bm.segments = 2
        bm.use_clamp_overlap = True
    return o


def cyl(r, h, loc, m, parent=None, rot=(0, 0, 0), verts=16, name="c"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    if parent:
        o.parent = parent
    return o


def sphere(r, loc, m, parent=None, seg=12, name="s", scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def plane(size, loc, m, rot=(0, 0, 0), parent=None, name="p"):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0], size[1], 1)
    o.data.materials.append(m)
    if parent:
        o.parent = parent
    return o


def text_tex(text, w, h, bg=(0, 0, 0, 0), fg=(255, 255, 255, 255), font=FONT, size=None, name=None, outline=0, ocol=(0, 0, 0, 255), align="c"):
    im = Image.new("RGBA", (w, h), bg)
    d = ImageDraw.Draw(im)
    size = size or int(h * 0.7)
    f = ImageFont.truetype(font, size)
    bb = d.textbbox((0, 0), text, font=f, stroke_width=outline)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (w - tw) / 2 - bb[0] if align == "c" else 12 - bb[0]
    d.text((x, (h - th) / 2 - bb[1]), text, font=f, fill=fg, stroke_width=outline, stroke_fill=ocol)
    p = os.path.join(TEX, (name or "t%d" % abs(hash((text, w, h, bg, fg)))) + ".png")
    im.save(p)
    return p


def sign(text, size, loc, rot=(R(90), 0, 0), bg=(255, 255, 255, 255), fg=(30, 30, 30, 255), emit=0.0, parent=None, font=FONT, px=128):
    w = int(px * size[0] / size[1])
    p = text_tex(text, w, px, bg=bg, fg=fg, font=font)
    return plane(size, loc, img_mat(p, emit=emit, alpha=bg[3] < 255), rot=rot, parent=parent, name="sign")


# ---------------------------------------------------------------- world / light / camera
def sky(top="#5aa6ff", hor="#cfe8ff", bottom="#9ab0c0", strength=1.0, clouds=0.35, cloudcol=(1, 1, 1)):
    s = bpy.context.scene
    w = D.worlds.new("w")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.3
    mr.inputs["From Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position = 0.0
    e[0].color = hexc(bottom) + (1,)
    e[1].position = 0.55
    e[1].color = hexc(top) + (1,)
    mid = e.new(0.26)
    mid.color = hexc(hor) + (1,)
    col = ramp.outputs[0]
    if clouds > 0:
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 3.0
        nz.inputs["Detail"].default_value = 4
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1, 1, 3.2)
        nt.links.new(tc.outputs["Generated"], mp.inputs[0])
        nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.55
        cr.color_ramp.elements[1].position = 0.75
        nt.links.new(nz.outputs["Fac"], cr.inputs[0])
        # clouds only above horizon
        mask = nt.nodes.new("ShaderNodeMath")
        mask.operation = "MULTIPLY"
        hz = nt.nodes.new("ShaderNodeMapRange")
        hz.inputs["From Min"].default_value = 0.02
        hz.inputs["From Max"].default_value = 0.25
        nt.links.new(sep.outputs["Z"], hz.inputs["Value"])
        nt.links.new(cr.outputs[0], mask.inputs[0])
        nt.links.new(hz.outputs[0], mask.inputs[1])
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "MULTIPLY"
        mm.inputs[1].default_value = clouds
        nt.links.new(mask.outputs[0], mm.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(mm.outputs[0], mix.inputs[0])
        nt.links.new(col, mix.inputs[6])
        mix.inputs[7].default_value = tuple(cloudcol) + (1,)
        col = mix.outputs[2]
    nt.links.new(col, bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


def sun(rot=(R(50), 0, R(30)), energy=3.5, color=(1, 0.96, 0.9), angle=0.8):
    l = D.lights.new("sun", "SUN")
    l.energy = energy
    l.color = color
    l.angle = R(angle)
    o = D.objects.new("sun", l)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = rot
    return o


def point(loc, energy=200, color=(1, 0.8, 0.6), radius=0.2, kind="POINT", size=None):
    l = D.lights.new("pt", kind)
    l.energy = energy
    l.color = color
    if kind == "AREA":
        l.size = size or 2
    else:
        l.shadow_soft_size = radius
    o = D.objects.new("pt", l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def camera(loc, target, lens=35, roll=0, shake=0.0, seed=0):
    s = bpy.context.scene
    c = D.cameras.new("cam")
    c.lens = lens
    c.clip_end = 800
    o = D.objects.new("cam", c)
    s.collection.objects.link(o)
    loc = Vector(loc)
    tgt = Vector(target)
    if shake:
        rnd = random.Random(seed)
        loc += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * shake
        tgt += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * shake * 0.6
    o.location = loc
    d = tgt - loc
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    o.rotation_euler.rotate_axis("Z", R(roll))
    s.camera = o
    return o


def ground(size=200, color="#7fae5a", z=0, name="ground"):
    return box((size, size, 1), (0, 0, z - 0.5), mat(hexc(color), 0.9), name=name)


# ---------------------------------------------------------------- faces
FACE_CACHE = {}


def face_tex(expr="normal", skin="#f2c9a0", eye="#1b1b1b", glow=None, blush=False, tears=False, brow="#3a2a20"):
    key = (expr, skin, eye, glow, blush, tears, brow)
    if key in FACE_CACHE:
        return FACE_CACHE[key]
    S = 256
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ec = tuple(int(255 * (c ** (1 / 2.2))) for c in hexc(eye))
    bc = tuple(int(255 * (c ** (1 / 2.2))) for c in hexc(brow))
    ex = [78, 178]
    ey = 120
    big = expr in ("shock", "scared", "surprised")
    for i, x in enumerate(ex):
        if expr in ("happy", "laugh"):
            d.arc([x - 22, ey - 16, x + 22, ey + 20], 200, 340, fill=ec, width=8)
        elif expr == "closed":
            d.line([x - 20, ey + 4, x + 20, ey + 4], fill=ec, width=7)
        else:
            w, h = (17, 26) if big else (14, 22)
            if expr in ("angry", "smirk", "determined", "cold"):
                h = 16
            d.rounded_rectangle([x - w, ey - h, x + w, ey + h], 9, fill=ec)
            d.ellipse([x - w + 4, ey - h + 4, x - w + 13, ey - h + 13], fill=(255, 255, 255))
            if glow:
                gc = glow
                d.ellipse([x - w - 7, ey - h - 7, x + w + 7, ey + h + 7], outline=gc, width=5)
                d.rounded_rectangle([x - w + 3, ey - h + 3, x + w - 3, ey + h - 3], 7, fill=gc)
                d.ellipse([x - 5, ey - 5, x + 5, ey + 5], fill=(255, 255, 255))
        # brows
        s = 1 if i == 0 else -1
        if expr in ("angry", "determined", "cold"):
            d.line([x - 24 * s, ey - 40, x + 18 * s, ey - 26], fill=bc, width=9)
        elif expr in ("sad", "scared", "worried"):
            d.line([x - 22 * s, ey - 30, x + 18 * s, ey - 42], fill=bc, width=8)
        elif expr == "smirk":
            if i == 0:
                d.line([x - 22, ey - 36, x + 18, ey - 30], fill=bc, width=8)
            else:
                d.line([x - 18, ey - 44, x + 22, ey - 36], fill=bc, width=8)
        elif big:
            d.line([x - 20, ey - 52, x + 20, ey - 52], fill=bc, width=8)
        else:
            d.line([x - 20, ey - 40, x + 20, ey - 40], fill=bc, width=8)
    my = 190
    mc = (60, 25, 25)
    if expr in ("normal", "determined", "cold"):
        d.line([108, my, 148, my], fill=mc, width=7)
    elif expr == "happy":
        d.arc([96, my - 26, 160, my + 14], 20, 160, fill=mc, width=8)
    elif expr == "laugh":
        d.chord([92, my - 22, 164, my + 26], 0, 180, fill=mc)
        d.chord([104, my - 4, 152, my + 22], 20, 160, fill=(230, 110, 110))
    elif expr in ("shock", "surprised"):
        d.ellipse([112, my - 18, 144, my + 18], fill=mc)
    elif expr == "scared":
        d.rounded_rectangle([100, my - 10, 156, my + 14], 6, fill=mc)
        d.line([104, my + 2, 152, my + 2], fill=(255, 255, 255), width=4)
    elif expr in ("sad", "worried"):
        d.arc([100, my - 4, 156, my + 30], 200, 340, fill=mc, width=7)
    elif expr == "angry":
        d.arc([100, my - 2, 156, my + 30], 200, 340, fill=mc, width=8)
    elif expr == "smirk":
        d.line([106, my + 4, 132, my + 4], fill=mc, width=7)
        d.line([132, my + 4, 154, my - 10], fill=mc, width=7)
    elif expr == "closed":
        d.arc([100, my - 20, 156, my + 10], 20, 160, fill=mc, width=7)
    if blush:
        for x in ex:
            d.ellipse([x - 24, ey + 30, x + 18, ey + 46], fill=(255, 120, 130, 120))
    if tears:
        for x in ex:
            d.rounded_rectangle([x - 6, ey + 22, x + 6, ey + 80], 5, fill=(120, 190, 255, 230))
    p = os.path.join(TEX, "face_%d.png" % len(FACE_CACHE))
    im.save(p)
    FACE_CACHE[key] = p
    return p


# ---------------------------------------------------------------- characters
class Char:
    """블록 캐릭터. root는 발 밑 중앙. 키 약 2.4"""

    def __init__(self, name, spec, loc=(0, 0, 0), rot=0, scale=1.0, expr="normal"):
        self.name = name
        self.spec = spec
        sk = mat(hexc(spec.get("skin", "#f2c9a0")), 0.6)
        top = mat(hexc(spec.get("top", "#888888")), 0.8)
        sleeve = mat(hexc(spec.get("sleeve", spec.get("top", "#888888"))), 0.8)
        pants = mat(hexc(spec.get("pants", "#334466")), 0.8)
        shoe = mat(hexc(spec.get("shoes", "#eeeeee")), 0.6)
        hair = mat(hexc(spec.get("hair", "#1c1c1c")), 0.7)
        self.root = empty(name, loc, rot=(0, 0, R(rot)))
        self.root.scale = (scale,) * 3
        r = self.root
        self.hips = empty(name + "_hips", (0, 0, 0.95), r)
        self.body = empty(name + "_body", (0, 0, 0), self.hips)
        b = self.body
        # torso
        box((1.0, 0.5, 0.95), (0, 0, 0.475), top, b, bevel=0.05)
        t = spec.get("toptype", "shirt")
        if t == "hoodie":
            box((0.36, 0.06, 0.2), (0, -0.27, 0.22), mat(hexc(spec.get("top")), 0.9), b, bevel=0.02)  # pocket
            box((0.7, 0.18, 0.16), (0, 0.22, 0.98), top, b, bevel=0.05)  # hood back
            for xx in (-0.12, 0.12):
                box((0.03, 0.03, 0.26), (xx, -0.26, 0.78), mat((0.9, 0.9, 0.9)), b)
        if t == "jacket":
            box((1.06, 0.56, 0.5), (0, 0, 0.73), mat(hexc(spec.get("jacket", "#1e2a55")), 0.7), b, bevel=0.04)
            box((0.24, 0.04, 0.45), (0, -0.27, 0.5), mat((0.95, 0.95, 0.95)), b)  # shirt
            box((0.06, 0.03, 0.38), (0, -0.29, 0.48), mat(hexc("#c8a400")), b)  # tie
            # lightning mark on back
            bolt = mat(hexc("#ffd21f"), 0.5, emit=0.6)
            box((0.1, 0.03, 0.3), (0.04, 0.29, 0.75), bolt, b, rot=(0, R(-25), 0))
            box((0.1, 0.03, 0.3), (-0.04, 0.29, 0.5), bolt, b, rot=(0, R(-25), 0))
        if t == "cardigan":
            box((0.3, 0.04, 0.95), (0, -0.25, 0.475), mat(hexc(spec.get("inner", "#ffffff")), 0.8), b)
            for zz in (0.25, 0.5, 0.75):
                box((0.06, 0.03, 0.06), (0.2, -0.27, zz), mat(hexc("#f5f0e0")), b)
        if t == "track":
            for xx in (-0.5, 0.5):
                box((0.04, 0.52, 0.95), (xx, 0, 0.475), mat((0.95, 0.95, 0.95)), b)
        if t == "gown":
            box((1.04, 0.54, 0.95), (0, 0, 0.475), top, b, bevel=0.05)
        if spec.get("badge"):
            box((0.16, 0.03, 0.08), (-0.28, -0.26, 0.75), mat(hexc(spec["badge"])), b)
        # head
        self.neck = empty(name + "_neck", (0, 0, 0.95), b)
        hs = spec.get("head", 0.78)
        self.head = box((hs * 1.05, hs, hs), (0, 0, hs / 2 + 0.02), sk, self.neck, bevel=0.1)
        self.hs = hs
        self.face = None
        self.set_face(expr)
        self._hair(spec.get("hairstyle", "short"), hair, hs)
        # arms
        self.armL = empty(name + "_armL", (-0.73, 0, 0.85), b)
        self.armR = empty(name + "_armR", (0.73, 0, 0.85), b)
        for a in (self.armL, self.armR):
            box((0.44, 0.46, 0.62), (0, 0, -0.26), sleeve, a, bevel=0.05)
            box((0.42, 0.44, 0.34), (0, 0, -0.74), sk, a, bevel=0.05)
        # legs
        self.legL = empty(name + "_legL", (-0.25, 0, 0), self.hips)
        self.legR = empty(name + "_legR", (0.25, 0, 0), self.hips)
        for g in (self.legL, self.legR):
            box((0.48, 0.48, 0.78), (0, 0, -0.39), pants, g, bevel=0.04)
            box((0.5, 0.62, 0.2), (0, -0.05, -0.85), shoe, g, bevel=0.05)
            if spec.get("burnt"):
                box((0.52, 0.64, 0.06), (0, -0.05, -0.93), mat((0.06, 0.05, 0.05), 0.9), g)
        for acc in spec.get("acc", []):
            self._acc(acc, hs)
        self.pose()

    def set_face(self, expr="normal", **kw):
        sp = self.spec
        p = face_tex(expr, skin=sp.get("skin", "#f2c9a0"), eye=sp.get("eye", "#1b1b1b"), brow=sp.get("hair", "#3a2a20"), **kw)
        if self.face is None:
            hs = self.hs
            self.face = plane((hs * 0.95, hs * 0.95), (0, -hs / 2 - 0.012, hs / 2 + 0.02), img_mat(p), rot=(R(90), 0, 0), parent=self.neck, name="face")
        else:
            self.face.data.materials[0] = img_mat(p)

    def _hair(self, style, hm, hs):
        n = self.neck
        top = hs + 0.02
        if style == "messy":
            box((hs * 1.12, hs * 1.08, 0.2), (0, 0.02, top + 0.02), hm, n, bevel=0.05)
            box((hs * 1.12, 0.2, hs * 0.75), (0, hs / 2 + 0.06, top - hs * 0.38), hm, n, bevel=0.05)
            rnd = random.Random(3)
            for i in range(7):
                x = -0.36 + i * 0.12
                box((0.16, 0.22, 0.14 + rnd.random() * 0.1), (x, -hs / 2 - 0.02 + rnd.random() * 0.1, top - 0.08 - rnd.random() * 0.08), hm, n, rot=(R(rnd.uniform(-20, 20)), R(rnd.uniform(-25, 25)), 0), bevel=0.03)
            for sx in (-1, 1):
                box((0.14, hs * 0.9, 0.36), (sx * hs * 0.55, 0.05, top - 0.25), hm, n, bevel=0.03)
        elif style == "spiky":
            box((hs * 1.1, hs * 1.06, 0.14), (0, 0.02, top + 0.0), hm, n, bevel=0.04)
            box((hs * 1.1, 0.16, hs * 0.6), (0, hs / 2 + 0.05, top - hs * 0.3), hm, n, bevel=0.04)
            yel = mat(hexc(self.spec.get("hair2", "#ffd21f")), 0.5)
            for i in range(6):
                x = -0.33 + i * 0.13
                h = 0.32 + (i % 2) * 0.12
                box((0.14, 0.14, h), (x, -0.05 + (i % 3) * 0.12, top + h / 2 - 0.02), yel if i in (1, 4) else hm, n, rot=(R(-18), R((i - 2.5) * 9), 0), bevel=0.02)
            for i in range(5):
                box((0.15, 0.16, 0.16), (-0.3 + i * 0.15, -hs / 2 - 0.04, top - 0.06), yel if i == 3 else hm, n, rot=(R(-30), 0, 0), bevel=0.02)
        elif style == "bob":
            box((hs * 1.16, hs * 1.12, 0.18), (0, 0.02, top), hm, n, bevel=0.06)
            box((hs * 1.16, 0.22, hs * 0.9), (0, hs / 2 + 0.06, top - hs * 0.45), hm, n, bevel=0.05)
            for sx in (-1, 1):
                box((0.16, hs * 1.08, hs * 0.85), (sx * hs * 0.58, 0.02, top - hs * 0.42), hm, n, bevel=0.05)
            box((hs * 1.08, 0.16, 0.2), (0, -hs / 2 - 0.04, top - 0.1), hm, n, bevel=0.05)  # bangs
        elif style == "ponytail":
            box((hs * 1.12, hs * 1.08, 0.18), (0, 0.02, top), hm, n, bevel=0.05)
            box((hs * 1.12, 0.2, hs * 0.7), (0, hs / 2 + 0.06, top - hs * 0.35), hm, n, bevel=0.05)
            box((0.26, 0.26, 0.6), (0, hs / 2 + 0.22, top - 0.4), hm, n, rot=(R(15), 0, 0), bevel=0.06)
        elif style == "bun":
            box((hs * 1.1, hs * 1.06, 0.14), (0, 0.02, top), hm, n, bevel=0.05)
            box((hs * 1.1, 0.18, hs * 0.6), (0, hs / 2 + 0.05, top - hs * 0.3), hm, n, bevel=0.05)
            box((0.34, 0.34, 0.3), (0, 0.2, top + 0.18), hm, n, bevel=0.08)
        elif style == "cap":
            cm = mat(hexc(self.spec.get("capcol", "#cc3333")), 0.6)
            box((hs * 1.12, hs * 1.08, 0.26), (0, 0.02, top + 0.02), cm, n, bevel=0.06)
            box((hs * 0.9, 0.36, 0.06), (0, -hs / 2 - 0.16, top - 0.08), cm, n)
        elif style == "nurse":
            box((hs * 1.1, hs * 1.06, 0.14), (0, 0.02, top), hm, n, bevel=0.05)
            box((hs * 0.7, 0.3, 0.22), (0, -0.1, top + 0.14), mat((0.97, 0.97, 0.97)), n, bevel=0.04)
        elif style == "bald":
            box((0.14, hs * 0.9, 0.3), (-hs * 0.55, 0.05, top - 0.35), hm, n, bevel=0.03)
            box((0.14, hs * 0.9, 0.3), (hs * 0.55, 0.05, top - 0.35), hm, n, bevel=0.03)
        else:  # short
            box((hs * 1.1, hs * 1.06, 0.16), (0, 0.02, top), hm, n, bevel=0.05)
            box((hs * 1.1, 0.18, hs * 0.55), (0, hs / 2 + 0.05, top - hs * 0.28), hm, n, bevel=0.05)
            box((hs * 1.0, 0.14, 0.14), (0, -hs / 2 - 0.03, top - 0.04), hm, n, bevel=0.04)

    def _acc(self, a, hs):
        n = self.neck
        top = hs + 0.02
        if a == "flowerpin":
            w = mat((0.98, 0.98, 0.95), 0.5)
            for k in range(5):
                ang = k * 72
                box((0.09, 0.05, 0.09), (0.32 + 0.07 * math.cos(R(ang)), -0.3, top - 0.12 + 0.07 * math.sin(R(ang))), w, n)
            box((0.07, 0.06, 0.07), (0.32, -0.32, top - 0.12), mat(hexc("#ffcc33"), emit=0.2), n)
        if a == "whistle":
            box((0.03, 0.02, 0.5), (0, -0.27, 0.62), mat((0.1, 0.1, 0.1)), self.body)
            box((0.1, 0.08, 0.06), (0, -0.29, 0.38), mat((0.85, 0.85, 0.9), 0.3, metal=1), self.body)
        if a == "glasses":
            g = mat((0.1, 0.1, 0.1))
            for x in (-0.19, 0.19):
                box((0.24, 0.03, 0.03), (x, -hs / 2 - 0.03, 0.52), g, n)
                box((0.24, 0.03, 0.03), (x, -hs / 2 - 0.03, 0.34), g, n)
                box((0.03, 0.03, 0.2), (x - 0.12, -hs / 2 - 0.03, 0.43), g, n)
                box((0.03, 0.03, 0.2), (x + 0.12, -hs / 2 - 0.03, 0.43), g, n)
        if a == "mask":
            box((0.5, 0.04, 0.24), (0, -hs / 2 - 0.03, 0.24), mat((0.4, 0.75, 0.85)), n)
        if a == "backpack":
            box((0.8, 0.3, 0.8), (0, 0.4, 0.5), mat(hexc(self.spec.get("bag", "#3b6fd1"))), self.body, bevel=0.06)
        if a == "headband":
            box((hs * 1.08, hs * 1.04, 0.1), (0, 0, top - 0.1), mat(hexc("#e23b3b")), n)

    def pose(self, armL=(0, 0, 0), armR=(0, 0, 0), legL=(0, 0, 0), legR=(0, 0, 0), head=(0, 0, 0), body=(0, 0, 0), lift=0.0):
        self.armL.rotation_euler = [R(v) for v in armL]
        self.armR.rotation_euler = [R(v) for v in armR]
        self.legL.rotation_euler = [R(v) for v in legL]
        self.legR.rotation_euler = [R(v) for v in legR]
        self.neck.rotation_euler = [R(v) for v in head]
        self.body.rotation_euler = [R(v) for v in body]
        self.hips.location.z = 0.95 + lift
        return self

    def hand(self, side="R"):
        bpy.context.view_layer.update()
        a = self.armR if side == "R" else self.armL
        return a.matrix_world @ Vector((0, 0, -0.95))

    def walk(self, ph, amp=30, lift=0.0):
        s = math.sin(ph)
        return self.pose(armL=(amp * s, 0, 0), armR=(-amp * s, 0, 0), legL=(-amp * s, 0, 0), legR=(amp * s, 0, 0), lift=lift + abs(math.cos(ph)) * 0.04)

    def head_pos(self):
        bpy.context.view_layer.update()
        return self.neck.matrix_world.translation + Vector((0, 0, self.hs * 0.55 * self.root.scale[0]))


SPEC = {
    "hajun": dict(skin="#f1c9a2", hair="#1d1a1a", hairstyle="messy", toptype="hoodie", top="#8d9096", pants="#3d5f8c", shoes="#f2f2f2", burnt=True),
    "ryujin": dict(skin="#f0c49a", hair="#2a2320", hair2="#ffd21f", hairstyle="spiky", toptype="jacket", top="#ffffff", sleeve="#1e2a55", jacket="#1e2a55", pants="#2b2f3a", shoes="#111111"),
    "somi": dict(skin="#f6d2b0", hair="#6b4127", hairstyle="bob", toptype="cardigan", top="#a8d86a", inner="#ffffff", pants="#d9c7a7", shoes="#f4a6b8", acc=["flowerpin"]),
    "mom": dict(skin="#f2cba8", hair="#2a1f1a", hairstyle="bun", toptype="gown", top="#d6e7f2", pants="#d6e7f2", shoes="#ffffff"),
    "doctor": dict(skin="#e9bf98", hair="#4a4a4a", hairstyle="bald", toptype="gown", top="#f4f4f4", pants="#5a7aa0", shoes="#333333", acc=["glasses"]),
    "nurse": dict(skin="#f5d0ad", hair="#2a1f1a", hairstyle="nurse", toptype="shirt", top="#8fd3c8", pants="#8fd3c8", shoes="#ffffff", acc=["mask"]),
    "coach": dict(skin="#d9a77e", hair="#151515", hairstyle="cap", capcol="#1b5e20", toptype="track", top="#2e7d32", pants="#2e7d32", shoes="#ffffff", acc=["whistle"]),
}


def student(seed):
    rnd = random.Random(seed)
    hair = rnd.choice(["#1d1a1a", "#3b2a20", "#5a3a22", "#2a2a2a", "#7a4a2a"])
    style = rnd.choice(["short", "short", "bob", "ponytail", "messy", "cap", "bun"])
    top = rnd.choice(["#f4f4f4", "#1e2a55", "#e8e1d0", "#9fb7d9", "#f2b6c0", "#bcdcae", "#ffd59a", "#c9c3ef"])
    return dict(skin=rnd.choice(["#f2c9a0", "#eabf96", "#f6d6b6", "#d9ab82"]), hair=hair, hairstyle=style, capcol=rnd.choice(["#cc3333", "#3355cc", "#222222"]),
                toptype=rnd.choice(["shirt", "hoodie", "shirt", "cardigan"]), top=top, inner="#ffffff",
                pants=rnd.choice(["#2b2f3a", "#3d5f8c", "#6b6b6b", "#1e2a55", "#8a6d4a"]), shoes=rnd.choice(["#ffffff", "#222222", "#d33", "#36c"]),
                acc=rnd.choice([[], [], ["glasses"], ["backpack"], ["headband"]]), bag=rnd.choice(["#3b6fd1", "#e2574c", "#f2b53a"]))


# ---------------------------------------------------------------- effects
def bolt(p0, p1, seed=0, width=0.12, segs=9, col=(0.75, 0.85, 1.0), emit=40, jitter=0.6, branches=2):
    rnd = random.Random(seed)
    m = mat(col, emit=emit, name="bolt%d" % emit)
    p0, p1 = Vector(p0), Vector(p1)
    pts = [p0]
    for i in range(1, segs):
        f = i / segs
        q = p0.lerp(p1, f)
        q += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * jitter * (p1 - p0).length / segs * 2.2
        pts.append(q)
    pts.append(p1)
    objs = []
    for a, b in zip(pts, pts[1:]):
        objs.append(_seg(a, b, width, m))
    for k in range(branches):
        i = rnd.randint(1, segs - 2)
        a = pts[i]
        dirv = (p1 - p0).normalized() + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * 0.9
        b = a + dirv * (p1 - p0).length * 0.22
        objs.append(_seg(a, b, width * 0.6, m))
    return objs


def _seg(a, b, w, m):
    d = b - a
    o = box((w, w, d.length), (a + b) / 2, m)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def glow_ring(center, r, col=(0.6, 0.3, 1.0), emit=8, thick=0.08, rotx=0):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, location=center, rotation=(R(rotx), 0, 0), major_segments=64, minor_segments=8)
    o = bpy.context.active_object
    o.data.materials.append(mat(col, emit=emit, name="ring%.1f" % emit))
    return o


def rain(center, area=30, n=500, length=0.7, seed=1, z0=0, z1=18, col=(0.75, 0.8, 0.9)):
    rnd = random.Random(seed)
    m = mat(col, 0.2, emit=0.3, alpha=0.22, name="rain")
    for i in range(n):
        x = center[0] + rnd.uniform(-area / 2, area / 2)
        y = center[1] + rnd.uniform(-area / 2, area / 2)
        z = rnd.uniform(z0, z1)
        box((0.014, 0.014, length), (x, y, z), m, rot=(R(6), 0, 0))


def dust(center, n=40, r=3, seed=2, col=(0.7, 0.6, 0.45), size=(0.2, 0.6), zr=(0, 2)):
    rnd = random.Random(seed)
    m = mat(col, 0.95, alpha=0.85, name="dust%s" % str(col))
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0, r)
        s = rnd.uniform(*size)
        box((s, s, s), (center[0] + math.cos(a) * rr, center[1] + math.sin(a) * rr, center[2] + rnd.uniform(*zr)), m, rot=(rnd.random() * 3, rnd.random() * 3, rnd.random() * 3), bevel=0.0)


def speed_lines_png(path, w, h, col=(255, 255, 255, 200), n=70, seed=0, inner=0.32):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = rnd.uniform(inner, inner + 0.2) * max(w, h)
        r1 = max(w, h)
        wd = rnd.uniform(0.004, 0.012)
        p = [(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a - wd) * r1, cy + math.sin(a - wd) * r1), (cx + math.cos(a + wd) * r1, cy + math.sin(a + wd) * r1)]
        d.polygon(p, fill=col)
    im.save(path)
    return path


def render(path):
    s = bpy.context.scene
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
