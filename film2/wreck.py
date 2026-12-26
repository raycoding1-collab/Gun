"""Solid damage: holes that stay in the walls, rubble that lands and lies there, and the tower as pieces with their own weight."""
import bpy, bmesh, numpy as np, math, story as ST, fx2 as FX, world2 as W2, town
from scene import MB, NT; from mathutils import Matrix, Euler, Vector, Quaternion, noise as mnoise
link = lambda o: bpy.context.scene.collection.objects.link(o)
def rock(name, seed, mats, sub=2, amp=.35):
    """a broken lump: hull of random corners, fine edges, crumbled surface"""
    r = np.random.default_rng(seed + 40); bm = bmesh.new(); asp = r.uniform(.45, 1., 3); P = r.uniform(-.5, .5, (13 if sub > 1 else 24, 3)) * asp; P = P / max(np.abs(P).max(), 1e-6) * .5; [bm.verts.new(p) for p in P]; h = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=.022, segments=1, affect="EDGES"); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for _ in range(4): E = [e for e in bm.edges if e.calc_length() > .085]; bmesh.ops.subdivide_edges(bm, edges=E, cuts=1) if E else None; bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.normal_update(); o = Vector((seed * 3.7, seed * 1.3, seed * .7)); mv = [(v, v.normal.copy(), mnoise.fractal(v.co * 5 + o, .6, 2.1, 5), mnoise.noise(v.co * 2.1 - o)) for v in bm.verts]
    for v, n, f, g in mv: v.co += n * (.030 * f + (-.085 * max(g - .15, 0) / .5 if g > .15 else 0)) * (amp / .35)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; return me
def wound(seed, mats):
    """a hole punched in a wall, seen from outside: plaster burst off round it, a bitten brick edge stepping like broken courses, a burning room behind, bent bars, cracks running out.
    local: wall plane x=0, outside +x, unit radius. slots: smouldering lip, room, iron, bare brick, crack"""
    r = np.random.default_rng(seed); m = MB(); n = 260; th = np.linspace(0, 2 * np.pi, n, endpoint=False); c, s_ = np.cos(th), np.sin(th)
    def ragged(amp, f0=7, oct_=5):
        o = np.zeros(n)
        for k in range(oct_): f = f0 * 2 ** k; a = r.uniform(-1, 1, f); o += np.interp(th / (2 * np.pi) * f, np.arange(f + 1), np.append(a, a[0])) * amp * .62 ** k
        return o
    q = 1 + .20 * np.sin(th * 3 + seed) + .14 * np.sin(th * 5 + 2 * seed); q *= np.where(s_ < 0, 1.05, .92); q = q + ragged(.10); spall = q * (1.04 + np.maximum(ragged(.20, 5) + .10, 0)); lip = q * (1 - np.abs(ragged(.05, 24, 3)) - .015)
    by, bz = .115 / 2.4, .075 / 2.4; step = lambda k: (np.round(k * c / by) * by, np.round(k * s_ / bz) * bz)                    # whole and half bricks, whole courses
    R = [(np.full(n, .004), spall * c, spall * s_), (.016 + .012 * r.random(n), (.5 * spall + .5 * q) * c, (.5 * spall + .5 * q) * s_), (.030 + .030 * r.random(n), *step(q)), (.022 + .02 * r.random(n), *step(lip)), (np.full(n, .009), *step(lip * .985))]
    V = [tuple(map(float, p)) for a in R for p in zip(*a)]; band = lambda j: [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]; m.add(V, band(0) + band(1), 3); m.add(V, band(2) + band(3), 0)
    m.add([V[4 * n + i] for i in range(n)] + [(.009, 0., 0.)], [(i, (i + 1) % n, n) for i in range(n)], 1)
    for _ in range(11):                                                       # cracks: thin, forked, running out from the edge
        a = r.uniform(0, 6.283); k0 = float(np.interp(a, th, spall)) * .96; L = r.uniform(.25, .9); P = [np.array([k0 * math.cos(a), k0 * math.sin(a)])]; d = a
        for u in np.linspace(1 / 7, 1, 7): d = a + (d - a) * .4 + r.normal(0, .55); P.append(P[-1] + L / 7 * np.array([math.cos(d), math.sin(d)]))
        w = .016 * r.uniform(.6, 1.4) * np.linspace(1, .05, 8); N = [np.array([-(P[min(i + 1, 7)] - P[max(i - 1, 0)])[1], (P[min(i + 1, 7)] - P[max(i - 1, 0)])[0]]) for i in range(8)]; N = [v / max(np.linalg.norm(v), 1e-6) for v in N]; Q = [(.005, *(p + v * k)) for p, v, k in zip(P, N, w)] + [(.005, *(p - v * k)) for p, v, k in zip(P, N, w)]; m.add([tuple(map(float, x)) for x in Q], [(i, i + 1, 9 + i, 8 + i) for i in range(7)], 4)
    for _ in range(12): a = r.uniform(0, 6.28); k = r.uniform(.55, .95); L = r.uniform(.2, .7); W = r.normal(0, .5, 3); m.box((.07 + L * .25, k * math.cos(a), k * math.sin(a)), (L, .009, .009), 2, np.array(Matrix.Rotation(W[0] * .9, 3, "Z") @ Matrix.Rotation(W[1] * .9, 3, "Y")))
    for _ in range(26): a = r.uniform(3.5, 5.9); k = float(np.interp(a, th, q)) * r.uniform(.86, 1.02); z = r.uniform(.03, .10); m.box((.05 + z * .4, k * math.cos(a), k * math.sin(a)), (z * 1.6, z * 1.3, z * .7), 3, np.array(Matrix.Rotation(r.normal(0, .5), 3, "X") @ Matrix.Rotation(r.normal(0, .4), 3, "Z")))
    return m.obj(f"wound{seed}", mats, 0, 0)
