"""Clothes: garments grown around a body as distance fields, remeshed to quads, skinned, then simulated as cloth."""
import os, time
import numpy as np, os, struct
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from scipy.spatial.transform import Rotation as Ro, Slerp
import people as PP
B = PP.BONES; ix = {b: i for i, b in enumerate(B)}
def child(man, height=1.27):
    """child proportions from the neutral body; only ever used under clothes"""
    b = man.scaled(1.0, 1.24, .90); sq = lambda p: p * np.array([.86, .92, 1.]); w = b.w[:, ix["Head"]][:, None]; hc = b.J["Head"]; v = sq(b.v); b.v = v * (1 - w) + (hc + (b.v - hc)) * w; b.J = {k: (sq(p) if k != "Head" else p) for k, p in b.J.items()}; k = height / b.v[:, 2].max(); b.v = b.v * k; b.J = {n: p * k for n, p in b.J.items()}; return PP.raised(b)
class Field:
    """signed distance to a body plus the body part nearest to each cell"""
    def __init__(s, body, h=.009):
        s.b, s.h = body, h; v = body.v; pts, nr, wt = [v], [], [body.w]; vn = np.zeros_like(v)
        for n in (3, 4):
            F = np.array([f for f in body.f if len(f) == n])
            if len(F): fn = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, -1]] - v[F[:, 0]]); [np.add.at(vn, F[:, i], fn) for i in range(n)]
        vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12; nr.append(vn)
        for n in (3, 4):
            F = np.array([f for f in body.f if len(f) == n])
            if len(F):
                pts.append(v[F].mean(1)); nr.append(vn[F].mean(1)); wt.append(body.w[F].mean(1)); 
                for i in range(n): q = F[:, [i, (i + 1) % n]]; pts.append(v[q].mean(1)); nr.append(vn[q].mean(1)); wt.append(body.w[q].mean(1))
        s.p, s.n, s.w = np.vstack(pts), np.vstack(nr), np.vstack(wt); s.tree = cKDTree(s.p); s.lo = v.min(0) - .16; s.hi = v.max(0) + .16; s.dim = np.ceil((s.hi - s.lo) / h).astype(int); g = np.stack(np.meshgrid(*[s.lo[i] + h * np.arange(s.dim[i]) for i in range(3)], indexing="ij"), -1); s.g = g; d, i = s.tree.query(g.reshape(-1, 3), workers=4); sg = np.sum((g.reshape(-1, 3) - s.p[i]) * s.n[i], 1); s.d = np.where(sg < 0, -d, d).reshape(s.dim); s.i = i.reshape(s.dim); s.H = v[:, 2].max()
    def part(s, *names): k = [ix[n] for b in names for n in ([b] if b in ix else ["Left" + b, "Right" + b])]; return s.w[:, k].sum(1)[s.i]
    def close(s, o, r): a = edt(~o) * s.h <= r; return edt(a) * s.h > r
    def surf(s, o, sm=.012):
        from skimage.measure import marching_cubes
        f = gaussian_filter((edt(~o) - edt(o)) * s.h, sm / s.h); v, t, _, _ = marching_cubes(np.pad(f, 1, constant_values=1.), 0, allow_degenerate=False); return (v - 1) * s.h + s.lo, t
    def arm(s, p, side=1):
        """distance along the arm: 0 shoulder, 1 wrist"""
        a, e, w = [s.b.J[("Left" if side > 0 else "Right") + k] for k in ("Arm", "ForeArm", "Hand")]; ax = w - a; L = ax @ ax; return ((p - a) @ ax) / L
