"""FFT ocean on a camera-centred polar grid, with wakes from the creature and the final shot."""
import numpy as np, math, bpy, timeline as TL
from scene import NT
class Tile:
    def __init__(s, L, N, wind, amp, seed, cut=0):
        r = np.random.default_rng(seed); k = np.fft.fftfreq(N, L / N) * 2 * np.pi; s.kx, s.ky = np.meshgrid(k, k, indexing="ij"); K = np.hypot(s.kx, s.ky); K[0, 0] = 1; s.L, s.N, s.K = L, N, K; Lw = wind**2 / 9.81; c = (s.kx * .35 + s.ky * -.94) / K
        P = np.exp(-1 / (K * Lw)**2) / K**4 * (c**2 * .85 + .15) * np.exp(-(K * .18)**2) * (K > cut); P[0, 0] = 0; h = (r.standard_normal((N, N)) + 1j * r.standard_normal((N, N))) * np.sqrt(P); s.h0 = h; s.w = np.sqrt(9.81 * K); z = np.fft.ifft2(h).real; s.g = amp / z.std()
    def at(s, t, chop=1.1):
        h = s.h0 * np.exp(-1j * s.w * t) * s.g; H = np.fft.ifft2(h).real; Dx = np.fft.ifft2(-1j * s.kx / s.K * h).real * chop; Dy = np.fft.ifft2(-1j * s.ky / s.K * h).real * chop; d = s.L / s.N
        J = (1 + np.gradient(Dx, d, axis=0)) * (1 + np.gradient(Dy, d, axis=1)) - np.gradient(Dx, d, axis=1) * np.gradient(Dy, d, axis=0); return np.stack([H, Dx, Dy, J], -1).astype(np.float32)
    def sample(s, F, x, y):
        N = s.N; a = (x / s.L * N) % N; b = (y / s.L * N) % N; i, j = a.astype(int) % N, b.astype(int) % N; f, g = (a - np.floor(a))[..., None], (b - np.floor(b))[..., None]; i2, j2 = (i + 1) % N, (j + 1) % N; return (F[i, j] * (1 - f) + F[i2, j] * f) * (1 - g) + (F[i, j2] * (1 - f) + F[i2, j2] * f) * g
def water_mat():
    m = NT("water"); at = lambda n: m.n("ShaderNodeAttribute", attribute_name=n).outputs["Fac"]; v = m.geo(); cd = m.n("ShaderNodeCameraData"); near = m.math("DIVIDE", 1.0, m.math("ADD", 1.0, m.math("MULTIPLY", cd.outputs["View Distance"], .006)))
    n1, n2 = m.noise(v, .55, 6, .62), m.noise(v, 2.6, 4, .6); br = m.noise(v, .30, 8, .75); foam = m.math("MULTIPLY", at("foam"), m.ramp(br, [(.40, 0.), (.62, 1.)])); q = m.n("ShaderNodeBump"); q.inputs["Distance"].default_value = .55; m.l(m.math("MULTIPLY", near, .75), q.inputs["Strength"]); m.l(m.math("ADD", n1, m.math("MULTIPLY", n2, .3)), q.inputs["Height"]); m.l(q.outputs[0], m.b.inputs["Normal"])
    m.l(m.mix(foam, (.0035, .012, .015), (.42, .45, .45)), m.b.inputs["Base Color"]); m.l(m.math("ADD", at("rgh"), m.math("MULTIPLY", foam, .6)), m.b.inputs["Roughness"]); m.b.inputs["IOR"].default_value = 1.33; return m.mat
class Ocean:
    NR, NA = 520, 560
    def __init__(s):
        s.A = Tile(430, 512, 15, 1.05, 1); s.B = Tile(61, 256, 7, .13, 2, .35); nr, na = s.NR, s.NA; i = np.arange(nr - 1)[:, None] * na + np.arange(na - 1)[None]; f = np.stack([i, i + 1, i + na + 1, i + na], -1).reshape(-1, 4)
        me = s.me = bpy.data.meshes.new("ocean"); me.vertices.add(nr * na); me.loops.add(f.size); me.polygons.add(len(f)); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4)); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); s.foam = me.attributes.new("foam", "FLOAT", "POINT"); s.rgh = me.attributes.new("rgh", "FLOAT", "POINT"); me.update(); me.materials.append(water_mat()); s.ob = bpy.data.objects.new("ocean", me); bpy.context.scene.collection.objects.link(s.ob)
    def update(s, shot, t):
        p, r, u, f, lens = TL.cam_basis(shot, t); T = TL.start(shot) / TL.FPS + t; half = math.atan(18 / lens) + .30 + (.5 if abs(f[2]) > .35 else 0); yaw = math.atan2(f[1], f[0]); R = np.geomspace(max(2.0, p[2] * .28), 16000, s.NR)[:, None]; a = yaw + np.linspace(half, -half, s.NA)[None]; x, y = p[0] + R * np.cos(a), p[1] + R * np.sin(a)
        A, B = s.A.sample(s.A.at(T), x, y), s.B.sample(s.B.at(T), x, y); wa = 1 / (1 + (R / 2600)**2); wb = 1 / (1 + (R / 260)**2); h = A[..., 0] * wa + B[..., 0] * wb; X, Y = x + A[..., 1] * wa + B[..., 1] * wb, y + A[..., 2] * wa + B[..., 2] * wb; foam = np.clip((.62 - A[..., 3]) * 2.4, 0, 1) * wa
        q = np.hypot(x, y); st = TL.state(shot, t)
        if shot in ("still", "rise", "ascend"):
            k = TL.ss(.2, 3.2, t) if shot == "still" else 1.0; k2 = {"rise": 1 - TL.ss(5, 7, t) * .3, "ascend": .7 - .4 * t / 5}.get(shot, 1); h += k * (8 * np.exp(-(q / 85)**2) * (shot == "still") + 1.7 * k2 * np.sin(q / 12 - T * 2.4) * np.exp(-q / 330) * (q > 25)); foam += k * k2 * (1.3 * np.exp(-((q - 70) / 55)**2) + .55 * np.exp(-q / 260) * (.5 + .5 * np.sin(q / 12 - T * 2.4)))
        if shot in ("volley", "under", "after"): foam += .35 * np.exp(-((q - 600) / 420)**2)
        if shot == "maw" and t > 3.0: k = 360 * (t - 3.0) + 20; e = math.exp(-k / 1500); h += 15 * e * np.exp(-((q - k) / 26)**2) - 6 * e * np.exp(-((q - k + 60) / 45)**2); foam += 1.6 * e * np.exp(-((q - k + 14) / 42)**2) + .5 * (q < k)
        me = s.me; me.vertices.foreach_set("co", np.stack([X, Y, h], -1).astype(np.float32).ravel()); s.foam = me.attributes["foam"]; s.foam.data.foreach_set("value", np.clip(foam, 0, 1).astype(np.float32).ravel()); me.attributes["rgh"].data.foreach_set("value", np.broadcast_to(.045 + .20 * np.clip(R / 1500, 0, 1)**.7, x.shape).astype(np.float32).ravel()); me.update()
