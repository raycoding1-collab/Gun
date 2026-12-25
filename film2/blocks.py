"""Everything behind the avenue: a street grid with blocks of houses, parked cars and trees. Added after the main town so nothing that already stands moves."""
import numpy as np, math, bpy
from scene import MB, NT, inst, T, R; import world2 as W2, town
D = town.DECK
def plan(L, seed=5):
    """(streets, houses, cars, trees). Streets are (x, y, w, d); a house is (x, y, w, d, h, facing)"""
    r = np.random.default_rng(seed); taken = [(b["x"], b["y"], b["w"] + 1.5, b["d"] + 1.5) for b in L if b["kind"] in ("tower", "fall", "shop")]; free = lambda x, y, w, d: not any(abs(x - a) < (w + c) / 2 and abs(y - b) < (d + e) / 2 for a, b, c, e in taken); ST_, HO, CA_, TR = [], [], [], []; W = 11.
    ys = [-55.5]
    while ys[-1] > -900: ys.append(ys[-1] - r.uniform(58, 82))
    for sd in (-1, 1):
        xs = [47.]
        while xs[-1] < 700: xs.append(xs[-1] + r.uniform(62, 104))
        for x in xs: ST_.append((sd * x, (ys[0] + ys[-1]) / 2, W, ys[0] - ys[-1] + W))
        for y in ys: ST_.append((sd * (xs[0] + xs[-1]) / 2, y, xs[-1] - xs[0], W))
        for x0, x1 in zip(xs, xs[1:]):
            for y0, y1 in zip(ys, ys[1:]):
                a, b, t, u = x0 + W / 2 + 2.6, x1 - W / 2 - 2.6, y0 - W / 2 - 2.6, y1 + W / 2 + 2.6; tall = r.uniform(11, 20) + 12 * math.exp(-((x0 - 230) / 230)**2 - ((y0 + 380) / 330)**2)
                for face, yy in ((180, t), (0, u)):                           # two rows, back to back, fronts on the streets
                    x = a
                    while x < b - 8:
                        w = min(r.uniform(11, 24), b - x); w = b - x if b - x - w < 9 else w; d = min(r.uniform(12, 17), (t - u) * .42); yc = yy - d / 2 if face else yy + d / 2
                        if r.random() < .94 and free(sd * (x + w / 2), yc, w, d): HO.append((sd * (x + w / 2), yc, w - .1, d, max(8, tall + r.normal(0, 3.2)), face))
                        x += w
                for face, xx in ((90, a), (-90, b)):                           # the short ends of the block
                    y = t - 18; n = t - 18 - (u + 18)
                    if n > 9 and free(sd * (xx + (7 if face > 0 else -7)), y - n / 2, 14, n): HO.append((sd * (xx + (7 if face > 0 else -7)), y - n / 2, n, 14., max(8, tall + r.normal(0, 3.2)), (-face if sd < 0 else face) + 180))
                for _ in range(int(r.integers(3, 8))): q = (sd * r.uniform(a + 16, b - 16), r.uniform(u + 18, t - 18)) if b - a > 34 and t - u > 38 else None; (q and free(*q, 5, 5)) and TR.append((*q, r.uniform(.7, 1.25)))
                for x in np.arange(a, b, 6.1):
                    if r.random() < .55 and free(sd * x, y0 - W / 2 + 1.2, 5, 2): CA_.append((sd * x, y0 - W / 2 + 1.2, 90 if r.random() < .5 else -90))
                    elif r.random() < .35 and free(sd * x, t + 1.2, 4, 3): TR.append((sd * x, t + 1.3, r.uniform(.5, .85)))
                for y in np.arange(u, t, 6.1):
                    if r.random() < .55 and free(sd * (x0 + W / 2 - 1.2), y, 2, 5): CA_.append((sd * (x0 + W / 2 - 1.2), y, 0 if r.random() < .5 else 180))
    return ST_, HO, CA_, TR
