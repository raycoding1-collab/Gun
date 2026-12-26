"""GRAVEMOUTH - original creature: horned four-eyed beast skull, caged furnace heart, six wings feathered with cannon, spinal tail."""
import numpy as np, math, bpy
import timeline as TL
from scene import MB, NT, metal, emis, barrel, inst, empty, T, R, rng
from mathutils import Matrix, Vector
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter

# ---------------------------------------------------------------- SDF sculpting
class SDF:
    def __init__(s, lo, hi, h):
        s.lo, s.h = np.array(lo, float), h; ax = [np.arange(l, u, h, dtype=np.float32) for l, u in zip(lo, hi)]; s.p = np.stack(np.meshgrid(*ax, indexing="ij"), -1); s.d = np.full(s.p.shape[:3], 1e3, np.float32)
    def ell(s, c, r): q = (s.p - np.array(c, np.float32)) / np.array(r, np.float32); k = np.linalg.norm(q, axis=-1); return (k - 1) * min(r) * (.6 + .4 * np.minimum(k, 1))
    def cap(s, a, b, r0, r1=None, sq=(1, 1, 1)):
        r1 = r0 if r1 is None else r1; sq = np.array(sq, np.float32); a, b = np.array(a, np.float32), np.array(b, np.float32); ab = b - a; h = np.clip(((s.p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm((s.p - a - h[..., None] * ab) / sq, axis=-1) - (r0 + (r1 - r0) * h)
    def add(s, d, k=4.0): h = np.clip(.5 + .5 * (s.d - d) / k, 0, 1); s.d = s.d + (d - s.d) * h - k * h * (1 - h)
    def cut(s, d, k=2.5): h = np.clip(.5 - .5 * (s.d + d) / k, 0, 1); s.d = s.d + (-d - s.d) * h + k * h * (1 - h)
    def rough(s, amp, sig, seed): n = gaussian_filter(np.random.default_rng(seed).standard_normal(s.d.shape).astype(np.float32), sig); s.d += amp * n / n.std()
    def mesh(s): v, f, _, _ = marching_cubes(s.d, 0.0); return v * s.h + s.lo, f[:, ::-1]
def mir(f): f(1); f(-1)
def skull():
    g = SDF((-46, -116, -36), (46, 30, 48), .8)
    g.add(g.ell((0, -16, 11), (29, 33, 25))); g.add(g.cap((0, -34, 5), (0, -98, -3), 21, 9.5, (1, 1, .86)), 9); g.add(g.cap((0, -28, 29), (0, -92, 8), 5, 3), 7)
    def side(s):
        g.add(g.cap((s * 5, -46, 25), (s * 33, -28, 21), 5.5, 6.5), 5); g.add(g.cap((s * 33, -28, 20), (s * 36, -12, 6), 6, 4.5), 4); g.add(g.cap((s * 35, -14, -6), (s * 15, -70, -6), 6.5, 5), 5); g.add(g.ell((s * 25, -4, -8), (11, 14, 12)), 6)
        g.add(g.cap((s * 9, -58, 17), (s * 21, -52, 8), 3.4, 3), 3); g.add(g.cap((s * 24, -8, 30), (s * 30, 4, 38), 10, 8), 6)
    mir(side)
    def cuts(s):
        g.cut(g.ell((s * 22, -43, 11), (10.5, 13, 8.4)), 2); g.cut(g.ell((s * 13, -44, 9), (8, 9, 6)), 3); g.cut(g.ell((s * 17.5, -65, 6), (6.5, 8, 4.4)), 1.6); g.cut(g.ell((s * 4.6, -99, 3), (3.4, 9, 5)), 1.5); g.cut(g.ell((s * 34, -4, 8), (7, 11, 9)), 3)
        for k in range(4): g.cut(g.cap((s * (13 - k * 1.6), -72 - 6 * k, 9 - 1.6 * k), (s * (17 - k * 2), -70 - 6 * k, 2 - k), .9), 1.2)
    mir(cuts); g.cut(g.ell((0, -58, -22), (15, 54, 17)), 3); g.cut(g.cap((0, -10, -20), (0, 40, -14), 13), 4)
    def teeth(s):
        for i in range(12):
            u = i / 11; x = s * (18.5 - 11.5 * u ** 1.4); y = -46 - 51 * u; L = (9 + 5 * math.sin(i * 2.1)) * (1.75 if i in (8, 11) else 1); g.add(g.cap((x, y, -8 + 1 * u), (x * 1.06, y - 3, -13 - L), 3.0, .35), 1.6)
    mir(teeth); g.rough(.20, 2.4, 1); g.rough(.10, .9, 2); g.rough(.6, 8, 3); return g.mesh()
def jaw():
    g = SDF((-38, -112, -34), (38, 16, 34), .8)
    def side(s):
        g.add(g.cap((s * 26, 0, 4), (s * 22, -26, -12), 8, 7, (.7, 1, 1)), 4); g.add(g.cap((s * 22, -26, -12), (s * 7, -92, -9), 7, 5.5, (.75, 1, 1)), 4); g.add(g.cap((s * 24, 2, 4), (s * 25, -2, 16), 5, 3), 4)
        for i in range(11):
            u = i / 10; x = s * (18.5 - 12 * u ** 1.3); y = -34 - 58 * u; L = (8 + 5 * math.sin(i * 1.7 + 1)) * (1.9 if i == 9 else 1); g.add(g.cap((x, y, -6), (x * 1.05, y - 3, 1 + L), 2.9, .35), 1.6)
        g.add(g.cap((s * 6, -90, -14), (s * 12, -78, -26), 4, .8), 3)
    mir(side); g.add(g.ell((0, -92, -10), (10, 8, 7)), 4); g.rough(.2, 2.4, 4); g.rough(.1, .9, 5); return g.mesh()
def vertebra():
    g = SDF((-20, -20, -8), (20, 26, 8), .55); g.add(g.cap((0, 0, -4), (0, 0, 4), 8, 8, (1, .9, 1)), 2); g.cut(g.ell((0, -10, 0), (6, 4, 3)), 2)
    g.add(g.cap((0, 6, 0), (0, 23, -4), 3.2, .9), 3); [g.add(g.cap((s * 6, 3, 0), (s * 17, 8, -2), 2.8, .9), 3) for s in (1, -1)]; g.rough(.25, 1.8, 6); return g.mesh()

def tube(m, P, r, n=12, mat=0, ridge=None):
    P = np.asarray(P, float); r = np.broadcast_to(r, len(P)); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(t[0], [.31, .2, .93]); u /= np.linalg.norm(u); V = []; a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for i in range(len(P)):
        u = u - t[i] * (u @ t[i]); u /= np.linalg.norm(u); w = np.cross(t[i], u); q = r[i] * (1 if ridge is None else ridge[i]); V.append(P[i] + q * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((len(P) - 1) * n + j for j in range(n))]; m.add(np.concatenate(V), f, mat)
def bez(c, n):
    c = np.array(c, float); u = np.linspace(0, 1, n)[:, None]; k = len(c) - 1; return sum(math.comb(k, i) * (1 - u) ** (k - i) * u ** i * c[i] for i in range(k + 1))

# ---------------------------------------------------------------- materials
def bone_mat():
    m = NT("bone"); v = m.coord(); big = m.noise(v, .045, 6, .6); fine = m.noise(v, .8, 7, .72); st = m.noise(m.coord((1, .10, 1)), .34, 9, .74); geo = m.n("ShaderNodeNewGeometry"); cav = m.ramp(geo.outputs["Pointiness"], [(.40, 0.), (.52, 1.)])
    c = m.mix(m.ramp(big, [(.35, 0.), (.65, 1.)]), (.25, .21, .155), (.42, .37, .29)); c = m.mix(m.ramp(st, [(.40, 1.), (.62, 0.)]), c, (.075, .045, .026)); c = m.mix(cav, (.035, .02, .014), c); c = m.mix(.55, c, m.ramp(fine, [(.32, .38), (.62, 1.)]), "MULTIPLY")
    m.l(c, m.b.inputs["Base Color"]); m.l(m.ramp(st, [(.3, .30), (.7, .62)]), m.b.inputs["Roughness"]); m.bump(m.math("ADD", fine, m.math("MULTIPLY", st, .8)), .55, .5); m.b.inputs["Coat Weight"].default_value = .22; m.b.inputs["Coat Roughness"].default_value = .15; return m.mat
def sinew_mat():
    m = NT("sinew"); f = m.noise(m.coord((1, 1, .2)), .9, 6, .7); m.l(m.mix(m.ramp(f, [(.35, 0.), (.65, 1.)]), (.030, .006, .006), (.17, .022, .016)), m.b.inputs["Base Color"]); m.b.inputs["Roughness"].default_value = .28; m.b.inputs["Coat Weight"].default_value = .6; m.bump(f, .7, .5); return m.mat
def heart_mat():
    m = NT("heart"); v = m.coord(); w = m.noise(v, .085, 7, .66); crack = m.ramp(w, [(.40, 0.), (.50, 1.), (.60, 0.)]); hot = m.mix(crack, (.16, .012, .001), (1.0, .30, .055)); m.l(hot, m.b.inputs["Emission Color"]); m.b.inputs["Base Color"].default_value = (.02, .01, .008, 1); m.b.inputs["Emission Strength"].default_value = 20; return m.mat
def materials():
    G = dict(iron=metal("iron", (.040, .042, .046), (.082, .084, .088), (.085, .036, .018), .54, .70, (.25, .55), .09), wear=metal("wear", (.34, .32, .29), (.20, .19, .175), (.10, .07, .05), .6, .8, (.22, .42), .3), bone=bone_mat(), sinew=sinew_mat(), core=heart_mat(),
             eye=emis("eye", (1.0, .17, .025), 0), hot=emis("hot", (1.0, .23, .035), 0), bore=NT("bore").mat)
    b = G["bore"].node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.004, .004, .004, 1); b.inputs["Roughness"].default_value = .9; return G

# ---------------------------------------------------------------- build
def raw(name, vf, mat, parent): m = MB(); m.add(vf[0], [tuple(q) for q in vf[1].tolist()], 0); o = m.obj(name, [mat], 0, 180); o.parent = parent; return o
def build(G):
    M = [G["iron"], G["bone"], G["wear"], G["bore"], G["hot"], G["sinew"]]; C = {}; hide = []; root = C["root"] = empty("root"); r = np.random.default_rng(21)
    head = C["head"] = empty("head", root); raw("skull", skull(), G["bone"], head); jw = C["jaw"] = empty("jaw", head); jw.location = (0, -4, -16); raw("jaw", jaw(), G["bone"], jw)
    for x, y, z, q in ((19, -38, 11, 3.3), (15.5, -60, 6, 1.9)):
        for s in (1, -1): e = MB(); e.lathe([(q * math.sin(a), -q * math.cos(a), 0) for a in np.linspace(.001, 3.14, 12)], 18); e = e.obj("eye", [G["eye"]], 0, 60); e.parent = head; e.location = (s * x, y, z)
    # horns: two great sweeping pairs, a crest of spikes, and a mane of gun barrels
    h = MB()
    for s in (1, -1):
        for c, r0, n in (([(s * 26, -2, 34), (s * 62, 26, 62), (s * 112, 20, 66), (s * 122, -44, 104), (s * 84, -70, 150)], 11.5, 90), ([(s * 31, -2, 12), (s * 66, 22, 8), (s * 88, -14, -14), (s * 74, -62, -10)], 7.5, 60), ([(s * 14, 2, 36), (s * 26, 30, 66), (s * 40, 34, 104), (s * 34, 6, 134)], 6.5, 60)):
            P = bez(c, n); u = np.linspace(0, 1, n); tube(h, P, r0 * (1 - u) ** .8 + .25, 18, 1, 1 + .085 * np.sin(u * n * .85) * (1 - u) + .03 * r.standard_normal(n))
        for k in range(6): P = bez([(s * (4 + k * 4.6), -36 + k * 5, 34 - k * 1.5), (s * (5 + k * 5.4), -28 + k * 5, 44), (s * (6 + k * 6.6), -8 + k * 5, 50 + 5 * (k % 3))], 14); tube(h, P, 2.6 * (1 - np.linspace(0, 1, 14)) + .15, 9, 1)
    h = h.obj("horns", M, 0, 180); h.parent = head
    mg = [barrel(L, q, 1.4, 6, 14).obj(f"mane{L}", M, .1, 35, 2) for L, q in ((58, 1.7), (84, 2.2), (112, 2.6))]; hide += mg
    for i in range(46):
        a = r.uniform(-78, 78); el = r.uniform(8, 66); inst(mg[int(r.integers(0, 3))], "mane", head, T(24 * math.sin(math.radians(a)), 8 + 5 * r.random(), 12 + 20 * math.cos(math.radians(a)) * r.random()) @ R("Y", a * .85) @ R("X", -el) @ T(0, 0, -8))
    tg = MB(); tg.lathe([(0, 0, 0), (9.6, 0, 2), (9.6, 26, 2), (8.4, 27, 0), (8.4, 31, 4), (7.9, 31.5, 4), (7.9, 34, 0), (8.4, 34.5, 0), (8.4, 62, 2), (7.4, 63, 0), (7.4, 66, 4), (7.0, 66.4, 4), (7.0, 69, 0), (7.4, 69.4, 0), (7.4, 88, 2), (10.4, 89, 0), (10.4, 93, 2), (7, 93.6, 3), (7, 95.4, 0), (10.8, 96, 0), (11.2, 102, 2), (10.4, 104, 2), (5.6, 104, 3), (5.4, 60, 4), (0, 59, 4)], 40)
    for i in range(6): Mz = TL.rotz(60 * i); tg.box(Mz @ np.array([8.6, 0, 46]), (2, 2.4, 82), 0, Mz, .8)
    tg = C["throat"] = tg.obj("throatGun", M, .18, 35, 2); tg.parent = head
    # spine, neck, tail
    vt = raw("vert", vertebra(), G["bone"], None); hide.append(vt); C["tail"] = []
    neck = bez([(0, -8, 98), (0, 22, 86), (0, 26, 50), (0, 20, 10), (0, 16, -30), (0, 8, -62)], 17)
    def frame(P, i, sc): z = P[max(i - 1, 0)] - P[min(i + 1, len(P) - 1)]; z = Vector(z).normalized(); x = Vector((1, 0, 0)); y = z.cross(x).normalized(); x = y.cross(z); return Matrix(((x[0] * sc, y[0] * sc, z[0] * sc, P[i][0]), (x[1] * sc, y[1] * sc, z[1] * sc, P[i][1]), (x[2] * sc, y[2] * sc, z[2] * sc, P[i][2]), (0, 0, 0, 1)))
    C["frame"] = frame
    for i in range(17): inst(vt, "v", root, frame(neck, i, 1.0 + .25 * math.sin(i / 16 * 3)))
    q = barrel(30, 1.2, 1.4, 3, 12).obj("quill", M, .07, 35, 2); hide.append(q)
    for i in range(40):
        e = empty("tl", root); C["tail"].append(e); inst(vt, "tv", e, Matrix())
        if i % 2 == 0 and i < 36:
            for s in (1, -1): inst(q, "quill", e, T(s * 9, 5, 0) @ R("Y", s * 128) @ R("X", -18))
    # ribs: hinged cage, sternum plates of iron; organs of sinew
    C["ribs"] = []
    for j in range(10):
        z = 66 - 12.2 * j; w = 41 * (1 - .055 * abs(j - 3) ** 1.35) ; d = 37 * (1 - .05 * abs(j - 3) ** 1.3)
        for s in (1, -1):
            e = empty("rib", root); e.location = (s * 6, 24 - .10 * abs(j - 3), z); C["ribs"].append((e, s, j)); th = np.linspace(.08, 2.72 - .05 * j, 34); P = np.stack([s * (w * np.sin(th) - 3), -d * (1 - np.cos(th)) * .92, -15 * np.sin(th * .55) - 7 * (th / 2.7) ** 2], 1); u = np.linspace(0, 1, 34)
            b = MB(); tube(b, P, (4.1 - 2.6 * u ** 1.5) * (1 - .5 * np.clip((u - .93) / .07, 0, 1)), 12, 1, 1 + .05 * r.standard_normal(34)); 
            for k in range(3): c = P[8 + 6 * k]; b.lathe([(0, -2.2, 0), (4.9 - .5 * k, -2.2, 2), (4.9 - .5 * k, 2.2, 2), (0, 2.2, 0)], 14, M=np.array(Vector(P[9 + 6 * k] - P[7 + 6 * k]).to_track_quat("Z", "Y").to_matrix()), o=c)
            b = b.obj("ribm", M, 0, 60); b.parent = e
    k = MB(); k.lathe([(1, 0)], 3) if False else None
    g = SDF((-30, -32, -4), (30, 32, 60), 1.0); g.add(g.ell((0, 0, 28), (21, 19, 25)), 5); g.add(g.ell((8, 2, 46), (13, 12, 12)), 7); g.rough(1.5, 5, 8); g.rough(.5, 1.6, 9); ht = C["heart"] = raw("heart", g.mesh(), G["core"], root); ht.location = (0, 0, -4)
    sn = MB()
    for i in range(90):                                                               # sinew strung inside the cage and up the neck
        a, b_ = r.uniform(0, 6.28, 2); z0, z1 = r.uniform(-62, -20), r.uniform(48, 98); R0, R1 = r.uniform(12, 26), (r.uniform(8, 24) if z1 < 74 else r.uniform(8, 15)); y1 = 10 if z1 < 74 else 0
        P = bez([(R0 * math.cos(a), 8 + R0 * .8 * math.sin(a), z0), (34 * math.cos(a), 6 + 28 * math.sin(a), z0 * .6), (30 * math.cos(b_), 8 + 26 * math.sin(b_), z1 * .5), (R1 * math.cos(b_), y1 + R1 * .8 * math.sin(b_), z1)], 18); tube(sn, P, r.uniform(.7, 2.3) * (1 + .5 * np.abs(np.linspace(-1, 1, 18)) ** 2), 8, 5 if r.random() < .7 else 0)
    for i in range(26):
        a = r.uniform(0, 6.28); P = bez([(15 * math.cos(a), 10 + 12 * math.sin(a), -40), (13 * math.cos(a), 10 + 10 * math.sin(a), -66), (6 * math.cos(a), 12 + 6 * math.sin(a), -100)], 14); tube(sn, P, np.linspace(2.4, .6, 14), 8, 5)
    sn = sn.obj("sinew", M, 0, 180); sn.parent = root
    # shoulders: iron yokes bristling with casemate guns
    cg = barrel(34, 1.8, 1.4, 4, 14).obj("caseGun", M, .1, 35, 2); hide.append(cg)
    for s in (1, -1):
        y = MB()
        for k in range(5): y.lathe([(0, 25 - 3 * k, 0), (13 + 3.2 * k, 21 - 3.4 * k, 1 if k % 2 else 0), (22 + 3 * k, 9 - 4.4 * k, 2), (23 + 3 * k, 5 - 4.6 * k, 0), (20 + 3 * k, 5 - 4.6 * k, 0)], 28, o=(s * (30 + 2.5 * k), 10, 58 - 5 * k), M=np.array((R("Y", s * (22 + 8 * k))).to_3x3()))
        for k in range(60): a = r.uniform(0, 6.28); q_ = r.uniform(8, 24); y.box((s * 34 + q_ * math.cos(a), 10 + q_ * math.sin(a), 80 - q_ * .62), tuple(r.uniform(1, 5, 3)), int(r.choice([0, 0, 2])))
        y = y.obj("yoke", M, .25, 32, 2); y.parent = root
        for k in range(15): inst(cg, "cg", root, T(s * r.uniform(24, 48), r.uniform(-8, 24), r.uniform(60, 76)) @ R("Z", r.uniform(-30, 30)) @ R("Y", s * r.uniform(8, 62)) @ R("X", r.uniform(-20, 62)))
    # wings: bone arms + cannon feathers
    arm = MB(); u = np.linspace(0, 1, 26); tube(arm, np.stack([0 * u, 0 * u, u], 1), .075 * (1 - .38 * np.sin(u * math.pi)) , 14, 1)
    for a in np.linspace(0, 6.28, 7)[:-1]: tube(arm, np.stack([.075 * np.cos(a + u * 1.3), .075 * np.sin(a + u * 1.3), .04 + .92 * u], 1), .017, 7, 5 if a % 2 < 1 else 0)
    for z in (.2, .42, .64, .86): arm.lathe([(0, z - .02, 0), (.098, z - .02, 2), (.098, z + .02, 2), (0, z + .02, 0)], 18)
    arm = arm.obj("arm", M, 0, 50); hide.append(arm); kn = MB(); kn.lathe([(8.6 * math.sin(a), -8.6 * math.cos(a), 0) for a in np.linspace(.01, 3.13, 10)], 18); kn.lathe([(0, -9, 0), (6, -9, 2), (6, 9, 2), (0, 9, 0)], 20, M=np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])); kn = kn.obj("knuckle", M, .15, 40, 2); hide.append(kn)
    C["arms"] = [[inst(arm, "arm", root, Matrix()) for _ in range(3)] + [inst(kn, "kn", root, Matrix()) for _ in range(4)] for _ in range(6)]; fm = {}; C["feat"] = []
    for f in TL.feathers(TL.state("volley", 2)):
        L = int(round(f[2] / 12) * 12); 
        if L not in fm:
            w = 1.35 + L * .0088; b = barrel(L, w, 1.5, 8 if L > 80 else 5, 16); b.box((0, 0, L * .13), (w * 3.4, w * 4.4, L * .26), 0, None, .8); b.box((0, w * 1.4, L * .30), (w * 1.5, w * 1.6, L * .42), 0, None, .6)
            for k in range(6): b.box((0, 0, L * (.29 + .05 * k)), (w * 3.1, w * 3.1, L * .012), 2)
            for x in (-1, 1): b.lathe([(0, 0, 0), (w * .5, 0, 0), (w * .5, L * .4, 2), (w * .3, L * .4, 2), (w * .3, L * .6, 2), (0, L * .6, 0)], 9, o=(x * w * 1.6, 0, 0)); b.box((x * w * 1.75, -w * .6, L * .12), (w * .2, w * .7, L * .16), 4)
            b = b.obj(f"feather{L}", M, .1, 35, 2); hide.append(b); fm[L] = b
        C["feat"].append(inst(fm[L], "fe", root, Matrix()))
    for o in hide: bpy.data.objects.remove(o)
    return C

