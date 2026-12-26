"""Finished frames: python final.py ASSETS OUT --at shot:t,... | --frames a:b:step  [--w 1920 --spp 40]. Linear HDR + depth per frame, resumable."""
import sys, os, math, time, argparse, ctypes as ct, numpy as np; D0 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D0]; sys.path.append(D0 + "/../film")
import bpy, cv2, OpenEXR; from mathutils import Matrix, Vector
ap = argparse.ArgumentParser(); ap.add_argument("assets"); ap.add_argument("out"); ap.add_argument("--at"); ap.add_argument("--frames"); ap.add_argument("--w", type=int, default=1920); ap.add_argument("--spp", type=int, default=40); ap.add_argument("--threads", type=int, default=0); ap.add_argument("--list"); ap.add_argument("--seed", type=int, default=0, help="other noise, same picture: for measuring"); ap.add_argument("--nosun", action="store_true", help="for measuring sun against shade"); ap.add_argument("--budget", type=float, default=1e9); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); T0 = time.time(); W, H = a.w, int(a.w * 804 / 1920) // 2 * 2
import story as ST, actors as AC, wardrobe as WD, town, look as LK
cast = AC.Cast(a.assets); _W, _J = cast.joints("ilo", "stand", 1., 26); _e = cast.b["ilo"]; ST.EYE_ILO = AC.rz(math.pi) @ (_W["Head"] @ (cast.eye() - _e.J["Head"]) + _J["Head"]); cast.pair(ST.people("hands", 1.)); ST.HAND = cast.mid - ST.V(-.02, -73.9, ST.DECK)
bpy.ops.wm.read_factory_settings(use_empty=True); import timeline as TL, scene as S1, gravemouth as GM, world2 as W2; TL.state = lambda s, t: ST.state(t); from sea2 import Sea; import fx2 as FX, life as LF, wreck as WK, eye as EY, puddle as PD, face as FC, child as CH, people as PP; sc = bpy.context.scene; link = sc.collection.objects.link
# ---- volumetric engine
LIB = ct.CDLL(os.environ.get("VOL2_SO", D0 + "/vol2.so")); F3, F2, fl = ct.c_float * 3, ct.c_float * 2, ct.c_float; SW, SH = 3000, 1400
class P(ct.Structure): _fields_ = [("cam", F3), ("r", F3), ("u", F3), ("f", F3), ("tanx", fl), ("tany", fl), ("sun", F3), ("sunc", F3)] + [(n, fl) for n in ("time", "hole", "swirl", "fog", "cover", "flash")] + [("sr", F3), ("su", F3), ("smin", F2), ("smax", F2), ("amb", fl)] + [(n, ct.c_int) for n in ("w", "h", "sw", "sh", "nl", "np", "frame", "env")] + [("zen", F3), ("hor", F3), ("am", F3)] + [(n, fl) for n in ("glow", "disc", "dsmin", "veil", "rveil", "cx", "cy", "basez")]
fp = lambda x: None if x is None else x.ctypes.data_as(ct.c_void_p)
def params(shot, t, w, h, fid, env=False):
    q = P(); L = LK.look(shot, t); p, r, u, f, lens = ST.basis(shot, t); q.cam, q.r, q.u, q.f = F3(*p), F3(*r), F3(*u), F3(*f); q.tanx = 18 / lens; q.tany = q.tanx * h / w; s = ST.sun_dir(); q.sun, q.sunc = F3(*s), F3(*L["sunc"]); sr = np.cross([0, 0, 1.], s); sr /= np.linalg.norm(sr); su = np.cross(s, sr); q.sr, q.su = F3(*sr), F3(*su); q.smin, q.smax = F2(-450, -330), F2(450, 640); q.sw, q.sh = SW, SH; q.time = ST.clock(shot, t); q.swirl = .4 + .02 * q.time; q.zen, q.hor, q.am = F3(*L["zen"]), F3(*L["hor"]), F3(*L["am"]); c = ST.where(ST.clock(shot, t)); q.cx, q.cy, q.basez, q.dsmin = c[0], c[1], 170, .12; q.w, q.h, q.frame, q.env = w, h, fid, int(env)
    for k in ("fog", "cover", "amb", "glow", "disc", "veil", "rveil"): setattr(q, k, float(L[k]))
    return q, L
def vol(q, rgba, z, sh, lights, puffs): o, tr = np.zeros((q.h, q.w, 3), "f4"), np.zeros((q.h, q.w), "f4"); lights = np.ascontiguousarray(lights, "f4").reshape(-1, 7); puffs = np.ascontiguousarray(puffs, "f4").reshape(-1, 10); q.nl, q.np = len(lights), len(puffs); LIB.render_vol(ct.byref(q), fp(rgba), fp(z), fp(sh), fp(lights), fp(puffs), fp(o), fp(tr)); return o, tr
_CO = {}
def collar(w):
    """how far each point of the coat moves so the collar lies on the neck: measured against the throat all the way round, high at the nape and low under the chin"""
    if w not in _CO:
        r = cast.g[w]["coat"][0]; jn = cast.b[w].J["Neck"]; m = w == "mara"; q = (r - jn) * [1, 1, 0]; d = np.linalg.norm(q, axis=1); an = np.degrees(np.abs(np.arctan2(q[:, 0], -q[:, 1]))); hz = r[:, 2] - jn[2]; A = [0, 25, 48, 70, 90, 120, 180]
        rad = np.interp(an, A, [.104, .103, .098, .090, .083, .068, .054] if m else [.088, .087, .086, .084, .080, .070, .058]); top = np.interp(an, A, [-.034, -.030, -.014, .006, .018, .026, .030] if m else [-.022, -.020, -.006, .012, .022, .030, .032])
        up = np.clip((hz + .070) / .055, 0, 1); up = up * up * (3 - 2 * up); near = 1 - np.clip((d - np.interp(an, A, [.19, .19, .17, .125, .110, .105, .11])) / .05, 0, 1); near[an < 50] = 1. * (d[an < 50] < .23); f = (up * near)[:, None]
        nd = np.minimum(d, rad + np.maximum(-.02 - hz, 0) * .35); dl = q / (d + 1e-9)[:, None] * (nd - d)[:, None]; sq = np.minimum(hz, top - .010 * (1 - np.clip((hz + .02) / .055, 0, 1))); dl[:, 2] += sq - hz; _CO[w] = dl * f
    return _CO[w]
_TH = {}
def throat(w):
    """the body's own neck draws in under the acting head's neck, and everything above the collar bone line of it goes away"""
    if w not in _TH:
        r = cast.g[w]["skin"][0]; jn = cast.b[w].J["Neck"]; hz = r[:, 2] - jn[2]; c = np.array([jn[0], jn[1] - .031, 0]); q = (r - c) * [1, 1, 0]; near = np.linalg.norm(q, axis=1) < .17; top = (cast.g[w]["skin"][2][:, PP.BONES.index("Head")] > .5) | (near & (hz > .0)); k = np.clip((hz + .065) / .055, 0, 1); k = k * k * (3 - 2 * k); _TH[w] = (-q * (.26 * k * near * (np.linalg.norm(q, axis=1) < .125))[:, None], top)
    return _TH[w]
# ---- scene
_, cam, sun = S1.setup(a.spp, W, H); sc = bpy.context.scene; link = sc.collection.objects.link; cam.data.clip_start = .03; sun.data.angle = math.radians(.53); sun.rotation_quaternion = Vector(ST.sun_dir()).to_track_quat("Z", "Y"); c_ = sc.cycles; c_.max_bounces = 6; c_.diffuse_bounces = 3; c_.transparent_max_bounces = 8; c_.sample_clamp_indirect = 5; c_.adaptive_threshold = .015
try: c_.denoising_quality = "HIGH"
except Exception: pass
if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
G2, BLD, CARS = W2.build(); G = GM.materials(); C = GM.build(G); sea = Sea(); BOATS = LF.harbour(G2); GULLS = LF.Gulls(); CROWD = LF.Crowd(cast, a.assets); FO = next(o for o, b in BLD if b["kind"] == "fall"); ROAD = next(o for o in bpy.data.objects if o.name == "road"); FX.choose_towers(BLD); BASE = {i: BLD[i][0].matrix_world.copy() for i in FX.TOP}; WR = WK.Wreck(G2, FO); LAMP = WK.Lamps(); PUD = PD.Puddle(); EYE = EY.EyeRig(a.assets); FACE = FC.FaceRig(a.assets); KID = CH.ChildRig(a.assets); RIDE = ("pier", "hands", "volley", "run", "side", "tower", "dust", "found"); MEYE = np.array([0, .115, 1.527]); EM = []
for _o in sorted((o for o in bpy.data.objects if o.name.split('.')[0] == 'eye' and o.type == 'MESH'), key=lambda o: o.name): _m = G['eye'].copy(); _o.data = _o.data.copy(); _o.data.materials.clear(); _o.data.materials.append(_m); EM.append(_m)
for _o in [o for o in bpy.data.objects if o.name.split(".")[0] == "eye" and o.type == "MESH" and abs(o.location.x) > 17]: _o.location = (_o.location.x + math.copysign(3.5, _o.location.x), _o.location.y - 5, _o.location.z + 2)      # the rear pair sat behind the brow: from the front only two eyes could be seen
for _s in (1, -1):                                                           # dried jaw muscle fills the gap behind the cheek, so no sky shows through the skull
    _e = S1.MB(); _e.lathe([(math.sin(q_), -math.cos(q_), 0) for q_ in np.linspace(.001, 3.14, 16)], 26); _e = _e.obj("temple", [G["sinew"]], 0, 60); _e.parent = C["head"]; _e.location = (_s * 29, -15, 1); _e.scale = (9.5, 17, 14)
