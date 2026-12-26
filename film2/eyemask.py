"""eyemask.py SHOT OUT_DIR FROM TO : where the creature's four eyes are really uncovered, picture by picture (white = eye, black = skull in front of it)"""
import sys, os, math, numpy as np; D0 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D0]; sys.path.append(D0 + "/../film")
import bpy; from mathutils import Matrix, Vector
import story as ST
bpy.ops.wm.read_factory_settings(use_empty=True); import timeline as TL, scene as S1, gravemouth as GM; TL.state = lambda s, t: ST.state(t)
shot, out, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True)
G = GM.materials(); C = GM.build(G); sc = bpy.context.scene
for o in [o for o in bpy.data.objects if o.name.split(".")[0] == "eye" and o.type == "MESH" and abs(o.location.x) > 17]: o.location = (o.location.x + math.copysign(3.5, o.location.x), o.location.y - 5, o.location.z + 2)
for s in (1, -1): e = S1.MB(); e.lathe([(math.sin(q), -math.cos(q), 0) for q in np.linspace(.001, 3.14, 16)], 26); e = e.obj("temple", [G["sinew"]], 0, 60); e.parent = C["head"]; e.location = (s * 29, -15, 1); e.scale = (9.5, 17, 14)
def flat(n, v): m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (v, v, v, 1); q = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0], q.inputs[0]); return m
W, K = flat("w", 1), flat("k", 0); keep = 0
for o in bpy.data.objects:
    if o.type != "MESH": continue
    n = o.name.split(".")[0]; use = n in ("eye", "skull", "jaw", "horns", "temple", "sinew", "mane"); o.hide_render = not use; keep += use
    if use:
        if n == "mane": continue
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(W if n == "eye" else K); [setattr(p, "material_index", 0) for p in o.data.polygons]
for m in G.values():
    if hasattr(m, "node_tree") and m.name not in ("w", "k"):
        t = m.node_tree; q = next((x for x in t.nodes if x.type == "OUTPUT_MATERIAL"), None)
        if q: e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (0, 0, 0, 1); t.links.new(e.outputs[0], q.inputs[0])
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 1e5; cam.data.clip_start = .03; cam.data.sensor_width = 36
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.cycles.max_bounces = 0; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", 4)); sc.render.use_persistent_data = True
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 3840, 1608, 100; r.use_border = True; r.use_crop_to_border = False; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "BW"; sc.view_settings.view_transform = "Raw"; w, h = 3840, 1608
print("parts", keep)
for fid in range(a, b + 1):
    t = fid / 24 + ST.T0 - ST.start(shot); c = ST.clock(shot, t); s = ST.state(c); wh = ST.where(c); GM.pose(C, G, shot, c); C["root"].matrix_world = Matrix.Translation((wh[0], wh[1], 0)) @ C["root"].matrix_world
    p, x, u, f, lens = ST.basis(shot, t); cam.data.lens = lens; cam.matrix_world = Matrix(((x[0], u[0], -f[0], p[0]), (x[1], u[1], -f[1], p[1]), (x[2], u[2], -f[2], p[2]), (0, 0, 0, 1)))
    M = TL.root_rot(s); hp, hr = TL.head_frame(s); B = []
    for X, Y, Z, q in ((22.5, -43, 13, 3.3), (15.5, -60, 6, 1.9)):
        for sg in (1, -1): d = wh + M @ (hp + hr @ np.array([sg * X, Y, Z])) - p; zz = d @ f; k = w * lens / 36 / zz; B.append((w / 2 + d @ x * k, h / 2 - d @ u * k, q * k)) if zz > 1 else None
    B = np.array(B); m = 12; r.border_min_x, r.border_max_x = max(0, (B[:, 0] - B[:, 2]).min() - m) / w, min(w, (B[:, 0] + B[:, 2]).max() + m) / w; r.border_min_y, r.border_max_y = 1 - min(h, (B[:, 1] + B[:, 2]).max() + m) / h, 1 - max(0, (B[:, 1] - B[:, 2]).min() - m) / h
    r.filepath = f"{out}/m{fid:05d}.png"; bpy.ops.render.render(write_still=True)