def quads(v, t, n):
    """even quads from a marching-cubes surface; stops if the remesher refuses, instead of passing bad triangles on"""
    import bpy, bmesh
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in (v * 10).tolist()]; bm.verts.ensure_lookup_table()
    for q in t.tolist():
        try: bm.faces.new([vs[i] for i in q])
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.012); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.002); seen, best = set(), []
    for a in bm.verts:                                                      # drop crumbs: keep pieces above 5% of the mesh
        if a in seen: continue
        st, c = [a], []; seen.add(a)
        while st:
            x = st.pop(); c.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        best.append(c)
    tot = sum(map(len, best)); bmesh.ops.delete(bm, geom=[x for c in best if len(c) < .05 * tot for x in c], context="VERTS"); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bad = sum(not e.is_manifold for e in bm.edges); me = bpy.data.meshes.new("g"); bm.to_mesh(me); bm.free(); nt = len(me.polygons)
    o = bpy.data.objects.new("g", me); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; r = bpy.ops.object.quadriflow_remesh(target_faces=n, seed=1); q4 = np.mean([len(p.vertices) == 4 for p in o.data.polygons])
    if "FINISHED" not in r or q4 < .95: raise RuntimeError(f"remesh failed: {r}, quads {q4:.2f}, non-manifold edges {bad} of {nt} faces")
    v = np.array([x.co for x in o.data.vertices]) / 10; f = [tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o); return v, f
def clip(v, f, fn):
    """keep fn(v) > 0; boundary is pulled onto the cut so hems are clean"""
    s = fn(v); keep = [q for q in f if (s[list(q)] > 0).sum() * 2 >= len(q)]; u = np.unique([i for q in keep for i in q]); m = -np.ones(len(v), int); m[u] = np.arange(len(u)); f = [tuple(m[i] for i in q) for q in keep]; v = v[u].copy(); from collections import Counter
    e = Counter(tuple(sorted((q[i], q[(i + 1) % len(q)]))) for q in f for i in range(len(q))); bd = np.unique([i for k, c in e.items() if c == 1 for i in k])
    if len(bd):
        for _ in range(4):
            g = np.zeros((len(bd), 3)); s0 = fn(v[bd])
            for a in range(3): q = v[bd].copy(); q[:, a] += 1e-4; g[:, a] = (fn(q) - s0) / 1e-4
            n2 = (g**2).sum(1); near = np.abs(s0) < .03; st = -s0[:, None] * g / (n2[:, None] + 1e-6); v[bd[near]] += np.clip(st[near], -.02, .02)
    return v, f
def weights(F, v, f, it=14):
    d, i = F.tree.query(v, k=10, workers=4); q = 1 / (d + .006)**2; w = (F.w[i] * q[..., None]).sum(1) / q.sum(1)[:, None]; a = np.array([(q[j], q[(j + 1) % len(q)]) for q in f for j in range(len(q))]); 
    for _ in range(it): s = np.zeros_like(w); c = np.zeros(len(v)); np.add.at(s, a[:, 0], w[a[:, 1]]); np.add.at(s, a[:, 1], w[a[:, 0]]); np.add.at(c, a[:, 0], 1); np.add.at(c, a[:, 1], 1); w = .5 * w + .5 * s / np.maximum(c, 1)[:, None]
    return w / w.sum(1)[:, None]