def tree(seed, G):
    r = np.random.default_rng(seed); m = MB(); m.lathe([(.22, 0, 0), (.15, 3.2, 0), (.05, 5, 0)], 7, 0)
    for _ in range(26):
        c = r.normal(0, 1, 3); c *= np.array([1.7, 1.7, 1.3]) * r.random() ** .4 / np.linalg.norm(c); s = r.uniform(.75, 1.35); V, F = [], []; n, k = 7, 5
        for i in range(k + 1):
            for j in range(n): th, ph = math.pi * i / k, 2 * math.pi * j / n; q = 1 + r.normal(0, .16); V.append((c[0] + s * q * math.sin(th) * math.cos(ph), c[1] + s * q * math.sin(th) * math.sin(ph), 5.4 + c[2] + s * .85 * q * math.cos(th)))
        for i in range(k): F += [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for j in range(n)]
        m.add(V, F, 1)
    return m.obj(f"tree{seed}", [G["iron"], G["leaf"]], 0, 60)
def add(G, L, cars):
    """builds it; returns [(object, spec)] in the same form as the main town, so power cuts reach it too"""
    lf = NT("leaf"); v = lf.geo(); lf.l(lf.mix(lf.ramp(lf.noise(v, 1.1, 5, .7), [(.3, 0.), (.7, 1.)]), (.012, .022, .009), (.050, .066, .022)), lf.b.inputs["Base Color"]); lf.b.inputs["Roughness"].default_value = .7; lf.bump(lf.noise(v, 7, 5, .8), 1., .10); G["leaf"] = lf.mat
    r = np.random.default_rng(6); ST_, HO, CA_, TR = plan(L); m = MB(); [m.box((x, y, D - .155), (w, d, .05), 0) for x, y, w, d in ST_]; o = m.obj("side streets", [G["asphalt"]], 0, 0); o.color = (.30, 0, 0, 1); m = MB(); [m.box((x, y, D - .127), (.16, d, .008) if d > w else (w, .16, .008), 0) for x, y, w, d in ST_]; m.obj("side lines", [G["line"]], 0, 0); out = []
    K = [(W2.house(w, d, h, 700 + i, G, i % 5), w, d, h) for i, (w, d, h) in enumerate([(12, 13, 12), (16, 14, 15), (21, 14, 15), (13, 14, 20), (18, 15, 20), (23, 15, 22), (15, 14, 27), (20, 15, 30), (13, 14, 33), (17, 13, 17)])]
    for k in K: k[0].location.z = -1200
    for x, y, w, d, h, f in HO:
        c = np.argsort([abs(w / k[1] - 1) + 1.6 * abs(h / k[3] - 1) + .15 * r.random() for k in K])[0]; k = K[c]; o = bpy.data.objects.new("fill", k[0].data); bpy.context.scene.collection.objects.link(o); o.scale = (w / k[1], d / k[2], h / k[3]); o.location = (x, y, D - .2); o.rotation_euler.z = math.radians(f); o.color = (0, r.random(), 0, 1); out.append((o, dict(kind="fill", x=x, y=y, w=w, d=d, h=h, seed=int(abs(x * 31 + y * 17)) + 3)))
    for x, y, a in CA_: q = inst(cars[int(r.integers(8))], "carQ", None, T(x, y, D - .13) @ R("Z", a + r.normal(0, 1.5))); q.color = (0, r.random(), 0, 1)
    TT = [tree(i, G) for i in range(4)]
    for t in TT: t.location.z = -1200
    for x, y, s in TR: q = bpy.data.objects.new("treeQ", TT[int(r.integers(4))].data); bpy.context.scene.collection.objects.link(q); q.location = (x, y, D - .2); q.scale = (s, s, s * r.uniform(.9, 1.2)); q.rotation_euler.z = r.uniform(0, 6.28)
    print("blocks: %d houses, %d cars, %d trees" % (len(HO), len(CA_), len(TR)), flush=True); return out
