"""Ilo's face: the same acting rig as Mara's, reshaped to a child of about eight, with a damp fringe under the hood. Also: how either face rides its body."""
import bpy, numpy as np, math; from face import FaceRig, ss; from scene import NT; from mathutils import Matrix; from scipy.spatial import cKDTree
class ChildRig(FaceRig):
    def __init__(s, A, seed=23):
        super().__init__(A, seed); s.T0 = [np.array([v.co for v in o.data.vertices], float) for o in s.TH]
        for o in s.O[1:4]: pass
    def morph(s, V):
        """child proportions: shorter lower face, small soft nose, round cheeks, narrow chin, flat brow ridge, bigger eyes"""
        V = V.copy(); xs = V[:, 0] - s.mx; x, sg = abs(xs), np.sign(xs); y, z = V[:, 1], V[:, 2]; fr = 1 - ss(.010, .075, y); d = np.zeros_like(V); G = lambda cx, cz, rx, rz: np.exp(-((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2) * fr
        low = ss(-.012, -.040, z); q = np.clip(-z - .014, 0, None); d[:, 2] += .17 * np.minimum(q, .105) * low * (1 - ss(.05, .11, y))                       # lower face is short
        n = G(0, -.032, .0135, .017); d[:, 1] += .0066 * n; d[:, 2] += .0030 * n; d[:, 0] -= sg * x * .16 * G(.006, -.036, .016, .013); d[:, 1] += .0016 * G(0, -.006, .009, .016)          # nose
        d[:, 0] += sg * .0040 * G(.043, -.046, .020, .024); d[:, 1] -= .0036 * G(.034, -.050, .019, .022)                                                        # cheeks
        d[:, 0] -= sg * x * .13 * ss(-.066, -.108, z) * fr; d[:, 1] += .0040 * G(0, -.100, .024, .016)                                                             # chin
        d[:, 1] -= .0030 * G(0, .052, .040, .026); d[:, 1] += .0016 * G(.012, .018, .020, .007); d[:, 0] -= sg * x * .10 * G(.010, -.073, .030, .012)               # forehead, brow ridge, small mouth
        ex = np.where(xs < 0, V[:, 0], 2 * s.mx - V[:, 0]); r = np.sqrt(ex ** 2 + y ** 2 + z ** 2); k = .085 * (1 - ss(s.R * 1.35, s.R * 3.0, r)); d[:, 0] += np.where(xs < 0, 1, -1) * ex * k; d[:, 1] += y * k; d[:, 2] += z * k
        return V + d
    def express(s, **k):
        s.skin.data.vertices.foreach_set("co", s.neck(s.morph(s.act(s.V0, s.wj, **k))).astype("f4").ravel()); s.skin.data.update(); a = math.radians(k.get("jaw", 0)); c_, s_ = math.cos(a), math.sin(a)
        for i, (o, V) in enumerate(zip(s.TH, s.T0)):
            if i: y, z = V[:, 1] - .055, V[:, 2] + .030; V = np.stack([V[:, 0], .055 + y * c_ - z * s_, -.030 + y * s_ + z * c_], 1)
            o.data.vertices.foreach_set("co", s.morph(V).astype("f4").ravel()); o.data.update()
        for o in s.O:
            if o.name.split(".")[0] in ("eye_lash", "eye_brow", "eye_hair"): o.data.position_data.foreach_set("vector", s.morph(s.act(s.rest[o.name], None, **k)).astype("f4").ravel()); o.data.update_tag()
    def show(s, on): super().show(on)
    def skinmat(s):
        k = NT("iloface"); v = k.coord(); sp = k.n("ShaderNodeSeparateXYZ"); k.l(v, sp.inputs[0]); x, z = k.math("ABSOLUTE", k.math("SUBTRACT", sp.outputs[0], s.mx)), sp.outputs[2]
        def spot(cx, cz, rx, rz, lo=.35): a = k.math("DIVIDE", k.math("SUBTRACT", x, cx), rx); b = k.math("DIVIDE", k.math("SUBTRACT", z, cz), rz); return k.ramp(k.math("ADD", k.math("MULTIPLY", a, a), k.math("MULTIPLY", b, b)), [(lo * .5, 1.), (1., 0.)])
        front = k.math("LESS_THAN", sp.outputs[1], .03); mot = k.noise(v, 80, 6, .6); c = k.mix(k.ramp(mot, [(.25, 0.), (.75, 1.)]), (.470, .262, .180), (.520, .305, .216)); c = k.mix(k.math("MULTIPLY", spot(.038, -.034, .024, .020), .46), c, (.56, .195, .130)); c = k.mix(k.math("MULTIPLY", spot(0., -.024, .013, .013), .42), c, (.54, .180, .120)); c = k.mix(k.math("MULTIPLY", spot(.031, -.012, .020, .007), .22), c, (.300, .130, .100)); lips = k.math("MULTIPLY", spot(0., -.0610, .0225, .0092, .75), front); c = k.mix(k.math("MULTIPLY", lips, .52), c, (.400, .135, .112)); fre = k.math("MULTIPLY", k.ramp(k.noise(v, 330, 0, .5), [(.62, 0.), (.74, 1.)]), spot(.018, -.020, .034, .020)); c = k.mix(k.math("MULTIPLY", fre, .30), c, (.270, .110, .060))
        dirt = k.math("MULTIPLY", k.ramp(k.noise(v, 19, 7, .72), [(.54, 0.), (.72, 1.)]), .34); c = k.mix(dirt, c, (.105, .076, .058)); c = k.mix(k.math("MULTIPLY", k.n("ShaderNodeAttribute", attribute_name="scalp").outputs["Fac"], .80), c, (.040, .024, .015)); k.l(c, k.b.inputs["Base Color"])
        k.b.inputs["Subsurface Weight"].default_value = .26; k.b.inputs["Subsurface Radius"].default_value = (.0040, .0015, .0008); k.b.inputs["Subsurface Scale"].default_value = 1.; po = k.n("ShaderNodeTexVoronoi"); po.inputs["Scale"].default_value = 1700; k.l(v, po.inputs["Vector"]); fine = k.noise(v, 800, 3, .6); h = k.math("ADD", k.math("MULTIPLY", k.ramp(po.outputs[0], [(0, 0.), (.30, 1.)]), .40), k.math("MULTIPLY", fine, .55)); k.bump(h, .30, .00018)
        sh = k.math("ADD", k.math("MULTIPLY", spot(0., .035, .045, .030), .06), k.math("ADD", k.math("MULTIPLY", spot(0., -.016, .012, .030), .12), k.math("MULTIPLY", lips, .16))); k.l(k.math("SUBTRACT", k.math("ADD", .44, k.math("MULTIPLY", mot, .14)), sh), k.b.inputs["Roughness"]); s.skin.data.materials.clear(); s.skin.data.materials.append(k.mat)
    def brow(s, hv, r):
        """fine, fair, short brows"""
        q = hv - s.c; n = 330; u = r.random(n) ** .9; x = np.interp(u, [0, 1], [.0165, -.0245]); th = .0024 * (1 - .6 * u) * np.clip(.5 + 3 * u, 0, 1); z = .0205 + .0050 * np.sin(np.pi * np.clip(1 - u * .95, 0, 1) * .62) - .0045 * u ** 3 + np.clip(r.normal(0, 1, n), -1.7, 1.7) * th * .62; f = q[(q[:, 1] < 0) & (abs(q[:, 2] - .022) < .03)]; dd, i = cKDTree(f[:, [0, 2]]).query(np.stack([x, z], 1), k=4); y = (f[i, 1] / (dd + 1e-4)).sum(1) / (1 / (dd + 1e-4)).sum(1); b = np.stack([x, y + .0002, z], 1); L = r.uniform(.0035, .0062, n) * (1 - .25 * u); a = np.radians(np.interp(u, [0, .22, .6, 1], [74, 32, 6, -20]) + r.normal(0, 11, n)); d = np.stack([-np.cos(a), np.full(n, -.13), np.sin(a)], 1); t = np.linspace(0, 1, 8)[None, :, None]; C = b[:, None] + d[:, None] * t * L[:, None, None] + np.array([0, .20, -.10]) * (t ** 2) * L[:, None, None]; s.hairobj("eye_brow", C, np.full(n, .000034) * r.uniform(.7, 1.1, n), .80)
    def scalp(s, r):
        """a wet fringe stuck to the forehead in clumps; the hood hides the rest"""
        V = s.V0; me = s.skin.data; me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, "i4"); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3); c = V[T].mean(1); A_, Z_ = [0, 22, 45, 60, 80, 120, 180], [.062, .060, .050, .026, .008, -.030, -.060]; az = lambda p: np.degrees(np.arctan2(abs(p[:, 0] - s.mx), -(p[:, 1] - .078))); at = me.attributes.new("scalp", "FLOAT", "POINT"); at.data.foreach_set("value", ss(-.001, .010, V[:, 2] - np.interp(az(V), A_, Z_)).astype("f4")); out = np.linalg.norm(c - [s.mx, .078, .030], axis=1) > .080
        ok = (c[:, 2] > np.interp(az(c), A_, Z_)) & (az(c) < 88) & out; T = T[ok]; Ar = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); n = 9000; i = r.choice(len(T), n, p=Ar / Ar.sum()); b = r.dirichlet([1, 1, 1], n); P = (V[T[i]] * b[..., None]).sum(1); K = cKDTree(V); N = np.empty(len(V) * 3, "f4"); me.vertices.foreach_get("normal", N); N = N.reshape(-1, 3); m = 18; C = np.zeros((n, m, 3)); C[:, 0] = P; gc = P[r.choice(n, 260)]; gi = cKDTree(gc).query(P)[1]
        side = r.normal(0, .32, 260)[gi] + (P[:, 0] - s.mx) * 9; end = r.uniform(.026, .046, 260)[gi] - .55 * abs(P[:, 0] - s.mx) + r.normal(0, .002, n); L = np.clip(np.linalg.norm(P - np.stack([P[:, 0], np.full(n, -.022), end], 1), axis=1) * 1.05, .012, .085); lift = .0012 + .0042 * r.random(260)[gi] + .0010 * r.random(n); D = np.stack([side, np.full(n, -1.), np.full(n, -.2)], 1); D /= np.linalg.norm(D, axis=1)[:, None]
        for j in range(1, m):
            q = C[:, j - 1] + D * (L / (m - 1))[:, None]; _, ix = K.query(q); nn = N[ix]; h = ((q - V[ix]) * nn).sum(1); q += nn * (lift * min(j / 4, 1) - h)[:, None] * np.where(h < lift * 2.5, 1, .30)[:, None]; D = (q - C[:, j - 1]) + np.array([0, 0, -.0011]); D /= np.linalg.norm(D, axis=1)[:, None]; C[:, j] = q
        t = np.linspace(0, 1, m); cen = np.stack([np.bincount(gi, C[:, j, a], 260) / np.maximum(np.bincount(gi, minlength=260), 1) for j in range(m) for a in range(3)], 1).reshape(260, m, 3); C += (cen[gi] - C) * (t ** .9 * .72)[None, :, None]; s.hairobj("eye_hair", C, np.full(n, .000042), .93, .40); q = s.O.pop(); q.name = "eye_hair_ilo"; s.H = q