def make(F, kind):
    """returns dict name -> (verts, faces, weights, pin)"""
    H, g, d = F.H, F.g, F.d; z = g[..., 2] / H; arm = F.part("Arm", "ForeArm", "Hand"); leg = F.part("UpLeg", "Leg"); foot = F.part("Foot", "ToeBase"); head = F.part("Head", "Neck"); tor = 1 - arm - foot - F.part("Head"); out = {}; al = np.where(g[..., 0] > 0, F.arm(g, 1), F.arm(g, -1)); kid = kind == "ilo"
    def add(n, o, nq, fn, sm, pin): v, t = F.surf(o, sm); v, f = quads(v, t, nq); v, f = clip(v, f, fn); out[n] = (v, f, weights(F, v, f), np.clip(pin(v), 0, 1))
    A = lambda v: np.where(v[:, 0] > 0, F.arm(v, 1), F.arm(v, -1)); far = lambda v: abs(v[:, 0]) > .15 * H
    hem, base, fl = (.37, .020, .055) if kid else (.475, .020, .018); t = np.clip((.62 - z) / (.62 - hem), 0, 1); body_ = F.close((d < base + fl * t) & (tor > .45) & (z > hem - .05) & (z < .885), .07); sl = F.close((d < (.020 if kid else .017)) & (arm > .35) & (al < 1.12), .022)
    add("coat", body_ | sl, 9000 if kid else 11000, lambda v: np.where(far(v), (.97 - A(v)) * .5, np.minimum(v[:, 2] - hem * H, .872 * H - v[:, 2])), .011, lambda v: np.maximum((v[:, 2] / H - .845) / .02, np.where(far(v), (A(v) - .93) / .03 * .5, 0)))
    leg_ = F.close((d < (.013 if kid else .012)) & (leg + F.part("Hips", "LowerBack") > .5) & (z < .62), .018); cuff = .16 if kid else .085
    add("trousers", leg_, 7000, lambda v: np.minimum((.455 if kid else .545) * H - v[:, 2], v[:, 2] - cuff * H), .008, lambda v: np.maximum((v[:, 2] / H - (.43 if kid else .52)) / .02, (cuff + .03 - v[:, 2] / H) / .02 * .8))
    top = .215 if kid else .125; bt = F.close((d < (.012 if kid else .011)) & (foot + leg > .5) & (z < top + .05) & (g[..., 2] > .004), .045); fp = F.close((d < .010) & (foot > .3) & (g[..., 2] < .05), .05).any(2); sole = (edt(~fp) * F.h < .007)[..., None] & (g[..., 2] > -.024) & (g[..., 2] < .012); add("boots", bt | sole, 4200, lambda v: top * H - v[:, 2], .0045, lambda v: np.ones(len(v)))
    if kid:
        hv = F.b.v[F.b.w[:, ix["Head"]] > .9]; yf, yb, zt = hv[:, 1].min(), hv[:, 1].max(), hv[:, 2].max(); e = lambda c, r: (((g - np.array(c)) / np.array(r))**2).sum(-1) < 1; hd = F.close((d < .020) & (head > .35) & (z > .80), .05) | e((0, yb - .030, zt - .045), (.060, .075, .062)) | e((0, yb - .005, zt - .150), (.070, .050, .080)); hd |= (edt(~hd) * F.h < .010); add("hood", F.close(hd, .04), 4200, lambda v: np.minimum(v[:, 1] - (yf + .030 + .16 * np.clip(.90 * H - v[:, 2], 0, 1)), v[:, 2] - .815 * H), .013, lambda v: np.maximum(np.clip((yf + .075 - v[:, 1]) / .03, 0, 1), np.clip((.845 * H - v[:, 2]) / .02, 0, 1)) + .12)
    b = F.b; kp = (b.w[:, ix["Head"]] + b.w[:, ix["Neck"]] + b.w[:, ix["LeftHand"]] + b.w[:, ix["RightHand"]] > .35) | ((A(b.v) > .86) & far(b.v)); fs = [q for q in b.f if kp[list(q)].all()]; u = np.unique([i for q in fs for i in q]); m = -np.ones(len(b.v), int); m[u] = np.arange(len(u)); out["skin"] = (b.v[u], [tuple(m[i] for i in q) for q in fs], b.w[u], np.ones(len(u))); return out
def lbs(v, w, J, W, P, i):
    o = np.zeros_like(v)
    for k, b in enumerate(B):
        m = w[:, k] > 1e-4
        if m.any(): o[m] += w[m, k, None] * ((v[m] - J[b]) @ W[b][i].T + P[b][i])
    return o
