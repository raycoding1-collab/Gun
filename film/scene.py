"""Blender scene for GRAVEMOUTH: mesh helpers, materials, gun barrels, drowned city, render setup."""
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
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_quality = "FAST"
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
