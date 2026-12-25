"""The finished world: pier, street, houses, towers, cars and clutter at human scale. Uses the mesh and node helpers of the first film."""
import bpy, numpy as np, math, sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../film"))
from scene import MB, NT, inst, T, R; import town, story as ST
from mathutils import Matrix, Vector
D = town.DECK
# ---------------------------------------------------------------- materials (object colour: r = window power 0..1, g = tint, b = soot 0..1)
def oc(m): o = m.n("ShaderNodeObjectInfo"); s = m.n("ShaderNodeSeparateColor"); m.l(o.outputs["Color"], s.inputs[0]); return s.outputs[0], s.outputs[1], s.outputs[2], o.outputs["Random"]
def soot(m, c, b): v = m.geo((1, 1, .25)); return m.mix(m.math("MULTIPLY", b, m.ramp(m.noise(v, .35, 6, .7), [(.34, 0.), (.60, 1.)])), c, (.022, .020, .018))
def wall(name, a, b, bump=.35, brick=False):
    m = NT(name); v = m.geo(); st = m.geo((1, 1, .06)); _, g, s, _ = oc(m); big = m.noise(v, .22, 5, .6); fine = m.noise(v, 5, 6, .7); run = m.noise(st, 1.6, 6, .72); c = m.mix(g, a, b)
    if brick:
        q = m.n("ShaderNodeTexBrick"); tc = m.n("ShaderNodeSeparateXYZ"); m.l(v, tc.inputs[0]); cb = m.n("ShaderNodeCombineXYZ"); m.l(m.math("ADD", tc.outputs[0], tc.outputs[1]), cb.inputs[0]); m.l(tc.outputs[2], cb.inputs[1]); m.l(cb.outputs[0], q.inputs["Vector"]); q.inputs["Scale"].default_value = 1; q.inputs["Brick Width"].default_value = .23; q.inputs["Row Height"].default_value = .075; q.inputs["Mortar Size"].default_value = .006; q.inputs["Color1"].default_value = (*a, 1); q.inputs["Color2"].default_value = (*b, 1); q.inputs["Mortar"].default_value = (.30, .28, .25, 1); c = q.outputs[0]
    c = m.mix(m.ramp(big, [(.38, 0.), (.70, .55)]), c, tuple(x * .62 for x in a)); c = m.mix(.8, c, m.ramp(run, [(.30, .38), (.56, 1.)]), "MULTIPLY"); c = m.mix(.45, c, m.ramp(fine, [(.3, .6), (.7, 1.)]), "MULTIPLY"); m.l(soot(m, c, s), m.b.inputs["Base Color"]); m.b.inputs["Roughness"].default_value = .86; m.bump(m.math("ADD", fine, m.math("MULTIPLY", big, .6)), bump, .012); return m.mat
def paint(name, col, rough=.45, chip=.62, under=(.10, .05, .03), metallic=0.):
    m = NT(name); v = m.coord(); ch = m.ramp(m.noise(v, 7, 7, .72), [(chip, 0.), (chip + .035, 1.)]); g = m.noise(v, 30, 4, .7); c = m.mix(ch, m.mix(g, col, tuple(x * .72 for x in col)), under); _, _, s, _ = oc(m); m.l(soot(m, c, s), m.b.inputs["Base Color"]); m.l(m.math("ADD", rough, m.math("MULTIPLY", ch, .35)), m.b.inputs["Roughness"]); m.b.inputs["Metallic"].default_value = metallic; m.bump(m.math("SUBTRACT", m.math("MULTIPLY", g, .3), ch), .35, .002); return m.mat
def glass():
    m = NT("glass2"); p, _, s, rnd = oc(m); v = m.geo(); sn = m.n("ShaderNodeVectorMath", operation="SNAP"); sn.inputs[1].default_value = (1.45, 1.45, 3.3); m.l(v, sn.inputs[0]); w = m.n("ShaderNodeTexWhiteNoise", noise_dimensions="3D"); m.l(sn.outputs[0], w.inputs[0]); r = w.outputs[0]; cur = m.ramp(r, [(.52, 0.), (.54, 1.)]); m.l(m.mix(cur, (.010, .014, .017), (.17, .16, .145)), m.b.inputs["Base Color"]); m.l(m.math("ADD", .04, m.math("MULTIPLY", s, .4)), m.b.inputs["Roughness"]); m.b.inputs["IOR"].default_value = 1.5
    m.l(m.ramp(w.outputs[1], [(0., (1., .58, .26)), (.6, (1., .74, .46)), (1., (.72, .86, 1.))]), m.b.inputs["Emission Color"]); m.l(m.math("MULTIPLY", p, m.ramp(r, [(.60, 0.), (.62, .30), (1., 1.)])), m.b.inputs["Emission Strength"]); wv = m.noise(v, .9, 2, .5); m.bump(wv, .10, .02); return m.mat
