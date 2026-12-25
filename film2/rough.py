"""Grey rough cut: python rough.py ASSETS OUT --shots a,b --step N [--w 640 --spp 6]. Judges story, timing and camera only."""
import sys, os, math, time, argparse, numpy as np; D0 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D0, D0 + "/../film"]
import bpy, cv2; from mathutils import Matrix, Vector
ap = argparse.ArgumentParser(); ap.add_argument("assets"); ap.add_argument("out"); ap.add_argument("--shots"); ap.add_argument("--step", type=int, default=2); ap.add_argument("--n", type=int, default=0); ap.add_argument("--w", type=int, default=640); ap.add_argument("--spp", type=int, default=6); ap.add_argument("--threads", type=int, default=0); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); t0 = time.time()
import story as ST, actors as AC, town
cast = AC.Cast(a.assets); _W, _J = cast.joints("ilo", "stand", 1., 26); _e = cast.b["ilo"]; ST.EYE_ILO = AC.rz(math.pi) @ (_W["Head"] @ (cast.eye() - _e.J["Head"]) + _J["Head"]); cast.pair(ST.people("hands", 1.)); ST.HAND = cast.mid - ST.V(-.02, -73.9, ST.DECK); print("eye", ST.EYE_ILO.round(3), "hands", ST.HAND.round(3), flush=True); bpy.ops.wm.read_factory_settings(use_empty=True); import timeline as TL, scene as S1, gravemouth as GM
TL.state = lambda s, t: ST.state(t); sc = bpy.context.scene; link = sc.collection.objects.link
def clay(n, col, rough=.8, win=False):
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if win:                                                                   # window grid lit through the object colour
        tc, sp, oi = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeObjectInfo"); L.new(tc.outputs["Position"], sp.inputs[0]); ad = N.new("ShaderNodeMath"); L.new(sp.outputs[0], ad.inputs[0]); L.new(sp.outputs[1], ad.inputs[1]); w = None
        for src, p, d in ((ad.outputs[0], 3.1, .45), (sp.outputs[2], 3.5, .5)):
            q = N.new("ShaderNodeMath"); q.operation = "PINGPONG"; q.inputs[1].default_value = p / 2; L.new(src, q.inputs[0]); r = N.new("ShaderNodeMath"); r.operation = "GREATER_THAN"; r.inputs[1].default_value = p * d / 2; L.new(q.outputs[0], r.inputs[0])
            if w is None: w = r.outputs[0]
            else: k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; L.new(w, k.inputs[0]); L.new(r.outputs[0], k.inputs[1]); w = k.outputs[0]
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(w, mx.inputs[0]); mx.inputs[6].default_value = (*col, 1); mx.inputs[7].default_value = (.05, .06, .08, 1); L.new(mx.outputs[2], b.inputs["Base Color"]); s2 = N.new("ShaderNodeSeparateColor"); L.new(oi.outputs["Color"], s2.inputs[0]); k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; L.new(w, k.inputs[0]); L.new(s2.outputs[0], k.inputs[1]); b.inputs["Emission Color"].default_value = (1, .72, .4, 1); L.new(k.outputs[0], b.inputs["Emission Strength"])
    return m
def glow(n, col, s): m = clay(n, (0, 0, 0)); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = s; return m
Mc = dict(shop=clay("shop", (.42, .38, .34), win=True), tower=clay("tower", (.36, .38, .41), win=True), ship=clay("ship", (.6, .6, .6)), crane=clay("crane", (.55, .28, .12)), car=clay("car", (.2, .2, .22), .3), ground=clay("ground", (.23, .225, .215)), pier=clay("pier", (.34, .28, .22)), sea=clay("sea", (.05, .11, .14), .34), dust=clay("dust", (.33, .30, .27)), lamp=clay("lamp", (.1, .1, .1)), bulb=glow("bulb", (1, .7, .35), 0), fire=glow("fire", (1, .42, .12), 30), kite=clay("kite", (.75, .06, .04)), gun=clay("gun", (.055, .055, .06), .5), bone=clay("bone", (.38, .34, .27), .6))
Mc["fall"] = Mc["tower"]
def box(n, c, d, m): me = bpy.data.meshes.get("unit"); 
def cube():
    me = bpy.data.meshes.new("unit"); v = [(x, y, z) for z in (0, 1) for y in (-.5, .5) for x in (-.5, .5)]; me.from_pydata(v, [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)]); return me