def slit_eye(m):
    """a burning iris with a slit, not a light bulb"""
    N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; n = lambda t, **k: [N.new(t)] + [None] * 0
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeVectorMath"); nz.operation = "NORMALIZE"; K.new(tc.outputs["Object"], nz.inputs[0]); sp = N.new("ShaderNodeSeparateXYZ"); K.new(nz.outputs[0], sp.inputs[0])
    def M(op, a, c=None): q = N.new("ShaderNodeMath"); q.operation = op; [K.new(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v) for i, v in enumerate((a, c)) if v is not None]; return q.outputs[0]
    ang = M("ARCCOSINE", M("MULTIPLY", sp.outputs[1], -1.)); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 5.; no.inputs["Detail"].default_value = 7; vm = N.new("ShaderNodeMapping"); vm.inputs["Scale"].default_value = (2.2, .4, 1.); K.new(nz.outputs[0], vm.inputs[0]); K.new(vm.outputs[0], no.inputs["Vector"]); slit = M("ADD", M("MULTIPLY", M("ABSOLUTE", sp.outputs[0]), 1.), M("MULTIPLY", M("POWER", M("ABSOLUTE", sp.outputs[2]), 2.), .32)); r = N.new("ShaderNodeValToRGB"); K.new(slit, r.inputs[0]); E = r.color_ramp.elements; E[0].position, E[0].color = .085, (.0, .0, .0, 1); E[1].position, E[1].color = .125, (1, 1, 1, 1); rr = N.new("ShaderNodeValToRGB"); K.new(M("DIVIDE", ang, 1.6), rr.inputs[0]); E = rr.color_ramp.elements; E[0].position, E[0].color = 0., (1., .62, .16, 1); E[1].position, E[1].color = 1., (.06, .004, .0, 1); q = E.new(.38); q.color = (1., .26, .03, 1); q = E.new(.60); q.color = (.35, .035, .003, 1); mx = N.new("ShaderNodeVectorMath"); mx.operation = "MULTIPLY"; K.new(r.outputs[0], mx.inputs[0]); K.new(rr.outputs[0], mx.inputs[1]); m2 = N.new("ShaderNodeVectorMath"); m2.operation = "SCALE"; K.new(mx.outputs[0], m2.inputs[0]); K.new(M("ADD", M("MULTIPLY", M("POWER", no.outputs[0], 2.6), 5.), .22), m2.inputs["Scale"]); K.new(m2.outputs[0], b.inputs["Emission Color"]); b.inputs["Base Color"].default_value = (.01, .006, .004, 1); b.inputs["Roughness"].default_value = .12
for _m in EM: slit_eye(_m)
def eyelids(shot, up_, lo_):
    """a lid of old hide and bone over each ball, grown into the skull. On the way up the eyes are still shut, with a smouldering crack; in the last shot they look at us, half open"""
    from mathutils import noise as MN
    L_ = []; nb, na = 150, 300
    for k, o in enumerate(o for o in bpy.data.objects if o.name.split(".")[0] == "eye" and o.type == "MESH"):
        q = max(o.dimensions) / 2; sx = math.copysign(1, o.location.x); ax = np.array([sx * .80, -.60, .05] if shot == "ascent" else [sx * .34, -.92, -.16]); ax /= np.linalg.norm(ax); up = np.array([sx * (-.16 if shot == "ascent" else -.42), .0, 1.]); up -= ax * (up @ ax); up /= np.linalg.norm(up); h = np.cross(ax, up); r_ = np.random.default_rng(40 + k); ph = r_.uniform(0, 6.28, 8); V = []; psi0 = .66; flat_ = .62
        for i in range(nb):
            b = math.pi * (.008 + .984 * i / (nb - 1)); sb = math.sin(b); wob = .016 * math.sin(3.1 * b + ph[0]) + .008 * math.sin(7.3 * b + ph[1]); tp = max(1 - (math.cos(b) / .80) ** 2, 0) ** .85; a0, a1 = up_ * tp + wob * sb ** 2 + .002, lo_ * tp - wob * sb ** 2 + .002
            for j in range(na):
                v = .5 - .5 * math.cos(math.pi * j / (na - 1)); al = a0 + (2 * math.pi - a0 - a1) * v; s_ = min(al - a0, 2 * math.pi - a1 - al); low = al > math.pi; n = math.cos(b) * h + sb * (math.cos(al) * ax + math.sin(al) * up); c_ = float(np.clip(n @ ax, -1, 1)); psi = math.acos(c_); e = n - ax * c_; e /= max(np.linalg.norm(e), 1e-6); th = math.atan2(e @ up, e @ h)
                fold = (math.sin(s_ * 21 + 1.9 * math.sin(b * 2.3 + ph[2 + low]) + ph[4]) + .5 * math.sin(s_ * 47 + 3 * math.sin(b * 3.1 + ph[3]))) * math.exp(-s_ / .75); R = q * (1.075 + .060 * math.exp(-(s_ / .08) ** 2) + .045 * fold * sb - .075 * math.exp(-s_ / .022))
                x = max(psi - psi0, 0) / (math.pi - psi0); brow = max(math.sin(th + .25), 0) ** 1.5; crease = .075 * math.sin(th * 9 + 2.2 * math.sin(th * 2 + ph[5]) + 7 * x) * math.sin(min(x * 7, math.pi / 2)) * math.exp(-x * 1.6) + .06 * math.sin(th * 4 + ph[6] + 11 * x) * min(x * 4, 1)
                if psi > psi0: p_ = ax * R * (math.cos(psi0) - .95 * x ** 1.25 - 2.6 * x ** 2.6 + (.62 * brow + .16) * math.sin(min(x * 4.2, math.pi)) + crease) + e * R * (math.sin(psi0) + (2.05 + .55 * brow + .22 * math.sin(th * 3 + ph[1]) + .13 * math.sin(th * 5 + ph[2])) * x)      # leaves the ball and runs out into the bone, heavier above: a brow
                else: p_ = n * R
                z_ = MN.fractal(Vector((p_ / q * 2.6 + ph[7]).tolist()), .8, 2.1, 5); p_ = p_ + n * q * .055 * z_ * min(s_ * 8, 1); V.append(p_ - ax * (p_ @ ax) * (1 - flat_))
        F = [(i * na + j, i * na + j + 1, (i + 1) * na + j + 1, (i + 1) * na + j) for i in range(nb - 1) for j in range(na - 1)]; me = bpy.data.meshes.new("eyelid"); me.from_pydata([tuple(map(float, p)) for p in V], [], F); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.materials.append(G["bone"]); l_ = bpy.data.objects.new("eyelid", me); link(l_); l_.parent = o.parent; l_.location = o.location; l_.hide_render = True
        R_ = np.stack([-h, -ax, up], 1); A = R_ @ np.diag([1, flat_, 1]); m0 = o.matrix_basis.copy(); m1 = m0.copy(); sh = np.array(o.location) + ax * q * .22                                                    # iris towards the crack, the ball as flat as its lid
        for a_ in range(3):
            for b_ in range(3): m1[a_][b_] = float(A[a_, b_])
            m1[a_][3] = float(sh[a_])
        l_.location = Vector(sh.tolist()); L_.append((shot, l_, o, m0, m1))
    return L_