def sign():
    m = NT("sign"); _, _, s, rnd = oc(m); v = m.geo(); sn = m.n("ShaderNodeVectorMath", operation="SNAP"); sn.inputs[1].default_value = (7., 7., 40.); m.l(v, sn.inputs[0]); w = m.n("ShaderNodeTexWhiteNoise", noise_dimensions="3D"); m.l(sn.outputs[0], w.inputs[0]); c = m.ramp(w.outputs[0], [(0., (.30, .035, .03)), (.18, (.03, .13, .20)), (.36, (.40, .27, .06)), (.54, (.035, .15, .08)), (.72, (.50, .46, .38)), (.9, (.06, .055, .06))]); c = m.mix(.5, c, m.ramp(m.noise(v, 3, 6, .7), [(.3, .5), (.7, 1.)]), "MULTIPLY"); m.l(soot(m, c, s), m.b.inputs["Base Color"]); m.b.inputs["Roughness"].default_value = .7; return m.mat
def wood():
    m = NT("planks"); v = m.geo(); sp = m.n("ShaderNodeSeparateXYZ"); m.l(v, sp.inputs[0]); id_ = m.n("ShaderNodeMath", operation="FLOOR"); m.l(m.math("DIVIDE", sp.outputs[1], .19), id_.inputs[0]); w = m.n("ShaderNodeTexWhiteNoise", noise_dimensions="1D"); m.l(id_.outputs[0], w.inputs["W"]); of = m.n("ShaderNodeCombineXYZ"); m.l(m.math("ADD", m.math("MULTIPLY", sp.outputs[0], .10), m.math("MULTIPLY", w.outputs[0], 40)), of.inputs[0]); m.l(sp.outputs[1], of.inputs[1]); gr = m.noise(of.outputs[0], 34, 7, .72); fi = m.noise(of.outputs[0], 120, 3, .6)
    c = m.mix(w.outputs[0], (.155, .118, .085), (.27, .225, .175)); c = m.mix(.85, c, m.ramp(gr, [(.32, .30), (.66, 1.)]), "MULTIPLY"); worn = m.ramp(m.noise(v, .55, 5, .6), [(.42, 0.), (.68, 1.)]); c = m.mix(m.math("MULTIPLY", worn, .5), c, (.33, .30, .26)); wet = m.ramp(m.noise(v, .33, 5, .6), [(.57, 0.), (.63, 1.)]); c = m.mix(m.math("MULTIPLY", wet, .62), c, (.035, .028, .022)); m.l(c, m.b.inputs["Base Color"]); m.l(m.math("SUBTRACT", .82, m.math("MULTIPLY", wet, .66)), m.b.inputs["Roughness"]); m.bump(m.math("ADD", gr, m.math("MULTIPLY", fi, .3)), .55, .004); return m.mat
def asphalt():
    m = NT("asphalt"); v = m.geo(); fine = m.noise(v, 55, 4, .7); big = m.noise(v, .30, 6, .62); pat = m.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); pat.inputs["Scale"].default_value = .34; wv = m.n("ShaderNodeVectorMath", operation="ADD"); nn = m.n("ShaderNodeTexNoise"); nn.inputs["Scale"].default_value = 1.4; nn.inputs["Detail"].default_value = 6; m.l(v, nn.inputs["Vector"]); m.l(v, wv.inputs[0]); m.l(nn.outputs[1], wv.inputs[1]); m.l(wv.outputs[0], pat.inputs["Vector"]); crack = m.ramp(pat.outputs[0], [(.0, 1.), (.012, 0.)]); soak = oc(m)[0]; pn = m.noise(v, .34, 7, .62); wet = m.ramp(m.math("ADD", pn, m.math("MULTIPLY", soak, .115)), [(.56, 0.), (.64, 1.)]); damp = m.math("MULTIPLY", soak, m.ramp(m.noise(v, 1.7, 5, .6), [(.25, .45), (.7, 1.)]))
    c = m.mix(m.ramp(fine, [(.3, 0.), (.7, 1.)]), (.040, .040, .042), (.105, .102, .098)); c = m.mix(m.ramp(big, [(.35, 0.), (.65, .6)]), c, (.13, .125, .115)); c = m.mix(m.math("MULTIPLY", crack, .8), c, (.012, .012, .012)); c = m.mix(m.math("MULTIPLY", damp, .55), c, (.022, .022, .023)); c = m.mix(m.math("MULTIPLY", wet, .6), c, (.016, .016, .017)); m.l(c, m.b.inputs["Base Color"]); rg = m.math("SUBTRACT", .86, m.math("MULTIPLY", damp, .48)); m.l(m.math("ADD", m.math("MULTIPLY", rg, m.math("SUBTRACT", 1., wet)), m.math("MULTIPLY", wet, .06)), m.b.inputs["Roughness"]); m.bump(m.math("SUBTRACT", m.math("MULTIPLY", fine, m.math("SUBTRACT", 1., wet)), crack), .5, .006); return m.mat
