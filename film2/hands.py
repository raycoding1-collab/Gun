"""Working fingers for a mesh whose skeleton stops at the wrist: finds the five digits by walking the surface, then bends each at three joints."""
import numpy as np, heapq, math
def rodr(ax, a):
    """rotation matrices about a unit axis for an array of angles"""
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); a = np.asarray(a)[..., None, None]; return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * (K @ K)
def geo(adj, src, lim=1e9):
    d = {i: 0. for i in src}; h = [(0., i) for i in src]; heapq.heapify(h)
    while h:
        c, i = heapq.heappop(h)
        if c > d[i]: continue
        for j, l in adj[i]:
            e = c + l
            if e < lim and e < d.get(j, 1e9): d[j] = e; heapq.heappush(h, (e, j))
    return d
class Hand:
    NAMES = ("thumb", "index", "middle", "ring", "little")
    def __init__(s, v, f, J, side):
        w, e = J[side + "Hand"], J[side + "ForeArm"]; s.w = w; ax = (w - e) / np.linalg.norm(w - e); sx = 1 if side == "Left" else -1; s.n = len(v); m = ((v - w) @ ax > -.01) & (v[:, 0] * sx > 0) & (np.linalg.norm(v - w, axis=1) < .30); ids = np.flatnonzero(m); inn = set(ids.tolist()); adj = {i: [] for i in ids}
        for q in f:
            for a, b in zip(q, list(q[1:]) + [q[0]]):
                if a in inn and b in inn: l = np.linalg.norm(v[a] - v[b]); adj[a].append((b, l)); adj[b].append((a, l))
        ring = [i for i in ids if (v[i] - w) @ ax < .006]; D = geo(adj, ring); s.L = max(D.values()); tips, ex = [], set()                   # tips = points far from the wrist that nothing nearby beats
        for i in sorted(D, key=lambda i: -D[i]):
            if i in ex: continue
            near = geo(adj, [i], s.L * .20)
            if D[i] >= max(D[k] for k in near) - 1e-9 and D[i] > .35 * s.L: tips.append(i)
            ex |= set(near)
            if len(tips) == 5: break
        s.ok = len(tips) == 5; s.tips = tips
        if not s.ok: return
        T = v[tips]; c = v[ids].mean(0); long4 = sorted(range(5), key=lambda k: -D[tips[k]]); cen = T.mean(0); th = max(range(5), key=lambda k: np.sort(np.linalg.norm(T - T[k], axis=1))[1]); oth = [k for k in range(5) if k != th]; oth.sort(key=lambda k: np.linalg.norm(T[k] - T[th])); order = [th] + oth; s.tips = [tips[k] for k in order]; T = v[s.tips]
        fwd = T[1:].mean(0) - w; fwd /= np.linalg.norm(fwd); across = T[4] - T[1]; across -= fwd * (across @ fwd); across /= np.linalg.norm(across); pn = -np.cross(fwd, across) * sx; s.fwd, s.across, s.palm = fwd, across, pn                       # palm = unit normal out of the palm
        G = [geo(adj, [t]) for t in s.tips]; s.dig = []
        for k, t in enumerate(s.tips):
            own = [i for i in ids if i in G[k] and all(G[k][i] <= G[j].get(i, 1e9) for j in range(5) if j != k)]; g = np.array([G[k][i] for i in own]); P = v[own]; r = np.array([abs(G[k][i] - min(G[j].get(i, 1e9) for j in range(5) if j != k)) for i in own]); web = np.percentile(g[r < .008], 5) if (r < .008).any() else .5 * s.L
            d1 = P[(g > web * .55) & (g < web * .85)].mean(0); d = v[t] - d1; d /= np.linalg.norm(d); base = v[t] - d * (web + (.018 if k else .012) * s.L / .19); Lf = np.linalg.norm(v[t] - base); s.dig.append(dict(d=d, b=base, L=Lf, web=web, own=np.array(own)))
        md = s.dig[2]["d"] + s.dig[3]["d"]; md /= np.linalg.norm(md); s.fan = [0.] + [math.degrees(math.atan2(np.cross(md, q["d"]) @ pn, md @ q["d"])) for q in s.dig[1:]]      # how far the resting mesh spreads each finger
        s.ids = ids; s.v = v; s.W = []                                                    # soft membership: how much each vertex belongs to a digit
        for k, q in enumerate(s.dig): x = (v[ids] - q["b"]) @ q["d"] / q["L"]; lat = np.linalg.norm(v[ids] - q["b"] - np.clip(x, 0, 1)[:, None] * q["L"] * q["d"], axis=1); own = np.isin(ids, q["own"]); s.W.append((x, np.where(own, 1., np.clip(1 - (lat - .010 * s.L / .19) / (.008 * s.L / .19), 0, 1) * np.clip((.45 - x) / .2, 0, 1) * .6)))
    def bend(s, v, pose, thumb_in=0.):
        """pose = {digit: (knuckle, middle, end) degrees, spread}. v is the rest mesh; returns a bent copy"""
        o = v.copy(); X = v[s.ids].copy(); st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
        for k, q in enumerate(s.dig):
            a = tuple(pose[s.NAMES[k]]) + (0.,) * (4 - len(pose[s.NAMES[k]])); a = a[:3] + (a[3] - pose.get("fan", (0.,))[0] * s.fan[k],); x, own = s.W[k]; d = q["d"]; ax = np.cross(d, s.palm) if k else np.cross(d, (s.across * .75 + s.palm * .65)); ax /= np.linalg.norm(ax); J = (0., .46, .74) if k else (0., .42, .72); Y = X.copy()
            for j, (x0, w) in reversed(list(enumerate(zip(J, (.11, .08, .07))))): c = q["b"] + d * q["L"] * x0; R = rodr(ax, np.radians(a[j]) * st(x0 - w, x0 + w, x)); Y = np.einsum("nij,nj->ni", R, Y - c) + c
            if len(a) > 3: c = q["b"]; R = rodr(s.palm, np.radians(a[3]) * st(-.15, .15, x)); Y = np.einsum("nij,nj->ni", R, Y - c) + c
            X = X + (Y - X) * own[:, None]
        o[s.ids] = X; return o