def tidy(garm, body):
    """trim scraps hanging below the coat's hem, and let the shoulders carry the coat so it never hangs from its collar"""
    if "coat" not in garm: return garm
    v, f, w, pin = garm["coat"]; pin = np.array(pin, float); cnt = {}
    for q in f:
        for i in range(len(q)): e = (min(q[i], q[(i + 1) % len(q)]), max(q[i], q[(i + 1) % len(q)])); cnt[e] = cnt.get(e, 0) + 1
    b = np.unique([e for e, k in cnt.items() if k == 1]); hem = np.median(v[b[v[b, 2] < body.J["Hips"][2] + .1], 2]); low = v[:, 2] < hem - .012; f = [q for q in f if not low[list(q)].any()]; top = body.J["Neck"][2] + (.017 if body.J["Head"][2] < 1.3 else .062); f = [q for q in f if not (v[list(q), 2].min() > top - .004)]; used = np.zeros(len(v), bool); used[np.unique([i for q in f for i in q])] = True; pin[~used] = 1.
    sh = (body.J["LeftArm"][2] + body.J["RightArm"][2]) / 2; k = (body.J["Head"][2] - body.J["Hips"][2]) / .58; aw = w[:, [ix[a + b_] for a in ("Left", "Right") for b_ in ("Arm", "ForeArm", "Hand")]].sum(1); yoke = np.clip((v[:, 2] - (sh - .055 * k)) / (.075 * k), 0, 1) * np.clip((.9 - aw) / .3, 0, 1); pin = np.maximum(pin, (.62 + .36 * np.clip((v[:, 2] - sh - .01 * k) / (.03 * k), 0, 1)) * yoke); return dict(garm, coat=(v, f, w, pin))
def preroll(body, W, P, n=26, hold=16, base=None):
    """ease from the rest pose into the clip so cloth starts clean"""
    e = np.linspace(0, 1, n)**2 * (3 - 2 * np.linspace(0, 1, n)); W2, P2 = {}, {}
    for b in B: W2[b] = np.concatenate([Slerp([0, 1], Ro.from_matrix(np.stack([np.eye(3) if base is None else base, W[b][0]])))(e).as_matrix(), np.repeat(W[b][:1], hold, 0), W[b]])
    P2["Hips"] = np.concatenate([body.J["Hips"] * (1 - e[:, None]) + P["Hips"][0] * e[:, None], np.repeat(P["Hips"][:1], hold, 0), P["Hips"]])
    m = n + hold
    if base is not None: v0 = (P["Hips"][3] - P["Hips"][0]) / 3 * [1, 1, 0]; P2["Hips"][:m] = P["Hips"][0] - v0 * (m - np.arange(m))[:, None]                      # already in place and already moving
    for b in B[1:]: P2[b] = P2[PP.PAR[b]] + np.einsum("nij,j->ni", W2[PP.PAR[b]], body.J[b] - body.J[PP.PAR[b]])
    for b in B: P2[b][m:] = P[b]
    return W2, P2, m
def pc2(path, a): open(path, "wb").write(struct.pack("<12siiffi", b"POINTCACHE2\0", 1, a.shape[1], 1., 1., a.shape[0]) + a.astype("<f4").tobytes())
def iron(a, f, pin=None, k=3.0):
    """take out single-point dimples (a vertex caught on the body underneath) and the finest jitter, keep the folds. a = (frames, verts, 3)"""
    from scipy.sparse import coo_matrix
    E = np.unique(np.sort(np.array([(q[i], q[(i + 1) % len(q)]) for q in f for i in range(len(q))]), 1), axis=0); n = a.shape[1]; i, j = np.concatenate([E, E[:, ::-1]]).T; c = np.bincount(i, minlength=n); L = coo_matrix((1. / np.maximum(c[i], 1), (i, j)), (n, n)).tocsr(); ok = (c > 2)[:, None]; b = np.empty_like(a)
    cnt = {}
    for q in f:
        for m in range(len(q)): e = (min(q[m], q[(m + 1) % len(q)]), max(q[m], q[(m + 1) % len(q)])); cnt[e] = cnt.get(e, 0) + 1
    rim = np.zeros(n, bool); rim[np.unique([e for e, m in cnt.items() if m == 1])] = True; ok &= ~rim[:, None]
    for t in range(len(a)):
        v = a[t].astype(float)
        for _ in range(4): d = L @ v - v; m = np.linalg.norm(d, axis=1); ref = np.maximum(np.median(m), L @ m); w = np.clip((m / (ref * 1.35 + 1e-9) - 1) * 2, 0, 1)[:, None] * ok; v = v + .85 * w * d
        for _ in range(2): v = v + .50 * ok * (L @ v - v); v = v - .52 * ok * (L @ v - v)
        b[t] = v
    return b