def carpaint(name, col):
    """lacquer over colour, door gaps, handles' shadow line, road dirt thrown up from below"""
    m = NT(name); v = m.coord(); sp = m.n("ShaderNodeSeparateXYZ"); m.l(v, sp.inputs[0]); x, y, z = sp.outputs[0], sp.outputs[1], sp.outputs[2]; near = lambda a, c, w: m.math("LESS_THAN", m.math("ABSOLUTE", m.math("SUBTRACT", a, c)), w); side = m.math("GREATER_THAN", m.math("ABSOLUTE", x), .72); low = m.math("MULTIPLY", m.math("GREATER_THAN", z, .36), m.math("LESS_THAN", z, .97)); gap = 0
    for y0 in (-.92, .10, 1.06): gap = m.math("MAXIMUM", gap, m.math("MULTIPLY", m.math("MULTIPLY", near(y, y0, .0045), side), low))
    gap = m.math("MAXIMUM", gap, m.math("MULTIPLY", m.math("MULTIPLY", near(z, .365, .005), side), near(y, .07, .99))); hood = m.math("MULTIPLY", m.math("LESS_THAN", m.math("ABSOLUTE", x), .74), m.math("MAXIMUM", near(y, 1.36, .005), near(y, -1.62, .005))); gap = m.math("MAXIMUM", gap, m.math("MULTIPLY", hood, m.math("GREATER_THAN", z, .78))); n = m.noise(v, 9, 7, .70); fine = m.noise(v, 60, 4, .7); dirt = m.ramp(m.math("ADD", m.math("MULTIPLY", z, -1.05), m.math("MULTIPLY", n, .95)), [(-.10, 0.), (.30, .85)]); dust = m.math("MULTIPLY", m.ramp(n, [(.45, 0.), (.75, .35)]), m.ramp(fine, [(.3, .4), (.7, 1.)])); c = m.mix(m.math("MAXIMUM", dirt, dust), col, (.105, .092, .076)); c = m.mix(gap, c, (.004, .004, .004)); _, _, s, _ = oc(m); m.l(soot(m, c, s), m.b.inputs["Base Color"]); m.l(m.math("ADD", .30, m.math("MULTIPLY", m.math("MAXIMUM", dirt, dust), .45)), m.b.inputs["Roughness"]); m.l(m.math("SUBTRACT", 1., m.math("MAXIMUM", dirt, gap)), m.b.inputs["Coat Weight"]); m.b.inputs["Coat Roughness"].default_value = .04; m.bump(m.math("SUBTRACT", m.math("MULTIPLY", fine, .03), gap), .6, .004); return m.mat
def carglass(): m = NT("carglass"); v = m.coord(); n = m.noise(v, 7, 6, .7); m.l(m.mix(m.ramp(n, [(.45, 0.), (.80, .22)]), (.006, .008, .009), (.10, .09, .075)), m.b.inputs["Base Color"]); m.l(m.math("ADD", .025, m.math("MULTIPLY", m.ramp(n, [(.45, 0.), (.80, 1.)]), .28)), m.b.inputs["Roughness"]); return m.mat
def flat(name, col, rough=.7, metallic=0., emit=None): m = NT(name); m.b.inputs["Base Color"].default_value = (*col, 1); m.b.inputs["Roughness"].default_value = rough; m.b.inputs["Metallic"].default_value = metallic; (m.b.inputs["Emission Color"].__setattr__("default_value", (*emit, 1)), m.b.inputs["Emission Strength"].__setattr__("default_value", 0)) if emit else None; return m.mat
def pile():
    m = NT("pile"); v = m.geo(); sp = m.n("ShaderNodeSeparateXYZ"); m.l(v, sp.inputs[0]); n = m.noise(v, 3.5, 7, .7); z = m.math("ADD", sp.outputs[2], m.math("MULTIPLY", n, .5)); wet = m.ramp(m.math("ADD", m.math("MULTIPLY", z, .25), .5), [(.50, 1.), (.62, 0.)]); alg = m.ramp(m.math("ADD", m.math("MULTIPLY", z, .25), .5), [(.42, 1.), (.55, 0.)]); c = m.mix(m.ramp(n, [(.3, 0.), (.7, 1.)]), (.10, .085, .07), (.24, .21, .18)); c = m.mix(m.math("MULTIPLY", wet, .8), c, (.018, .020, .014)); c = m.mix(m.math("MULTIPLY", alg, m.ramp(m.noise(v, 14, 5, .7), [(.45, 0.), (.6, .8)])), c, (.20, .20, .17)); m.l(c, m.b.inputs["Base Color"]); m.l(m.math("SUBTRACT", .85, m.math("MULTIPLY", wet, .6)), m.b.inputs["Roughness"]); m.bump(m.math("ADD", n, m.noise(v, 22, 5, .7)), .8, .02); return m.mat
def materials():
    W = [wall("plaster_cream", (.50, .43, .32), (.60, .55, .46)), wall("brick", (.22, .075, .045), (.30, .13, .08), .5, True), wall("plaster_blue", (.25, .33, .37), (.36, .42, .43)), wall("concrete2", (.27, .265, .25), (.36, .35, .33)), wall("plaster_ochre", (.46, .27, .12), (.52, .36, .19))]
    return dict(walls=W, glass=glass(), trim=paint("trim", (.52, .49, .43), .6), dark=flat("dark2", (.02, .02, .021), .8), sign=sign(), iron=paint("iron2", (.035, .05, .048), .42, .60, (.12, .05, .025), .2), wood=wood(), asphalt=asphalt(), pave=wall("pave", (.27, .26, .245), (.33, .32, .30)), line=flat("line", (.55, .54, .50), .8), pile=pile(), bulb=flat("bulb2", (.6, .58, .5), .3, 0, (1., .66, .32)), rubber=flat("rubber", (.012, .012, .013), .75), chrome=flat("chrome", (.5, .5, .5), .2, 1.), cloth=[flat(f"cl{i}", c, .9) for i, c in enumerate([(.46, .45, .43), (.09, .13, .20), (.26, .07, .06), (.30, .27, .20)])], carglass=carglass(), paint=[carpaint(f"car{i}", c) for i, c in enumerate([(.42, .42, .42), (.04, .05, .07), (.32, .03, .025), (.05, .13, .22), (.55, .53, .48), (.09, .15, .10)])])
