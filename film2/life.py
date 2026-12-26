"""Everything alive or afloat around the two leads: ships, harbour cranes, gulls, and a crowd in which everyone reacts differently."""
import bpy, numpy as np, math, os, story as ST, town, actors as AC, wardrobe as WD, people as PP, hands as HD
from scene import MB, NT, inst, T, R; import world2 as W2
link = lambda o: bpy.context.scene.collection.objects.link(o)
# ---------------------------------------------------------------- harbour
def hull(m, L, B, H, dr, n=26, mat=(0, 1)):
    """lofted hull along X: bow at +L/2, waterline at z=0, main deck at H"""
    u = np.linspace(0, 1, n); V = []; lv = [(-dr, .55), (-dr * .4, .90), (.35, 1.), (H * .55, 1.0), (H, 1.03), (H + .9, 1.03)]
    for a in u:
        full = min(1, (a / .10) ** .5 if a < .10 else 1) * (1 - max(0, (a - .72) / .28) ** 2.1); fl = max(0, (a - .70) / .30)
        for k, (z, w) in enumerate(lv): sh = H * (.10 * max(0, (a - .6) / .4) ** 2 + .03 * max(0, (.2 - a) / .2)) * (k >= 3); x = (a - .5) * L + fl * fl * (z / H) * L * .035; V.append([(x, s * B / 2 * max(full * (1 - (1 - w) * (1 + fl)), .012), z + sh) for s in (-1, 1)])
    P = np.array(V).reshape(n, len(lv), 2, 3); k = len(lv); idx = lambda i, j, s: (i * k + j) * 2 + s; vv = P.reshape(-1, 3)
    for j in range(k - 1): m.add(vv, [q for i in range(n - 1) for q in ((idx(i, j, 1), idx(i + 1, j, 1), idx(i + 1, j + 1, 1), idx(i, j + 1, 1)), (idx(i, j, 0), idx(i, j + 1, 0), idx(i + 1, j + 1, 0), idx(i + 1, j, 0)))] + [(idx(0, j, 0), idx(0, j, 1), idx(0, j + 1, 1), idx(0, j + 1, 0))], mat[0] if j < 2 else mat[1])
    m.add(vv, [(idx(i, 4, 0), idx(i, 4, 1), idx(i + 1, 4, 1), idx(i + 1, 4, 0)) for i in range(n - 1)], 2)
def ship(L, G, seed):
    r = np.random.default_rng(seed); m = MB(); B, H = L * .145, L * .055 + 1.2; hull(m, L, B, H, L * .035)
    if L > 30:                                                              # freighter: bridge aft, stacks forward, two derricks
        x0 = -L * .34; h = 0
        for k in range(4): w = B * (.86 - .05 * k); m.box((x0, 0, H + 1.4 + 2.7 * k), (L * .13 - k * .4, w, 2.7), 3); m.box((x0 + L * .065 - k * .2, 0, H + 1.7 + 2.7 * k), (.08, w * .86, .9), 4); [m.box((x0, s * w / 2, H + 1.7 + 2.7 * k), (L * .10, .08, .8), 4) for s in (-1, 1)]; h = H + 2.75 + 2.7 * k
        m.box((x0, 0, h + .2), (L * .07, B * 1.02, .3), 3); m.lathe([(1.5, 0, 1), (1.3, 5, 1), (0, 5, 1)], 14, 1, o=(x0 - L * .045, 0, h - 1)); m.box((x0, 0, h + 4), (.3, .3, 8), 5); m.box((x0, 0, h + 5.5), (.2, 3.4, .15), 5)
        for i in range(int(L * .52 / 6.4)):
            for j in range(int(B * .86 / 2.5)):
                for k in range(int(r.integers(0, 4))): m.box((-L * .22 + 6.4 * i, -B * .43 + 2.5 * (j + .5), H + 1.35 + 2.6 * k), (6.1, 2.42, 2.55), 6 + int(r.integers(4)))
        for x in (-L * .2, L * .12, L * .36): m.box((x, 0, H + 6), (.5, .5, 12), 5); m.box((x + 3, 0, H + 9), (7, .25, .25), 5, np.array([[.8, 0, -.6], [0, 1, 0], [.6, 0, .8]]))
    else:                                                                    # fishing boat
        m.box((-L * .12, 0, H + 1.3), (L * .24, B * .62, 2.6), 3); m.box((-L * .12 + L * .121, 0, H + 1.7), (.06, B * .54, .8), 4); [m.box((-L * .12, s * B * .312, H + 1.7), (L * .17, .06, .7), 4) for s in (-1, 1)]; m.box((-L * .12, 0, H + 2.7), (L * .29, B * .72, .16), 1); m.box((L * .10, 0, H + 3.2), (.16, .16, 6.4), 5); m.box((L * .10 - 1.7, 0, H + 4.8), (4.6, .10, .10), 5, np.array([[.8, 0, .6], [0, 1, 0], [-.6, 0, .8]])); [m.box((r.uniform(-.38, .3) * L, r.uniform(-.25, .25) * B, H + .4), tuple(r.uniform(.5, 1.1, 3)), 6 + int(r.integers(4))) for _ in range(7)]
    return m.obj(f"ship{seed}", [G["antifoul"], G["paint"][(1, 3, 5)[seed % 3]], G["dark"], G["trim"], G["glass"], G["iron"], *G["box"]], .02, 35)
