"""Harbour water: FFT swell on a camera-centred grid, the sea drawing back, and the wake of the thing coming up."""
import numpy as np, math, bpy, story as ST
from ocean import Tile, water_mat
class Sea:
    NR, NA = 560, 620
    def __init__(s):
        s.A = Tile(310, 512, 7.5, .20, 1); s.B = Tile(47, 256, 4.5, .055, 2, .35); nr, na = s.NR, s.NA; i = np.arange(nr - 1)[:, None] * na + np.arange(na - 1)[None]; f = np.stack([i, i + 1, i + na + 1, i + na], -1).reshape(-1, 4); me = s.me = bpy.data.meshes.new("ocean"); me.vertices.add(nr * na); me.loops.add(f.size); me.polygons.add(len(f)); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4)); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); [me.attributes.new(n, "FLOAT", "POINT") for n in ("foam", "rgh")]; me.update(); me.materials.append(water_mat()); s.ob = bpy.data.objects.new("ocean", me); bpy.context.scene.collection.objects.link(s.ob)
    @staticmethod
    def level(shot, t):
        g = ST.start(shot) + t; low = 1.9 * ST.ss(1.8, 5, t) if shot == "birds" else 1.9 if 17 <= g < 21 else 1.9 * (1 - ST.ss(21.5, 25.5, ST.clock(shot, t))) if g < 33 else 0; return -.25 - low
    def update(s, shot, t):
        p, r, u, f, lens = ST.basis(shot, t); c = ST.clock(shot, t); hd = f[:2] / (np.linalg.norm(f[:2]) + 1e-9); half = math.atan(18 / lens) + .32 + (.6 if abs(f[2]) > .3 else 0); down = f[2] < -.45; half = math.pi if down else half; yaw = math.atan2(hd[1], hd[0]); z0 = s.level(shot, t); H = max(p[2] - z0, .4); R = np.geomspace(max(.7, H * (.004 if down else .22)), 15000, s.NR)[:, None]; a = yaw + np.linspace(half, -half, s.NA)[None]; x, y = p[0] + R * np.cos(a), p[1] + R * np.sin(a); k0 = 1 + 1.1 * ST.ss(24, 34, c)
        A, B = s.A.sample(s.A.at(c), x, y), s.B.sample(s.B.at(c), x, y); wa = k0 / (1 + (R / 2200)**2); wb = 1.5 / (1 + (R / 420)**2) if shot == "over" else 1 / (1 + (R / 220)**2); h = A[..., 0] * wa + B[..., 0] * wb; X, Y = x + A[..., 1] * wa + B[..., 1] * wb, y + A[..., 2] * wa + B[..., 2] * wb; foam = np.clip((.50 - A[..., 3]) * 2.4, 0, 1) * wa
        w = ST.where(c); q = np.hypot(x - w[0], y - w[1]); up = ST.ss(20.6, 23.5, c) * (1 - ST.ss(33, 41, c)); 
        if up > 0: h += up * (6 * np.exp(-(q / 70)**2) * (1 - ST.ss(23, 25, c)) + 1.5 * np.sin(q / 13 - c * 2.3) * np.exp(-q / 260) * (q > 20)); foam += up * (1.25 * np.exp(-((q - 62) / 52)**2) + .5 * np.exp(-q / 230) * (.5 + .5 * np.sin(q / 13 - c * 2.3)))
        me = s.me; h = np.where(Y < 1.5, np.minimum(h, 0) - 3, h); me.vertices.foreach_set("co", np.stack([X, Y, h + z0], -1).astype("f4").ravel()); me.attributes["foam"].data.foreach_set("value", np.clip(foam, 0, 1).astype("f4").ravel()); me.attributes["rgh"].data.foreach_set("value", np.broadcast_to(np.maximum(.04 + .22 * np.clip(R / 1300, 0, 1)**.7, (.27 + .10 * np.clip((R - 180) / 500, 0, 1)) if shot == "over" else 0), x.shape).astype("f4").ravel()); me.update()