# ---------------------------------------------------------------- buildings
def house(w, d, h, seed, G, wi):
    """street house: front faces local -Y. slots: wall glass trim dark sign iron"""
    r = np.random.default_rng(seed); m = MB(); gf = 4.3; nf = max(1, int((h - gf) / 3.3)); fh = (h - gf) / nf; m.box((0, 0, h / 2), (w - .7, d - .7, h - .2), 1); style = int(r.integers(3))
    for (ln, off, ax, sg) in ((w, d / 2, 0, -1), (w, d / 2, 0, 1), (d, w / 2, 1, -1), (d, w / 2, 1, 1)):
        front = ax == 0 and sg == -1; nb = max(2, int(ln / r.uniform(2.7, 3.3))); bw = ln / nb; ww = bw * r.uniform(.40, .52)
        def put(u, z, du, dz, dep, mat=0, out=0.): c = (u, sg * (off - dep / 2 + out), z) if ax == 0 else (sg * (off - dep / 2 + out), u, z); m.box(c, (du, dep, dz) if ax == 0 else (dep, du, dz), mat)
        for q in range(nb + 1): e = q in (0, nb); u = -ln / 2 + bw * q; W_ = (bw - ww) / (2 if e else 1); put((u + (W_ / 2 if q == 0 else -W_ / 2 if q == nb else 0)) * (1 - .012 * 2 / ln * ax), (gf + h) / 2, W_, h - gf - .02, .34)
        for k in range(nf + 1): z = gf + fh * k; put(0, z + (.10 if k else 0), ln - (.024 if ax else 0), fh * (.52 if 0 < k < nf else .42), .34, 0, .008)
        for k in range(nf):
            for q in range(nb):
                u, z = -ln / 2 + bw * (q + .5), gf + fh * (k + .5) + .05; wh = fh * .52; put(u, z - wh / 2 - .02, ww + .26, .10, .20, 2, .10)
                if not (front or ax == 1): continue
                put(u, z, .06, wh, .06, 2, -.22); put(u, z + wh * .18, ww, .05, .06, 2, -.22); put(u, z + wh / 2 + .05, ww + .16, .12, .10, 2, .05)
                if front and style == 1: [put(u + s * (ww / 2 + ww * .24), z, ww * .44, wh, .05, 4, .05) for s in (-1, 1)]
                if front and r.random() < (.30 if style != 1 else .12): put(u, z - wh / 2 - .10, bw * .86, .12, .95, 2, .90); [put(u + x * bw * .42, z - wh / 2 + .45, .035, 1.0, .035, 5, .88) for x in np.linspace(-1, 1, 11)]; put(u, z - wh / 2 + .95, bw * .86, .05, .05, 5, .89); [m.box((u + s * bw * .42, sg * (off + .45), z - wh / 2 + .95), (.05, .9, .05), 5) for s in (-1, 1)] if ax == 0 else None
                elif r.random() < .13: put(u + r.uniform(-.2, .2), z - wh / 2 - .42, .82, .56, .36, 2, .36); put(u, z - wh / 2 - .42, .5, .42, .02, 3, .375)
        if front:                                                              # shopfronts with fascia, awnings, doors
            n = max(1, int(round(w / 6.2))); sw = w / n; put(0, gf - .42, w, .84, .42, 2, .06)
            for q in range(n):
                u = -w / 2 + sw * (q + .5); put(u, gf - .42, sw * .84, .60, .07, 4, .13); put(u - sw / 2 + .22, gf / 2 - .3, .44, gf - .6, .40, 0, .04); put(u, .28, sw - .4, .56, .30, 2)
                for x in np.linspace(-.38, .38, 5): put(u + x * sw, 1.9, .07, 2.8, .09, 5, -.05)
                put(u + sw * .26, 1.35, 1.0, 2.6, .07, 3, -.02)
                if r.random() < .62: a = math.radians(r.uniform(20, 32)); L = r.uniform(1.4, 2.1); m.box((u, -(d / 2 + L * .5 * math.cos(a)), gf - .85 - L * .5 * math.sin(a)), (sw * .86, L, .04), 4, np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])); m.box((u, -(d / 2 + L * math.cos(a)), gf - .95 - L * math.sin(a)), (sw * .86, .03, .26), 4)
                if r.random() < .45: m.box((u - sw * .40, -(d / 2 + .75), gf + r.uniform(.7, 1.6)), (.12, 1.1, r.uniform(1.2, 2.6)), 4)
        else: put(0, gf / 2, ln - .024 * ax, gf, .30, 0, -.004)
        for x in (-ln / 2 + .25,): m.lathe([(.055, 0, 5), (.055, h, 5)], 7, 5, o=(x, sg * (off + .07), 0) if ax == 0 else (sg * (off + .07), x, 0))
    m.box((0, 0, h + .12), (w + .55, d + .55, .26), 2); m.box((0, 0, h - .16), (w + .28, d + .28, .3), 2); [m.box((sx * w / 2 * (1 - .3 / w) if ax else 0, 0 if ax else sx * d / 2 * (1 - .3 / d), h + .62), (.25, d, .8) if ax else (w, .25, .8), 0) for ax in (0, 1) for sx in (-1, 1)]; m.box((0, 0, h + .30), (w - .4, d - .4, .10), 3)
    x, y = r.uniform(-.25, .25) * w, r.uniform(-.2, .25) * d; m.box((x, y, h + 1.6), (2.6, 3.2, 2.6), 0); m.box((x, y, h + 2.95), (2.9, 3.5, .14), 2)
    for _ in range(int(r.integers(3, 8))): m.box((r.uniform(-.4, .4) * w, r.uniform(-.4, .4) * d, h + .8), (r.uniform(.5, 1.6), r.uniform(.5, 1.4), r.uniform(.6, 1.3)), int(r.choice([2, 5, 0])))
    if r.random() < .4: x, y = r.uniform(-.3, .3) * w, r.uniform(-.3, .3) * d; m.lathe([(0, 3.4, 5), (1.15, 3.0, 5), (1.1, 1.3, 5), (0, 1.3, 5)], 16, 5, o=(x, y, h + .3)); [m.box((x + a * .7, y + b * .7, h + .95), (.09, .09, 1.5), 5) for a in (-1, 1) for b in (-1, 1)]
    for _ in range(int(r.integers(1, 4))): x, y, l = r.uniform(-.4, .4) * w, r.uniform(-.4, .4) * d, r.uniform(1.6, 3.6); m.box((x, y, h + .3 + l / 2), (.035, .035, l), 5); [m.box((x, y, h + .3 + l * (.6 + .12 * k)), (.9 - .18 * k, .025, .025), 5) for k in range(4)]
    return m.obj(f"house{seed}", [G["walls"][wi], G["glass"], G["trim"], G["dark"], G["sign"], G["iron"]], 0, 0)