CU = {k: cube() for k in Mc}; [CU[k].materials.append(m) for k, m in Mc.items()]
def put(k, x, y, z, w, d, h): o = bpy.data.objects.new(k, CU[k]); link(o); o.location = (x, y, z); o.scale = (w, d, h); return o
SEA = put("sea", 0, 3000, -.3, 12000, 6000, .3); WET = [put("lamp", sx * 4.4, y, -2.2, .53, .53, 2.1) for sx in (-1, 1) for y in range(4, 168, 8)]; put("ground", 0, -1500, -5, 6000, 3000, 8); put("pier", 0, 84, 2.4, 10, 168, .6); [put("pier", sx * 4.4, y, -4, .5, .5, 6.6) for sx in (-1, 1) for y in range(4, 168, 8)]; [put("lamp", sx * 4.8, y, 3, .07, .07, 1.05) for sx in (-1, 1) for y in range(2, 168, 3)]; [put("lamp", sx * 4.8, 84, 3 + z, .06, 168, .05) for sx in (-1, 1) for z in (.55, 1.05)]
B = []; fall = None
for b in town.layout():
    k = b["kind"]; z = 0 if k == "ship" else 3
    if k == "crane":
        for dx in (-5, 5): put("crane", b["x"] + dx, b["y"], 3, 1.4, 1.4, 40)
        put("crane", b["x"], b["y"] + 14, 42, 3, 62, 3); continue
    o = put(k, b["x"], b["y"], z, b["w"], b["d"], b["h"]); r = np.random.default_rng(b["seed"])
    if k in ("shop", "tower", "fall"): B.append((o, b, r.uniform(.4, 1.3)))
    if k == "fall": fall = (o, b)
    if k == "lamp": q = put("bulb", b["x"] - .9 * np.sign(b["x"]), b["y"], 3 + b["h"] - .1, 1.0, .3, .12)
    if k == "ship": put("ship", b["x"] - b["w"] * .2, b["y"], b["h"] * .6, b["w"] * .3, b["w"] * .16, b["h"])
G = dict(iron=Mc["gun"], wear=Mc["gun"], bone=Mc["bone"], sinew=clay("sin", (.12, .02, .015)), core=glow("core", (1, .35, .08), 1), eye=glow("eyeg", (1, .17, .03), 0), hot=glow("hotg", (1, .4, .1), 0), bore=Mc["gun"]); C = GM.build(G)
kt = bpy.data.meshes.new("k"); kt.from_pydata([(0, 0, .55), (.38, .06, .1), (0, 0, -.6), (-.38, .06, .1), (0, .02, -.6), (.05, 0, -1.6), (-.05, 0, -1.6)], [], [(0, 1, 2, 3), (4, 5, 6)]); kt.materials.append(Mc["kite"]); KO = bpy.data.objects.new("kite", kt); link(KO)
CM = {("mara", "coat"): clay("a", (.62, .16, .03)), ("mara", "trousers"): clay("b", (.05, .07, .11)), ("ilo", "coat"): clay("c", (.75, .5, .03)), ("ilo", "hood"): clay("d", (.75, .5, .03)), ("ilo", "trousers"): clay("e", (.08, .1, .14)), "boots": clay("f", (.05, .035, .03)), "skin": clay("g", (.42, .26, .18))}; hair = clay("h", (.03, .02, .015)); PO = {}
eb = bpy.data.objects.new("eyeball", None); link(eb); EY = []
for w in ("mara", "ilo"):
    for n in cast.g[w]: o = bpy.data.objects.new(w + n, bpy.data.meshes.new(w + n)); link(o); PO[w, n] = o
def setmesh(o, v, f, m): old = o.data; me = bpy.data.meshes.new(o.name); me.from_pydata(v.tolist(), [], f); me.polygons.foreach_set("use_smooth", [True] * len(f)); me.materials.append(m); o.data = me; bpy.data.meshes.remove(old)
# crowd: shared posed bodies, coloured per person
rc = np.random.default_rng(4); CC = [(.1, .12, .2, 1), (.3, .3, .3, 1), (.35, .08, .07, 1), (.08, .2, .13, 1), (.45, .4, .33, 1), (.05, .05, .06, 1)]; CL = clay("crowd", (.3, .3, .3)); _n = CL.node_tree; _o = _n.nodes.new("ShaderNodeObjectInfo"); _n.links.new(_o.outputs["Color"], _n.nodes["Principled BSDF"].inputs["Base Color"]); crowd = {}
def body(act, ph):
    if (act, ph) not in crowd:
        W, J = AC.stand(cast.b["mara"], 0, ph, 16 * (ph % 3)) if act == "stand" else cast.c["mara"][act].pose(ph / 8 * cast.c["mara"][act].L / 60); m = cast.mesh("mara", (W, J, np.eye(3), np.zeros(3))); V, F, n = [], [], 0
        for k, (v, f) in m.items(): V.append(v); F += [tuple(i + n for i in q) for q in f]; n += len(v)
        me = bpy.data.meshes.new("c"); me.from_pydata(np.vstack(V).tolist(), [], F); o = bpy.data.objects.new("c", me); link(o); d = o.modifiers.new("d", "DECIMATE"); d.ratio = .16; m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); m2.materials.append(CL); crowd[act, ph] = m2
    return crowd[act, ph]
