"""Ordinary harbour-town cars, built as real bodies: curved sections, tumblehome, inset glass with seals, cut wheel arches, spoked rims, lamps that wrap the corners."""
import numpy as np, math
from scipy.interpolate import PchipInterpolator as PC
from mathutils import Vector; from mathutils.bvhtree import BVHTree
from scene import MB
PAINT, GLASS, RUBBER, CHROME, DARK, TAIL, HEAD = range(7)
KIND = dict(                                                                   # length, width, roof line (y, z), shoulder line (y, z), centre pillars
    saloon=(4.50, 1.80, [(-2.25, .90), (-2.17, 1.00), (-1.72, 1.04), (-1.60, 1.07), (-.92, 1.38), (-.25, 1.43), (.10, 1.40), (.95, .955), (1.10, .925), (1.85, .80), (2.14, .71), (2.25, .62)], [(-2.25, .86), (-2.10, .95), (-1.2, .93), (0, .90), (1.0, .865), (1.85, .755), (2.25, .58)], [(-.10, .05), (-1.02, .06)]),
    hatch=(4.05, 1.76, [(-2.02, .84), (-1.96, .98), (-1.86, 1.05), (-1.48, 1.40), (-.9, 1.48), (-.2, 1.49), (.18, 1.45), (.92, .985), (1.08, .95), (1.65, .84), (1.92, .74), (2.02, .64)], [(-2.02, .82), (-1.85, .95), (-1.0, .94), (0, .91), (.95, .885), (1.6, .79), (2.02, .60)], [(-.10, .05), (-1.05, .07)]),
    estate=(4.62, 1.80, [(-2.31, .86), (-2.24, 1.02), (-2.14, 1.08), (-1.82, 1.40), (-1.2, 1.46), (-.2, 1.47), (.12, 1.43), (.98, .955), (1.14, .925), (1.9, .80), (2.2, .71), (2.31, .62)], [(-2.31, .84), (-2.12, .94), (-1.2, .93), (0, .90), (1.0, .865), (1.9, .755), (2.31, .58)], [(-.10, .05), (-1.05, .06), (-1.62, .05)]),
    van=(4.95, 1.94, [(-2.47, 1.72), (-2.42, 1.90), (-2.25, 1.97), (-.5, 1.99), (.55, 1.96), (.80, 1.90), (1.62, 1.16), (1.78, 1.10), (2.22, .93), (2.40, .80), (2.47, .68)], [(-2.47, 1.12), (-1, 1.12), (.6, 1.10), (1.6, 1.02), (2.2, .86), (2.47, .64)], [(-.02, .07)]))
S_SIDE = [(0., .195), (.50, .195), (.86, .20), (.95, .225), (.975, .29), (.985, .36), (.996, .45), (1.0, .54), (1.0, .61), (.994, .67)]
S_BELT = [(.984, -.115), (.973, -.06), (.957, -.018), (.930, 0.)]; S_GH = [.05, .10, .28, .46, .64, .80, .87]; S_TOP = [(.985, .925), (.95, .960), (.89, .984), (.82, .994), (.64, 1), (.45, 1), (.25, 1), (.0, 1)]
def blob(m, c, d, mat, p=3.2, n=14, k=8):
    """a rounded block"""
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(-np.pi / 2, np.pi / 2, k), indexing="ij"); f = lambda x: np.sign(x) * np.abs(x) ** (2 / p); V = np.stack([f(np.cos(b)) * f(np.cos(a)), f(np.cos(b)) * f(np.sin(a)), f(np.sin(b))], -1) * np.array(d) / 2 + np.array(c); m.add(V.reshape(-1, 3), [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)], mat)
def wheel(m, x, y, sx, style, R=.325):
    A = np.array([[0, 0, sx], [0, 1, 0], [-1, 0, 0.]]); o = (x, y, R); q = [(R * .70, .085, RUBBER), (R * .74, .098, RUBBER), (R * .90, .102, RUBBER), (R * .965, .088, RUBBER), (R * .995, .060, RUBBER), (R, .03, RUBBER), (R, .026, RUBBER), (R * .985, .024, RUBBER), (R * .985, .018, RUBBER), (R, .016, RUBBER), (R, -.03, RUBBER), (R * .985, -.032, RUBBER), (R * .985, -.038, RUBBER), (R, -.04, RUBBER), (R * .97, -.085, RUBBER), (R * .7, -.10, RUBBER)]
    m.lathe(q, 48, RUBBER, M=A, o=o); m.lathe([(R * .70, .086, CHROME), (R * .685, .092, CHROME), (R * .665, .080, CHROME), (R * .650, .02, CHROME), (R * .64, -.09, CHROME)], 48, CHROME, M=A, o=o); m.lathe([(0, -.005, DARK), (R * .42, -.005, CHROME), (R * .43, -.02, DARK), (R * .64, -.03, DARK)], 32, DARK, M=A, o=o); m.lathe([(0, .068, CHROME), (R * .11, .066, CHROME), (R * .15, .05, CHROME), (R * .20, .01, CHROME)], 20, CHROME, M=A, o=o)
    n = (5, 7, 10)[style]; w = (.062, .040, .026)[style]
    for k in range(n):
        a = 2 * math.pi * k / n + .3; c, s = math.cos(a), math.sin(a); M = A @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); P = np.array([[R * .10, .058], [R * .30, .062], [R * .52, .070], [R * .67, .082]]); W = [w * 1.25, w * .85, w * .8, w * 1.2]; V = []
        for (r_, z_), w_ in zip(P, W): V += [(r_, -w_ / 2, z_ - .030), (r_, -w_ / 2 * .72, z_), (r_, w_ / 2 * .72, z_), (r_, w_ / 2, z_ - .030)]
        m.add(np.array(V) @ M.T + np.array(o), [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(3) for j in range(3)], CHROME)