def tower(w, d, h, seed, G):
    r = np.random.default_rng(seed); m = MB(); st = int(r.integers(3)); fh = 3.4; nf = int(h / fh); m.box((0, 0, h / 2), (w - .9, d - .9, h), 1); bay = (3.1, 1.6, 4.4)[st]
    for (ln, off, ax) in ((w, d / 2, 0), (d, w / 2, 1)):
        for sg in (-1, 1):
            def put(u, z, du, dz, dep, mat=0, out=0.): c = (u, sg * (off - dep / 2 + out), z) if ax == 0 else (sg * (off - dep / 2 + out), u, z); m.box(c, (du, dep, dz) if ax == 0 else (dep, du, dz), mat)
            nb = max(3, int(ln / bay)); bw = ln / nb; [put(-ln / 2 + bw * q, h / 2, (.62, .22, .9)[st] * (2 if q in (0, nb) else 1), h, .55, 0, (0, .22, 0)[st]) for q in range(nb + 1)]; [put(0, fh * k, ln - .03 * ax, (1.25, .5, 1.5)[st], .5, 0, (.012, .012, .16)[st]) for k in range(nf + 1)]; [put(0, fh * k + fh * .5, ln, .06, .1, 2, -.38) for k in range(nf)]
    z = h
    if r.random() < .6: a = r.uniform(.5, .8); k = r.uniform(5, 14); m.box((0, 0, h + k / 2), (w * a, d * a, k), 0); z = h + k
    m.box((0, 0, h + .5), (w + .3, d + .3, 1.2), 0); [m.box((r.uniform(-.35, .35) * w, r.uniform(-.35, .35) * d, z + 1.2), (r.uniform(2, 6), r.uniform(2, 6), 2.6), int(r.choice([2, 0]))) for _ in range(5)]; l = r.uniform(6, 20); m.box((r.uniform(-.2, .2) * w, 0, z + l / 2), (.22, .22, l), 5); return m.obj(f"twr{seed}", [G["walls"][3 if st else 0], G["glass"], G["trim"], G["dark"], G["sign"], G["iron"]], 0, 0)