LIDS = eyelids("ascent", .105, .060) + eyelids("end", .34, .26)
def four_eyes(g):
    """they open one after another, each with a hard strike of light"""
    z = ST.start('gaze')
    for k, m in enumerate(EM): q = g - (z + .75 + .46 * k); GM.emi(m, 4.6 * ((.085 + .025 * math.sin(g * 2.3 + k) if g < ST.start("unfold") else .028) * ST.ss(37, 40, g) + (0 if q < 0 else 1 + 2.2 * math.exp(-q * 7))) * (1 + 2.5 * ST.ss(ST.start("end") + 1.0, ST.start("end") + 3.2, g)))
_c = 28.; GM.pose(C, G, "rise", _c); bpy.context.view_layer.update(); _r = np.array(C["root"].matrix_world.translation); _E = []
for _o in bpy.data.objects:
    _p = _o
    while _p.parent: _p = _p.parent
    if _p == C["root"] and _o.type == "MESH" and len(_o.data.vertices) > 20: _v = np.array([_o.matrix_world @ _o.data.vertices[int(i)].co for i in np.linspace(0, len(_o.data.vertices) - 1, 14)]); _E.append(_v - _r)
FX.EMIT = np.concatenate(_E); FX.EMIT = FX.EMIT[FX.EMIT[:, 2] > 10]; print("water emitters", len(FX.EMIT), "z range", FX.EMIT[:, 2].min().round(), FX.EMIT[:, 2].max().round(), "tower pieces", len(WR.T), "debris", len(WR.D), flush=True)
BTOP = {w: float(cast.g[w]["boots"][0][:, 2].max()) for w in ("mara", "ilo")}
def cloth_mat(name, col, rough, kind):
    m = W2.NT(name); at = m.n("ShaderNodeAttribute", attribute_name="rest").outputs["Vector"]; N, L = m.t.nodes, m.t.links; dirt = m.ramp(m.noise(at, 5, 6, .65), [(.48, 0.), (.72, 1.)]); f = m.noise(at, 60, 3); c = m.mix(m.math("MULTIPLY", dirt, .7), col, tuple(x * .5 for x in col)); c = m.mix(.35, c, m.ramp(f, [(.3, .55), (.7, 1.)]), "MULTIPLY")
    if kind == "hivis":
        sp = m.n("ShaderNodeSeparateXYZ"); L.new(at, sp.inputs[0])
        for lo in (.86, 1.02): k = m.n("ShaderNodeMath", operation="COMPARE"); L.new(sp.outputs[2], k.inputs[0]); k.inputs[1].default_value = lo; k.inputs[2].default_value = .024; c = m.mix(k.outputs[0], c, m.mix(f, (.40, .41, .40), (.56, .57, .56)))
    tail = None
    if kind in ("hivis", "rain"):                                             # how a real coat is put together: placket, snaps or zip, pocket flaps, stitched hem
        q_ = m.n("ShaderNodeSeparateXYZ"); L.new(at, q_.inputs[0]); X, Y, Z = q_.outputs; A = lambda op, a, b=None: m.math(op, a, b) if b is not None else m.math(op, a); front = A("LESS_THAN", Y, -.02); ax = A("ABSOLUTE", X); ln = lambda v, at_, w: A("LESS_THAN", A("ABSOLUTE", A("SUBTRACT", v, at_)), w); rg = lambda v, lo, hi: A("MULTIPLY", A("GREATER_THAN", v, lo), A("LESS_THAN", v, hi)); mul = lambda *v: __import__("functools").reduce(lambda p, q: A("MULTIPLY", p, q), v); mx = lambda *v: __import__("functools").reduce(lambda p, q: A("MAXIMUM", p, q), v)
        rain = kind == "rain"; hem, pz, ph, px0, px1 = (.485, .655, .030, .050, .125) if rain else (.782, .832, .030, .060, .150); seam = mul(front, ln(X, .021, .0011)); seam = mx(seam, mul(front, ln(Z, pz, .0012), rg(ax, px0, px1)), mul(front, ln(Z, A("ADD", pz - ph, A("MULTIPLY", A("ABSOLUTE", A("SUBTRACT", ax, (px0 + px1) / 2)), -.10)), .0014), rg(ax, px0, px1)), mul(front, mx(ln(ax, px0, .0011), ln(ax, px1, .0011)), rg(Z, pz - ph, pz)), mul(ln(Z, hem + .016, .0008), A("LESS_THAN", ax, .24)))
        if rain: u_ = A("SUBTRACT", A("FRACT", A("DIVIDE", Z, .082)), .5); r_ = A("SQRT", A("ADD", A("POWER", A("MULTIPLY", u_, .082), 2.), A("POWER", A("SUBTRACT", X, .004), 2.))); snap = mul(front, A("LESS_THAN", r_, .0062)); c = m.mix(A("MULTIPLY", snap, .85), c, (.30, .22, .06)); tail = A("SUBTRACT", A("MULTIPLY", snap, 1.6), A("MULTIPLY", seam, 1.5))
        else: zp = mul(front, A("LESS_THAN", ax, .0030)); tth = A("GREATER_THAN", A("FRACT", A("DIVIDE", Z, .0021)), .5); c = m.mix(A("MULTIPLY", zp, .9), c, m.mix(tth, (.03, .03, .032), (.22, .21, .20))); back = A("GREATER_THAN", Y, .0); yk = A("ADD", 1.335, A("MULTIPLY", ax, .10)); seam = mx(seam, mul(back, ln(Z, yk, .0012), A("LESS_THAN", ax, .19)), mul(back, ln(X, .0, .0011), rg(Z, .80, yk)), mul(A("LESS_THAN", ax, .24), mx(*[ln(Z, z_, .0009) for z_ in (.834, .886, .994, 1.046)]))); tail = A("SUBTRACT", A("MULTIPLY", zp, .8), A("MULTIPLY", seam, 1.5))
        c = m.mix(A("MULTIPLY", seam, .55), c, tuple(x * .28 for x in col))
    if kind != "skin":                                                        # threads, slubs, rubbed ridges and dirty dips in the colour itself, so they stay visible in the shade too
        ri_ = lambda sc_, d_: m.math("POWER", m.math("SUBTRACT", 1., m.math("ABSOLUTE", m.math("SUBTRACT", m.math("MULTIPLY", m.noise(at, sc_, d_, .55), 2.), 1.))), 5.); k_ = dict(rain=(.22, .34, .06), hivis=(.34, .46, .10)).get(kind, (.44, .50, .16)); st = m.n("ShaderNodeMapping"); st.inputs["Scale"].default_value = (1., 1., .22); L.new(at, st.inputs[0]); s2 = m.n("ShaderNodeMapping"); s2.inputs["Scale"].default_value = (.22, .22, 1.); L.new(at, s2.inputs[0]); slub = m.math("MULTIPLY", m.math("ADD", m.noise(st.outputs[0], 1150, 3, .6), m.noise(s2.outputs[0], 1150, 3, .6)), .5)
        c = m.mix(k_[0], c, m.ramp(slub, [(.34, .62), (.66, 1.28)]), "MULTIPLY"); c = m.mix(m.math("MULTIPLY", m.math("MAXIMUM", ri_(23, 3), m.math("MULTIPLY", ri_(48, 3), .7)), k_[1]), c, m.mix(.60, c, (0, 0, 0))); wear = m.math("MULTIPLY", m.ramp(m.noise(at, 11, 5, .55), [(.42, 0.), (.74, 1.)]), k_[2]); c = m.mix(wear, c, m.mix(.30, c, (.62, .58, .52)))
    if name in ("mb", "ib"):                                                  # boots: a rubber sole with a welt above it, and a rim at the top of the child's
        sz_ = m.n("ShaderNodeSeparateXYZ"); L.new(at, sz_.inputs[0]); z_ = m.math("ADD", sz_.outputs[2], m.math("MULTIPLY", m.math("SUBTRACT", m.noise(at, 40, 2), .5), .003)); kid_ = name == "ib"; c = m.mix(m.math("LESS_THAN", z_, .012), c, m.mix(m.noise(at, 90, 5), (.20, .17, .13), (.36, .32, .26)) if kid_ else (.011, .010, .010)); c = m.mix(m.math("LESS_THAN", m.math("ABSOLUTE", m.math("SUBTRACT", z_, .0145)), .0022), c, (.012, .008, .007))
        if kid_: c = m.mix(m.math("GREATER_THAN", sz_.outputs[2], BTOP["ilo"] - .017), c, (.30, .27, .22))
    if kind == "skin":                                                        # hands seen from a metre away: creases at the joints, blood in the tips, nails
        A = lambda op, a, b=None: m.math(op, a, b) if b is not None else m.math(op, a); at_ = lambda k_: m.n("ShaderNodeAttribute", attribute_name=k_).outputs["Fac"]; al, mi, pl = at_("along"), at_("mine"), at_("plate"); nail = A("GREATER_THAN", pl, -2.); wob = A("MULTIPLY", A("SUBTRACT", m.noise(at, 260, 3), .5), .034); al = A("ADD", al, wob); near = lambda c_, s_: A("POWER", 2.718, A("MULTIPLY", -1., A("POWER", A("DIVIDE", A("SUBTRACT", al, c_), s_), 2.))); jt = A("ADD", near(.46, .052), A("ADD", near(.74, .034), near(.02, .055))); lines = A("POWER", A("ABSOLUTE", A("SINE", A("MULTIPLY", al, 3.1416 / .0165))), 2.6); cre = A("MULTIPLY", A("MULTIPLY", A("MULTIPLY", jt, mi), m.ramp(al, [(.24, 0.), (.32, 1.)])), A("SUBTRACT", 1., lines)); tip = A("MULTIPLY", mi, m.ramp(al, [(.70, 0.), (.95, 1.)])); c = m.mix(A("MULTIPLY", A("ADD", A("MULTIPLY", tip, .50), A("MULTIPLY", A("MULTIPLY", jt, mi), .34)), 1.), c, (.50, .195, .125)); c = m.mix(A("MULTIPLY", cre, .30), c, (.16, .070, .045)); c = m.mix(A("MULTIPLY", m.ramp(m.noise(at, 150, 5, .7), [(.42, 0.), (.70, 1.)]), .22), c, (.34, .150, .095)); nc = m.mix(m.ramp(A("ADD", A("MULTIPLY", pl, .5), .5), [(.80, 0.), (.86, 1.)]), m.mix(m.ramp(A("ADD", A("MULTIPLY", pl, .5), .5), [(.0, 1.), (.22, 0.)]), (.56, .315, .245), (.64, .42, .345)), (.60, .52, .42)); nc = m.mix(A("MULTIPLY", m.ramp(m.noise(at, 700, 4), [(.45, 0.), (.65, 1.)]), .35), nc, (.22, .14, .09)); c = m.mix(nail, c, nc); po = m.n("ShaderNodeTexVoronoi"); po.inputs["Scale"].default_value = 980; m.l(at, po.inputs["Vector"]); skin_h = A("ADD", A("MULTIPLY", cre, -2.4), A("ADD", A("MULTIPLY", m.ramp(po.outputs[0], [(0, 0.), (.42, 1.)]), .42), A("MULTIPLY", m.noise(at, 90, 6, .66), 1.1))); L.new(m.math("SUBTRACT", A("ADD", .40, A("MULTIPLY", m.noise(at, 60, 5), .22)), A("MULTIPLY", nail, .24)), m.b.inputs["Roughness"])
    L.new(c, m.b.inputs["Base Color"]); m.b.inputs["Roughness"].default_value = rough; wv = m.n("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 260; L.new(at, wv.inputs["Vector"]); bh = m.math("ADD", m.math("MULTIPLY", wv.outputs[1], .10 if kind != "rain" else 0.), m.noise(at, 380 if kind != "skin" else 240, 3)); bh = m.math("ADD", bh, tail) if tail is not None else bh
    if kind != "skin":                                                        # creases: cloth that has been worn, rained on and slept in
        rid = lambda sc_, d_: m.math("POWER", m.math("SUBTRACT", 1., m.math("ABSOLUTE", m.math("SUBTRACT", m.math("MULTIPLY", m.noise(at, sc_, d_, .55), 2.), 1.))), 3.); k_ = dict(rain=(2.6, 1.1), hivis=(3.4, 1.5)).get(kind, (2.8, 1.2)); bh = m.math("ADD", bh, m.math("ADD", m.math("MULTIPLY", rid(9, 2), k_[0]), m.math("MULTIPLY", rid(23, 3), k_[1])))
        if kind == "rain": L.new(m.math("ADD", rough + .10, m.math("MULTIPLY", m.noise(at, 34, 5, .65), .34)), m.b.inputs["Roughness"]); m.b.inputs["Specular IOR Level"].default_value = .26
    if kind == "rain": bh = m.math("ADD", m.math("MULTIPLY", bh, .42), m.math("ADD", m.math("MULTIPLY", rid(4.6, 2), 1.7), m.math("MULTIPLY", rid(13, 2), 1.1)))      # stiff wet rubber: broad folds with sharp ridges
    if kind == "hivis": st_ = m.n("ShaderNodeMapping"); st_.inputs["Scale"].default_value = (1., 1., .55); L.new(at, st_.inputs[0]); r2_ = lambda sc_, d_: m.math("POWER", m.math("SUBTRACT", 1., m.math("ABSOLUTE", m.math("SUBTRACT", m.math("MULTIPLY", m.noise(st_.outputs[0], sc_, d_, .5), 2.), 1.))), 3.); fo_ = m.math("ADD", m.math("MULTIPLY", r2_(6.5, 2), 1.6), m.math("MULTIPLY", r2_(15, 2), .9)); bh = m.math("ADD", m.math("MULTIPLY", bh, .40), fo_); c = m.mix(m.math("MULTIPLY", m.ramp(m.math("MULTIPLY", fo_, .5), [(.27, 1.), (.75, 0.)]), .30), c, m.mix(.62, c, (0, 0, 0))); L.new(c, m.b.inputs["Base Color"])      # heavy work cloth: long folds, darker where it dips
    m.bump(bh, *((.42, .0042) if kind == "rain" else (.40, .0036) if kind == "hivis" else (.22, .0015))) if kind != "skin" else m.bump(A("MULTIPLY", skin_h, A("SUBTRACT", 1., nail)), .75, .00042)
    if kind == "skin": m.b.inputs["Subsurface Weight"].default_value = .12; m.b.inputs["Subsurface Radius"].default_value = (.012, .004, .002)
    if kind == "rain": m.b.inputs["Coat Weight"].default_value = .35; m.b.inputs["Coat Roughness"].default_value = .22; tr = m.n("ShaderNodeBsdfTranslucent"); L.new(c, tr.inputs[0]); ms = m.n("ShaderNodeMixShader"); ms.inputs[0].default_value = .30; out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); L.new(m.b.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0])
    return m.mat
