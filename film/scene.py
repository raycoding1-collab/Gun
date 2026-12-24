"""Blender scene for THE CARILLON (original design): bell of black iron and verdigris bronze, crowned and skirted with guns."""
import bpy, numpy as np, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL
from mathutils import Matrix, Vector
rng = np.random.default_rng(3)

# ------------------------------------------------------------------ mesh helpers
class MB:
    """tiny mesh builder: verts, faces, material index per face"""
    def __init__(s): s.v, s.f, s.m, s.n = [], [], [], 0
    def add(s, v, f, m=0):
        v = np.asarray(v, float).reshape(-1, 3); s.v.append(v); s.f += [tuple(i + s.n for i in q) for q in f]
        s.m += ([m] * len(f) if np.isscalar(m) else list(m)); s.n += len(v)
    def box(s, c, d, m=0, M=None, taper=1.0):
        x, y, z = np.array(d) / 2.0; t = taper
        v = np.array([[-x, -y, -z], [x, -y, -z], [x, y, -z], [-x, y, -z], [-x * t, -y * t, z], [x * t, -y * t, z], [x * t, y * t, z], [-x * t, y * t, z]])
        if M is not None: v = v @ np.asarray(M).T
        s.add(v + np.array(c), [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    def lathe(s, prof, n=24, m=0, M=None, o=(0, 0, 0), a0=0, a1=360, close=True):
        """prof: [(r,z[,mat])] revolved round Z"""
        full = abs(a1 - a0 - 360) < 1e-6; k = n if full else n + 1
        a = np.radians(a0 + (a1 - a0) * np.arange(k) / n); P = np.array([p[:2] for p in prof], float); q = len(P)
        v = np.stack([np.outer(P[:, 0], np.cos(a)), np.outer(P[:, 0], np.sin(a)), np.repeat(P[:, 1:2], k, 1)], -1).reshape(-1, 3)
        if M is not None: v = v @ np.asarray(M).T
        f, mm = [], []
        for i in range(q - 1):
            for j in range(n):
                j2 = (j + 1) % k; f.append((i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j)); mm.append(prof[i][2] if len(prof[i]) > 2 else m)
        s.add(v + np.array(o), f, mm)
    def obj(s, name, mats, bevel=0.0, smooth=40, wear=None, seg=1):
        me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(s.v).tolist(), [], s.f); me.validate()
        for m in mats: me.materials.append(m)
        if len(me.polygons) == len(s.m): me.polygons.foreach_set("material_index", s.m)
        me.update(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        if bevel:
            b = ob.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(38); b.use_clamp_overlap = True
            if wear is not None: b.material = wear
        if smooth: 
            for p in me.polygons: p.use_smooth = True
            try: me.set_sharp_from_angle(angle=math.radians(smooth))
            except Exception as e: print(e)
        if bevel:   # freeze modifiers so instances share the evaluated mesh
            dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data = me2
            for p in me2.polygons: p.use_smooth = True
            me2.set_sharp_from_angle(angle=math.radians(smooth or 30))
        return ob
def inst(src, name, parent, M):
    o = bpy.data.objects.new(name, src.data); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.matrix_local = Matrix(M) if not isinstance(M, Matrix) else M; return o
def empty(name, parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def R(ax, d): return Matrix.Rotation(math.radians(d), 4, ax)

# ------------------------------------------------------------------ materials
class NT:
    def __init__(s, name):
        s.mat = bpy.data.materials.new(name); s.mat.use_nodes = True; s.t = s.mat.node_tree; s.b = s.t.nodes["Principled BSDF"]
    def n(s, typ, **k):
        q = s.t.nodes.new(typ)
        for a, v in k.items(): setattr(q, a, v)
        return q
    def l(s, a, b): s.t.links.new(a, b)
    def coord(s, scale=(1, 1, 1), kind="Object"):
        c = s.n("ShaderNodeTexCoord"); m = s.n("ShaderNodeMapping"); m.inputs["Scale"].default_value = scale; s.l(c.outputs[kind], m.inputs[0]); return m.outputs[0]
    def geo(s, scale=(1, 1, 1)):
        c = s.n("ShaderNodeNewGeometry"); m = s.n("ShaderNodeMapping"); m.inputs["Scale"].default_value = scale; s.l(c.outputs["Position"], m.inputs[0]); return m.outputs[0]
    def noise(s, vec, scale, detail=5, rough=.6):
        q = s.n("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = scale; q.inputs["Detail"].default_value = detail; q.inputs["Roughness"].default_value = rough; s.l(vec, q.inputs["Vector"]); return q.outputs[0]
    def ramp(s, fac, stops):
        q = s.n("ShaderNodeValToRGB"); e = q.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for el, (p, c) in zip(e, stops): el.position = p; el.color = (*c, 1) if not np.isscalar(c) else (c, c, c, 1)
        s.l(fac, q.inputs[0]); return q.outputs[0]
    def mix(s, f, a, b, mode="MIX"):
        q = s.n("ShaderNodeMix", data_type="RGBA", blend_type=mode)
        for v, i in ((f, 0), (a, 6), (b, 7)):
            if hasattr(v, "links") or hasattr(v, "is_output"): s.l(v, q.inputs[i])
            else: q.inputs[i].default_value = v if i == 0 else (*v, 1)
        return q.outputs[2]
    def math(s, op, a, b=0.0):
        q = s.n("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            if hasattr(v, "is_output"): s.l(v, q.inputs[i])
            else: q.inputs[i].default_value = v
        return q.outputs[0]
    def bump(s, h, strength=.4, dist=.3):
        q = s.n("ShaderNodeBump"); q.inputs["Strength"].default_value = strength; q.inputs["Distance"].default_value = dist; s.l(h, q.inputs["Height"]); s.l(q.outputs[0], s.b.inputs["Normal"])

def metal(name, base, base2, patina, pat_lo, pat_hi, rough=(.28, .6), scale=.06, metallic=1.0, bump=.5):
    m = NT(name); v = m.coord(); st = m.coord((1, 1, .10)); 
    big = m.noise(v, scale, 6, .62); fine = m.noise(v, scale * 14, 6, .7); streak = m.noise(st, scale * 7, 5, .65)
    c = m.mix(m.ramp(fine, [(.35, 0.), (.68, 1.)]), base, base2)
    mask = m.math("ADD", m.math("MULTIPLY", big, .55), m.math("MULTIPLY", streak, .45)); pm = m.ramp(mask, [(pat_lo, 0.), (pat_hi, 1.)])
    p2 = m.mix(m.ramp(fine, [(.3, 0.), (.7, 1.)]), tuple(x * .45 for x in patina), patina)
    c = m.mix(pm, c, p2); grime = m.ramp(streak, [(.30, .32), (.62, 1.)]); c = m.mix(.75, c, grime, "MULTIPLY")
    m.l(c, m.b.inputs["Base Color"]); inv = m.math("SUBTRACT", 1.0, pm); m.l(m.math("MULTIPLY", inv, metallic), m.b.inputs["Metallic"])
    rr = m.math("ADD", m.math("MULTIPLY", fine, rough[1] - rough[0]), m.math("ADD", m.math("MULTIPLY", pm, .22), rough[0] - .06)); m.l(rr, m.b.inputs["Roughness"])
    m.bump(m.math("ADD", m.math("MULTIPLY", fine, .6), m.math("MULTIPLY", pm, .5)), bump, .35); m.b.inputs["Coat Weight"].default_value = .25; m.b.inputs["Coat Roughness"].default_value = .12
    return m.mat
def emis(name, col, strength):
    m = NT(name); m.b.inputs["Base Color"].default_value = (.02, .02, .02, 1); m.b.inputs["Emission Color"].default_value = (*col, 1); m.b.inputs["Emission Strength"].default_value = strength; return m.mat

def materials():
    G = {}
    G["iron"] = metal("iron", (.045, .048, .052), (.085, .088, .092), (.075, .038, .02), .56, .70, (.26, .55), .09)
    G["bronze"] = metal("bronze", (.16, .105, .05), (.07, .05, .03), (.085, .20, .165), .43, .57, (.3, .6), .035)
    G["wear"] = metal("wear", (.36, .33, .28), (.22, .2, .18), (.10, .13, .11), .6, .8, (.22, .42), .3)
    G["bore"] = NT("bore").mat; b = G["bore"].node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.004, .004, .004, 1); b.inputs["Roughness"].default_value = .9
    G["core"] = emis("core", (1.0, .50, .16), 20); G["vent"] = emis("vent", (1.0, .34, .07), 0)
    return G

# ------------------------------------------------------------------ guns
def barrel(L, r, brake=1.45, bands=5, n=18, flute=True):
    """profile along +X-forward after rotation; built on Z, muzzle at z=L"""
    p = [(0, 0, 0), (r * 1.55, 0, 0), (r * 1.55, L * .12, 2), (r * 1.4, L * .125, 0), (r * 1.4, L * .28, 2), (r * 1.18, L * .285, 0)]
    for k in range(bands):
        a = L * (.33 + .5 * k / bands); q = r * (1.15 - .2 * k / bands)
        p += [(q, a, 0), (q * 1.17, a + r * .12, 2), (q * 1.17, a + r * .7, 2), (q * .98, a + r * .8, 0)]
    b = L - r * 4.2
    p += [(r * .93, b, 2), (r * brake, b + r * .25, 0), (r * brake, b + r * 1.0, 2), (r * 1.0, b + r * 1.1, 3), (r * 1.0, b + r * 1.5, 0), (r * brake, b + r * 1.6, 0), (r * brake, b + r * 2.4, 2),
          (r * 1.0, b + r * 2.5, 3), (r * 1.0, b + r * 2.9, 0), (r * brake * 1.04, b + r * 3.0, 0), (r * brake * 1.04, L, 2), (r * .74, L, 3), (r * .70, L - r * 5, 3), (0, L - r * 5.2, 3)]
    m = MB(); m.lathe(p, n); return m
MATS = lambda G: [G["iron"], G["bronze"], G["wear"], G["bore"], G["vent"]]

def build_creature(G):
    M = MATS(G); C = {}; root = C["root"] = empty("root"); hide = []
    # ---- bell: hero bronze shell
    prof = [(100, 0, 1), (111, -2, 2), (115, 1, 1), (115, 7, 2), (111, 9, 0), (109, 14, 1), (103, 22, 2), (104.5, 23, 1), (104.5, 27, 2), (101, 28, 1), (92, 45, 1), (84, 62, 2), (86, 63, 1), (86, 68, 2), (82.5, 69, 1),
            (76, 88, 1), (69, 106, 2), (71, 107, 1), (71, 112, 2), (67, 113, 1), (59, 128, 1), (48, 141, 2), (50, 142, 1), (50, 147, 2), (45, 148, 0), (30, 154, 0), (22, 158, 0), (0, 158, 0)]
    b = MB(); b.lathe(prof, 144)
    b.lathe([(100, 0, 0), (94, 12, 0), (84, 40, 0), (70, 70, 0), (50, 92, 0), (0, 98, 0)], 72)                     # inside
    rb = lambda z: float(np.interp(z, [9, 28, 45, 62, 88, 106, 128, 141], [109, 101, 92, 84, 76, 69, 59, 48]))
    for i in range(24):                                                                                          # big ribs following the shell
        a = 360 / 24 * i + 7.5; Mz = TL.rotz(a)
        zs = np.linspace(9, 146, 12)
        for z0, z1 in zip(zs[:-1], zs[1:]):
            r0, r1 = rb(z0), rb(z1); c = np.array([(r0 + r1) / 2 + 1.0, 0, (z0 + z1) / 2]); L = math.hypot(z1 - z0, r1 - r0); t = math.atan2(r1 - r0, z1 - z0)
            Ry = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]]); b.box(Mz @ c, (4.4, 2.6, L * .985), 0, Mz @ Ry)
    for k in range(1500):                                                                                         # armour plates + greebles
        z = rng.uniform(12, 142); a = rng.uniform(0, 360); r = rb(z); t = math.atan2(rb(z + 1) - rb(z - 1), 2)
        Ry = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]]); Mz = TL.rotz(a); s = rng.random()
        d = (rng.uniform(.8, 1.8), rng.uniform(3, 9), rng.uniform(4, 13)) if s < .55 else (rng.uniform(1.4, 3.6), rng.uniform(.7, 2.4), rng.uniform(.8, 5))
        b.box(Mz @ np.array([r + d[0] * .25, 0, z]), d, int(rng.choice([0, 1, 1, 1, 2] if s < .55 else [0, 0, 2])), Mz @ Ry, .86)
    C["bell"] = b.obj("bell", M, .32, 32, 2); C["bell"].parent = root
    # ---- casemate guns: four belts punched through the bell
    cg = barrel(27, 1.75, 1.35, 3, 14); cg.lathe([(0, -4, 0), (5.2, -4, 0), (5.2, 3, 2), (4.0, 6, 0), (2.6, 7, 0), (0, 7, 0)], 16); cg = cg.obj("caseGun", M, .1, 35, 2); hide.append(cg)
    C["case"] = []
    for z, n, off in ((36, 36, 0), (54, 36, 5), (78, 30, 0), (97, 30, 6), (120, 24, 0), (134, 18, 5)):
        for i in range(n):
            a = 360 * i / n + off; e = rng.uniform(80, 98); C["case"].append(inst(cg, "case", root, R("Z", a) @ T(rb(z) - 4, 0, z) @ R("Y", e) @ T(0, 0, rng.uniform(-3, 2))))
    # ---- crown of upright barrels, like broken organ pipes
    pipes = []
    for L, rr in ((60, 2.5), (92, 3.1), (128, 3.7)):
        q = barrel(L, rr, 1.4, 6, 18).obj(f"pipe{L}", M, .12, 35, 2); hide.append(q); pipes.append(q)
    for ring, (n, r, tilt, w) in enumerate(((6, 9, 2, (2, 2, 1)), (13, 22, 6, (1, 2, 1, 0)), (20, 35, 13, (0, 1, 0, 1)), (28, 46, 24, (0, 0, 1)))):
        for i in range(n):
            a = 360 * i / n + rng.uniform(-3, 3); inst(pipes[w[i % len(w)]], "pipe", root, R("Z", a) @ T(r, 0, 146 - ring * 6 + rng.uniform(-8, 6)) @ R("Y", tilt + rng.uniform(-2.5, 2.5)))
    # ---- rim deck + triple turrets
    ringA = C["ring"] = empty("ringA", root)
    d = MB(); d.lathe([(106, 10, 0), (133, 10, 2), (134, 11, 0), (134, 14.5, 2), (133, 15.5, 0), (108, 16, 0)], 144)
    for i in range(96):
        Mz = TL.rotz(i * 3.75); d.box(Mz @ np.array([134.2, 0, 12.6]), (1.6, 3.4, 4.6), int(i % 3 == 0) * 2, Mz)
        if i % 2: d.box(Mz @ np.array([121, 0, 9.0]), (20, 1.5, 2.6), 0, Mz)
    d = d.obj("deck", M, .18, 32, 2); d.parent = ringA
    h = MB(); h.lathe([(0, -4, 0), (10, -4, 0), (10, -1, 2), (9.4, 0, 0), (0, 0, 0)], 32)
    h.box((-1.5, 0, 4), (21, 17, 8), 0, None, .82); h.box((-6, 0, 9), (9, 8, 2.6), 1, None, .8); h.box((8.5, 0, 3.8), (3, 14.5, 5), 1, None, .9)
    for y in (-7.6, 7.6): h.box((-2, y, 5.2), (11, 1.4, 3), 2)
    for k in range(16): h.box((rng.uniform(-10, 5), rng.uniform(-6, 6), 8.4), tuple(rng.uniform(.6, 2.4, 3)), int(rng.choice([0, 1, 2])))
    h = h.obj("turret", M, .22, 32, 2); hide.append(h); tb = barrel(L_ := TL.L_TUR, 1.55, 1.4, 6, 16).obj("turBarrel", M, .08, 35, 2); hide.append(tb); C["tur"] = []
    for i in range(TL.N_TUR):
        e = empty("tur", ringA); e.matrix_local = R("Z", 360 / TL.N_TUR * i) @ T(TL.R_TUR, 0, 16.5); inst(h, "th", e, Matrix()); g = empty("tg", e); C["tur"].append(g); g.location = (0, 0, TL.Z_TUR - 16.5)
        for y in (-4.4, 0, 4.4): inst(tb, "tb", g, T(0, y, 0))
    # ---- petals: hinged cannon skirt
    pb = barrel(TL.L_PET, 2.5, 1.5, 9, 20)
    for y in (-4.1, 4.1): pb.lathe([(0, 2, 0), (1.3, 2, 0), (1.3, 58, 2), (.75, 58.5, 2), (.75, 82, 2), (0, 82, 0)], 12, o=(0, y, 0))      # recoil cylinders
    pb.box((0, 0, 16), (8, 11, 34), 1, None, .8); pb.box((3.6, 0, 40), (2.6, 5, 40), 0, None, .7); pb.box((-3.6, 0, 40), (2.6, 5, 46), 0, None, .7)
    for k in range(9): pb.box((0, 0, 24 + 6.2 * k), (7.6, 9.6, 1.1), 2 if k % 3 == 0 else 0)
    for x in (-4.9, 4.9): pb.box((x, 0, 14), (.5, 1.6, 20), 4)
    pb.lathe([(0, -7, 0), (4.6, -7, 2), (4.6, 7, 2), (0, 7, 0)], 24, M=np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]))
    pb = pb.obj("petal", M, .13, 35, 2); hide.append(pb); C["pet"] = []
    for i in range(TL.N_PET):
        e = empty("pe", root); e.matrix_local = R("Z", 360 / TL.N_PET * i) @ T(TL.R_PET, 0, TL.Z_PET); g = empty("pg", e); C["pet"].append(g); inst(pb, "pb", g, Matrix())
    u = MB(); u.lathe([(98, -1, 0), (94, -9, 2), (76, -11, 0), (70, -6, 2), (66, -13, 0), (50, -14, 2), (47, -8, 0), (47, 4, 0), (98, 2, 0)], 144); u = u.obj("underDeck", M, .15, 32, 2); u.parent = root
    # ---- rotary clusters
    gm = MB()
    for k in range(8):
        a = math.pi / 4 * k; o = (3.3 * math.cos(a), 3.3 * math.sin(a), 0); gm.lathe([(0, 0, 0), (1.05, 0, 0), (1.05, TL.L_GAT, 2), (.62, TL.L_GAT, 3), (.6, TL.L_GAT - 5, 3), (0, TL.L_GAT - 5, 3)], 10, o=o)
    for z in (4, 18, 34, 52): gm.lathe([(0, z, 0), (5.1, z, 2), (5.1, z + 2.6, 2), (0, z + 2.6, 0)], 24)
    gm.lathe([(0, -8, 0), (6.5, -8, 2), (6.5, 6, 2), (5, 9, 0), (0, 9, 0)], 24); gm = gm.obj("gat", M, .1, 35, 2); hide.append(gm); C["gat"] = []
    for i in range(TL.N_GAT):
        e = empty("ge", root); e.matrix_local = R("Z", 360 / TL.N_GAT * i + 7.5) @ T(TL.R_GAT, 0, TL.Z_GAT) @ R("Y", 180 - 12); C["gat"].append(inst(gm, "gb", e, Matrix()))
    # ---- clapper: the great gun
    L = TL.L_CLAP; cp = [(0, 0, 0), (17, 0, 2), (18.5, 3, 0), (18.5, 30, 2), (16, 33, 0), (16, 38, 4), (15.2, 38.5, 4), (15.2, 41, 0), (16, 42, 0), (16, 64, 2), (14, 67, 0), (14, 71, 4), (13.3, 71.5, 4), (13.3, 74, 0), (14, 75, 0), (14, 98, 2), (12.2, 101, 0),
        (12.2, 105, 4), (11.6, 105.5, 4), (11.6, 108, 0), (12.2, 109, 0), (12.2, 136, 2), (10.8, 139, 0), (10.6, 192, 2), (17.5, 195, 0), (17.5, 202, 2), (11.5, 203, 3), (11.5, 206, 0), (18, 207, 0), (18, 214, 2), (11.5, 215, 3), (11.5, 218, 0), (19, 219, 0), (20, 232, 2), (19, L, 2), (8.4, L, 3), (8.0, L - 60, 4), (0, L - 62, 4)]
    cm = MB(); cm.lathe(cp, 48)
    for i in range(8):
        Mz = TL.rotz(45 * i); cm.box(Mz @ np.array([14.6, 0, 88]), (3.2, 3.4, 170), 0, Mz, .72); cm.box(Mz @ np.array([18.6, 0, 16]), (2.4, 6, 24), 1, Mz, .85)
        for k in range(11): cm.box(Mz @ np.array([15.6 - .24 * k, 0, 36 + 13 * k]), (4, 5, 2.4), 2, Mz)
    clap = C["clap"] = empty("clap", root); c = cm.obj("clapper", M, .3, 35, 2); c.parent = clap; C["clapm"] = c
    # ---- core + iris
    k = MB(); k.lathe([(29 * math.sin(a), -29 * math.cos(a), 0) for a in np.linspace(.001, math.pi - .001, 24)], 48); k = k.obj("coreS", [G["core"]], 0, 60); k.parent = root; k.location = (0, 0, 24); C["core"] = k
    bl = MB(); n = 16; ang = np.radians(np.linspace(0, 58, 9)); o = np.stack([54 * np.cos(ang), 54 * np.sin(ang), ang * 0], 1); i_ = np.stack([17 * np.cos(ang * .7 + .5), 17 * np.sin(ang * .7 + .5), ang * 0], 1)
    v = np.concatenate([o, i_, o + [0, 0, 1.4], i_ + [0, 0, 1.4]]); f = []
    for q in range(8): f += [(q, q + 1, q + 10, q + 9), (q + 18, q + 27, q + 28, q + 19), (q, q + 18, q + 19, q + 1), (q + 9, q + 10, q + 28, q + 27)]
    f += [(0, 9, 27, 18), (8, 26, 35, 17)]; v[:, 0] -= 54; bl.add(v, f, 0); bl = bl.obj("blade", M, .15, 35, 2); hide.append(bl); C["iris"] = []
    for i in range(n): e = empty("ie", root); e.matrix_local = R("Z", 360 / n * i) @ T(54, 0, -5 + .16 * (i % 2)) @ R("X", 3); g = empty("ig", e); C["iris"].append(g); inst(bl, "ib", g, Matrix())
    # ---- broken halos: curved armour with outward guns
    hb = barrel(24, 1.0, 1.4, 3, 12).obj("haloGun", M, .06, 35, 2); hide.append(hb); C["halo"] = []
    for (R0, Z0, ht, slots, gone, tx, ty) in ((168, 62, 15, 18, {2, 3, 8, 13}, 8, 3), (204, 112, 9, 22, {0, 1, 5, 6, 7, 12, 16, 17}, -11, 6)):
        ax = empty("haloAx", root); ax.matrix_local = T(0, 0, Z0) @ R("X", tx) @ R("Y", ty); sp = empty("halo", ax); C["halo"].append(sp); st = 360 / slots
        for i in range(slots):
            if i in gone: continue
            q = MB(); a0, a1 = st * i + rng.uniform(.4, 1.6), st * (i + 1) - rng.uniform(.4, 1.6); hz = ht * rng.uniform(.8, 1.1)
            q.lathe([(R0 - 3, -hz / 2, 0), (R0 + 1.5, -hz / 2, 2), (R0 + 3, -hz * .3, 1), (R0 + 3, hz * .3, 2), (R0 + 1.5, hz / 2, 0), (R0 - 3, hz / 2, 2), (R0 - 4, hz * .3, 0), (R0 - 4, -hz * .3, 0), (R0 - 3, -hz / 2, 0)], 12, a0=a0, a1=a1)
            for a in (a0, a1):
                pr = [(R0 - 3, -hz / 2), (R0 + 1.5, -hz / 2), (R0 + 3, -hz * .3), (R0 + 3, hz * .3), (R0 + 1.5, hz / 2), (R0 - 3, hz / 2), (R0 - 4, hz * .3), (R0 - 4, -hz * .3)]
                q.add([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z) for r, z in pr], [tuple(range(8))], 0)
            for g in range(26):
                a = rng.uniform(a0 + 1, a1 - 1); Mz = TL.rotz(a); q.box(Mz @ np.array([R0 + rng.choice([3.2, -4.2]), 0, rng.uniform(-hz * .28, hz * .28)]), (rng.uniform(.6, 2.6), rng.uniform(1, 6), rng.uniform(.8, 4)), int(rng.choice([0, 1, 2])), Mz)
            q = q.obj("haloSeg", M, .15, 32, 2); q.parent = sp; Mj = T(0, 0, rng.uniform(-5, 5)) @ R("X", rng.uniform(-2, 2)); q.matrix_local = Mj
            for g in np.linspace(a0 + 2.5, a1 - 2.5, 4 if ht > 10 else 3): inst(hb, "hg", sp, Mj @ R("Z", g) @ T(R0, 0, 0) @ R("Y", 90 + rng.uniform(-6, 14)))
    for o in hide: bpy.data.objects.remove(o)
    return C

