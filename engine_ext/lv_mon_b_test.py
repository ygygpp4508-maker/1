"""python lv_mon_b_test.py <eng> <out> <view> name:frames ...   (yg_test.py 방식)"""
import math, os, sys, time
eng, outd, view = sys.argv[1:4]
R = os.path.join(eng, "bounce", "render")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), R, os.path.join(eng, "bounce", "core"), os.path.join(eng, "blender")]
import bpy
from mathutils import Vector
import proplib, lv_mon_b as M
os.makedirs(outd, exist_ok=True)
VW = {"sf": ((0, 14, 3.2), (0, 0, 2.7), 28), "sq": ((9, 10, 4.5), (0, 0, 2.6), 28), "sb": ((7, -12, 4), (0, 0, 2.6), 28),
      "df": ((0, 24, 5), (0, 0, 3.0), 34), "dq": ((14, 17, 7), (0, 0, 3.6), 36), "ds": ((23, 1, 5), (0, -0.5, 3.6), 34), "db": ((9, -20, 9), (0, 0, 3.6), 36), "face": ((1.5, 12, 6.2), (0, 2.6, 5.9), 24), "ff": ((1.5, 14, 5.5), (0, 3, 4.6), 26), "bf": ((0, 22, 1.5), (0, 0, 0.2), 32), "bq": ((13, 16, 3), (0, 0, 0.2), 34), "low": ((0, 5, 2.4), (0, 0, 0.6), 60)}
for it in sys.argv[4:]:
    name, _, fs = it.partition(":")
    anim = "-" in fs
    fs = list(range(int(fs.split("-")[0]), int(fs.split("-")[1]) + 1)) if anim else [int(x) for x in (fs or "1").split(",")]
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True); proplib._MATS.clear()
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = int(os.environ.get("SAMP", "8")); sc.eevee.use_shadows = True
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.7, 0.95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.data.energy = 2.6; s.data.angle = math.radians(3)
    s.rotation_euler = (math.radians(48), 0, math.radians(150)); sc.collection.objects.link(s)
    g = bpy.data.objects.new("g", bpy.data.meshes.new("g")); gz = -5 if name in ("lv_bird", "lv_bird_dive") else 0
    g.data.from_pydata([(-300, -300, gz), (300, -300, gz), (300, 300, gz), (-300, 300, gz)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("gm"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.5, 0.28, 1); g.data.materials.append(m); sc.collection.objects.link(g)
    k = proplib.Kit("prop"); M.BUILDERS[name](k)
    if os.environ.get("MAN") == "1" and name.endswith("_fly"):                                          # 자리에 앉은 사람 크기 표시
        bd = next(o for o in k.root.children_recursive if o.name.startswith("ud_dbody"))
        q = proplib.Kit("man"); q.box((1.7, 0.85, 1.7), (0, 0, 0.85), "#e2503f"); q.sphere(0.62, (0, 0, 2.3), "#f0c49a")
        for a in (-1, 1): q.box((0.8, 0.8, 1.7), (a * 1.25, 0, 0.85), "#f0c49a"); q.box((0.8, 1.7, 0.8), (a * 0.43, 0.9, 0.4), "#33406a")
        q.root.parent = bd; q.root.location = M.SEAT
    p, t, fov = VW[view]
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); cam.data.sensor_fit = "HORIZONTAL"; cam.data.angle = math.radians(fov)
    W = int(os.environ.get("RES", "480")); sc.render.resolution_x, sc.render.resolution_y = W, int(W * float(os.environ.get("ASP", "1")))
    od = os.path.join(outd, "move_" + name) if anim else outd
    os.makedirs(od, exist_ok=True)
    if anim: sc.render.use_motion_blur = os.environ.get("MB", "0") == "1"
    for f in fs:
        sc.frame_set(f); sc.render.filepath = os.path.join(od, "%04d.png" % f) if anim else os.path.join(outd, "%s_%s_%02d.png" % (view, name, f))
        bpy.ops.render.render(write_still=True)
    print(name, view, "objs", len(k.root.children_recursive), "%.1fs" % (time.time() - t0), flush=True)