GU = bpy.data.meshes.new("gull"); GU.from_pydata([(0, -.25, 0), (0, .25, 0), (.35, .05, .12), (.75, .12, .02), (-.35, .05, .12), (-.75, .12, .02)], [], [(0, 2, 1), (2, 3, 1), (0, 1, 4), (4, 1, 5)]); GU.materials.append(clay("gu", (.8, .8, .8))); GULL = [bpy.data.objects.new("gull", GU) for _ in range(26)]; [link(o) for o in GULL]; rg = np.random.default_rng(9); GP = rg.uniform(0, 1, (26, 5))
def gulls(shot, t):
    for i, o in enumerate(GULL):
        q = GP[i]; o.hide_render = shot not in ("city", "pier", "birds")
        if shot == "birds": k = max(t - 1.0 - .7 * q[4], 0); o.location = (-4.8, 122 + 26 * q[0], 4.2) if k == 0 else (-4.8 - (7 + 8 * q[1]) * k, 122 + 26 * q[0] - (3 + 10 * q[2]) * k, 4.2 + (3 + 3 * q[3]) * k); fl = math.sin((t + q[0]) * 26) if k else 0; o.rotation_euler = (0, 0, 2.0 + q[1]); o.scale = (1, 1, 1 + 4 * fl) if k else (.35, 1, .5)
        else: a = q[0] * 6.28 + t * (.25 + .2 * q[1]); o.location = (-30 + 60 * q[2] + 16 * math.cos(a), (10 if shot == "city" else 130) + 70 * q[3] + 16 * math.sin(a), 14 + 16 * q[4]); o.rotation_euler = (0, .3, a + 1.6); o.scale = (1, 1, 1 + 3 * math.sin((t + q[0]) * 20) * (q[1] > .4))
NC = 34; CR = [(rc.uniform(-10, 10), rc.uniform(-66, -26) if i < 24 else rc.uniform(-112, -84), rc.uniform(1.3, 5.2), rc.uniform(2.8, 4.2), int(rc.integers(6)), rc.uniform(.92, 1.08), int(rc.integers(8))) for i in range(NC)]; DAY = [(rc.uniform(-3.8, 3.8), rc.uniform(28, 150), int(rc.integers(6)), rc.choice([0, 180]), int(rc.integers(8))) for i in range(11)]; CO = [bpy.data.objects.new(f"crowd{i}", CU["dust"]) for i in range(NC)]; [link(o) for o in CO]
def do_crowd(shot, t):
    g = ST.start(shot) + t
    for i, o in enumerate(CO):
        x, y, d, sp, c, s, ph = CR[i]; o.hide_render = False
        if shot in ("city", "pier", "birds", "blackout"):
            if i >= len(DAY): o.hide_render = True; continue
            x, y, c, hd, ph = DAY[i]; dr = 1 if hd == 0 else -1; act = "walk"; y += dr * 1.1 * g if shot != "blackout" else 0; x = math.copysign(max(abs(x), 1.9), x); k = int(g * 1.1 / cast.c["mara"]["walk"].speed / (cast.c["mara"]["walk"].L / 60) * 8 + ph) % 8
            if shot == "blackout": act, k = "stand", ph
        elif shot in ("unfold", "gaze", "face", "hands", "volley", "wide", "run", "side", "tower", "dust"):
            g0 = ST.start("unfold") + d + (3.4 if i % 3 else 0); run = max(g - g0, 0); hd = 180 * ST.ss(0, .6, run) if run > 0 else 0; act = "run" if run > .3 else "stand"; y -= sp * max(run - .3, 0); k = int(run * sp / cast.c["mara"]["run"].speed / (cast.c["mara"]["run"].L / 60) * 8 + ph) % 8 if act == "run" else ph
            if abs(x) < 1.7: x += math.copysign(1.9, x)
        else: o.hide_render = True; continue
        o.data = body(act, k); o.color = CC[c]; o.location = (x, y, 3); o.rotation_euler.z = math.radians(180 - hd); o.scale = (s,) * 3