EVENTS = {}
def load_events(shot):
    d = {}
    for e in TL.volleys(shot): d.setdefault((e["kind"], e["idx"]), []).append(e["t0"])
    EVENTS[shot] = d
def zframe(p, d, up=(0, 0, 1), sx=1.0, sz=1.0):
    z = Vector(d).normalized(); x = Vector(up).cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x); return Matrix(((x[0] * sx, y[0] * sx, z[0] * sz, p[0]), (x[1] * sx, y[1] * sx, z[1] * sz, p[1]), (x[2] * sx, y[2] * sx, z[2] * sz, p[2]), (0, 0, 0, 1)))
def emi(m, v): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
def pose(C, G, shot, t):
    s = TL.state(shot, t); C["root"].matrix_world = T(0, 0, s["z"]) @ Matrix(TL.root_rot(s)).to_4x4(); hp, hr = TL.head_frame(s); C["head"].matrix_local = T(*hp) @ Matrix(hr).to_4x4(); C["jaw"].rotation_euler.x = math.radians(38 * s["jaw"])
    C["throat"].matrix_local = T(0, -30 + 34 * (1 - s["gun"]) + 0, -11) @ T(0, -(62 * s["gun"] + 28 - 104) + s["recoil"], 0) @ R("X", 90 + 3.4)
    ev = EVENTS.get(shot, {}); cnt = [0, 0]
    for o, f in zip(C["feat"], TL.feathers(s)):
        i = cnt[f[5]]; cnt[f[5]] += 1; kick = min(11, sum(9 * math.exp(-(t - q) * 6) for q in ev.get((("pri", "cov")[f[5]], i), []) if 0 <= t - q < 1)); o.matrix_local = zframe(f[0] - f[1] * kick, f[1], (0, -1, .01))
    n = 0
    for side in (-1, 1):
        for k in range(3):
            J, w = TL.wing_joints(s, side, k); A = C["arms"][n]; n += 1
            for q in range(3): d = J[q + 1] - J[q]; L = np.linalg.norm(d); A[q].matrix_local = zframe(J[q], d, (0, 1, 0), 72 - 13 * q - 6 * k, L)
            for q in range(4): A[3 + q].matrix_local = T(*J[q]) @ Matrix.Scale(1.0 - .16 * q, 4)
    P = TL.tail_points(s); 
    for i, e in enumerate(C["tail"]): e.matrix_local = C["frame"](P, i, 1.15 - .85 * (i / 39) ** 1.1)
    for e, sd, j in C["ribs"]: e.rotation_euler = (0, 0, math.radians(sd * (4 + 46 * s["ribs"] * (1 - .05 * j))))
    b = 1 + .12 * math.sin(t * 7); C["heart"].scale = (b ** .2,) * 3; emi(G["core"], 30 * s["core"] * b); emi(G["eye"], 11 * s["eyes"]); emi(G["hot"], 14 * s["charge"] + (.5 if s["wing"] > .9 else 0)); return s