FIT = dict(mara=((0, -.115, 1.527), 1.), ilo=((0, -.1116, 1.1606), .96))
def ride(o, w, body):
    """the head bone's motion as a matrix that carries a point of the resting body into the world"""
    W, J, R, q = o[w]; A = R @ W["Head"]; t = R @ (J["Head"] - W["Head"] @ body.J["Head"]) + q + [0, 0, .024]; M = Matrix.Identity(4)
    for i in range(3):
        for j in range(3): M[i][j] = float(A[i, j])
        M[i][3] = float(t[i])
    return M @ Matrix.Translation(FIT[w][0])
def feel(shot, w, t):
    """what each of them is going through, shot by shot"""
    e = lambda a, b: float(ss(a, b, t)); ph = 0 if w == "mara" else 1.7; pant = .5 + .5 * math.sin(6.283 * (1.9 if w == "mara" else 2.5) * t + ph); bl = max([max(0, 1 - abs(t - b) / .09) for b in ((.9, 2.3) if w == "mara" else (.45, 1.75, 3.05))])
    if shot in ("run", "side"): return dict(dart=((-9 * e(1.2, 1.35) * (1 - e(1.9, 2.05))) if w == "mara" else 0, -3 if w == "mara" else 4), pupil=.42, ex=dict(jaw=(3.0 if w == "mara" else 4.2) + 3.2 * pant, wide=4 - 30 * bl, lowlid=3, fear=.55 if w == "mara" else .9, knit=.8 if w == "mara" else .25, stretch=.55))
    if shot == "pier":                                                         # before: he shows her the kite, she looks at him more than at it
        g_ = e(1.6, 1.75) - e(3.3, 3.45); return dict(dart=((-10 * g_, 9 - 13 * g_) if w == "mara" else (3 * math.sin(t * 1.3), 13)), pupil=.24, ex=dict(jaw=.5 + .4 * pant if w == "mara" else 2.4 + .5 * pant, wide=2 - 32 * bl, lowlid=3.0, fear=0., knit=0., stretch=.42 if w == "mara" else .55))
    if shot == "volley": q = e(.12, .3); return dict(dart=(0, 9), pupil=.40, ex=dict(jaw=2 + 6 * q * (1 - .4 * e(.8, 1.6)), wide=4 + 6 * q - 26 * max(0, 1 - abs(t - .22) / .10) - 24 * bl * (t > 1), lowlid=3, fear=.5 + .5 * q, knit=.5 * (w == "mara"), stretch=.5 * q))
    if shot in ("tower", "unfold", "hands"): return dict(dart=(0, 12), pupil=.44, ex=dict(jaw=3 + 1.5 * pant, wide=8 - 34 * bl, lowlid=1, fear=.9, knit=.2, stretch=.3))
    if shot == "dust": q = e(.25, .7); return dict(dart=(0, -6), pupil=.4, ex=dict(jaw=2 + 5 * max(0, math.sin(6.283 * 1.1 * t)) ** 3, wide=5 * (1 - q) - 21 * q - 8 * bl, lowlid=2 + 7 * q, fear=.7, knit=.6 * q, stretch=.6))
    if shot == "found": q = e(1.7, 2.3); return dict(dart=(7 * math.sin(t * 2.1) * (1 - q), (-4 - 6 * q if w == "mara" else 2 + 3 * q)), pupil=.42, ex=dict(jaw=(1.6 + 1.6 * pant) * (1 - q) + .15 * q if w == "mara" else 1.6 + 1.6 * pant * (1 - .5 * q) + 1.4 * q, wide=4 + 2 * q - max(32 * bl, (34 if w == "mara" else 0) * e(2.65, 2.95)), lowlid=2.5 + 2 * q, fear=(.75 - .55 * q) if w == "mara" else .75 - .15 * q, knit=.55 if w == "mara" else .3, stretch=(.35 - .2 * q) if w == "mara" else .35 + .3 * q))
    return dict(dart=(0, 6), pupil=.40, ex=dict(jaw=1.6 + .6 * pant, wide=4 - 32 * bl, lowlid=1, fear=.5, knit=.2, stretch=.1))
