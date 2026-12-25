"""One puddle in the street, placed where the wings are mirrored in it, with rain rings running over it."""
import bpy, numpy as np, story as ST; from scene import NT
class Puddle:
    X, Y, W, L, N = 1.25, -77.60, 4.2, 3.4, 420
    def __init__(s):
        n = s.N; gx, gy = np.meshgrid(np.linspace(-.5, .5, n) * s.W, np.linspace(-.5, .5, n) * s.L); s.g = np.stack([gx.ravel(), gy.ravel()], 1); i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); me = s.me = bpy.data.meshes.new("puddle"); me.from_pydata(np.c_[s.g, 0 * s.g[:, 0]].tolist(), [], np.stack([i, i + 1, i + n + 1, i + n], 1).tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        k = NT("puddle"); v = k.coord(); T = k.t; N_, ln = T.nodes, k.l; sp = k.n("ShaderNodeSeparateXYZ"); ln(v, sp.inputs[0]); ex, ey = k.math("DIVIDE", sp.outputs[0], s.W / 2), k.math("DIVIDE", sp.outputs[1], s.L / 2); r = k.math("SQRT", k.math("ADD", k.math("MULTIPLY", ex, ex), k.math("MULTIPLY", ey, ey))); edge = k.math("ADD", r, k.math("MULTIPLY", k.math("SUBTRACT", k.noise(v, .9, 6, .58), .5), 1.15)); m = k.ramp(edge, [(.70, 1.), (.80, 0.)])
        gl, fr, tr, dk, a, b = (k.n(x) for x in ("ShaderNodeBsdfGlossy", "ShaderNodeFresnel", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfDiffuse", "ShaderNodeMixShader", "ShaderNodeMixShader")); gl.inputs["Roughness"].default_value = .004; fr.inputs[0].default_value = 2.4; dk.inputs[0].default_value = (.006, .007, .008, 1); ln(fr.outputs[0], a.inputs[0]); ln(dk.outputs[0], a.inputs[1]); ln(gl.outputs[0], a.inputs[2]); ln(m, b.inputs[0]); ln(tr.outputs[0], b.inputs[1]); ln(a.outputs[0], b.inputs[2]); ln(b.outputs[0], next(x for x in N_ if x.type == "OUTPUT_MATERIAL").inputs[0])
        me.materials.append(k.mat); s.o = bpy.data.objects.new("puddle", me); bpy.context.scene.collection.objects.link(s.o); s.o.location = (s.X, s.Y, ST.DECK + .024); s.o.hide_render = True; q = np.random.default_rng(3); n = 150; s.D = np.stack([q.uniform(-1, 5, n), q.uniform(-.5, .5, n) * s.W, q.uniform(-.5, .5, n) * s.L, q.uniform(.5, 1.1, n)], 1)
    def update(s, shot, t):
        s.o.hide_render = shot != "unfold"
        if shot != "unfold": return
        h = np.zeros(len(s.g))
        for t0, x, y, a in s.D:                                               # each drop: a short train of rings, running out at about a quarter of a metre a second and dying within a second
            q = t - t0
            if not 0 < q < 1.0: continue
            r = np.hypot(s.g[:, 0] - x, s.g[:, 1] - y); w = np.abs(r - .26 * q) < .12; d = r[w] - .26 * q; h[w] += a * .00034 * np.exp(-q * 3.4) * np.exp(-(d / .034) ** 2) * np.cos(d * 170)
        s.me.vertices.foreach_set("co", np.c_[s.g, h].astype("f4").ravel()); s.me.update()