def nails(g, hs):
    """a real plate on every finger tip, laid on the skin and sunk at its root and sides. Adds it to the skin mesh and tells the hand how it bends. Returns per-point marks: how far along its finger, how much it belongs to one, and where on a nail it is"""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    v, f, w, pin = g; n0 = len(v); V, F, W_ = [], [], []; along, mine, plate = np.full(n0, -1.), np.zeros(n0), np.full(n0, -9.); T = BVHTree.FromPolygons(np.asarray(v, float).tolist(), [list(map(int, q)) for q in f]); nu, nv = 11, 9; n = n0
    for h in hs:
        ids0 = h.ids.copy()
        for k, q in enumerate(h.dig): x, own = h.W[k]; m = own > .99; along[ids0[m]] = x[m]; mine[ids0[m]] = 1.
        for k, q in enumerate(h.dig):
            d, L = q["d"], q["L"]; flex = h.palm if k else h.across * .75 + h.palm * .65; up = -(flex - d * (flex @ d)); up /= np.linalg.norm(up); sd = np.cross(d, up); x, own = h.W[k]; own = own[:len(ids0)] > .99; xs = x[:len(ids0)][own]; P = h.v[ids0[own]] - q["b"]; x0, x1 = (.835, .972) if k else (.815, .965); X, Z = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing="ij"); u, s_ = X.ravel(), Z.ravel(); xx = (x0 + x1) / 2 + (x1 - x0) / 2 * u * (1 - .16 * s_ ** 2 * (u > 0) - .10 * s_ ** 2 * (u < 0)); c = np.array([np.average(P[abs(xs - a) < .05] @ sd) if (abs(xs - a) < .05).any() else 0. for a in xx]); c = np.full_like(c, np.median(c)); half = np.percentile(abs(P[(xs > x0) & (xs < x1)] @ sd - np.median(c)), 92) * .80; o = q["b"] + np.outer(xx * L, d) + np.outer(c + s_ * half * (1 - .10 * (u < -.6)), sd); hit = np.empty((len(o), 3)); ok = np.ones(len(o), bool)
            for i, a in enumerate(o):
                r = T.ray_cast(Vector(a + up * .04), Vector(-up), .08)
                if r[0] is None: ok[i] = False
                else: hit[i] = r[0]
            if not ok.all(): j = np.array([np.argmin(np.linalg.norm(o[ok] - a, axis=1)) for a in o[~ok]]); hit[~ok] = o[~ok] + up * ((hit[ok][j] - o[ok][j]) @ up)[:, None]
            hs_ = L / .097; H = (hit - o) @ up; cv = H.reshape(nu, nv); mid = cv[:, nv // 2][:, None]; H = (.55 * cv + .45 * (mid - .9 * half * (1 - np.sqrt(np.clip(1 - (.62 * Z) ** 2, 0, 1))))).ravel(); rim = np.maximum(np.abs(s_) ** 6, np.clip(-u, 0, 1) ** 8); lift = np.where(u > .6, .00055 + .0005 * np.clip((u - .6) / .4, 0, 1), .00050) - .0011 * rim * (u < .7); pts = o + up * (H + lift * hs_)[:, None]; a = len(ids0) and int(ids0[own][np.argmin(abs(xs - (x0 + x1) / 2))]); V.append(pts); W_.append(np.repeat(np.asarray(w)[a][None], len(pts), 0)); F += [(n + i * nv + j, n + i * nv + j + 1, n + (i + 1) * nv + j + 1, n + (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)]
            if np.cross(pts[1] - pts[0], pts[nv] - pts[0]) @ up < 0: F[-(nu - 1) * (nv - 1):] = [q_[::-1] for q_ in F[-(nu - 1) * (nv - 1):]]
            m = len(pts); new = np.arange(n, n + m); h.ids = np.concatenate([h.ids, new]); xv = np.full(m, (x0 + x1) / 2)
            for j in range(5): e = h.W[j]; h.W[j] = (np.concatenate([e[0], xv if j == k else np.zeros(m) - 1]), np.concatenate([e[1], np.full(m, 1. if j == k else 0.)]))
            along = np.concatenate([along, xv]); mine = np.concatenate([mine, np.ones(m)]); plate = np.concatenate([plate, u]); n += m
    nv_ = np.concatenate([v] + V).astype(np.asarray(v).dtype); nw = np.concatenate([w] + W_).astype(np.asarray(w).dtype)
    for h in hs: h.v = nv_
    g_ = (nv_, [tuple(map(int, q)) for q in f] + F, nw, None if pin is None else np.concatenate([pin, np.zeros(n - n0, np.asarray(pin).dtype)])); return g_, dict(along=along, mine=mine, plate=plate)
RELAX = dict(thumb=(12, 12, 10), index=(14, 18, 10), middle=(18, 22, 12), ring=(22, 26, 14), little=(26, 28, 14), fan=(.45,))
OPEN = dict(thumb=(0, 4, 4), index=(4, 8, 4), middle=(6, 9, 4), ring=(9, 12, 6), little=(12, 14, 8), fan=(.60,))
WRAP = dict(thumb=(-10, 70, 33, -15), index=(34, 60, 48, 0), middle=(43, 50, 32, -5), ring=(36, 30, 28, -3), little=(19, 30, 28, -2), fan=(0.9,))      # solved on the two meshes: four fingers side by side, pads on the back of his hand
CLING = dict(thumb=(-10, 0, 3, -10), index=(7, 20, 15, 0), middle=(19, 15, 15, 5), ring=(20, 44, 26, 5), little=(17, 70, 54, -4), fan=(0.75,))
FIST = dict(thumb=(40, 40, 30), index=(70, 85, 45), middle=(74, 88, 48), ring=(76, 88, 48), little=(76, 86, 48))
def mixp(a, b, u): q = lambda p: tuple(p) + (0.,) * (4 - len(p)); return {k: tuple(x * (1 - u) + y * u for x, y in zip(q(a.get(k, (0.,))), q(b.get(k, (0.,))))) for k in {**a, **b}}
if __name__ == "__main__":
    import sys, actors as AC; c = AC.Cast(sys.argv[1])
    for who in ("mara", "ilo"):
        v, f, w, p = c.g[who]["skin"]
        for sd in ("Left", "Right"):
            h = Hand(v, f, c.b[who].J, sd); print(who, sd, "digits", len(h.tips), "hand length %.1f cm" % (100 * h.L), "digit lengths cm", [round(100 * q["L"], 1) for q in h.dig] if h.ok else "-", "verts", len(h.ids)); 
            if h.ok: b = h.bend(v, WRAP); print("   curl moves tips by cm", [round(100 * np.linalg.norm(b[t] - v[t]), 1) for t in h.tips], "toward palm", [round(100 * float((b[t] - v[t]) @ h.palm), 1) for t in h.tips], "wrist moved mm %.2f" % (1000 * np.abs(b[h.ids] - v[h.ids])[(v[h.ids] - h.w) @ h.fwd < .01].max()))