# impacts: placed to press on the two of them; flash, then growing dust
HIT = ST.hits(); w0 = ST.start("tower")
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10); sp = bpy.context.object.data; bpy.data.objects.remove(bpy.context.object); s2 = sp.copy(); sp.materials.append(Mc["fire"]); s2.materials.append(Mc["dust"]); HO = [(bpy.data.objects.new("f", sp), bpy.data.objects.new("d", s2)) for _ in HIT]; [link(o) for q in HO for o in q]
EM = [clay("white", (.62, .58, .55), .15), clay("iris", (.10, .055, .025), .1), clay("pupil", (.002, .002, .002), .05)]; s3 = sp.copy(); s3.materials.clear(); [s3.materials.append(m) for m in EM]; bm_ = [2 if p.center.normalized().y > .975 else 1 if p.center.normalized().y > .88 else 0 for p in s3.polygons]; EYES = [bpy.data.objects.new("eye_ilo", s3) for _ in range(2)]; [link(q) for q in EYES]; [setattr(q, "scale", (.0128,) * 3) for q in EYES]; s3.polygons.foreach_set("material_index", bm_)
MF = [bpy.data.objects.new("mf", sp) for _ in range(40)]; [link(o) for o in MF]
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); link(sun); sun.data.angle = math.radians(.53); sun.data.color = (1, .87, .7); sun.rotation_mode = "QUATERNION"; sun.rotation_quaternion = Vector(ST.sun_dir()).to_track_quat("Z", "Y"); fl = bpy.data.objects.new("fl", bpy.data.lights.new("fl", "POINT")); link(fl); fl.data.color = (1, .55, .25); fl.data.shadow_soft_size = 3
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; N, L = wd.node_tree.nodes, wd.node_tree.links; bg = N["Background"]; tc, sx, cr = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB"); L.new(tc.outputs["Generated"], sx.inputs[0]); L.new(sx.outputs[2], cr.inputs[0]); cr.color_ramp.elements[1].position = .45; sd = Vector(ST.sun_dir()); dt = N.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; dt.inputs[1].default_value = sd; L.new(tc.outputs["Generated"], dt.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[4].default_value = .99985, .99995, 30; L.new(dt.outputs["Value"], mr.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "ADD"; mx.inputs[0].default_value = 1; L.new(cr.outputs[0], mx.inputs[6]); L.new(mr.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], bg.inputs[0])
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); link(cam); sc.camera = cam; cam.data.clip_end = 20000; cam.data.clip_start = .04; sc.render.engine = "CYCLES"; c = sc.cycles; c.samples = a.spp; c.use_denoising = True; c.denoising_quality = "FAST"; c.max_bounces = 2; c.sample_clamp_indirect = 4; sc.render.resolution_x, sc.render.resolution_y = a.w, int(a.w * ST.H / ST.W) // 2 * 2; sc.view_settings.view_transform = "AgX"; sc.render.use_persistent_data = True
if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
def fallstate(t):
    th, om = .16, .12; dt_ = .01
    for _ in range(int(max(t, 0) / dt_)): om += 1.5 * 9.81 / 118 * math.sin(th) * dt_ * 2.2; th = min(th + om * dt_, 1.5)
    return th