def car(G, i):
    m = MB(); r = np.random.default_rng(i); van = i % 4 == 3; L, W, z0 = (4.9, 1.92, .30) if van else (4.35, 1.78, .28); body = [(-L / 2, .34, .62), (-L / 2 + .10, z0, .74), (L / 2 - .16, z0, .70), (L / 2, .38, .60)]
    if van: prof = [(-L/2, .32), (-L/2 + .02, 1.05), (-L/2 + .10, 1.95), (L/2 - 1.55, 1.98), (L/2 - .82, 1.18), (L/2 - .10, .98), (L/2, .60), (L/2 - .04, .32)]; cab = [(-L/2 + .06, 1.18), (-L/2 + .13, 1.80), (L/2 - 1.56, 1.83), (L/2 - 1.02, 1.20)]
    else: prof = [(-L/2, .36), (-L/2 + .03, .82), (-L/2 + .22, .92), (-L/2 + .55, .96), (-L/2 + 1.05, 1.36), (-L/2 + 1.55, 1.43), (-L/2 + 2.45, 1.40), (-L/2 + 3.10, .97), (L/2 - .32, .86), (L/2 - .04, .70), (L/2, .36)]; cab = [(-L/2 + .72, .99), (-L/2 + 1.10, 1.31), (-L/2 + 1.56, 1.37), (-L/2 + 2.42, 1.34), (-L/2 + 2.92, .99)]
    def ext(P, hw, top, mat, n0=9):                                            # side profile extruded with rounded shoulders
        P = np.array(P); n = len(P); xs = np.array([-1, -.97, -.86, 0, .86, .97, 1]); V = [(x * hw * (1 - top * max(0, (z - .9)) / .55), y, .5 * z0 + z * (1 - .5 * z0 / max(z, .3)) if False else z - (.035 if abs(x) > .98 else .008 if abs(x) > .96 else 0) * (z > .6)) for x in xs for y, z in P]; F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(6) for j in range(n - 1)] + [tuple(range(n))[::-1], tuple(6 * n + k for k in range(n))]; m.add(V, F, mat)
    ext(prof, W / 2, .16, 0); C = np.array(cab)
    for s in (-1, 1): k = lambda z: W / 2 * (1 - .16 * max(0, z - .9) / .55) + .006; m.add([(s * k(z), y, z) for y, z in C], [tuple(range(len(C)))[::s]], 1)
    for a, b in (((cab[0], cab[1])), ((cab[-2], cab[-1]))): dx = -.045 if a is cab[0] else .05; m.add([(-W * .40, a[0] + dx, a[1] + .02), (W * .40, a[0] + dx, a[1] + .02), (W * .37, b[0] + dx, b[1] + .02), (-W * .37, b[0] + dx, b[1] + .02)], [(0, 1, 2, 3)], 1)
    for sx in (-1, 1):
        for y in (-L / 2 + .82, L / 2 - .85): Mx = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0.]]); m.lathe([(0, .11, 3), (.20, .11, 3), (.215, .08, 2), (.31, .10, 2), (.325, .05, 2), (.325, -.09, 2), (.2, -.10, 2)], 20, 2, M=Mx * np.array([[sx], [1], [1]]), o=(sx * (W / 2 - .10), y, .325)); m.lathe([(0, .02, 4), (.38, .02, 4), (.38, -.12, 4)], 20, 4, M=Mx * np.array([[sx], [1], [1]]), o=(sx * (W / 2 - .02), y, .345))
        m.box((sx * W * .36, L / 2 - .02, .68), (.34, .06, .13), 6); m.box((sx * W * .37, -L / 2 + .01, .74), (.30, .05, .15), 5); m.box((sx * (W / 2 + .08), L / 2 - 1.62, 1.0), (.16, .08, .11), 0)
    m.box((0, -L / 2 - .02, .44), (W * .94, .10, .15), 4); m.box((0, L / 2 + .02, .42), (W * .94, .10, .15), 4); m.box((0, -L / 2 - .015, .62), (.50, .02, .11), 3); return m.obj(f"car{i}", [G["paint"][i % 6], G["carglass"], G["rubber"], G["chrome"], G["dark"], G["tail"], G["head"]], .012, 38)
def lamp(G, h=8.2, arm=1.6):
    m = MB(); m.lathe([(.17, 0, 0), (.17, .5, 0), (.11, .6, 0), (.085, 1.2, 0), (.05, h, 0), (0, h, 0)], 12); m.box((arm / 2, 0, h - .05), (arm, .06, .06), 0); m.box((arm, 0, h - .06), (.62, .24, .10), 0); m.box((arm, 0, h - .125), (.50, .18, .03), 1); return m.obj("lampA", [G["iron"], G["bulb"]], .006, 40)
def tubes(P, r0, mat, G, name, n=6):
    m = MB()
    for p in P:
        p = np.asarray(p, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; a = np.cross(d, [0, 0, 1.]); a[np.linalg.norm(a, axis=1) < 1e-3] = [1, 0, 0]; a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(d, a); th = np.linspace(0, 2 * np.pi, n, endpoint=False); V = p[:, None] + r0 * (np.cos(th)[None, :, None] * a[:, None] + np.sin(th)[None, :, None] * b[:, None]); m.add(V.reshape(-1, 3), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(p) - 1) for j in range(n)], 0)
    return m.obj(name, [mat], 0, 60)