TT = [time.time()]
def follow(h, sig=7., pad=40):
    """a smooth path that travels with the wearer at the wearer's own speed, from a standing start or a running one"""
    k = np.arange(1, pad + 1)[:, None]; a, b = (h[3] - h[0]) / 3, (h[-1] - h[-4]) / 3; e = np.concatenate([h[0] - a * k[::-1], h, h[-1] + b * k]); g = np.exp(-.5 * (np.arange(-3 * int(sig), 3 * int(sig) + 1) / sig) ** 2); g /= g.sum(); p = np.stack([np.convolve(e[:, i], g, "same") if i < 2 else 0 * e[:, 2] for i in range(3)], 1)[pad:pad + len(h)]; return p - p[-1] + h[-1] * [1, 1, 0]
def turning(w, sig=2.5):
    """the wearer's heading, smoothed, as rotations about the vertical: a coat turns with its wearer"""
    a = np.unwrap(np.arctan2(w[:, 0, 1], -w[:, 1, 1])); g = np.exp(-.5 * (np.arange(-8, 9) / sig) ** 2); g /= g.sum(); a = np.convolve(np.pad(a, 8, mode="edge"), g, "valid"); a = a - a[0]; c, s_, o, l = np.cos(a), np.sin(a), 0 * a, 0 * a + 1; return np.stack([np.stack([c, -s_, o], 1), np.stack([s_, c, o], 1), np.stack([o, o, l], 1)], 1)
def normals(v, T):
    n = np.zeros_like(v); c = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]); [np.add.at(n, T[:, i], c) for i in range(3)]; return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
def tris(f): return np.array([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)])
def outward(v, T):
    """+1 if the surface's faces already point out of the volume, -1 if they point in"""
    return np.sign(np.einsum("ij,ij->i", v[T[:, 0]], np.cross(v[T[:, 1]], v[T[:, 2]])).sum()) or 1.
def guard(a, ref, f, low, inner, gap=.007, out=.13, side=.075, inw=.006):
    """cloth may swing out and slide, but never sinks through what it covers. a, ref = (frames, verts, 3) simulated and fitted cloth; low = 0..1 freedom per vertex; inner = [(verts per frame, tris)]"""
    T = tris(f); sg = outward(ref[0] - ref[0].mean(0), T); inn = [(q, t, outward(q[0] - q[0].mean(0), t)) for q, t in inner]; b = np.empty_like(a); lo, ls = (.35 + .65 * low) * out, (.4 + .6 * low) * side; soft = lambda m, l: np.where(m < .6 * l, m, l * (.6 + .4 * np.tanh((m / l - .6) / .4)))
    from scipy.sparse import coo_matrix
    E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); I, J_ = np.concatenate([E, E[:, ::-1]]).T; N_ = len(low); deg = np.maximum(np.bincount(I, minlength=N_), 1); L = coo_matrix((1. / deg[I], (I, J_)), (N_, N_)).tocsr()
    for t in range(len(a)):
        n = normals(ref[t], T) * sg; d = a[t] - ref[t]; h = (d * n).sum(1); s_ = d - n * h[:, None]; m = np.linalg.norm(s_, axis=1); h = np.where(h > 0, soft(np.maximum(h, 0), lo), -soft(np.maximum(-h, 0), inw)); v = ref[t] + n * h[:, None] + s_ * (soft(m, ls) / (m + 1e-9))[:, None]
        r0 = np.linalg.norm(ref[t][I] - ref[t][J_], axis=1) + 1e-6; sr = abs(np.linalg.norm(v[I] - v[J_], axis=1) / r0 - 1); w = np.clip((np.bincount(I, sr, N_) / deg - .30) / .30, 0, 1)                # tangled where edges are far from their own length
        for _ in range(5): w = np.maximum(w, (L @ w) * 1.05).clip(0, 1)
        for _ in range(3): w = L @ w
        d = v - ref[t]; ds = d
        for _ in range(24): ds = .4 * ds + .6 * (L @ ds)
        v = ref[t] + d * (1 - w[:, None]) + ds * w[:, None]
        for q, tq, sq in inn:
            nq = normals(q[t], tq) * sq; K = cKDTree(q[t])
            for _ in range(2): dd, i = K.query(v, k=3, distance_upper_bound=.09); ok = np.isfinite(dd[:, 0]); i = np.where(np.isfinite(dd), i, i[:, :1])[ok]; w = 1 / (np.where(np.isfinite(dd[ok]), dd[ok], 9) + .002); w /= w.sum(1)[:, None]; c, nn = (q[t][i] * w[..., None]).sum(1), (nq[i] * w[..., None]).sum(1); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; e = gap - ((v[ok] - c) * nn).sum(1); v[ok] += nn * np.clip(e, 0, .06)[:, None]
        b[t] = v
    return b