def frame(shot, t, fn):
    g = ST.start(shot) + t; cg = ST.clock(shot, t); day = 1 - ST.ss(27.2, 33.0, cg); adapt = 1 + .9 * ST.ss(31.6, 34.0, cg); gulls(shot, t); low = 1.9 * ST.ss(1.8, 5, t) if shot == "birds" else 1.9 if 17 <= g < 21 else 1.9 * (1 - ST.ss(21, 25, g)) if g < 29 else 0; SEA.location.z = -.3 - low; P = ST.people(shot, t); hold = shot not in ("stop", "rise", "shadow", "eye", "blackout", "ascent", "dust") and not (shot == "found" and t < 2.5); look = ST.lerp(0, 24, ST.ss(1.5, 6, t)) if shot == "rise" else 26 if shot in ("shadow", "eye", "ascent") else 30 * ST.ss(1, 5, t) if shot == "unfold" else 18 if shot == "end" else 0; o, gap = cast.pair(P, hold, look)
    for w in o:
        for n, (v, f) in cast.mesh(w, o[w]).items(): setmesh(PO[w, n], v, f, CM.get((w, n)) or CM[n])
    W_, J_, R_, p_ = o["ilo"]; ey = cast.eye(); 
    for sx, ob in zip((1, -1), EYES): c0 = ey * [sx, 1, 1] + [0, .0115, 0]; ob.location = R_ @ (W_["Head"] @ (c0 - cast.b["ilo"].J["Head"]) + J_["Head"]) + p_; ob.rotation_euler = (0, 0, 0)
    do_crowd(shot, t); GM.pose(C, G, shot, cg); c_ = ST.where(cg); C["root"].matrix_world = Matrix.Translation((c_[0], c_[1], 0)) @ C["root"].matrix_world; k = ST.kite(shot, t); KO.hide_render = k is None
    if k is not None: KO.location = k; KO.rotation_euler = (-.5 + .3 * math.sin(g * 3), .3 * math.sin(g * 2.2), .3 * math.sin(g * 1.7))
    lamps = 3.0 if ST.start("blackout") + .3 < g < ST.start("blackout") + 1.6 and int(g * 17) % 5 else 0; G_ = Mc["bulb"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; G_.default_value = lamps * 9
    for ob, b, w in B: off = ST.start("blackout") + 1.5 + 1.7 * min(abs(b["y"]) / 700, 1) + .15 * (int(abs(b["x"]) / 90) % 3); e = w * .9 * (ST.ss(ST.start("eye"), ST.start("blackout") + .2, g) if g < off else 0); ob.color = (e, 0, 0, 1)
    th = fallstate(t + .2) if shot == "tower" else (0 if g < w0 else 1.5); fo, fb = fall; fo.matrix_world = Matrix.Translation((fb["x"] - fb["w"] / 2, fb["y"], 3)) @ Matrix.Rotation(-th, 4, "Y") @ Matrix.Translation((fb["w"] / 2, 0, 0)) @ Matrix.Diagonal((fb["w"], fb["d"], fb["h"], 1))
    li = 0; lp = (0, 0, 20)
    for (h, x, y, z, s), (f1, d1) in zip(HIT, HO):
        q = g - h; f1.hide_render = not 0 <= q < .13; R1 = s * (.6 + .62 * math.sqrt(max(q, 0))); cp = ST.basis(shot, t)[0]; mp = P["mara"][0]; d1.hide_render = not (.06 < q < 3.2 and np.linalg.norm(cp - [x, y, 3 + z]) > R1 + 5 and np.linalg.norm(mp - [x, y, 3 + z]) > R1 + 3)
        if 0 <= q < .13: f1.location = (x, y, 3 + z); f1.scale = (s * (.5 + 4 * q),) * 3; li += 3.0e4 * s * (1 - q / .14); lp = (x * .7, y, 6 + z)
        if .06 < q < 9: d1.location = (x, y, 3 + z + .8 * q); d1.scale = (R1 * (1 - ST.ss(2, 3.2, q)) + .01,) * 3
    fl.data.energy = li; fl.location = lp; fire = ST.state(g)["fire"]; mz = TL.feathers(ST.state(cg)) if fire else []; rr = np.random.default_rng(int(g * 24)); 
    for i, m in enumerate(MF):
        m.hide_render = not fire
        if fire: q = mz[int(rr.integers(len(mz)))]; p = q[0] + q[1] * q[2]; m.location = (c_[0] + p[0], c_[1] + p[1], c_[2] + p[2]); m.scale = (rr.uniform(3, 9),) * 3
    e = cr.color_ramp.elements; e[0].color = (*[ST.lerp(n_, d_, day) for d_, n_ in zip((.80, .84, .90), (.115, .165, .215))], 1); e[1].color = (*[ST.lerp(n_, d_, day) for d_, n_ in zip((.13, .27, .60), (.016, .026, .048))], 1); bg.inputs[1].default_value = ST.lerp(.62, 1.0, day) * adapt; mr.inputs[4].default_value = 40 * day; sun.data.energy = 4.6 * max(day, 0.0)
    p, r, u, f, lens = ST.basis(shot, t); cam.data.lens = lens; cam.matrix_world = Matrix(((r[0], u[0], -f[0], p[0]), (r[1], u[1], -f[1], p[1]), (r[2], u[2], -f[2], p[2]), (0, 0, 0, 1))); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); return gap
gaps = {}
for shot in (a.shots.split(",") if a.shots else ST.NAMES):
    n = ST.LEN[shot]; fr = [int((n - 1) * (i + .5) / a.n) for i in range(a.n)] if a.n else range(0, n, a.step)
    for i in fr:
        fn = f"{a.out}/r{int(ST.start(shot) * 24) + i:05d}_{shot}.png"
        if not os.path.exists(fn): gaps[shot] = np.nanmax([gaps.get(shot, 0), frame(shot, i / 24, fn)])
    print(shot, len(fr), "frames, %.0fs so far, hand gap %.3f" % (time.time() - t0, gaps.get(shot, float("nan"))), flush=True)