def pier(G):
    r = np.random.default_rng(2); m = MB(); y = -.6
    while y < ST.PIER_END: dz, dr = r.normal(0, .0035), r.normal(0, .0022); m.box((r.normal(0, .02), y + .0925, D - .04 + dz), (10.2 + r.uniform(-.06, .06), .178, .08), 0, np.array([[1, 0, -dr], [0, 1, 0], [dr, 0, 1]])); y += .19
    o = m.obj("deck", [G["wood"]], .006, 30); m = MB(); [m.box((sx * x, ST.PIER_END / 2, D - .28), (.24, ST.PIER_END, .38), 0) for sx in (-1, 1) for x in (1.6, 4.5)]; [m.box((0, y, D - .58), (10, .30, .30), 0) for y in np.arange(4, 168, 8)]
    for sx in (-1, 1):
        for y in np.arange(4, 168, 8.): m.lathe([(.27, -9, 0), (.27, .4, 0), (.25, D - .4, 0)], 16, 0, o=(sx * 4.4 + r.normal(0, .04), y, 0)); m.box((sx * 2.2, y, D - 1.7), (4.6, .14, .16), 0, np.array([[math.cos(.45), 0, -sx * math.sin(.45)], [0, 1, 0], [sx * math.sin(.45), 0, math.cos(.45)]]))
    m.obj("piles", [G["pile"]], 0, 45); m = MB()
    for sx in (-1, 1):
        for y in np.arange(2, 168, 2.4): m.box((sx * 4.86, y, D + .54), (.075, .075, 1.08), 0); m.box((sx * 4.86, y, D + 1.10), (.11, .11, .04), 0)
        for z, q in ((1.06, .07), (.70, .035), (.38, .035)): m.box((sx * 4.86, 84, D + z), (q, 167, q), 0)
    [m.box((0, ST.PIER_END - .1, D + z), (9.7, q, q), 0) for z, q in ((1.06, .07), (.70, .035), (.38, .035))]; [m.box((x, ST.PIER_END - .1, D + .54), (.075, .075, 1.08), 0) for x in np.linspace(-4.8, 4.8, 5)]; m.obj("rails", [G["iron"]], .008, 40); LA = lamp(G, 5.4, .7); LA.location.z = -100
    for y in range(8, 166, 22):
        for sx, yy in ((1, y), (-1, y + 11)): o = inst(LA, "lampP", None, T(sx * 4.62, yy, D) @ R("Z", 180 if sx > 0 else 0)); o.color = (0, .5, 0, 1)
    be = MB(); [be.box((0, x, .45), (.09, .0, .0), 0) for x in ()]; [be.box((-.18 + .11 * k, 0, .45), (.09, 1.7, .035), 0) for k in range(4)]; [be.box((.25 + .03 * k, 0, .62 + .13 * k), (.03, 1.7, .10), 0) for k in range(3)]; [be.box((x, s * .7, h / 2), (.06, .05, h), 1) for s in (-1, 1) for x, h in ((-.16, .44), (.24, .95))]; be = be.obj("bench", [G["wood"], G["iron"]], .005, 30); be.location.z = -100
    for y in (36, 70, 92, 128): s = 1 if y % 4 else -1; inst(be, "benchP", None, T(s * 4.2, y, D) @ R("Z", 0 if s > 0 else 180))
    lb = MB(); th = np.linspace(0, 2 * np.pi, 41); m = tubes([np.stack([.34 * np.cos(th), 0 * th, .34 * np.sin(th)], 1)], .065, G["cloth"][2], G, "buoy", 10); m.location.z = -100; [inst(m, "buoyP", None, T(sx * 4.74, y, D + .74) @ R("Z", 90)) for sx, y in ((1, 44), (-1, 82), (1, 122), (-1, 148))]