def simulate(body, garm, W, P, skip, tmp, tag, wind=0., shock=(), shrink=-.05, hold=0.):
    """two passes: trousers over the body, then coat and hood over body plus finished trousers. Arms steer sleeves by pinning, never by collision.
    returns name -> (frames, verts, 3); shock = [(frame, strength, (dx, dy, dz))] gusts"""
    import bpy
    n = len(P["Hips"]); path, Rz = follow(P["Hips"]), turning(W["Hips"]); fast = float(np.linalg.norm(path[-1] - path[0]) / max(n - 1, 1) * 24); P = {k: np.einsum("nji,nj->ni", Rz, v - path) for k, v in P.items()}; W = {k: np.einsum("nji,njk->nik", Rz, v) for k, v in W.items()}                    # travel with the wearer: still air must not strip a runner
    sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, n; sc.gravity = (0, 0, -9.81); res = {}; skinned = lambda v, w: np.stack([lbs(v, w, body.J, W, P, i) for i in range(n)]); arm = body.w[:, [ix[a + b] for a in ("Left", "Right") for b in ("Arm", "ForeArm", "Hand")]].sum(1); hd = body.w[:, ix["Head"]]; keep = [q for q in body.f if arm[list(q)].max() < .45 and hd[list(q)].max() < .35]                    # the chin must not trap the collar
    def cached(nm, v, f, a): p = f"{tmp}/{tag}_{nm}.pc2"; pc2(p, a); me = bpy.data.meshes.new(nm); me.from_pydata(v.tolist(), [], f); o = bpy.data.objects.new(nm, me); sc.collection.objects.link(o); m = o.modifiers.new("mc", "MESH_CACHE"); m.cache_format = "PC2"; m.filepath = p; m.frame_start = 1; m.forward_axis, m.up_axis = "POS_Y", "POS_Z"; return o
    def solid(nm, v, f, a, th): o = cached(nm, v, f, a); o.modifiers.new("col", "COLLISION"); o.collision.thickness_outer = th; o.collision.cloth_friction = 10; return o
    base = {k: skinned(v, w) for k, (v, f, w, pin) in garm.items()}; bodyA = skinned(body.v, body.w)
    for names in (("trousers",), ("coat", "hood")):
        names = [k for k in names if k in garm]; obs = [solid("c_body", body.v, keep, bodyA, .004)]; cl = {}
        if "coat" in names: v, f = garm["trousers"][:2]; obs.append(solid("c_trs", v, f, res["trousers"], .005))
        if wind or shock:
            e = bpy.data.objects.new("wind", None); sc.collection.objects.link(e); obs.append(e); bpy.context.view_layer.objects.active = e; bpy.ops.object.select_all(action="DESELECT"); e.select_set(True); bpy.ops.object.forcefield_toggle(); e.field.type = "WIND"; e.field.noise = 2.5
        for nm in names:
            v, f, w, pin = garm[nm]; o = cached(nm, v, f, base[nm]); obs.append(o); aw = w[:, [ix[a + b] for a in ("Left", "Right") for b in ("Arm", "ForeArm", "Hand")]].sum(1); pin = np.maximum(pin, np.clip((aw - .45) / .4, 0, 1) * .34) if nm == "coat" else pin; pin = np.maximum(pin, hold * (np.clip((v[:, 2] - body.J["Hips"][2] + .02) / .16, .25, 1) if nm == "coat" else 2.4)) if hold else pin; g = o.vertex_groups.new(name="pin"); [g.add([int(i)], float(pin[i]), "REPLACE") for i in np.flatnonzero(pin > .001)]; m = o.modifiers.new("cloth", "CLOTH"); q, k = m.settings, m.collision_settings
            q.quality = 9; q.mass = .32; q.tension_stiffness = q.compression_stiffness = 18; q.shear_stiffness = 6; q.bending_stiffness = 1.4 if nm == "coat" else .7; q.tension_damping = q.compression_damping = 6; q.air_damping = 1.5; q.vertex_group_mass = "pin"; q.pin_stiffness = 1.; q.shrink_min = shrink if nm == "coat" else -.07; k.distance_min = .003 if nm == "trousers" else .009; k.collision_quality = 4; k.use_self_collision = False; m.point_cache.frame_start, m.point_cache.frame_end = 1, n; cl[nm] = (o, [])
        for i in range(1, n + 1):
            for o in obs:
                if o.name.startswith("c_"): o.collision.cloth_friction = 0. if i < skip - 5 else 10. * min((i - skip + 6) / 6, 1)      # slides freely into place, then grips
            if wind or shock:
                gu = min(max((i - skip + 10) / 10, 0), 1) * wind * (1 + .5 * np.sin(i * .21) + .3 * np.sin(i * .57)); d = np.array([.25, -1., .1]); 
                for fr, st, dr in shock: k_ = i - (fr + skip); gu, d = (st * np.exp(-k_ / 4.), np.array(dr, float)) if 0 <= k_ < 14 else (gu, d)
                from mathutils import Vector; e.field.strength = float(gu); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = Vector(Rz[i - 1].T @ d).to_track_quat("Z", "Y")
            if os.environ.get("CLOTHLOG"): print(names[0], i, round(time.time() - TT[0], 1), flush=True); TT[0] = time.time()
            sc.frame_set(i); dg = bpy.context.evaluated_depsgraph_get()
            for nm, (o, L) in cl.items(): ev = o.evaluated_get(dg); me = ev.to_mesh(); a = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", a); ev.to_mesh_clear(); L.append(a.reshape(-1, 3))
        for nm, (o, L) in cl.items(): res[nm] = np.stack(L)
        for o in obs: bpy.data.objects.remove(o)
    ok = arm < .2; kp = [q for q in body.f if ok[list(q)].all() and hd[list(q)].max() < .3]; bod = (bodyA[skip:], tris(kp)); u = {}
    for k in ("trousers", "coat", "hood"):
        if k not in res: continue
        v, f, w, pin = garm[k]; hz = body.J["Hips"][2]; aw = w[:, [ix[p + q] for p in ("Left", "Right") for q in ("Arm", "ForeArm", "Hand")]].sum(1); low = np.clip((hz + .12 - v[:, 2]) / .22, 0, 1) if k == "coat" else np.full(len(v), .25); inner = [bod] if k == "trousers" else [bod, (u["trousers"], tris(garm["trousers"][1]))] if k == "coat" and "trousers" in u else []
        u[k] = iron(guard(iron(res[k][skip:], f), base[k][skip:], f, low, inner), f)
    return {k: np.einsum("nij,nvj->nvi", Rz[skip:], u.get(k, base[k][skip:])) + path[skip:, None] for k in garm}