YEL = (.78, .46, .022); PM = {("mara", "coat"): cloth_mat("mj", (.50, .135, .028), .82, "hivis"), ("mara", "trousers"): cloth_mat("mt", (.030, .045, .080), .88, "c"), ("mara", "boots"): cloth_mat("mb", (.045, .028, .018), .55, "c"), ("mara", "skin"): cloth_mat("ms", (.42, .235, .15), .46, "skin"), ("ilo", "coat"): cloth_mat("ic", YEL, .36, "rain"), ("ilo", "hood"): cloth_mat("ih", YEL, .36, "rain"), ("ilo", "trousers"): cloth_mat("it", (.06, .08, .12), .88, "c"), ("ilo", "boots"): cloth_mat("ib", (.12, .025, .02), .28, "c"), ("ilo", "skin"): cloth_mat("is", (.45, .26, .17), .46, "skin")}; PO, CLOTH = {}, {}
for w in ("mara", "ilo"):
    for n, (v, f, wt, pin) in cast.g[w].items():
        me = bpy.data.meshes.new(w + n); me.from_pydata(v.tolist(), [], f); at = me.attributes.new("rest", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", v.astype("f4").ravel()); [me.attributes.new(k_, "FLOAT", "POINT").data.foreach_set("value", x_.astype("f4")) for k_, x_ in (cast.mark[w].items() if n == "skin" else ())]; me.polygons.foreach_set("use_smooth", [True] * len(f)); me.materials.append(PM[w, n]); o = bpy.data.objects.new(w + n, me); link(o); PO[w, n] = o
        if n in ("coat", "trousers", "hood"): s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .004; s.offset = -1
        u = o.modifiers.new("u", "SUBSURF"); u.levels = u.render_levels = 1
HAIR = WD.hair(cast.b["mara"])[0]; hc = bpy.data.hair_curves.new("hair"); hc.add_curves([HAIR.shape[1]] * len(HAIR)); ra = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT"); ra.data.foreach_set("value", np.tile(np.linspace(1, .35, HAIR.shape[1]) * .00006, len(HAIR)).astype("f4")); hm = bpy.data.materials.new("hair"); hm.use_nodes = True; hb = hm.node_tree.nodes.new("ShaderNodeBsdfHairPrincipled"); hb.parametrization = "MELANIN"; hb.inputs["Melanin"].default_value = .86; hb.inputs["Melanin Redness"].default_value = .45; hb.inputs["Roughness"].default_value = .32; hm.node_tree.links.new(hb.outputs[0], hm.node_tree.nodes["Material Output"].inputs[0]); hc.materials.append(hm); HO = bpy.data.objects.new("hair", hc); link(HO)
def cloth(shot, who):
    fn = f"{a.assets}/cloth/{shot}_{who}.npz"
    if (shot, who) not in CLOTH: CLOTH.clear() if len(CLOTH) > 3 else None; CLOTH[shot, who] = dict(np.load(fn)) if os.path.exists(fn) else None
    return CLOTH[shot, who]
TUCK = {}
for w in ("mara", "ilo"):
    br, tr_ = cast.g[w]["boots"][0], cast.g[w]["trousers"][0]; TUCK[w] = [(np.flatnonzero((br[:, 0] * sg > 0) & (br[:, 2] > BTOP[w] - .022)), np.flatnonzero((br[:, 0] * sg > 0) & (abs(br[:, 2] - BTOP[w] + .055) < .012)), np.flatnonzero((tr_[:, 0] * sg > 0) & (tr_[:, 2] < BTOP[w] + .055))) for sg in (-1, 1)]
def tuck(w, tv, bv):
    """trouser legs go inside the boots: near and below the rim they are never wider than the boot"""
    tv, bv = np.array(tv, float), np.array(bv, float); rz = cast.g[w]["trousers"][0][:, 2]
    for top_, low_, ti in TUCK[w]:
        c = bv[top_].mean(0); n = c - bv[low_].mean(0); n /= np.linalg.norm(n); q = bv[top_] - c; q -= np.outer(q @ n, n); rr = np.linalg.norm(q, axis=1).mean(); d = tv[ti] - c; h = np.outer(d @ n, n); rad = d - h; R = np.linalg.norm(rad, axis=1); k = 1 - np.clip((rz[ti] - BTOP[w] - .004) / .050, 0, 1); k = k * k * (3 - 2 * k); lim = np.minimum(1, rr * .84 / np.maximum(R, 1e-6)); tv[ti] = c + h + rad * ((1 - k) + k * lim)[:, None]
        e = bv[top_] - c; e -= np.outer(e @ n, n); bv[top_] += e * .07                                                          # the rim stands off the leg a little
    return tv, bv
def place(shot, t):
    p = ST.people(shot, t); o, gap = cast.pair(p, ST.hold(shot, t), ST.look(shot, t), ST.tight(shot, t), shot in ("city", "pier", "birds", "stop")); i = int(round(t * 24))
    for w in o:
        m = cast.mesh(w, o[w]); cc = cloth(shot, w); boot_ = None
        for n, (v, f) in sorted(m.items(), key=lambda q_: q_[0] == "boots"):
            if n == "skin" and (shot in RIDE or shot == "face" and w == "mara"): b_ = cast.b[w]; nk_, hm_ = throat(w); W_, J_, R_, q_ = o[w]; v = v + nk_ @ (R_ @ W_["Neck"]).T; v[hm_] = R_ @ (W_["Head"] @ np.array([0, .02, .035]) + J_["Head"]) + q_                # the acting head takes over from the scanned one
            if cc is not None and n in cc: L_ = len(cc[n]) - 1; k = min(int(t * 24 + 1e-6), L_); k2 = min(k + 1, L_); e_ = min(max(t * 24 - k, 0), 1); v = (cc[n][k] / 16000. + cc["p"][k]) * (1 - e_) + (cc[n][k2] / 16000. + cc["p"][k2]) * e_
            if n == "coat":                                                   # the collar closes round the neck
                v = v + collar(w) @ (o[w][2] @ o[w][0]["Neck"]).T
            if n == "trousers": v, boot_ = tuck(w, v, m["boots"][0])
            if n == "boots" and boot_ is not None: v = boot_
            v = v + [0, 0, .024]; me = PO[w, n].data; me.vertices.foreach_set("co", v.astype("f4").ravel()); me.update()
    W_, J_, R_, q = o["mara"]; X = ((HAIR - cast.b["mara"].J["Head"]) @ W_["Head"].T + J_["Head"]) @ R_.T + q + [0, 0, .024]; hc.position_data.foreach_set("vector", X.astype("f4").ravel()); hc.update_tag(); return o
kt = bpy.data.meshes.new("k"); n = 9; V, F = [], []
for i in range(n):
    for j in range(n): u, v = i / (n - 1) * 2 - 1, j / (n - 1) * 2 - 1; x, z = (u - v) * .19, (u + v) * .29; V.append((x, .05 * (abs(x) / .38) - .035 * math.exp(-(x * x + z * z) * 12), z + .02))
F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]; kt.from_pydata(V, [], F); km = W2.NT("kite"); kv = km.coord(); kx = km.n("ShaderNodeSeparateXYZ"); km.l(kv, kx.inputs[0]); ax = km.math("ABSOLUTE", kx.outputs[0]); spar = km.math("MAXIMUM", km.math("LESS_THAN", ax, .007), km.math("LESS_THAN", km.math("ABSOLUTE", km.math("ADD", kx.outputs[2], -.045)), .006)); hem = km.math("GREATER_THAN", km.math("ADD", km.math("DIVIDE", ax, .38), km.math("DIVIDE", km.math("ABSOLUTE", km.math("ADD", kx.outputs[2], -.02)), .58)), .955); cr = km.noise(kv, 5.5, 7, .68); patch = km.math("GREATER_THAN", km.math("MULTIPLY", kx.outputs[0], 1.), .0); kc = km.mix(km.ramp(cr, [(.36, 0.), (.64, 1.)]), (.46, .050, .030), (.27, .028, .020)); kc = km.mix(km.math("MULTIPLY", patch, .55), kc, (.50, .13, .035)); kc = km.mix(km.math("MULTIPLY", km.math("MAXIMUM", spar, hem), .82), kc, (.045, .022, .014)); km.l(kc, km.b.inputs["Base Color"]); km.b.inputs["Roughness"].default_value = .85; km.l(kc, km.b.inputs["Emission Color"]); km.b.inputs["Emission Strength"].default_value = 0; km.b.inputs["Specular IOR Level"].default_value = .12; km.bump(cr, .6, .012); tr = km.n("ShaderNodeBsdfTranslucent"); km.l(kc, tr.inputs[0]); ms = km.n("ShaderNodeMixShader"); ms.inputs[0].default_value = .34; km.l(km.b.outputs[0], ms.inputs[1]); km.l(tr.outputs[0], ms.inputs[2]); km.l(ms.outputs[0], next(q for q in km.t.nodes if q.type == "OUTPUT_MATERIAL").inputs[0]); kt.materials.append(km.mat); kt.polygons.foreach_set("use_smooth", [True] * len(F)); KO = bpy.data.objects.new("kite", kt); link(KO); STR = [None]
def do_kite(shot, t, o):
    k = ST.kite(shot, t); g = ST.clock(shot, t); KO.hide_render = k is None; km.b.inputs["Emission Strength"].default_value = {"ascent": .055, "blackout": .02}.get(shot, 0.)      # thin paper: the sky behind it shines through
    if STR[0]: me = STR[0].data; bpy.data.objects.remove(STR[0]); bpy.data.meshes.remove(me); STR[0] = None
    if k is None: return
    KO.location = k; KO.rotation_euler = ((1.10 if shot == "pier" else -.5) + .25 * math.sin(g * 3), .25 * math.sin(g * 2.2), .25 * math.sin(g * 1.7)); M = KO.rotation_euler.to_matrix(); tail0 = np.array(k) + np.array(M @ Vector((0, 0, -.56))); u = np.linspace(0, 1, 26); wind = np.array([.35, .8, -.55]); tail = tail0 + np.outer(u * 1.9, wind / np.linalg.norm(wind)) + np.stack([.10 * np.sin(u * 9 - g * 9) * u, .05 * np.cos(u * 8 - g * 8) * u, .09 * np.sin(u * 7 - g * 7) * u], 1); L = [tail]
    if shot in ("city", "pier", "birds", "stop"): h = cast.fist["ilo"] + [0, 0, .024]; s = np.linspace(0, 1, 40)[:, None]; sag = .12 + .9 * (ST.ss(1, 3.4, t) if shot == "stop" else 0); L.append(h * (1 - s) + np.array(k) * s - np.array([0, 0, 1]) * sag * 4 * s * (1 - s))
    STR[0] = W2.tubes(L, .0035, G2["cloth"][0], G2, "string", 5)