def room():
    """what burns behind the hole: black, with fire low down that dies away with the smoulder"""
    m = NT("room"); v = m.geo(); oi = m.n("ShaderNodeObjectInfo"); sp = m.n("ShaderNodeSeparateColor"); m.l(oi.outputs["Color"], sp.inputs[0]); tc = m.n("ShaderNodeTexCoord"); se = m.n("ShaderNodeSeparateXYZ"); m.l(tc.outputs["Object"], se.inputs[0]); low = m.ramp(m.math("ADD", m.math("MULTIPLY", se.outputs[2], -.55), .45), [(.25, 0.), (.95, 1.)]); f = m.ramp(m.noise(v, 1.1, 6, .62), [(.44, 0.), (.72, 1.)]); m.b.inputs["Base Color"].default_value = (.012, .011, .010, 1); m.b.inputs["Roughness"].default_value = 1.; m.b.inputs["Emission Color"].default_value = (1., .34, .07, 1); m.l(m.math("MULTIPLY", m.math("MULTIPLY", low, f), m.math("MULTIPLY", sp.outputs[0], 2.6)), m.b.inputs["Emission Strength"]); return m.mat
class Wreck:
    ND = 9
    def __init__(s, G, tower):
        s.G = G; e = NT("smoulder"); v = e.geo(); nn = e.noise(v, 3.2, 6, .7); e.l(e.mix(nn, (.045, .038, .034), (.20, .17, .14)), e.b.inputs["Base Color"]); e.b.inputs["Roughness"].default_value = .95; e.b.inputs["Emission Color"].default_value = (1, .22, .03, 1); hot = e.ramp(e.noise(v, 6, 5, .7), [(.60, 0.), (.70, 1.)]); oi = e.n("ShaderNodeObjectInfo"); sp = e.n("ShaderNodeSeparateColor"); e.l(oi.outputs["Color"], sp.inputs[0]); e.l(e.math("MULTIPLY", hot, e.math("MULTIPLY", sp.outputs[0], 7.)), e.b.inputs["Emission Strength"]); e.bump(nn, .8, .05); con = W2.wall("rubble", (.20, .185, .17), (.33, .30, .27), .7); s.rm = [rock(f"rock{i}", i, [con]) for i in range(7)] + [rock(f"brick{i}", 9 + i, [G["walls"][1]], 1, .2) for i in range(3)]
        bare = W2.wall("bare", (.115, .062, .046), (.18, .105, .080), .8, brick=True); W = [wound(i, [e.mat, room(), G["iron"], bare, G["dark"]]) for i in range(5)]; [setattr(o.location, "z", -500) for o in W]; r = np.random.default_rng(17); s.W, s.D = [], []; H = FX.HIT
        for i, (t0, x, y, h, S) in enumerate(H):
            wall = abs(x) > 12; X = np.array([math.copysign(15.98, x) if wall else x, y, ST.DECK + (h if wall else 0)])
            if wall: o = bpy.data.objects.new("wound", W[i % 5].data); link(o); k = S * r.uniform(.40, .58); o.matrix_world = Matrix.Translation(X + [0, 0, .5]) @ Matrix.Rotation(0 if x < 0 else math.pi, 4, "Z") @ Matrix.Rotation(r.uniform(-.5, .5), 4, "X") @ Matrix.Diagonal((1.0, k, k, 1)); s.W.append((o, t0))
            else: o = bpy.data.objects.new("crater", s.rm[i % 7]); link(o); o.location = (x, y, ST.DECK - .05); o.scale = (S * .55, S * .5, .14); s.W.append((o, t0))
            nd = s.ND if abs(x) < 18 and y > -150 else 4
            for j in range(nd):
                sz = .16 + .75 * r.random() ** 3.2; q_ = int(r.integers(10)); sz = min(sz, .30) if q_ > 6 else sz; o = bpy.data.objects.new("debris", s.rm[q_]); link(o); o.scale = (sz, sz * r.uniform(.6, 1), sz * r.uniform(.5, .9)); d = r.normal(0, 1, 3); d[2] = abs(d[2]) * .9 + .3; d /= np.linalg.norm(d); v = d * r.uniform(4, 17) / (1 + sz) + np.array([-np.sign(x) * (6 if wall else 0), 0, 0]); s.D.append((o, t0 + .02, X + r.normal(0, .3, 3) + [-np.sign(x) * .5 if wall else 0, 0, .4], v, r.normal(0, 7, 3), sz))
        s.T, s.tower = s.shatter(tower, con), tower
    def shatter(s, ob, con):
        """cut the real tower mesh into uneven blocks along floors and bays"""
        q = FX.FALL; r = np.random.default_rng(5); zs = [0.]; 
        while zs[-1] < q["h"]: zs.append(zs[-1] + (r.uniform(9, 14) if zs[-1] < 40 else r.uniform(5.5, 9.5)))
        zs[-1] = 1e3; P = []; src = bmesh.new(); src.from_mesh(ob.data); cut = lambda bm, p, n, keep: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p, plane_no=n, clear_outer=keep > 0, clear_inner=keep < 0)
        for a, b in zip(zs[:-1], zs[1:]):
            sl = src.copy(); til = (r.uniform(-.10, .10), r.uniform(-.10, .10), 1); cut(sl, (0, 0, a), til, -1) if a > 0 else None; cut(sl, (0, 0, b), til, 1) if b < 900 else None; xc = r.uniform(-4, 4); yc = [r.uniform(-6, -2), r.uniform(2, 6)] if a > 25 else [r.uniform(-2, 2)]
            for sx in (-1, 1):
                hx = sl.copy(); cut(hx, (xc, 0, 0), (1, r.uniform(-.2, .2), r.uniform(-.3, .3)), sx * -1 if False else (-1 if sx > 0 else 1)); E = [-99] + yc + [99]
                for y0, y1 in zip(E[:-1], E[1:]):
                    c = hx.copy(); cut(c, (0, y0, 0), (0, 1, r.uniform(-.2, .2)), -1) if y0 > -90 else None; cut(c, (0, y1, 0), (r.uniform(-.2, .2), 1, 0), 1) if y1 < 90 else None
                    if len(c.faces) < 6: c.free(); continue
                    co = np.array([v.co for v in c.verts]); lo, hi = co.min(0), co.max(0); cen = (lo + hi) / 2; [setattr(v, "co", v.co - Vector(cen)) for v in c.verts]; me = bpy.data.meshes.new("chunk"); c.to_mesh(me); c.free(); [me.materials.append(m) for m in ob.data.materials]; o = bpy.data.objects.new("chunk", me); link(o); o.color = (0., ob.color[1], .45, 1.); sz = hi - lo; k = bpy.data.objects.new("core", s.rm[int(r.integers(7))]); link(k); k.parent = o; k.scale = tuple(sz * [.70, .70, .80]); wd = np.array([FX.FALL["x"] + 13 + cen[0], FX.FALL["y"] + cen[1], ST.DECK + cen[2]]); f = cen[2] / q["h"]; P.append((o, dict(p=wd, s=float(cen[2]), r=float(min(sz) / 2), tb=max(.55, 2.35 - 1.15 * f + r.uniform(-.35, .55)) if cen[2] > 22 else 99., v=r.normal(0, 1.4, 3) * [1, 1.5, .4], w=r.normal(0, .30, 3), pile=r.uniform(.5, 2.0))))
                hx.free()
            sl.free()
        src.free(); return P
    def hull(s, me):
        """the corners of a lump that can touch the ground"""
        if not hasattr(s, "_h"): s._h = {}; r = np.random.default_rng(2); q = r.normal(0, 1, (160, 3)); s._q = q / np.linalg.norm(q, axis=1)[:, None]
        if me.name not in s._h: V = np.array([v.co for v in me.vertices]); s._h[me.name] = V[np.unique((V @ s._q.T).argmax(0))]
        return s._h[me.name]
    def incar(s):
        """lumps that would come to lie inside a parked car are left out from the start"""
        if not hasattr(s, "_c"):
            C = np.array([(b["x"], b["y"]) for b in town.layout() if b["kind"] == "car"]); s._c = set()
            for i, (o, t0, X, v, w, sz) in enumerate(s.D):
                zf = ST.DECK + sz * .22 + (.16 if abs(X[0]) > 11 else 0); tl = (v[2] + math.sqrt(max(v[2]**2 + 2 * 9.81 * (X[2] - zf), 0))) / 9.81; q = np.abs(C - (X + v * (tl + .4))[:2])
                if sz > .2 and ((q[:, 0] < .93 + sz * .4) & (q[:, 1] < 2.2 + sz * .4)).any(): s._c.add(i)
        return s._c
    def flat(s, i, o, w, tl):
        """how a thrown lump lies in the end: it topples from the way it lands until its weight can get no lower. Returns axis times angle, in the world"""
        if not hasattr(s, "_f"): s._f = {}
        if i not in s._f:
            E = s.hull(o.data) * np.array(o.scale); E = E - E.mean(0); Rf = np.array(Euler(tuple(w * (tl + .4))).to_matrix()); d0 = -Rf[2]; r = np.random.default_rng(i); D = np.vstack([d0[None], d0 + r.normal(0, .55, (11, 3))]); D /= np.linalg.norm(D, axis=1)[:, None]; best, bh = d0, 9e9
            for step in np.geomspace(.09, .0015, 170):
                q = D @ E.T; c = E[q.argmax(1)]; h = q.max(1); j = int(h.argmin())
                if h[j] < bh: best, bh = D[j].copy(), h[j]
                gr = c - (c * D).sum(1)[:, None] * D; D = D - step * gr / (np.linalg.norm(gr, axis=1)[:, None] + 1e-9); D /= np.linalg.norm(D, axis=1)[:, None]
            v = Rf @ best; ax = np.cross(v, [0, 0, -1.]); n = np.linalg.norm(ax); s._f[i] = ax / (n + 1e-9) * math.atan2(n, -v[2])
        return s._f[i]
    def update(s, shot, t):
        g = ST.start(shot) + t; tw = g - FX.TW; whole = tw < -1.2; s.tower.hide_render = not whole
        for o, t0 in s.W: o.hide_render = g < t0 + .03; o.color = (max(0, min(1, 1.3 - (g - t0) * .10)) if g > t0 else 0, 0, 0, 1)
        for i_, (o, t0, X, v, w, sz) in enumerate(s.D):
            a = g - t0; o.hide_render = a < 0 or i_ in s.incar()
            if o.hide_render: continue
            zf = ST.DECK + sz * .22 + (.16 if abs(X[0]) > 11 else 0); tl = (v[2] + math.sqrt(max(v[2]**2 + 2 * 9.81 * (X[2] - zf), 0))) / 9.81
            if a < tl: p = X + v * a - np.array([0, 0, 4.905 * a * a]); ang = a
            else: b = a - tl; vz = min(abs(v[2] - 9.81 * tl) * .28, 3.2); th = 2 * vz / 9.81; k = .4 * (1 - math.exp(-b * 2.6)); p = X + v * (tl + k); p[2] = zf + (max(vz * b - 4.905 * b * b, 0) if b < th else 0); ang = tl + .4 * (1 - math.exp(-b * 4.5))
            p[0] = max(min(p[0], 15.4), -15.4); o.rotation_euler = e_ = tuple(w * ang)
            if a >= tl:                                                          # topples onto a flat side and rests on it, a little sunk in
                q_ = s.flat(i_, o, w, tl) * float(ST.ss(0, .65, a - tl)); M_ = np.array((Quaternion(Vector(q_).normalized(), float(np.linalg.norm(q_))) if np.linalg.norm(q_) > 1e-6 else Quaternion()).to_matrix()) @ np.array(Euler(e_).to_matrix()); o.rotation_euler = Matrix(M_.tolist()).to_euler("XYZ")
                E = s.hull(o.data) * np.array(o.scale); lo = float((E @ M_[2]).min()); k = min((a - tl) / .12, 1); up = p[2] - zf; p[2] = p[2] * (1 - k) + k * (ST.DECK + (.165 if abs(p[0]) > 11 else 0) - .02 - .05 * sz - lo + up)
            o.location = p
        for o, c in s.T:
            o.hide_render = whole; [setattr(k, "hide_render", whole) for k in o.children]
            if whole: continue
            p, a, w = FX.chunk_pose(c, tw); o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(-a, 4, "Y") @ Matrix(np.eye(3).tolist()).to_4x4() @ Quaternion(Vector(w).normalized() if np.linalg.norm(w) > 1e-6 else Vector((0, 0, 1)), float(np.linalg.norm(w))).to_matrix().to_4x4()
            if tw > c["tb"] and abs(p[2] - ST.DECK - c["r"] * c["pile"]) < 1e-4:       # landed: on the street, or on the heap where the tower stood
                M = np.array(o.matrix_world)[:3, :3]; lo = float((s.hull(o.data) @ M[2]).min()); heap = max(0, 1 - abs(p[1] - FX.FALL["y"]) / 24) * (p[0] > -4); o.matrix_world.translation = Vector((p[0], p[1], ST.DECK - .15 - lo + heap * c["r"] * c["pile"] * 1.6))