def car(G, i):
    kind = ("saloon", "hatch", "estate", "van", "hatch", "saloon", "saloon", "hatch")[i % 8]; r = np.random.default_rng(i); L, W, roof, belt, pil = KIND[kind]; T, B = PC(*np.array(roof).T), PC(*np.array(belt).T); RE = .17; yw = (-L / 2 + .84, L / 2 - .86); RA = .385
    ys = np.unique(np.concatenate([np.linspace(-L / 2 + RE, L / 2 - RE, 128)] + [np.array([p - w, p + w]) for p, w in pil])); u = np.sin(np.linspace(0, 1, 9)[1:] * np.pi / 2); st = [(y, 1.) for y in ys]; cap = [(RE * k, 1 - .20 * (1 - math.sqrt(1 - k * k))) for k in u]; inn = [(RE + .020 * (1 - s), .80 * s) for s in (.86, .66, .44, .22, .02)]
    st = [(-L / 2 + RE - d, s) for d, s in (cap + inn)[::-1]] + st + [(L / 2 - RE + d, s) for d, s in cap + inn]; Y = np.array([a for a, _ in st]); SC = np.array([b for _, b in st]); yc = np.clip(Y, -L / 2, L / 2); tz, bz = T(yc), B(yc); hw = W / 2 * (1 - .055 * np.clip(yc / (L / 2), 0, 1) ** 3 - .10 * np.abs(yc / (L / 2)) ** 9 - .03 * np.clip(-yc / (L / 2), 0, 1) ** 3); h = np.maximum(tz - bz, .012); xt = .925 - (.20 if kind != "van" else .13) * np.clip(h / .45, 0, 1)
    rows = [(hw * a, np.full(len(Y), z)) for a, z in S_SIDE]; rows = [(x, np.minimum(z, bz - .14 + .02 * j / 10)) for j, (x, z) in enumerate(rows)] + [(hw * a, bz + d) for a, d in S_BELT] + [(hw * (.930 + (xt - .930) * k), bz + h * k) for k in S_GH] + [(hw * xt * a * (1 if a < .97 else 1), bz + h * z + .022 * (1 - (a) ** 2)) for a, z in S_TOP]
    X = np.stack([a for a, _ in rows], 1); Z = np.stack([b for _, b in rows], 1); cz = .56; X = X * SC[:, None]; Z = cz + (Z - cz) * SC[:, None]; ns = X.shape[1]; V = np.concatenate([np.stack([np.concatenate([-X, X[:, ::-1][:, 1:]], 1), np.repeat(Y[:, None], 2 * ns - 1, 1), np.concatenate([Z, Z[:, ::-1][:, 1:]], 1)], -1)]); ny, nn = V.shape[:2]; V = V.reshape(-1, 3).copy()
    iG0 = len(S_SIDE) + len(S_BELT); slope = np.gradient(tz, Y + 1e-9 * np.arange(ny)); F, M = [], []; cut = np.zeros(len(V), bool); keep = np.zeros(len(V), bool)
    for a in range(ny - 1):
        ym = (Y[a] + Y[a + 1]) / 2; hm = (h[a] + h[a + 1]) / 2; sl = (slope[a] + slope[a + 1]) / 2; pillar = any(abs(ym - p) < w for p, w in pil)
        for b in range(nn - 1):
            q = (a * nn + b, (a + 1) * nn + b, (a + 1) * nn + b + 1, a * nn + b + 1); j = min(b, nn - 2 - b); c = V[list(q)].mean(0); mat = PAINT                 # j: row below, counted from the sill
            if j < 16 and abs(c[0]) > W * .27 and any((c[1] - y) ** 2 + (c[2] - .325) ** 2 < RA ** 2 for y in yw) and c[2] < .325 + RA: cut[list(q)] = True; continue
            if iG0 <= j + 1 <= iG0 + 6 and hm > .17 and not (kind == "van" and ym < -.02):
                e = j + 1 - iG0; mat = DARK if e in (0, 6) or pillar else GLASS
                if hm < .20: mat = DARK
            elif j >= ns - 6 and abs(sl) > .30 and hm > .10 and (T(ym) > B(0) + .07) and not (kind == "van" and ym < 0): mat = GLASS if j >= ns - 5 else DARK
            elif c[2] < .285: mat = DARK
            keep[list(q)] = True; F.append(q); M.append(mat)
    for n_ in np.nonzero(cut & keep)[0]:                                          # the cut edge becomes a true arch
        y = min(yw, key=lambda y: abs(V[n_, 1] - y)); d = V[n_, 1:] - [y, .325]; l = np.linalg.norm(d); V[n_, 1:] = np.array([y, .325]) + d / max(l, 1e-6) * RA if V[n_, 2] > .21 else V[n_, 1:]
    body = BVHTree.FromPolygons([tuple(v) for v in V], F); m = MB()
    gl = {f for q, k in zip(F, M) if k == GLASS for f in q}; no = [f for q, k in zip(F, M) if k != GLASS for f in q]; inner = np.array(sorted(gl - set(no)), int); C = np.stack([0 * V[:, 0], V[:, 1], np.minimum(V[:, 2], .9)], 1); D_ = V - C; D_ /= np.linalg.norm(D_, axis=1)[:, None] + 1e-9; V[inner] -= D_[inner] * .009      # glass sits inside its seal
    m.add(V, F, M); m.add([(-W * .42, -L / 2 + .15, .205), (W * .42, -L / 2 + .15, .205), (W * .42, L / 2 - .15, .205), (-W * .42, L / 2 - .15, .205)], [(0, 1, 2, 3)], DARK)
    def patch(a0, a1, z0, z1, mat, front, off=.006, na=14, nz=5, dz=None, taper=0.):
        """a piece that follows the body: a0..a1 degrees round the corner from straight ahead"""
        s_ = 1 if front else -1; o = np.array([0, s_ * (L / 2 - .95), 0.]); P = []
        for a in np.linspace(a0, a1, na):
            for v in np.linspace(0, 1, nz):
                k = (a - a0) / (a1 - a0 + 1e-9); z = z0 + (z1 - z0) * (v * (1 - taper * (1 - k)) + taper * (1 - k) * .5) + (dz * abs(k) if dz else 0); d = np.array([math.sin(math.radians(a)), s_ * math.cos(math.radians(a)), 0]); hit = body.ray_cast(Vector(o + d * 4 + [0, 0, z]), Vector(-d)); p = np.array(hit[0]) if hit[0] else o + d * .9 + [0, 0, z]; n_ = np.array(hit[1]) if hit[0] else d; n_ = n_ * np.sign(n_ @ d); P.append(p + n_ * off * (1 if 0 < v < 1 and 0 < k < 1 else -.6))
        m.add(P, [(i_ * nz + j_, (i_ + 1) * nz + j_, (i_ + 1) * nz + j_ + 1, i_ * nz + j_ + 1) for i_ in range(na - 1) for j_ in range(nz - 1)], mat)
    fz, rz = (.70, 1.02) if kind == "van" else (.60, .80); fa = 1.0 if kind == "van" else .985
    for sg in (-1, 1):
        patch(sg * 26, sg * 50, fz - .005, fz + .125, GLASS, True, .004, dz=.012, taper=.35); patch(sg * 29, sg * 37, fz + .030, fz + .095, HEAD, True, .008, 6, 4); patch(sg * 40, sg * 44, fz + .045, fz + .090, CHROME, True, .008, 5, 4); patch(sg * 27, sg * 49, rz - .02, rz + (.30 if kind == "van" else .115), TAIL, False, .007, taper=.15); patch(sg * 26, sg * 27, rz - .02, rz + .115, DARK, False, .007, 3)
        patch(sg * 30, sg * 40, .335, .41, DARK, True, .004, 8, 4)
    patch(-21, 21, fz - .015, fz + .075, DARK, True, .004, 20, 4); [patch(-20, 20, fz + z, fz + z + .010, CHROME, True, .012, 20, 3) for z in (.005, .030, .055)]; patch(-27, 27, .31, .44, DARK, True, .003, 20, 4); patch(-46, 46, .475, .487, DARK, True, .003, 40, 3); patch(-46, 46, .56, .572, DARK, False, .003, 40, 3); patch(-30, 30, .27, .37, DARK, False, .003, 20, 4)
    patch(-14, 14, .49, .60 if kind != "van" else .60, CHROME, True, .012, 8, 3); patch(-14, 14, .60, .71, CHROME, False, .012, 8, 3)
    for sx in (-1, 1):
        for y in yw:
            x = W / 2 * .955 - .095; wheel(m, sx * x, y, sx, r.integers(0, 3) if sx < 0 and y == yw[0] else 0 if kind == "van" else i % 3); th = np.linspace(-.30, math.pi + .30, 30); P = []
            for a in th:                                                          # black lip round the arch, and the well behind it
                q = np.array([sx * W / 2 * .985, y + RA * math.cos(a), .325 + RA * math.sin(a)]); hit = body.ray_cast(Vector((sx * 3, y + (RA + .012) * math.cos(a), .325 + (RA + .012) * math.sin(a))), Vector((-sx, 0, 0))); xs = hit[0][0] if hit[0] and hit[0][0] * sx > .5 else q[0]; e = np.array([0, math.cos(a), math.sin(a)]); P += [q * [0, 1, 1] + [xs, 0, 0] + e * .030 + [sx * .001, 0, 0], q * [0, 1, 1] + [xs + sx * .010, 0, 0] + e * .022, q * [0, 1, 1] + [xs + sx * .010, 0, 0] + e * .002, q * [0, 1, 1] + [xs - sx * .02, 0, 0] - e * .004, q * [0, 1, 1] + [sx * W * .27, 0, 0] - e * .004]
            m.add(P, [(i_ * 5 + j_, (i_ + 1) * 5 + j_, (i_ + 1) * 5 + j_ + 1, i_ * 5 + j_ + 1) for i_ in range(29) for j_ in range(4)], DARK)
        ym = float(PC(T(np.linspace(0, 1.7, 80))[::-1], np.linspace(0, 1.7, 80)[::-1])(float(B(.5)) + .13)) - .12; zb = float(B(ym)); xm = float(W / 2 * .93); blob(m, (sx * (xm + .115), ym, zb + .085), (.20, .115, .135), PAINT, 3.0); blob(m, (sx * (xm + .115), ym - .052, zb + .085), (.17, .022, .11), GLASS, 4); blob(m, (sx * (xm + .03), ym + .005, zb + .035), (.12, .05, .035), DARK)
        for p, _ in pil[:2 if kind != "van" else 1]: hz = float(B(p)) - .135; hit = body.ray_cast(Vector((sx * 3, p + .16, hz)), Vector((-sx, 0, 0))); blob(m, ((hit[0][0] if hit[0] else sx * W / 2) + sx * .012, p + .16, hz), (.032, .19, .030), PAINT if i % 3 else CHROME, 3.5)
    yq = float(PC(T(np.linspace(.2, 1.7, 80))[::-1], np.linspace(.2, 1.7, 80)[::-1])(float(B(.9)) + .125))
    for x0 in (-.30, .28): p0, p1 = np.array([x0, yq + .12, float(T(yq + .12)) + .035]), np.array([x0 + .46, yq - .10, float(T(yq - .10)) + .030]); d = p1 - p0; e = np.array([-d[1], d[0], 0]); e = e / np.linalg.norm(e) * .009; m.add([p0 - e, p0 + e, p1 + e, p1 - e, p0 - e + [0, 0, .014], p0 + e + [0, 0, .014], p1 + e + [0, 0, .014], p1 - e + [0, 0, .014]], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], DARK)
    blob(m, (.0, -L / 2 + .75 if kind != "van" else -1.8, float(T(-L / 2 + .75 if kind != "van" else -1.8)) + .035), (.035, .13, .07), DARK, 2.4); return m.obj(f"car{i}", [G["paint"][i % 6], G["carglass"], G["rubber"], G["chrome"], G["dark"], G["tail"], G["head"]], 0, 40)