def crane(G):
    """quay crane: portal legs, braced towers, long boom with trolley and hook"""
    m = MB(); b = lambda p, q, w: (lambda d, L: m.box(tuple((np.array(p) + q) / 2), (w, w, L), 0, frame_(d)))(np.array(q, float) - p, np.linalg.norm(np.array(q, float) - p))
    def frame_(d): d = d / np.linalg.norm(d); a = np.array([1., 0, 0]) if abs(d[0]) < .9 else np.array([0, 1., 0]); x = np.cross(a, d); x /= np.linalg.norm(x); return np.stack([x, np.cross(d, x), d], 1)
    LG = [(sx * 6, sy * 7, 0) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y, _ in LG: b((x, y, 0), (x * .82, y * .72, 34), .95); m.box((x, y, .6), (1.4, 3.2, 1.2), 1)
    for z in (9, 22, 34): k = 1 - z / 34 * .18; q = 1 - z / 34 * .28; [b((-6 * k, sy * 7 * q, z), (6 * k, sy * 7 * q, z), .6) for sy in (-1, 1)]; [b((sx * 6 * k, -7 * q, z), (sx * 6 * k, 7 * q, z), .6) for sx in (-1, 1)]
    for sx in (-1, 1): b((sx * 6, -7, 9), (sx * 5.4, 5.7, 22), .35); b((sx * 5.4, -5.7, 22), (sx * 5, 5, 34), .35)
    for s in (-1, 1): b((s * 1.6, -24, 36), (s * 1.6, 46, 36), .55); b((s * 1.6, -22, 38.4), (s * 1.6, 44, 38.4), .32)
    for i, y in enumerate(np.arange(-22, 44, 3.3)): [b((s * 1.6, y, 36), (s * 1.6, y + 3.3, 38.4) if i % 2 else (s * 1.6, y, 38.4), .16) for s in (-1, 1)]; b((-1.6, y, 36), (1.6, y, 36), .16)
    b((-3, 0, 34), (0, 0, 53), .6); b((3, 0, 34), (0, 0, 53), .6); [b((0, 0, 53), (s * 1.6, y, 38.4), .13) for y in (-20, 22, 42) for s in (-1, 1)]; m.box((0, 5, 33.4), (2.6, 3, 2.7), 2); m.box((0, 24, 35.5), (3.8, 3, 1.1), 1); [b((s, 24, 35), (s * .5, 24, 17), .05) for s in (-1, 1)]; m.box((0, 24, 16.6), (2, .8, .8), 1); m.box((0, -17, 38.6), (4.6, 9, 4.4), 2); return m.obj("crane", [G["cranep"], G["iron"], G["trim"]], .02, 35)
def harbour(G):
    G["antifoul"] = W2.paint("antifoul", (.20, .035, .025), .6, .60, (.10, .05, .03)); G["box"] = [W2.paint(f"box{i}", c, .5, .66) for i, c in enumerate([(.30, .06, .035), (.035, .11, .20), (.33, .20, .05), (.10, .20, .13)])]; G["cranep"] = W2.paint("cranep", (.42, .22, .045), .5, .63, (.11, .045, .02)); O = []; C = crane(G); C.location.z = -400
    for i, b in enumerate(town.layout()):
        if b["kind"] == "crane": O.append((inst(C, "craneP", None, T(b["x"], b["y"] - 6, town.DECK)), None, 0))
        elif b["kind"] == "ship": o = ship(b["w"], G, b["seed"] % 97); O.append((o, (b["x"], b["y"], (.5, 2.7, -.3, 2.2, .9)[len(O) % 5]), b["w"]))
    F = [ship(l, G, k) for l, k in ((13, 11), (10, 13), (15, 15))]; [setattr(f.location, "z", -400) for f in F]; r = np.random.default_rng(6)
    for i, (x, y, a) in enumerate(((-14, 40, 1.5), (-21, 74, 1.7), (17, 58, 1.6), (24, 100, 1.45), (-34, 24, .2), (-52, 22, .1), (38, 26, 3.0), (60, 24, 3.2), (82, 23, .1), (-74, 25, 3.1))): o = bpy.data.objects.new("boat", F[i % 3].data); link(o); O.append((o, (x, y, a), 12))
    return O
def float_(O, shot, t, level):
    c = ST.clock(shot, t); k = 1 + 2.4 * ST.ss(23, 30, c)
    for i, (o, q, L) in enumerate(O):
        if q is None: continue
        s = min(1, 16 / L); a = lambda f, p: math.sin(c * f + p + i * 1.7); o.location = (q[0], q[1], level + .10 * s * k * a(.9, 0) + (.2 if L < 16 else 0)); o.rotation_euler = (.030 * s * k * a(.8, 1), .018 * s * k * a(.63, 2), q[2] + .02 * a(.13, 0))
# ---------------------------------------------------------------- gulls
class Gulls:
    def __init__(s, n=30):
        s.F = []; w = NT("gullw"); w.b.inputs["Base Color"].default_value = (.70, .60, .48, 1); w.b.inputs["Roughness"].default_value = .7; g = NT("gullg"); g.b.inputs["Base Color"].default_value = (.24, .205, .165, 1); k = NT("gullk"); k.b.inputs["Base Color"].default_value = (.02, .02, .02, 1)
        for p in range(8):                                                   # eight wing poses, inner and outer wing half a beat apart
            a = .62 * math.sin(p / 8 * 6.283); b = .55 * math.sin(p / 8 * 6.283 - 1.1); m = MB(); u = np.linspace(0, 1, 9); m.lathe([(.002, -.24, 0), (.030, -.20, 0), (.058, -.11, 0), (.070, -.01, 0), (.066, .07, 0), (.052, .125, 0), (.044, .155, 0), (.043, .185, 0), (.034, .212, 0), (.012, .228, 0), (.008, .262, 0), (.001, .275, 0)], 10, 0, M=np.array([[1, 0, 0], [0, 0, 1], [0, .85, 0.]]))
            for sx in (-1, 1):
                P = []
                for v in u: i = min(v / .45, 1); o_ = max(v - .45, 0) / .55; x = .05 + .28 * i * math.cos(a) + .36 * o_ * math.cos(a + b * 1.1); z = .02 + .28 * i * math.sin(a) + .36 * o_ * math.sin(a * .5 + b); ch = .17 * (1 - .15 * i) * (1 - .82 * o_ ** 1.5); y = .06 + .05 * i - .17 * o_; P += [(sx * x, y + ch * .4, z), (sx * x, y - ch * .1, z + .016 * (1 - o_)), (sx * x, y - ch * .6, z - .004)]
                f = [(3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j) for i in range(8) for j in range(2)]; m.add(P, [q[::sx] for q in f if q[0] // 3 < 6], 1); m.add(P, [q[::sx] for q in f if q[0] // 3 >= 6], 2)
            m.add([(-.03, -.20, 0), (.03, -.20, 0), (.07, -.36, 0), (-.07, -.36, 0)], [(0, 1, 2, 3)], 0); o = m.obj(f"gull{p}", [w.mat, g.mat, k.mat], 0, 60); s.F.append(o.data); bpy.data.objects.remove(o)
        s.O = [bpy.data.objects.new("gullP", s.F[0]) for _ in range(n)]; [link(o) for o in s.O]; s.q = np.random.default_rng(9).uniform(0, 1, (n, 6))
    def update(s, shot, t):
        for i, o in enumerate(s.O):
            q = s.q[i]; o.hide_render = shot not in ("city", "pier", "birds"); o.scale = (1.25,) * 3
            if shot == "birds":
                k = max(t - .9 - .75 * q[4], 0); y0 = 122 + 24 * q[0]; h = 4.11
                if k == 0: o.location = (-4.86, y0, h + .05); o.data = s.F[4]; o.rotation_euler = (0, 0, 1.6 + 1.2 * q[1]); o.scale = (.42, 1.1, 1.1)
                else: v = np.array([-(5 + 7 * q[1]), -(2 + 9 * q[2]), 2.4 + 2.6 * q[3]]); e = k - (1 - math.exp(-k * 2.2)) / 2.2; o.location = tuple(np.array([-4.86, y0, h + .05]) + v * e + [.5 * math.sin(k * 3 + i), 0, .8 * min(k, .5)]); o.data = s.F[int((t + q[5]) * 24 * .42) % 8]; o.rotation_euler = (.25, .35 * math.sin(k * 1.7 + i), math.atan2(-v[0], v[1]))
            elif shot == "city" and i < 5:                                     # five of them slide past the lens
                a = t - (.7 + .32 * i); v = np.array([-6.2 + .5 * i, 4.1 + .3 * i, .55 - .2 * i]); o.location = tuple(np.array([-7.5 + 1.1 * i, -152.5 + 2.1 * i * (1 if i % 2 else .6), 44.6 - .75 * i]) + v * a + [0, 0, .25 * math.sin(a * 2.2 + i)]); o.data = s.F[int((t + q[5]) * 24 * .30) % 8] if math.sin(t * 1.1 + i * 1.9) > -.35 else s.F[1]; o.rotation_euler = (.05, -.22 + .15 * math.sin(a + i), math.atan2(-v[0], v[1]))
            else: a = q[0] * 6.28 + t * (.22 + .20 * q[1]); ra = 9 + 22 * q[5]; o.location = (-34 + 68 * q[2] + ra * math.cos(a), (-60 if shot == "city" else 118) + 95 * q[3] + ra * math.sin(a), (30 if shot == "city" else 11) + 17 * q[4]); fl = math.sin(t * .7 + i * 2.1) > -.2; o.data = s.F[int((t + q[5]) * 24 * .26) % 8] if fl else s.F[1]; o.rotation_euler = (0, -.38, a)
# ---------------------------------------------------------------- crowd
class Crowd:
    COL = [(.030, .045, .085, 1), (.12, .12, .12, 1), (.16, .035, .03, 1), (.035, .085, .055, 1), (.24, .20, .15, 1), (.018, .018, .02, 1), (.20, .22, .24, 1), (.09, .055, .035, 1)]
    def __init__(s, cast, A, n=36):
        s.c = cast; fn = A + "/wardrobe2_man.npz"; mb = PP.raised(PP.Body(A + "/man.npz"))
        if not os.path.exists(fn): raise SystemExit("missing " + fn + " : run dress_man first")
        s.b = dict(woman=cast.b["mara"], man=mb); s.g = dict(woman=cast.g["mara"], man=np.load(fn, allow_pickle=True)["g"][0]); s.cy = dict(woman=cast.c["mara"], man={k: AC.Cycle(PP.Clip(f"{A}/bvh/{q}.bvh"), mb) for k, q in (("walk", "35_01"), ("run", "09_05"))}); s.h = {k: {d: HD.Hand(*s.g[k]["skin"][:2], s.b[k].J, d) for d in ("Left", "Right")} for k in s.b}; s.M = {}; m = NT("crowdcoat"); oi = m.n("ShaderNodeObjectInfo"); v = m.coord(); m.l(m.mix(.6, oi.outputs["Color"], m.ramp(m.noise(v, 9, 5, .65), [(.3, .5), (.7, 1.)]), "MULTIPLY"), m.b.inputs["Base Color"]); m.b.inputs["Roughness"].default_value = .85; m.bump(m.noise(v, 24, 4), .3, .01); tr = NT("crowdtr"); oi = tr.n("ShaderNodeObjectInfo"); tr.l(tr.ramp(oi.outputs["Random"], [(0, (.025, .035, .06)), (.4, (.03, .03, .032)), (.7, (.09, .075, .055)), (1, (.05, .055, .06))]), tr.b.inputs["Base Color"]); tr.b.inputs["Roughness"].default_value = .88; sk = NT("crowdsk"); oi = sk.n("ShaderNodeObjectInfo"); sk.l(sk.ramp(oi.outputs["Random"], [(0, (.10, .05, .03)), (.35, (.26, .14, .09)), (.7, (.42, .25, .17)), (1, (.50, .33, .25))]), sk.b.inputs["Base Color"]); sk.b.inputs["Roughness"].default_value = .5; bt = NT("crowdbt"); bt.b.inputs["Base Color"].default_value = (.03, .022, .016, 1); hr = NT("crowdhr"); oi = hr.n("ShaderNodeObjectInfo"); hr.l(hr.ramp(oi.outputs["Random"], [(0, (.006, .005, .004)), (.5, (.022, .012, .007)), (.8, (.07, .04, .02)), (1, (.16, .15, .14))]), hr.b.inputs["Base Color"]); hr.b.inputs["Roughness"].default_value = .42; hr.bump(hr.noise(hr.coord((60, 8, 8)), 3, 3), .8, .01); ph = NT("phone"); ph.b.inputs["Base Color"].default_value = (.01, .01, .01, 1); ph.b.inputs["Emission Color"].default_value = (.55, .75, 1, 1); ph.b.inputs["Emission Strength"].default_value = 1.5; s.mats = [m.mat, tr.mat, sk.mat, bt.mat, hr.mat, ph.mat]
        r = np.random.default_rng(4); s.CR = [dict(x=math.copysign(r.uniform(1.8, 10.5), r.uniform(-1, 1)), y=r.uniform(-66, -27) if i < 25 else r.uniform(-116, -88), d=r.uniform(.6, 4.6) + (1.5 if i % 3 else 0), sp=r.uniform(2.6, 4.1), col=s.COL[int(r.integers(8))], k=r.uniform(.93, 1.07) * (1.06 if i % 2 else 1), ph=int(r.integers(12)), sex="man" if i % 2 else "woman", how=("up", "phone", "mouth", "up", "point", "back")[i % 6], turn=r.uniform(-26, 26), dr=r.uniform(-.12, .12)) for i in range(n)]
        s.DAY = [dict(x=math.copysign(r.uniform(2.1, 3.9), r.uniform(-1, 1)), y=r.uniform(26, 150), hd=int(r.choice([0, 180])), col=s.COL[int(r.integers(8))], ph=int(r.integers(12)), sex="man" if i % 2 else "woman", still=i % 4 == 0) for i in range(13)]; s.ST = [dict(x=math.copysign(r.uniform(11.8, 14.5), r.uniform(-1, 1)), y=r.uniform(-300, -34), hd=int(r.choice([0, 180])), col=s.COL[int(r.integers(8))], ph=int(r.integers(12)), sex="man" if i % 2 else "woman") for i in range(n)]; s.O = [bpy.data.objects.new("crowdP", bpy.data.meshes.new("e")) for _ in range(n)]; [link(o) for o in s.O]
    def mesh(s, sex, act, k):
        q = (sex, act, k)
        if q in s.M: return s.M[q]
        b = s.b[sex]; cy = s.cy[sex]; pose = {d: HD.RELAX for d in ("Left", "Right")}; prop = None
        if act in ("walk", "run"): W, J = cy[act].pose(k / 12 * cy[act].L / 60); pose = {d: HD.mixp(HD.RELAX, HD.FIST, .45 if act == "run" else 0) for d in pose}
        else:
            W, J = AC.stand(b, k * .5, k, {"up": 24, "phone": 14, "mouth": 20, "point": 18, "back": 22}[act], -6 if act == "back" else 0); W, J = dict(W), dict(J); h = J["Head"]
            if act == "phone": AC.reach(b, W, J, "Right", h + [-.10, -.36, -.02]); pose["Right"] = HD.CLING; prop = J["Right" + "Hand"] + [.01, -.05, .09]
            if act == "mouth": [AC.reach(b, W, J, d, h + [sx * .05, -.13, -.07]) for d, sx in (("Left", 1), ("Right", -1))]
            if act == "point": AC.reach(b, W, J, "Right", J["RightArm"] + [-.06, -.46, .20])
            if act == "back": AC.reach(b, W, J, "Left", h + [.16, -.26, .06])
        W1, P1 = {a: v[None] for a, v in W.items()}, {a: v[None] for a, v in J.items()}; V, F, M, n = [], [], [], 0
        for nm, (v, f, w, pin) in s.g[sex].items():
            if nm == "skin": [v := h_.bend(v, pose[d]) for d, h_ in s.h[sex].items()]
            x = WD.lbs(v, w, b.J, W1, P1, 0); V.append(x); F += [tuple(i + n for i in q_) for q_ in f]; M += [dict(coat=0, trousers=1, skin=2, boots=3, hood=0)[nm]] * len(f); n += len(x)
            if nm == "skin":                                                 # short hair: scalp faces lifted and roughened
                hd = b.v[b.w[:, WD.ix["Head"]] > .9]; zt, yb = hd[:, 2].max(), hd[:, 1].max(); yc = (hd[:, 1].min() + yb) / 2; line = lambda p: (p[:, 2] - (zt - .062)) - np.clip((yc + .005 - p[:, 1]) * .28, -.035, .05) * 1.0 + np.clip((p[:, 1] - yc) * 1.15, 0, .115); ok = (w[:, WD.ix["Head"]] > .8) & (line(v) > 0); hf = [q_ for q_ in f if ok[list(q_)].all()]; u = np.unique([i for q_ in hf for i in q_]); mp = -np.ones(len(v), int); mp[u] = np.arange(len(u)); c0 = np.array([0, yc, zt - .10]); d_ = v[u] - c0; d_ /= np.linalg.norm(d_, axis=1)[:, None]; e = np.clip(line(v[u]) / .03, 0, 1)[:, None]; hv = v[u] + d_ * (.004 + .014 * e + .004 * np.sin(v[u] @ np.array([310, 170, 90.]))[:, None] * e); hx = WD.lbs(hv, w[u], b.J, W1, P1, 0); V.append(hx); F += [tuple(mp[i] + n for i in q_) for q_ in hf]; M += [4] * len(hf); n += len(hx)
        if prop is not None: c = np.array(prop); q_ = [c + [sx * .037, sy * .004, sz * .078] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; V.append(np.array(q_)); F += [tuple(i + n for i in z) for z in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6))]; M += [3, 3, 3, 3, 3, 5]; n += 8
        me = bpy.data.meshes.new("crowd"); me.from_pydata(np.vstack(V).tolist(), [], F); [me.materials.append(m) for m in s.mats]; me.polygons.foreach_set("material_index", M); me.polygons.foreach_set("use_smooth", [True] * len(F)); s.M[q] = me; return me
    def close(s, d, dr):
        """would this stroller pass right under the camera while it comes down the kite string? Decided once for the whole shot, so nobody pops in or out"""
        for t in np.linspace(0, 5, 11):
            y = 6 + (d["y"] + (0 if d["still"] else dr * 1.05 * (ST.start("pier") + t)) - 6) % 144; q = y - ST.people("pier", t)["ilo"][0][1]
            if -1 < q < 7.5: return True
        return False
    def update(s, shot, t):
        g = ST.start(shot) + t; n = 0; blast = ST.start("volley")
        def put(o, sex, act, k, x, y, hd, col, sc=1.): o.hide_render = False; o.data = s.mesh(sex, act, k); o.location = (x, y, ST.DECK + .024 + (.15 if abs(x) > 11.2 and y < -21.9 else 0)); o.rotation_euler.z = math.radians(180 - hd); o.scale = (sc,) * 3; o.color = col
        for i, o in enumerate(s.O):
            o.hide_render = True
            if shot == "hands": continue                                           # nobody else in the picture: only the two hands
            if shot in ("city", "pier", "birds", "stop", "over", "shadow"):
                if i < len(s.DAY): d = s.DAY[i]; cy = s.cy[d["sex"]]["walk"]; dr = 1 if d["hd"] == 0 else -1; y = d["y"] + (0 if d["still"] else dr * 1.05 * g); k = int(g * 1.05 / cy.speed * 60 / cy.L * 12 + d["ph"]) % 12; y = 6 + (y - 6) % 144; put(o, d["sex"], "up" if d["still"] else "walk", 0 if d["still"] else k, d["x"], y, d["hd"], d["col"]) if not (shot == "stop" or abs(y - ST.people(shot, t)["ilo"][0][1]) < 2.2 or shot == "pier" and s.close(d, dr)) else None
                else: d = s.ST[i]; cy = s.cy[d["sex"]]["walk"]; dr = 1 if d["hd"] == 0 else -1; k = int(g * 1.05 / cy.speed * 60 / cy.L * 12 + d["ph"]) % 12; put(o, d["sex"], "walk", k, d["x"], d["y"] + dr * 1.05 * g, d["hd"], d["col"])
            elif shot in ("unfold", "gaze", "face", "hands", "volley", "wide", "run", "side", "tower", "dust"):
                d = s.CR[i]; g0 = min(ST.start("unfold") + d["d"] + (5.2 if i % 4 else 0), blast + .15 + .7 * (d["ph"] / 12)); r = max(g - g0, 0); x, y = d["x"], d["y"]; cy = s.cy[d["sex"]]["run"]; m = max(r - .35, 0); m2 = m - .5 * (1 - math.exp(-2 * m)); y -= d["sp"] * m2; x += d["dr"] * d["sp"] * m2; x = max(min(x, 14.6), -14.6); P = ST.people(shot, t); fl = g - ST.start("tower") - 2.45 - .09 * d["ph"]; hd = 180 + math.degrees(-d["dr"])
                if fl > 0 and r > .35:                                               # the tower is down in front of them: they stop, turn and run back past the camera
                    b = max(fl - .45, 0); y += d["sp"] * (fl - (fl - .45 * (1 - math.exp(-fl / .45)))) * 0 + d["sp"] * min(fl, 9) * 1.0 - d["sp"] * .30 * (1 - math.exp(-fl * 3)) + 1.25 * d["sp"] * b; hd = hd * (1 - ST.ss(.05, .5, fl)); m2 = m2 + b * .25
                mid = (P["mara"][0] + P["ilo"][0]) / 2; cam = ST.basis(shot, t)[0] if shot in ("volley", "run", "tower", "dust", "side") else mid; lo_, hi_ = sorted((mid[1] + (.6 if mid[1] > cam[1] else -.6), cam[1])); f_ = min(max((y - cam[1]) / ((mid[1] - cam[1]) or 1), 0), 1); xc = cam[0] + (mid[0] - cam[0]) * f_ if shot != "side" else mid[0]; dy = max(lo_ - y, y - hi_, 0); sd = 1 if d["x"] > mid[0] else -1      # they part around the two of them, and around the lens, without a jump
                x += sd * min(max(1.45 - sd * (x - xc), 0), 2.6) * math.exp(-(dy / 1.5) ** 2)
                if y < ST.start("tower") and False: continue
                put(o, d["sex"], "run" if r > .35 else d["how"], int(m2 * d["sp"] / cy.speed * 60 / cy.L * 12 + d["ph"]) % 12 if r > .35 else d["ph"] % 3, x, y, (hd if r > .35 else d["turn"] + (180 - d["turn"]) * ST.ss(0, .4, r)), d["col"], d["k"])