class Lamps:
    """a fixed pool of real lights that follows the brightest events"""
    def __init__(s, n=20): s.O = []; [s.O.append(bpy.data.objects.new("evl", bpy.data.lights.new("evl", "POINT"))) or link(s.O[-1]) for _ in range(2 * n)]; s.G = s.O[n:]; s.O = s.O[:n]; [setattr(o, "visible_diffuse", False) for o in s.G]
    def update(s, L, k=1., big=0., spec=1.):
        """spec below 1: the light on surfaces stays, its mirror image in wet asphalt and paint is a twin lamp that much weaker"""
        for i, o in enumerate(s.O):
            o.hide_render = i >= len(L)
            if i < len(L): p = L[i]; I = max(float(p[3:6].max()), 1e-6); o.location = (p[0], p[1], p[2] if spec > .9 else max(p[2], ST.DECK + 2.6)); o.data.color = tuple(p[3:6] / I); o.data.energy = 39.5 * I * .10 * k; o.data.shadow_soft_size = max(float(min(p[6] * .4, 9)), big if p[2] > 60 else 0.)
            q = s.G[i]; o.visible_glossy = spec > .9; q.hide_render = o.hide_render or spec > .9
            if not q.hide_render: q.location = o.location + Vector((.11, .07, .31)); q.data.color = o.data.color; q.data.energy = o.data.energy * spec; q.data.shadow_soft_size = o.data.shadow_soft_size