# ---- light rig that follows the story
ENVF = []                                                                   # a new file name every frame: the renderer caches skies by name
def setenv(q, fn, k=1.): im, _ = vol(q, None, None, None, np.zeros((0, 7)), np.zeros((0, 10))); im = im * k; im[160:] = im[158:159].mean((0, 1)) * .30; im = np.minimum(im, 6.); cv2.imwrite(fn, im[..., ::-1]); [bpy.data.images.remove(i) for i in list(bpy.data.images) if 'env_' in i.filepath]; S1.set_env(fn); ENVF.append(fn); [os.remove(f) for f in ENVF[:-2] if os.path.exists(f)]; del ENVF[:-2]
gt = {}; names = {}; vs, ts, ms_, mc = [], [], [], []; nv = nt = 0; bpy.context.view_layer.update(); SO = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("eye") and o.name.split(".")[0] not in ("ocean", "string", "gullP", "crowdP", "debris", "wound", "crater", "puddle", "chunk", "core", "boat") and not (o.name.startswith("pavements"))]
for o in SO:
    me = o.data
    if me.name in names: continue
    names[me.name] = len(ms_); v = np.zeros(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", v); me.calc_loop_triangles(); q = np.zeros(len(me.loop_triangles) * 3, "i4"); me.loop_triangles.foreach_get("vertices", q); vs.append(v); ts.append(q + nv); ms_.append(nt); mc.append(len(q) // 3); nv += len(v) // 3; nt += len(q) // 3
geo = [np.concatenate(vs), np.concatenate(ts).astype("i4"), np.array(ms_, "i4"), np.array(mc, "i4")]; imesh = np.array([names[o.data.name] for o in SO], "i4"); print("ready %.0fs, %.2fM triangles, %d objects" % (time.time() - T0, nt / 1e6, len(SO)), flush=True)
DARK = []
def underdeck(on):
    """seen from straight above, sky mirrored in the water shines up through the gaps between the planks as white dashes. Under a real deck it is dark"""
    if on and not DARK: me = bpy.data.meshes.new("underdeck"); me.from_pydata([(-4.4, 1, ST.DECK - .088), (4.4, 1, ST.DECK - .088), (4.4, 166, ST.DECK - .088), (-4.4, 166, ST.DECK - .088)], [], [(0, 1, 2, 3)]); mt = bpy.data.materials.new("underdeck"); mt.use_nodes = True; b_ = mt.node_tree.nodes["Principled BSDF"]; b_.inputs["Base Color"].default_value = (.012, .014, .014, 1); b_.inputs["Roughness"].default_value = 1.; b_.inputs["Specular IOR Level"].default_value = 0.; me.materials.append(mt); DARK.append(bpy.data.objects.new("underdeck", me)); link(DARK[0])
    if DARK: DARK[0].hide_render = not on
CY = {}
def pose(shot, t, g, c):
    underdeck(shot == "pier")
    for sh_, l_, o_, m0, m1 in LIDS: l_.hide_render = shot != sh_; o_.matrix_basis = m0
    for sh_, l_, o_, m0, m1 in LIDS: o_.matrix_basis = m1 if shot == sh_ else o_.matrix_basis
    o = place(shot, t); do_kite(shot, t, o); ey_ = shot == "eye"; PO["ilo", "skin"].hide_render = ey_; PO["ilo", "hood"].hide_render = ey_; PUD.update(shot, t); EYE.update(ey_, ST.people(shot, t)["ilo"][0] + ST.EYE_ILO, 1., *ST.fright(t)); fa_ = shot == "face"; rd_ = RD[0] = shot in RIDE; HO.hide_render = fa_ or rd_; KID.update(rd_, None, CH.FIT["ilo"][1], base=CH.ride(o, "ilo", cast.b["ilo"]) if rd_ else None, **CH.feel(shot, "ilo", t)); ac = ST.acting(t); rs = ac.pop("rise"); m_ = ST.people(shot, t)["mara"][0]; FACE.update(True, None, 1., base=CH.ride(o, "mara", cast.b["mara"]), **CH.feel(shot, "mara", t)) if rd_ else FACE.update(fa_, m_ + MEYE + [0, 0, .024 + rs], 1., turn=math.pi, **ac); GM.pose(C, G, shot, c); four_eyes(c); w = ST.where(c); C["root"].matrix_world = Matrix.Translation((w[0], w[1], 0)) @ C["root"].matrix_world
    for ob, b in BLD: ob.color[0] = LK.power_at(b, g); ob.color[2] = .12 + min(.55, .16 * sum(1 for h in FX.HIT if h[0] < g and abs(h[2] - b["y"]) < 9 and h[1] * b["x"] > 0)) if abs(b["x"]) < 40 else .12
    ROAD.color[0] = ST.ss(ST.start("blackout"), ST.start("unfold"), g); ROAD.color[1] = ST.ss(ST.start("tower") + 3.4, ST.start("dust") + .5, g)                 # soaked by the devil's water, dulled when the dust comes down
    for i in FX.TOP:
        ob = BLD[i][0]; gone = g > ST.start("wide") + 6; ob.hide_render = gone
        if not gone: an, sd, dz = FX.topple(i, g); b_ = Vector((FX.TOP[i][1]["x"], FX.TOP[i][1]["y"], ST.DECK)); ob.matrix_world = Matrix.Translation(b_ - Vector((0, 0, dz))) @ Matrix.Rotation(an * sd, 4, "Y") @ Matrix.Rotation(an * .4, 4, "X") @ Matrix.Translation(-b_) @ BASE[i]
    for k, ob in enumerate(CARS):                                             # an ordinary morning: the inside lanes are moving
        if k not in CY: CY[k] = ob.location.y
        ob.location.y = CY[k] + ((9.2 + .9 * math.sin(k * 7)) * (t - 2.5) * (-1 if ob.location.x < 0 else 1) if shot in ("city", "over") and abs(ob.location.x) < 6.5 else 0.)
    for k, ob in enumerate(CARS): ob.color[0] = 1. if k % 3 == 0 and ST.start("eye") < g < ST.start("volley") + 2 + k * .4 else 0.
    LF.float_(BOATS, shot, t, Sea.level(shot, t)); GULLS.update(shot, t); CROWD.update(shot, t); WR.update(shot, t)
# ---- film lights on the actors, always from where the story's light really comes from
def flat(n, size, col): L = bpy.data.lights.new(n, "AREA"); L.size = size; L.color = col; o = bpy.data.objects.new(n, L); link(o); o.visible_camera = False; return o
KEYL, RIML = flat("key", 1.0, (1, .50, .21)), flat("rimL", 1.1, (.42, .60, 1.))
EYEL = flat("eye light", .42, (1, .60, .30)); EYEL.data.shape = "DISK"; EYEC = bpy.data.collections.new("wet eyes"); [EYEC.objects.link(o) for o in bpy.data.objects if o.name.startswith("eye_cornea")]; print("eyes lit:", [o.name for o in EYEC.objects], flush=True); EYEL.light_linking.receiver_collection = EYEC; SOFTL = flat("skin sheen", .42, (1, .60, .30)); SOFTL.data.shape = "DISK"; SOFTL.data.diffuse_factor = .10                                       # the burning heart, seen small in a wet eye
CR = flat("creature rim", 110, (.40, .58, 1.)); BL = flat("lightning", 60, (.72, .84, 1.)); CK = flat("cold side", 120, (.46, .62, 1.)); RIG = dict(unfold=(6, 16), face=(33, 20), hands=(21, 12), found=(0, 27), rise=(0, 0), volley=(13, 0), run=(11, 0))        # watts: warm glow of the furnace, cold sky from behind
NOTC = bpy.data.collections.new("not for these lamps")
def keep_off():
    """the lamps that shape the devil must not show up in the sea or bleach the kite"""
    have = {o.name for o in NOTC.objects}
    for o in bpy.data.objects:
        if (o.name.startswith(("ocean", "kite", "string", "puddle"))) and o.name not in have: NOTC.objects.link(o)
    for q in NOTC.collection_objects: q.light_linking.link_state = "EXCLUDE"
    for l_ in (CR, CK, BL): l_.light_linking.receiver_collection = NOTC
def actor_lights(shot, t, g):
    if shot in ("ascent", "unfold", "gaze"): keep_off()
    RIML.visible_glossy = shot != "unfold"              # no film lamps in the puddle
    CR.hide_render = shot not in ("gaze", "unfold", "ascent")
    if not CR.hide_render: h_ = ST.where(ST.clock(shot, t)) + [0, -34, 96]; v_ = h_ + np.array([95, 120, 150]); CR.location = v_; CR.rotation_euler = (Vector(h_) - Vector(v_)).to_track_quat("-Z", "Y").to_euler(); CR.data.energy = dict(gaze=1.5e5, unfold=5e4, ascent=2.6e5)[shot]
    fl = ST.flash(g); BL.hide_render = CR.hide_render or fl < .004; CK.hide_render = shot != "ascent"
    for o_, v_, e_ in ((BL, [-190, -95, 175], 3.4e6 * fl), (CK, [-150, -150, 60], 1.5e5)):
        if not o_.hide_render: h_ = ST.where(ST.clock(shot, t)) + [0, -34, 90]; o_.location = h_ + np.array(v_, float); o_.rotation_euler = (Vector(h_) - o_.location).to_track_quat("-Z", "Y").to_euler(); o_.data.energy = e_
    EYEL.hide_render = SOFTL.hide_render = shot != "face"
    if shot == "face": p_, r_, u_, f_, _ = ST.basis(shot, t); m_ = ST.people(shot, t)["mara"][0] + [0, .10, 1.56]; dn_ = ST.ss(2.16, 2.40, t); v_ = p_ + r_ * (.98 - .52 * dn_) + u_ * (1.08 - .76 * dn_) + f_ * -.1; EYEL.location = v_; EYEL.rotation_euler = (Vector(m_) - Vector(v_)).to_track_quat("-Z", "Y").to_euler(); SOFTL.matrix_world = Matrix.Translation(Vector(v_ - f_ * .06 - u_ * .03)) @ EYEL.rotation_euler.to_matrix().to_4x4(); SOFTL.data.energy = 3.6 * (.35 + .75 * ST.ss(.2, 1.7, t)); EYEL.data.energy = 60 * (.35 + .75 * ST.ss(.2, 1.7, t)) * (1 + .10 * math.sin(g * 6.6))
    k, r = RIG.get(shot, (0, 0)); KEYL.hide_render = k == 0; RIML.hide_render = r == 0; RIML.data.color = dict(hands=(.80, .78, .82), found=(.70, .84, 1.)).get(shot, (.42, .60, 1.)); RIML.data.size = 2.6 if shot == "found" else 1.1
    if not k and not r: return
    P_ = ST.people(shot, t); m = (P_["mara"][0] + P_["ilo"][0]) / 2 if shot != "face" else P_["mara"][0]; at = m + [0, .1, 1.5 if shot == "face" else 1.0]; h = ST.where(ST.clock(shot, t)) + [0, -30, 75]; d = h - at; d = d / np.linalg.norm(d); d = d * [1, 1, .80] + [-.82, 0, 0]; d /= np.linalg.norm(d)
    beat = 1 + .10 * math.sin(g * 6.6) + .05 * math.sin(g * 15.1); grow = (.55 + .75 * ST.ss(.2, 1.7, t)) if shot == "face" else 1.
    if shot in ("volley", "run"): at = at + [0, 0, .35]; d = np.array([-.62, -.92, .42]); grow = (ST.ss(1.0, 1.7, t) if shot == "volley" else 1.) * (.80 + .28 * math.sin(g * 9.3) * math.sin(g * 5.1 + 1))                  # burning houses on the side they run to
    KEYL.data.color = (1, .68, .42) if shot in ("volley", "run") else (1, .50, .21); KEYL.visible_glossy = shot not in ("volley", "run", "unfold")
    for o, e, v in ((KEYL, k * beat * grow, at + d * 3.0), (RIML, r, at + np.array(dict(hands=[-1.15, -1.5, .75], found=[-.5, -3.1, 1.7]).get(shot, [1.5, -2.1, 1.25])))): o.location = v; o.rotation_euler = (Vector(at) - Vector(v)).to_track_quat("-Z", "Y").to_euler(); o.data.energy = e
MOV = []; VEL0 = {}; RD = [False]
def snapshot():
    """where everything is a hundredth of a second away"""
    bpy.context.view_layer.update(); S = {}
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVES") and not o.hide_render and not o.name.startswith("ocean") and (RD[0] or not o.name.startswith("eye_")): S[o.name] = np.array(o.matrix_world, "f8")
    V = {k: np.empty(len(o.data.vertices) * 3, "f4") for k, o in PO.items()}; [o.data.vertices.foreach_get("co", V[k]) for k, o in PO.items()]; return S, V
def speeds(snap, k):
    """travel in metres while the shutter is open, written on each object and on each point of the actors' clothes and skin"""
    bpy.context.view_layer.update(); S, V = snap
    for o in bpy.data.objects:
        if o.name not in S:                                                    # not measured in this shot: it must not keep the speed it had in the last one
            if o.name in VEL0: o["vel"] = [0., 0., 0.]; o.update_tag()
            continue
        M = np.array(o.matrix_world, "f8"); c = np.append(np.mean(np.array([v[:] for v in o.bound_box]), 0), 1.); d = ((M - S[o.name]) @ c)[:3] * k; d = d if np.linalg.norm(d) < 9 else d * 0
        if np.abs(d).max() > 1e-5 or o.name in VEL0: o["vel"] = [float(x) for x in d]; VEL0[o.name] = 1; o.update_tag()
    for q, o in PO.items():
        a = np.empty(len(o.data.vertices) * 3, "f4"); o.data.vertices.foreach_get("co", a); d = (a - V[q]) * k; at = o.data.attributes.get("mvel") or o.data.attributes.new("mvel", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", np.clip(d, -1, 1).astype("f4")); o.data.update()
def velocity_pass():
    vl = bpy.context.view_layer; v = vl.aovs.add(); v.name = "vel"; v.type = "COLOR"; v = vl.aovs.add(); v.name = "near"; v.type = "VALUE"
    for m in bpy.data.materials:
        if not m.node_tree: continue
        N, K = m.node_tree.nodes, m.node_tree.links; a = N.new("ShaderNodeAttribute"); a.attribute_type = "OBJECT"; a.attribute_name = "vel"; b = N.new("ShaderNodeAttribute"); b.attribute_name = "mvel"; d = N.new("ShaderNodeVectorMath"); q = N.new("ShaderNodeOutputAOV"); q.aov_name = "vel"; K.new(a.outputs["Vector"], d.inputs[0]); K.new(b.outputs["Vector"], d.inputs[1]); K.new(d.outputs[0], q.inputs["Color"]); cd = N.new("ShaderNodeCameraData"); iv = N.new("ShaderNodeMath"); iv.operation = "DIVIDE"; iv.inputs[0].default_value = 1.; K.new(cd.outputs["View Z Depth"], iv.inputs[1]); q2 = N.new("ShaderNodeOutputAOV"); q2.aov_name = "near"; K.new(iv.outputs[0], q2.inputs["Value"])
velocity_pass()
EDGE = {}
def halo(img, raw, tr, z, s_=1.):
    """smoke does not swallow the light of a furnace behind it, it spreads it: what is lost on the straight way comes back as a glow around it"""
    hot = (np.clip((raw[..., :3].max(-1) - 2.5) / 3, 0, 1) * (z > 60)).astype("f4")
    if hot.max() <= 0: return img
    k = W / 1920; E = np.ascontiguousarray(np.minimum(raw[..., :3], 12) * (hot * (1 - np.clip(tr, 0, 1)))[..., None], "f4"); b = lambda q_: cv2.GaussianBlur(E, (0, 0), q_ * k); g_ = (.30 * b(5) + .26 * b(16) + .22 * b(48)) * s_; return img + g_ * np.clip((z - 60) / 60, 0, 1)[..., None]
def knit(img, z, inv, raw=None):
    """a pixel on an edge is part near thing, part far thing, and the haze between them belongs only to the far part. The mean of 1/distance tells how much of each: rebuild it from the finished colours on either side"""
    zc = np.minimum(z, 3e4).astype("f8"); h, w = zc.shape; mixed = np.abs(inv - 1 / zc) > .03 / zc + 4e-5; farz = cv2.dilate(zc.astype("f4"), np.ones((3, 3))); good = ~mixed; y, x = np.nonzero(mixed); n = len(y)
    EDGE.clear()
    if not n: return img
    z1 = np.minimum(cv2.erode(zc.astype("f4"), np.ones((3, 3))), zc)[y, x]; A, B = np.zeros((n, 3)), np.zeros((n, 3)); ca, cb, ia, ib = (np.zeros(n) for _ in range(4))
    for r in (1, 2, 3, 5, 7, 10):                                              # loose hair can fill more than three pixels: then what is behind it lies further off
        ta, tb = (ca == 0) & (r < 4), cb == 0
        for j in range(-r, r + 1):
            for i in range(-r, r + 1):
                if max(abs(i), abs(j)) != r: continue
                Y, X = np.clip(y + j, 0, h - 1), np.clip(x + i, 0, w - 1); q = zc[Y, X]; g = good[Y, X]; a = g & ta & (np.abs(q - z1) < .08 * z1 + .04); b = g & tb & (q > z1 * 1.12 + .06); c = img[Y, X]; A[a] += c[a]; ca[a] += 1; ia[a] += 1 / q[a]; B[b] += c[b]; cb[b] += 1; ib[b] += 1 / q[b]
    wire = (ca == 0) & (cb > 0); A[wire] = img[y, x][wire]; ia[wire] = 1 / z1[wire]; ca[wire] = 1                 # thinner than a pixel: nothing whole to copy, so its own colour counts for its own share only
    ok = (ca > 0) & (cb > 0); d = lambda v, k: v / np.maximum(k, 1); ia, ib = d(ia, ca), np.where(cb > 0, d(ib, cb), 0); ib = np.where(ib < 4e-5, 0, ib); k = np.clip((inv[y, x] - ib) / np.maximum(ia - ib, 1e-9), 0, 1)[:, None]; B_ = B / np.maximum(cb, 1)[:, None]; out = img.copy(); lu = lambda c: c @ np.array([.3, .5, .2]); fire = cv2.dilate((lu(raw) * (zc > 60)).astype('f4'), np.ones((5, 5)))[y, x] if raw is not None else np.zeros(n); m = ok & (farz[y, x] > 25) & (lu(img[y, x]) < 1.12 * np.maximum(lu(A / np.maximum(ca, 1)[:, None]), lu(B_)) + .002) | (ok & (fire > 3) & (fire > lu(img[y, x]))); out[y[m], x[m]] = (A / np.maximum(ca, 1)[:, None] * k + B_ * (1 - k))[m]      # closer than 25 m there is no air between them to get wrong
    EDGE.update(e=np.column_stack([y, x])[ok].astype("u2"), ek=np.column_stack([np.clip(out[y, x] - (1 - k) * B_, 0, 6e4), k, 1 / np.maximum(ia, 1e-5), np.minimum(1 / np.maximum(ib, 1.7e-5), 6e4)])[ok].astype("f2")); return out      # what the near thing gives to the pixel, how much of it it covers, how far both are
def frame(shot, t, fid, fn):
    t0 = time.time(); g, c = ST.start(shot) + t, ST.clock(shot, t); q, L = params(shot, t, W, H, fid + a.seed); qe, _ = params(shot, t, 640, 320, 0, True); p, r, u, f, lens = ST.basis(shot, t); qe.cam = F3(p[0], p[1], max(p[2], 20)); setenv(qe, f"{a.out}/env_{os.getpid()}_{fid}.hdr", 1.35 if shot in ("city", "over", "shadow") else .50 if shot == "pier" else 1.); sun.data.energy = 0. if a.nosun else L["sun"]; sun.data.color = tuple(L["sun_col"]); sun.data.angle = math.radians(3.2 if shot == "eye" else .53); cam.data.dof.use_dof = shot == "eye"; cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = ST.eye_focus(t) if shot == "eye" else 1., 32; cam.data.lens = lens; cam.matrix_world = Matrix(((r[0], u[0], -f[0], p[0]), (r[1], u[1], -f[1], p[1]), (r[2], u[2], -f[2], p[2]), (0, 0, 0, 1)))
    DT = 1 / 96; pose(shot, t - DT if t > DT else t + DT, g - DT if t > DT else g + DT, c - DT if t > DT else c + DT); snap = snapshot(); pose(shot, t, g, c); speeds(snap, (1 / 48) / (DT if t > DT else -DT)); sea.update(shot, t); actor_lights(shot, t, g)
    Lf, Pf, Sf = FX.compute(shot, t); ref = np.asarray(ST.basis(shot, ST.LEN[shot] / 48)[0]); Lf[:, 3:6] = LK.pale(Lf[:, 3:6]) * LK.EMBER.get(shot, 1.); LAMP.update(FX.lamps(Lf, p, len(LAMP.O), ref), dict(wide=.6).get(shot, 1.), 26. if shot == "wide" else 0., dict(wide=1., found=.6, end=.45, dust=.5, tower=.35, side=.35).get(shot, .16))                                   # wet asphalt mirrors fire, not a bare white lamp
    G2["bulb"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 60 * LK.lamps_at(g); bpy.context.view_layer.update(); ex = f"{a.out}/tmp_{os.getpid()}.exr"; sc.render.filepath = ex; sc.cycles.seed = fid + a.seed; sc.cycles.samples = int(a.spp * dict(wide=2., shadow=2., over=2., face=1.5, hands=1.5, eye=1.5).get(shot, 1.)); bpy.ops.render.render(write_still=True); t1 = time.time()
    ch = {k: np.asarray(v.pixels, "f4") for pt in OpenEXR.File(ex, separate_channels=True).parts for k, v in pt.channels.items()}; get = lambda s: next(v for k, v in ch.items() if k.endswith(s)); rgba = np.stack([get("Combined." + k) for k in "RGBA"], -1); z = get("Depth.Z").copy(); z = np.where((rgba[..., 3] > 0) & (z > 1e8), cv2.erode(z, np.ones((3, 3))), z).astype("f4"); far = np.clip((z - 6500) / 7500, 0, 1); far = far * far * (3 - 2 * far); rgba[..., :3] *= np.minimum(1, 12 / np.maximum(rgba[..., :3].max(-1, keepdims=True), 1e-6)); rgba = np.ascontiguousarray(rgba * (1 - far)[..., None], "f4"); z = np.ascontiguousarray(z)
    mats = np.ascontiguousarray(np.array([[row[:] for row in ob.matrix_world[:3]] for ob in SO], "f4").reshape(-1, 12)); sm = np.zeros((SH, SW), "f4"); LIB.raster_shadow(*[fp(x) for x in geo], fp(imesh), fp(mats), len(imesh), ct.byref(q), fp(sm)); r0 = rgba.copy(); r0[..., :3] = 0; av, at_ = vol(q, np.ascontiguousarray(r0), z, sm, FX.lamps(Lf * FX.air(shot), p, 40, ref), FX.cull(Pf, (p, r, u, f, lens), 2300)); zf = np.ascontiguousarray(np.where(rgba[..., 3] > .5, z, 3e4), 'f4'); av, at_ = np.ascontiguousarray(av, 'f4'), np.ascontiguousarray(at_, 'f4'); a2, t2 = np.zeros_like(av), np.zeros_like(at_); LIB.airfilter(fp(av), fp(at_), fp(zf), W, H, fp(a2), fp(t2)); rim = (rgba[..., 3] > .01) & (rgba[..., 3] < .99); a2[rim], t2[rim] = av[rim], at_[rim]; img = halo(a2 + rgba[..., :3] * t2[..., None], rgba, t2, zf, 1. if shot == "end" else .35); EDGE.clear(); EDGE.update(e=np.zeros((0, 2), "u2"), ek=np.zeros((0, 6), "f2")); img = img if shot == "eye" else knit(img, z, np.asarray(get("near.X"), "f8"), rgba[..., :3]); np.savez(fn, **EDGE, s=FX.project(Sf, shot, t, W, H).astype("f4").reshape(-1, 9), img=np.clip(img, 0, 6e4).astype("f2"), z=np.clip(np.where(rgba[..., 3] > .5, z, 3e4), 0, 6e4).astype("f2"), v=(np.stack([get("vel." + k) for k in "RGB"], -1) / np.maximum(rgba[..., 3:4], .05)).astype("f2")); print("%s %.2f  picture %.0fs  air %.0fs" % (shot, t, t1 - t0, time.time() - t1), flush=True)
J = []
if a.at: J += [(k.split(":")[0], float(k.split(":")[1])) for k in a.at.split(",")]
if a.list: J += [ST.locate(int(i)) for i in a.list.split(",") if i]
if a.frames: J += [ST.locate(i) for i in range(*map(int, a.frames.split(":")))]
for s, t in J:
    fid = ST.frame(s, t); fn = f"{a.out}/f{fid:05d}_{s}.npz"
    if time.time() - T0 > a.budget: print("out of time before", fid, flush=True); break
    if not os.path.exists(fn): frame(s, t, fid, fn)