def poke(outer, inner, f_outer):
    """worst depth (cm) and share of inner vertices that sit outside the outer garment where it covers them"""
    v = outer; F = np.array([q for q in f_outer if len(q) == 4]); c = v[F].mean(1); nr = np.cross(v[F[:, 2]] - v[F[:, 0]], v[F[:, 3]] - v[F[:, 1]]); nr /= np.linalg.norm(nr, axis=1)[:, None] + 1e-12; ctr = v[:, :2].mean(0); s = np.sign(np.sum(nr[:, :2] * (c[:, :2] - ctr), 1).mean()); d, i = cKDTree(c).query(inner); sd = s * np.sum((inner - c[i]) * nr[i], 1); lat = np.sqrt(np.maximum(d**2 - sd**2, 0)); m = (sd > .001) & (sd < .05) & (lat < .010); return 100 * (sd[m].max() if m.any() else 0), 100 * m.mean()
def hair(body, n=15000, m=18, seed=3):
    """Mara's hair in rest space: combed back over the skull into a low knot, with loose strands. returns (n, m, 3), radii"""
    r = np.random.default_rng(seed); hv = body.v[body.w[:, ix["Head"]] > .8]; zt = hv[:, 2].max(); c = np.array([0, (hv[:, 1].min() + hv[:, 1].max()) / 2 + .012, zt - .105]); q = hv - c; R = np.linalg.norm(q, axis=1); U = q / R[:, None]; T = cKDTree(U); rad = lambda u: (lambda d, i: (R[i] / (d + .02)).sum(-1) / (1 / (d + .02)).sum(-1))(*T.query(u, k=6))
    u = r.standard_normal((n * 8, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; line = np.interp(-u[:, 1], [-1, -.1, .35, 1], [-.52, -.22, .36, .60]); jag = .05 * r.standard_normal(len(u)); u = u[(u[:, 2] > line + jag)][:n]; tie = np.array([0, .93, -.26]); tie /= np.linalg.norm(tie); k = int(m * .62); s = np.linspace(0, 1, k)[None, :, None]; tj = tie + r.standard_normal((len(u), 3)) * .055; tj /= np.linalg.norm(tj, axis=1)[:, None]
    w = u[:, None] * (1 - s) + tj[:, None] * s + np.array([0, .25, .22]) * (s * (1 - s)); w /= np.linalg.norm(w, axis=2)[..., None]; lay = r.uniform(.002, .013, len(u))[:, None]; wav = .0022 * np.sin(s[..., 0] * r.uniform(5, 14, len(u))[:, None] + r.uniform(0, 6.28, len(u))[:, None]); P = c + w * (rad(w.reshape(-1, 3)).reshape(w.shape[:2]) + lay * np.minimum(s[..., 0] * 5 + .15, 1) + wav)[..., None]
    kc = c + tie * (rad(tie[None])[0] + .024); a0, tilt = r.uniform(0, 6.28, len(u)), r.uniform(0, 6.28, len(u)); v = np.linspace(0, 1, m - k)[None]; th = a0[:, None] + v * r.uniform(2.5, 5, len(u))[:, None]; ph = tilt[:, None] + v * 2; ro, ri = .021, .015 * np.sqrt(r.random(len(u)))[:, None]; K = np.stack([(ro + ri * np.cos(ph)) * np.cos(th), .8 * ri * np.sin(ph) + .006, (ro + ri * np.cos(ph)) * np.sin(th)], -1) + kc; bl = np.clip(v * 2.5, 0, 1)[..., None]; P = np.concatenate([P, P[:, -1:] * (1 - bl) + K * bl], 1)
    f = r.random(len(u)) < .035; o = r.standard_normal((f.sum(), 1, 3)) * .012 * np.linspace(0, 1, m)[None, :, None]**2 + np.array([0, .01, .006]) * np.linspace(0, 1, m)[None, :, None]; P[f] += o; return P, np.linspace(1, .35, m) * .000055
