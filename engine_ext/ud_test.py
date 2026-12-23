"""python yg_test.py <eng> <out> <front|side|cam> name:frames[,..] ...   RES 너비(9:16)"""
import math, os, sys, time
sys.argv = [a for a in sys.argv]
eng, outd, view = sys.argv[1:4]
R = os.path.join(eng, "bounce", "render")
sys.path[:0] = ["/tmp/ud/code", os.path.dirname(os.path.abspath(__file__)), R, os.path.join(eng, "bounce", "core"), os.path.join(eng, "blender")]
import bpy
from mathutils import Vector
import proplib, ud_bung as M
os.makedirs(outd, exist_ok=True)
VW = {"front": ((0, 13, 2.6), (0, 0, 2.2), 26), "q": ((8, 10, 3.6), (0, 0, 2.1), 28), "side": ((13, 2, 2.6), (0, 0, 2.1), 30), "back": ((-6, -12, 3.6), (0, 0, 2.1), 28), "face": ((0, 9, 3.1), (0, 0, 2.8), 26), "fly": ((9, 13, 5), (0, -2.5, 1.6), 38), "wide": ((3, 16, 4), (0, 0, 2), 32), "topf": ((5, 5, 10), (0, -1.5, 1.5), 40), "top": ((3, 12, 8), (0, 0, 1.5), 28)}
for it in sys.argv[4:]:
    name, _, fs = it.partition(":")
    if "-" in fs:
        a, b = fs.split("-"); fs = list(range(int(a), int(b) + 1)); anim = True
    else:
        fs = [int(x) for x in fs.split(",")] if fs else [1]; anim = False
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True); proplib._MATS.clear()
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = int(os.environ.get("SAMP", "8")); sc.eevee.use_shadows = True
    if os.environ.get("FINAL", "0") == "1":                                   # 본 렌더와 같은 품질
        for a_, v_ in (("use_raytracing", True), ("shadow_ray_count", 3), ("shadow_step_count", 12), ("use_fast_gi", True), ("fast_gi_distance", 6.0), ("gi_diffuse_bounces", 2)):
            setattr(sc.eevee, a_, v_)
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.72, 0.95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.data.energy = 2.7; s.data.angle = math.radians(3)
    s.rotation_euler = (math.radians(48), 0, math.radians(150)); sc.collection.objects.link(s)
    g = bpy.data.objects.new("g", bpy.data.meshes.new("g")); g.data.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("gm"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.5, 0.25, 1); g.data.materials.append(m); sc.collection.objects.link(g)
    k = proplib.Kit("prop"); M.BUILDERS[name](k); k.root.location = (0, 0, float(os.environ.get("UP", "0")))
    if os.environ.get("MAN", "0") == "1":                                     # 키 5 사람 크기 표시
        q = proplib.Kit("man"); q.box((1.6, 1, 2.0), (-4.2, 0, 2.9), "#d9a83a"); q.box((1.5, 0.9, 1.9), (-4.2, 0, 0.95), "#33503a"); q.sphere(0.65, (-4.2, 0, 4.5), "#f0c49a")
    if os.environ.get("MAN") == "2":                                          # 등에 앉은 키 4.3 사람 자리 (다리 앞으로)
        q = proplib.Kit("man"); x, y, z = 0.018, -0.383, 2.529
        q.box((1.3, 0.8, 1.5), (x, y, z + 0.75), "#d9a83a"); q.sphere(0.62, (x, y, z + 2.0), "#f0c49a")
        for s_ in (-1, 1): q.box((0.45, 1.9, 0.45), (x + s_ * 0.33, y + 1.0, z + 0.23), "#33503a")
    p, t, fov = VW[view]
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); cam.data.sensor_fit = "HORIZONTAL"; cam.data.angle = math.radians(fov); cam.data.clip_end = 1000
    W = int(os.environ.get("RES", "540")); sc.render.resolution_x, sc.render.resolution_y = W, int(W * float(os.environ.get("ASP", "1.25")))
    print(name, "built %.1fs" % (time.time() - t0), "objs", len(k.root.children_recursive), flush=True)
    if anim:
        sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
        od = os.path.join(outd, "move_" + name); os.makedirs(od, exist_ok=True)
    for f in fs:
        sc.frame_set(f); sc.render.filepath = os.path.join(od, "%04d.png" % f) if anim else os.path.join(outd, "%s_%s_%02d.png" % (view, name, f))
        bpy.ops.render.render(write_still=True)
    print("done %.1fs" % (time.time() - t0), flush=True)
