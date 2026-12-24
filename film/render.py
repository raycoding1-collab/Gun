"""Render frames: python render.py OUT --frames 0:100[:step] | --at shot:t,... [--scale 1.0] [--spp 24]. Writes linear HDR .npz per frame (resumable)."""
import sys, os, time, argparse, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, OpenEXR, bpy
import scene as S, gravemouth as GM, timeline as TL, fx, ocean, volpy as VP
from mathutils import Matrix
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--frames"); ap.add_argument("--at"); ap.add_argument("--scale", type=float, default=1); ap.add_argument("--spp", type=int, default=24); ap.add_argument("--threads", type=int, default=0); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True); W, H = int(TL.W * a.scale) // 2 * 2, int(TL.H * a.scale) // 2 * 2; t0 = time.time()
sc, cam, sun = S.setup(a.spp, W, H); G = GM.materials(); C = GM.build(G); city = S.build_city(); sea = ocean.Ocean()
if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
NL = 14; POOL = []
for i in range(NL): l = bpy.data.lights.new(f"p{i}", "POINT"); o = bpy.data.objects.new(f"p{i}", l); sc.collection.objects.link(o); POOL.append(o)
fm = bpy.data.materials.new("trace"); fm.use_nodes = True; nt = fm.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1, .45, .14, 1); e.inputs[1].default_value = 60; nt.links.new(e.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0]); fm.cycles.emission_sampling = "NONE"
tr = bpy.data.objects.new("trace", bpy.data.meshes.new("trace")); sc.collection.objects.link(tr); tr.visible_camera = tr.visible_diffuse = tr.visible_shadow = False
# ---- geometry table for the sun shadow map
bpy.context.view_layer.update(); SO = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in ("ocean", "trace")]; names = {}; vs, ts, ms, mc = [], [], [], []; nv = nt_ = 0
for o in SO:
    me = o.data
    if me.name in names: continue
    names[me.name] = len(ms); v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); me.calc_loop_triangles(); q = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", q); vs.append(v); ts.append(q + nv); ms.append(nt_); mc.append(len(q) // 3); nv += len(v) // 3; nt_ += len(q) // 3
geo = dict(v=np.concatenate(vs), tri=np.concatenate(ts).astype(np.int32), ms=np.array(ms, np.int32), mc=np.array(mc, np.int32)); imesh = np.array([names[o.data.name] for o in SO], np.int32)
print("ready %.1fs meshes %d inst %d tris %d" % (time.time() - t0, len(ms), len(SO), nt_), flush=True)
cur = [None]
def begin(shot):
    if cur[0] == shot: return
    cur[0] = shot; GM.load_events(shot); q = VP.params(shot, TL.LEN[shot] / TL.FPS * (.75 if shot == "maw" else .5), 640, 320, 0, env=True); q.cam = VP.F3(0, -300, 60); im, _ = VP.render(q, None, None, None, np.zeros((0, 7)), np.zeros((0, 10))); im[160:] = im[159:160] * .35; im = np.minimum(im, 4.5); fn = f"{a.out}/env_{shot}_{os.getpid()}.hdr"; cv2.imwrite(fn, im[..., ::-1].astype(np.float32)); S.set_env(fn, 1.0)
    # Blender's equirect has azimuth increasing to the left from -X centre; match by rotating the mapping
    w = sc.world.node_tree; env = next(n for n in w.nodes if n.type == "TEX_ENVIRONMENT"); tc, mp = w.nodes.new("ShaderNodeTexCoord"), w.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, 0); w.links.new(tc.outputs["Generated"], mp.inputs[0]); w.links.new(mp.outputs[0], env.inputs[0])
    L = VP.LOOK[shot]; sun.data.energy = 5.0 * L["sun"]; sun.data.specular_factor = .04 if shot == "volley" else .16; sun.data.color = tuple(VP.SUNC / VP.SUNC.max())
fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN")); sc.collection.objects.link(fill); fill.data.angle = .7; fill.data.color = (.50, .74, 1.0); fill.rotation_euler = (math.radians(52), 0, math.radians(-38))
FILL = dict(still=.14, rise=.30, ascend=.50, detail=.70, open=.50, volley=.34, under=.30, maw=.36, after=.24)
def frame(shot, t, fid, fn):
    t0 = time.time(); begin(shot); S.set_cam(cam, shot, t); fill.data.energy = FILL[shot]; cb = TL.cam_basis(shot, t); GM.pose(C, G, shot, t); sea.update(shot, t)
    for i in (0, 3): sk, tx, ty = TL.collapse(shot, t, i); b = TL.CITY[i]; city[i].location.z = -sk; city[i].rotation_euler = (math.radians(tx), math.radians(ty), math.radians(b["rot"]))
    L, Pf, St, Tr = fx.compute(shot, t); near = L[np.linalg.norm(L[:, :3] - cb[0], axis=1) < 9000] if len(L) else L; M = fx.merge_lights(near, NL)
    for i, o in enumerate(POOL):
        if i < len(M): p = M[i]; I = max(p[3:6].max(), 1e-6); o.location = p[:3]; o.data.color = tuple(p[3:6] / I); o.data.energy = 3.4 * I; o.data.shadow_soft_size = min(p[6] * .5, 14); o.hide_render = False
        else: o.hide_render = True
    me = bpy.data.meshes.new("trace"); old = tr.data
    if len(Tr):
        q = Tr[:900]; n = len(q); w = np.array([.9, 0, 0]), np.array([0, .6, .7]); V = np.concatenate([q[:, :3] - w[0], q[:, :3] + w[0], q[:, 3:] + w[0], q[:, 3:] - w[0], q[:, :3] - w[1], q[:, :3] + w[1], q[:, 3:] + w[1], q[:, 3:] - w[1]]); i = np.arange(n); F = np.concatenate([np.stack([i, i + n, i + 2 * n, i + 3 * n], 1), np.stack([i + 4 * n, i + 5 * n, i + 6 * n, i + 7 * n], 1)]); me.from_pydata(V.tolist(), [], F.tolist())
    me.materials.append(fm); tr.data = me; bpy.data.meshes.remove(old); bpy.context.view_layer.update()
    ex = f"{a.out}/tmp_{os.getpid()}.exr"; sc.render.filepath = ex; sc.cycles.seed = fid; bpy.ops.render.render(write_still=True); t1 = time.time(); ch = {k: v for p in OpenEXR.File(ex, separate_channels=True).parts for k, v in p.channels.items()}; g = lambda s: next(np.asarray(v.pixels, np.float32) for k, v in ch.items() if k.endswith(s)); rgba = np.ascontiguousarray(np.stack([g("Combined." + c) for c in "RGBA"], -1)); z = np.ascontiguousarray(next(np.asarray(v.pixels, np.float32) for k, v in ch.items() if k.endswith("Depth.Z") or k.endswith("Depth.V") or k.endswith(".Z")))
    bad = (rgba[..., 3] > 0) & (z > 1e8); z = np.where(bad, cv2.erode(z, np.ones((3, 3))), z).astype(np.float32); far = np.clip((z - 6500) / 7500, 0, 1); far = far * far * (3 - 2 * far); rgba[..., :3] = np.minimum(rgba[..., :3], 5); rgba = np.ascontiguousarray(rgba * (1 - far)[..., None]); z = np.ascontiguousarray(z)
    q = VP.params(shot, t, W, H, fid); mats = np.array([[r[:] for r in o.matrix_world[:3]] for o in SO], np.float32).reshape(-1, 12); sh = VP.shadow(q, geo, imesh, np.ascontiguousarray(mats)); lit = fx.merge_lights(L, 26); img, T = VP.render(q, rgba, z, sh, lit, fx.cull(Pf, cb)); al = np.ascontiguousarray(rgba[..., 3]); VP.splat(fx.project(St, cb, W, H), z, al, img)
    np.savez(fn, img=np.clip(img, 0, 6e4).astype(np.float16), z=np.clip(np.where(al > .5, z, 3e4), 0, 6e4).astype(np.float16)); print("%s %.2f f%d  cycles %.1f  vol %.1f" % (shot, t, fid, t1 - t0, time.time() - t1), flush=True)
jobs = []
if a.at:
    for k in a.at.split(","): n, t = k.split(":"); jobs.append((n, float(t), TL.start(n) + int(float(t) * TL.FPS), f"{a.out}/{n}_{float(t):05.2f}.npz"))
if a.frames:
    r = [int(x) for x in a.frames.split(":")]
    for f in range(*r): n, k = TL.locate(f); jobs.append((n, k / TL.FPS, f, f"{a.out}/f{f:05d}.npz"))
for n, t, f, fn in jobs:
    if not os.path.exists(fn): frame(n, t, f, fn)