def pose(C, G, shot, t):
    s = TL.state(shot, t); r = C["root"]; r.matrix_world = T(0, 0, s["z"]) @ R("Y", s["sway"] * .4) @ R("Z", s["yaw"]); C["ring"].rotation_euler.z = math.radians(s["ring"])
    for g in C["tur"]: g.rotation_euler = (0, math.radians(90 - s["tur_el"]), 0)
    ev = EVENTS.get(shot, {}); a = TL.petal_angle(s["petal"])
    for i, g in enumerate(C["pet"]):
        kick = sum(9 * math.exp(-(t - q) * 6) for q in ev.get(("pet", i), []) if 0 <= t - q < 1.0); g.rotation_euler = (0, math.radians(180 - a), 0); g.children[0].location = (0, 0, -min(kick, 12))
    for i, g in enumerate(C["gat"]): g.rotation_euler.z = t * (22 if shot in ("volley", "under") else 1.2) + i
    for i, g in enumerate(C["tur"]):
        kick = sum(6 * math.exp(-(t - q) * 6) for q in ev.get(("tur", i), []) if 0 <= t - q < 1.0)
        for c in g.children: c.location.z = -min(kick, 8)
    for g in C["iris"]: g.rotation_euler.z = math.radians(lerp_(2, -74, s["iris"]))
    C["halo"][0].rotation_euler.z = math.radians(s["halo1"]); C["halo"][1].rotation_euler.z = math.radians(s["halo2"])
    inv = R("Z", -s["yaw"]); C["clap"].matrix_local = inv @ T(0, 0, TL.Z_CLAP) @ R("Z", s["clap_az"]) @ R("Y", 180 - s["clap"]) @ T(0, 0, -s["recoil"])
    G["core"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 26 * s["core"]; G["vent"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 9 * s["vent"]
    return s
def lerp_(a, b, t): return a + (b - a) * t
EVENTS = {}
def load_events(shot):
    d = {}
    for e in TL.volleys(shot): d.setdefault((e["kind"], e["idx"]), []).append(e["t0"])
    EVENTS[shot] = d

# ------------------------------------------------------------------ drowned towers
def city_materials():
    m = NT("concrete"); v = m.geo(); st = m.geo((1, 1, .07)); big = m.noise(v, .035, 5); fine = m.noise(v, .9, 6, .7); sk = m.noise(st, .5, 5, .7)
    c = m.mix(m.ramp(big, [(.3, 0.), (.7, 1.)]), (.13, .125, .115), (.23, .22, .20)); c = m.mix(.85, c, m.ramp(sk, [(.33, .22), (.6, 1.)]), "MULTIPLY"); c = m.mix(.5, c, m.ramp(fine, [(.3, .5), (.7, 1.)]), "MULTIPLY")
    sep = m.n("ShaderNodeSeparateXYZ"); m.l(v, sep.inputs[0]); wl = m.ramp(m.math("ADD", m.math("MULTIPLY", sep.outputs[2], .055), m.math("MULTIPLY", sk, .5)), [(.30, 0.), (.75, 1.)]); c = m.mix(wl, (.018, .024, .017), c)
    m.l(c, m.b.inputs["Base Color"]); m.b.inputs["Roughness"].default_value = .72; m.bump(fine, .5, .25); conc = m.mat
    g = NT("glass"); oi = g.n("ShaderNodeObjectInfo"); br = g.n("ShaderNodeTexWhiteNoise", noise_dimensions="3D"); sn = g.n("ShaderNodeVectorMath", operation="SNAP"); sn.inputs[1].default_value = (3.1, 3.1, 3.6); g.l(g.geo(), sn.inputs[0]); g.l(sn.outputs[0], br.inputs[0])
    g.l(g.mix(g.ramp(br.outputs[0], [(.55, 0.), (.6, 1.)]), (.012, .016, .018), (.002, .002, .002)), g.b.inputs["Base Color"]); g.l(g.ramp(br.outputs[0], [(.0, .04), (.55, .16), (.6, .8)]), g.b.inputs["Roughness"])
    dk = NT("dark").mat; dk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.03, .029, .027, 1); dk.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .85
    return [conc, g.mat, dk]

def tower_mesh(arch, w, d, h, seed, mats, detail=True):
    r = np.random.default_rng(seed); m = MB(); fh = 3.7; z0 = -12.0
    def block(w, d, zb, zt, arch):
        nf = max(1, int((zt - zb) / fh)); fhh = (zt - zb) / nf
        m.box((0, 0, (zb + zt) / 2), (w - 1.6, d - 1.6, zt - zb - .1), 1)                                    # glazing core
        for (ln, off, ax) in ((w, d / 2, 0), (d, w / 2, 1)):
            for sg in (-1, 1):
                def put(u, z, du, dz, dep, mat=0, out=0.0):
                    c = (u, sg * (off - dep / 2 + out), z) if ax == 0 else (sg * (off - dep / 2 + out), u, z); m.box(c, (du, dep, dz) if ax == 0 else (dep, du, dz), mat)
                nb = max(3, int(ln / (3.4 if arch != 1 else 2.3))); bw = ln / nb
                for q in range(nb + 1): put(-ln / 2 + bw * q, (zb + zt) / 2, {0: .85, 1: .7, 2: .45, 3: 1.2}[arch] * (1.7 if q in (0, nb) else 1), zt - zb, 1.2, 0, {1: .5}.get(arch, 0))
                if arch != 1 or True:
                    for k in range(nf + 1): put(0, zb + fhh * k, ln, {0: 1.0, 1: .5, 2: 1.75, 3: .9}[arch], 1.0, 0, .25 if arch == 2 else 0)
                if detail:
                    for q in range(int(nf * nb * .07)):                                                    # blown-out rooms, hanging panels
                        b_, k = r.integers(0, nb), r.integers(0, nf); put(-ln / 2 + bw * (b_ + .5), zb + fhh * (k + .5), bw * .9, fhh * .8, .25, 2, -.35)
                    for q in range(int(nf * nb * .03)):
                        b_, k = r.integers(0, nb), r.integers(0, nf); put(-ln / 2 + bw * (b_ + .5), zb + fhh * (k + .35), bw * .55, .9, .9, 2, .7)
    if arch == 3: block(w, d, z0, h * .62, 3); block(w * .74, d * .74, h * .62, h * .88, 3); block(w * .48, d * .48, h * .88, h, 3); tw, td = w * .48, d * .48
    else: block(w, d, z0, h, arch); tw, td = w, d
    # broken crown: exposed slabs and columns
    ztop = h
    for k in range(int(r.integers(1, 4))):
        ex = r.uniform(.45, .95); ey = r.uniform(.5, .95); cx = (1 - ex) * tw / 2 * r.choice([-1, 1]); cy = (1 - ey) * td / 2 * r.choice([-1, 1]); ztop += 3.7; m.box((cx, cy, ztop), (tw * ex, td * ey, .55), 0)
        for q in range(12): m.box((cx + r.uniform(-.46, .46) * tw * ex, cy + r.uniform(-.46, .46) * td * ey, ztop - 1.85), (.6, .6, 3.7), 0)
    m.box((r.uniform(-.2, .2) * tw, r.uniform(-.2, .2) * td, ztop + 2.4), (tw * .3, td * .3, 5), 0); 
    for q in range(7): m.box((r.uniform(-.4, .4) * tw, r.uniform(-.4, .4) * td, h + 1.2), (r.uniform(1, 4), r.uniform(1, 4), 2.4), 2)
    for q in range(3): x, y, l = r.uniform(-.3, .3) * tw, r.uniform(-.3, .3) * td, r.uniform(7, 24); m.box((x, y, ztop + l / 2), (.28, .28, l), 2); m.box((x, y, ztop + l * .7), (2.2, .16, .16), 2)
    for q in range(26): a = r.uniform(0, 6.28); l = r.uniform(1.5, 5); m.box((math.copysign(tw / 2, math.cos(a)) * r.uniform(.6, 1), math.copysign(td / 2, math.sin(a)) * r.uniform(.6, 1), h + l / 2), (.1, .1, l), 2, TL.rotz(0) @ np.array([[1, 0, r.uniform(-.4, .4)], [0, 1, r.uniform(-.4, .4)], [0, 0, 1]]))
    return m.obj(f"tower{seed}", mats, 0, 0)
def build_city():
    mats = city_materials(); out = []; pool = {}
    for i, b in enumerate(TL.CITY):
        if i < 8: o = tower_mesh(b["arch"], b["w"], b["d"], b["h"], 100 + i, mats)
        else:
            k = (b["arch"], int(np.clip((b["h"] - 30) // 55, 0, 3)))
            if k not in pool: pool[k] = tower_mesh(k[0], 38, 38, 55 + 55 * k[1], 300 + k[0] * 10 + k[1], mats); src = pool[k]; o = src
            else: o = bpy.data.objects.new("tw", pool[k].data); bpy.context.scene.collection.objects.link(o)
            o.scale = (b["w"] / 38, b["d"] / 38, b["h"] / (55 + 55 * k[1]))
        o.location = (b["x"], b["y"], 0); o.rotation_euler.z = math.radians(b["rot"]); out.append(o)
    return out

# ------------------------------------------------------------------ setup
def setup(samples=32, w=TL.W, h=TL.H):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 0; c.volume_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6; c.blur_glossy = .6
    sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100; sc.render.use_persistent_data = True; sc.render.threads_mode = "AUTO"
    sc.view_settings.view_transform = "Raw"; sc.view_layers[0].use_pass_z = True
    im = sc.render.image_settings
    try: im.media_type = "MULTI_LAYER_IMAGE"
    except Exception: pass
    im.file_format = "OPEN_EXR_MULTILAYER"; im.color_depth = "16"; im.exr_codec = "ZIP"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_width = 36; cam.data.clip_end = 60000; cam.data.clip_start = .5
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun); sun.data.angle = math.radians(1.2); sun.rotation_mode = "QUATERNION"; sun.rotation_quaternion = Vector(TL.sun_dir()).to_track_quat("Z", "Y")
    return sc, cam, sun
def set_env(path, strength=1.0):
    wd = bpy.context.scene.world; nt = wd.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputWorld"); b = nt.nodes.new("ShaderNodeBackground"); nt.links.new(b.outputs[0], o.inputs[0])
    if path: e = nt.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(path, check_existing=False); e.image.colorspace_settings.name = "Non-Color"; nt.links.new(e.outputs[0], b.inputs[0])
    else: b.inputs[0].default_value = (.06, .085, .11, 1)
    b.inputs[1].default_value = strength
def set_cam(cam, shot, t):
    p, r, u, f, lens = TL.cam_basis(shot, t); cam.data.lens = lens; cam.matrix_world = Matrix(((r[0], u[0], -f[0], p[0]), (r[1], u[1], -f[1], p[1]), (r[2], u[2], -f[2], p[2]), (0, 0, 0, 1)))