def street(G):
    m = MB(); m.box((0, -350, D - .10), (22, 656, .2), 0); m.box((0, -11, D - .10), (900, 22, .2), 0); m.obj("road", [G["asphalt"]], 0, 0); m = MB(); [m.box((sx * 13.5, -350, D + .02), (5, 650, .28), 0) for sx in (-1, 1)]; m.box((0, -.55, D + .06), (900, 1.1, .5), 0); m.box((0, -1600, D - 2.2), (6000, 3150, 4), 0); m.obj("pavements", [G["pave"]], .02, 0); m = MB(); y = -30
    while y > -640: m.box((0, y, D + .006), (.14, 2.4, .006), 0); y -= 6
    [m.box((sx * 7.4, -350, D + .006), (.10, 650, .006), 0) for sx in (-1, 1)]; [m.box((x, -25.5, D + .006), (.55, 3, .006), 0) for x in np.arange(-10, 10.5, 1.1)]; m.obj("lines", [G["line"]], 0, 0); r = np.random.default_rng(31); P = []
    for y in np.arange(-44, -560, -17.): a, b, h0, h1 = -16, 16, r.uniform(8, 13), r.uniform(8, 13); u = np.linspace(0, 1, 22); y1 = y + r.uniform(-9, 9); [P.append(np.stack([a + (b - a) * u, y + (y1 - y) * u + k * .3, D + h0 + (h1 - h0) * u - (1.1 + .4 * k) * 4 * u * (1 - u)], 1)) for k in range(int(r.integers(1, 4)))]
    tubes(P, .016, G["dark"], G, "cables"); wash = MB()
    SH = [[(-.30, 0), (.30, 0), (.52, -.20), (.42, -.34), (.27, -.22), (.27, -.78), (-.27, -.78), (-.27, -.22), (-.42, -.34), (-.52, -.20)], [(-.20, 0), (.20, 0), (.25, -.95), (.06, -.95), (0, -.34), (-.06, -.95), (-.25, -.95)], [(-.75, 0), (.75, 0), (.73, -1.5), (-.76, -1.46)], [(-.24, 0), (.24, 0), (.24, -.62), (-.24, -.60)]]
    for y, h in ((-96, 9.5), (-171, 10.5), (-236, 8.6)):
        x = r.uniform(-9, -6)
        while x < r.uniform(1, 7):
            q = SH[int(r.choice(4, p=[.4, .2, .15, .25]))]; z = D + h - .9 * (1 - (x / 16)**2); k = r.uniform(.85, 1.1); w = max(abs(p[0]) for p in q); tw = r.normal(0, .16); V = [(x + w + p[0] * k * math.cos(tw), y + p[0] * k * math.sin(tw) + .10 * p[1] * r.uniform(.3, 1.6), z + p[1] * k) for p in q]; wash.add(V, [tuple(range(len(V)))], int(r.integers(4))); x += 2 * w + r.uniform(.12, .9)
        tubes([np.stack([np.linspace(-16, 16, 20), np.full(20, y), D + h + .02 - .9 * (1 - np.linspace(-1, 1, 20)**2)], 1)], .008, G["dark"], G, "washline")
    wash.obj("washing", G["cloth"], 0, 60); m = MB()
    for y in np.arange(-33, -600, -7.3):
        for sx in (-1, 1): k = r.random(); x = sx * r.uniform(11.6, 12.6); 
        if k < .40: m.lathe([(.26, 0, 0), (.30, .85, 0), (.33, .87, 0), (.28, .98, 0), (0, 1.02, 0)], 14, 0, o=(x, y, D + .15))
        elif k < .62: m.box((x, y, D + .15 + .55), (.5, .75, 1.1), 0); m.box((x - sx * .02, y, D + 1.3), (.6, .85, .08), 0)
        elif k < .8: m.box((x, y, D + 1.45), (.06, .06, 2.7), 0); m.box((x, y, D + 2.6), (.05, .6, .6), 1)
        else: [m.box((x + r.uniform(-.4, .4), y + r.uniform(-.6, .6), D + .33), tuple(r.uniform(.3, .55, 3)), 2) for _ in range(4)]
    m.obj("clutter", [G["iron"], G["sign"], G["cloth"][3]], .02, 40)
def build(town_l=None, far=True):
    """returns G, buildings [(object, spec)], cars"""
    G = materials(); G["head"] = NT("head"); h_ = G["head"]; h_.b.inputs["Base Color"].default_value = (.55, .55, .52, 1); h_.b.inputs["Roughness"].default_value = .12; h_.b.inputs["Emission Color"].default_value = (1, .86, .62, 1); h_.l(h_.math("MULTIPLY", oc(h_)[0], 40.), h_.b.inputs["Emission Strength"]); G["head"] = h_.mat; G["tail"] = flat("tail", (.30, .01, .008), .3, 0, (1, .04, .02)); pier(G); street(G); out, cars = [], []; r = np.random.default_rng(77); LA = lamp(G); LA.location.z = -100; CA = [car(G, i) for i in range(8)]; [setattr(c.location, "z", -100) for c in CA]; TW = {}
    for b in (town_l or town.layout()):
        k = b["kind"]
        if k == "shop": av = abs(b["x"]) < 42 and b["y"] < -26 and abs(b["x"]) < 16 + b["w"]; wdt, dep = (b["d"], b["w"]) if av else (b["w"], b["d"]); o = house(wdt, dep, b["h"], b["seed"], G, int(r.integers(5))); o.location = (b["x"], b["y"], D); o.rotation_euler.z = math.radians((-90 if b["x"] > 0 else 90) if av else 180)
        elif k in ("tower", "fall"):
            q = (b["seed"] % 7, int(b["h"] // 32)); 
            if k == "fall": o = tower(b["w"], b["d"], b["h"], 991, G); o.location = (b["x"], b["y"], D)
            else:
                if q not in TW: TW[q] = (tower(32, 32, 16 + 32 * q[1], 400 + q[0] * 20 + q[1], G), 16 + 32 * q[1]); TW[q][0].location.z = -900
                o = bpy.data.objects.new("tw", TW[q][0].data); bpy.context.scene.collection.objects.link(o); o.scale = (b["w"] / 32, b["d"] / 32, b["h"] / TW[q][1]); o.location = (b["x"], b["y"], D)
        elif k == "car": o = inst(CA[int(r.integers(8))], "carP", None, T(b["x"], b["y"], D) @ R("Z", (180 if b["x"] > 0 else 0) + r.normal(0, 1.5))); cars.append(o); o.color = (0, r.random(), 0, 1); continue
        elif k == "lamp":
            if b["h"] > 6: o = inst(LA, "lampS", None, T(b["x"], b["y"], D + .15) @ R("Z", 180 if b["x"] > 0 else 0)); o.color = (0, .5, 0, 1)
            continue
        else: continue
        o.color = (0, r.random(), 0, 1); out.append((o, b))
    return G, out, cars
