"""sprayfix.py IN_DIR OUT_DIR [frames...] : redraws the spray of the ascent in the finished pictures.
The drops were drawn as even, bright lines with cut ends, like ruled ink. Where each one lies is known exactly
(same formula as fx2.py), so the line is filled from the clean picture on both sides of it, and the drop is drawn
again the way a lens sees water: faint, uneven along its length, fading out at both ends, wider and softer when near."""
import sys, os, glob, numpy as np, cv2
D_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D_); sys.path.append(os.path.join(os.path.dirname(D_), "film"))
import story as ST, fx2 as FX
from fx import h01
from concurrent.futures import ProcessPoolExecutor

def drops(t, n0, n1, seed=40):
    """drops n0..n1 around the lens at shot time t: start, end, radius, distance of closest approach (the first 240 are those in the picture)"""
    k = np.arange(n0, n1); p = ST.basis("ascent", t)[0]; cell = np.array([24.] * 3)
    q = np.stack([h01(k, seed), h01(k, seed + 1), h01(k, seed + 2)], -1) * cell - np.outer(np.full(len(k), t), [0, 0, 7.])
    q = p + np.mod(q - p + cell / 2, cell) - cell / 2; rel = np.array([0, 0, -7.]) / 24 * .5
    nd = np.linalg.norm(np.cross(q - p, rel / np.linalg.norm(rel)), axis=1)
    return k, q, q + rel, np.minimum(.0022 + .0040 * h01(k, 43) ** 2, .0008 * nd), nd

def lines(t, n0, n1, w, h):
    k, a, b, r, nd = drops(t, n0, n1); S = np.column_stack([a, b, r, k, nd, np.zeros(len(k))])
    P = FX.project(np.column_stack([a, b, r, np.ones((len(k), 3))]), "ascent", t, w, h)          # which survive: matched by projecting an index along
    keep = []
    for i in range(len(k)):
        q = FX.project(np.column_stack([a[i:i+1], b[i:i+1], r[i:i+1], np.ones((1, 3))]), "ascent", t, w, h)
        if len(q): keep.append((k[i], nd[i], *q[0][:6]))
    return keep

def patch(im, L, half, w, h):
    """coordinates of every pixel within `half` of the line, as (rows, cols, along 0..1, across in pixels)"""
    x0, y0, x1, y1 = L; dx, dy = x1 - x0, y1 - y0; l = np.hypot(dx, dy) + 1e-6; ux, uy = dx / l, dy / l
    X0, X1 = max(0, int(min(x0, x1) - half)), min(w, int(max(x0, x1) + half) + 2); Y0, Y1 = max(0, int(min(y0, y1) - half)), min(h, int(max(y0, y1) + half) + 2)
    if X1 <= X0 or Y1 <= Y0: return None
    yy, xx = np.mgrid[Y0:Y1, X0:X1]; px, py = xx + .5 - x0, yy + .5 - y0; s = px * ux + py * uy; c = -px * uy + py * ux
    m = (np.abs(c) <= half) & (s > -half) & (s < l + half)
    if not m.any(): return None
    return yy[m], xx[m], s[m], c[m], l, (-uy, ux)

def samp(im, x, y): return cv2.remap(im, np.asarray(x, "f4").reshape(-1, 1), np.asarray(y, "f4").reshape(-1, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, 3)

def redo(im, t, old=None, more=None, e_t=None, n0=240, guard=False):
    h, w = im.shape[:2]; K = w / 3840; o = im.astype("f4"); low = cv2.GaussianBlur(o, (0, 0), 1.4 * K); grain = o - low; info = []
    if old is None: old, more = lines(t, 0, 240, w, h), lines(t, 240, 1500, w, h); e_t = float(ST.ss(.8, 2, t) * (1 - .6 * ST.ss(5, 8, t)))
    for k, nd, x0, y0, x1, y1, R, z in old:                                      # 1. take the ruled lines out
        R = max(R, .55); half = R * 2.1 + 2.5 * K; g = patch(o, (x0, y0, x1, y1), half, w, h)
        if g is None: continue
        yy, xx, s, c, l, (nx, ny) = g; off = half + 2 * K; A = samp(low, xx + (off - c) * nx, yy + (off - c) * ny); B = samp(low, xx - (off + c) * nx, yy - (off + c) * ny); u = ((c + off) / (2 * off))[:, None]; bg = B * (1 - u) + A * u
        core = np.abs(c) < max(R * .5, .7); up = (low[yy, xx] - bg).mean(1); seen = float(np.median(up[core & (s > 0) & (s < l)])) if (core & (s > 0) & (s < l)).sum() > 4 else 0.
        info.append((k, nd, x0, y0, x1, y1, R, max(seen, 0)))
        if seen < .8: continue
        e = np.clip((half - np.abs(c)) / (1.6 * K), 0, 1)[:, None] * np.clip((np.minimum(s, l - s) + half) / (1.6 * K), 0, 1)[:, None]
        gs = samp(grain, xx + 2 * off * nx, yy + 2 * off * ny) * 1.05; new = bg + gs
        if guard:                                                                 # fire, rounds in flight and the edges of things are not water: there only the drop's own light is taken off
            d_ = (low[yy, xx] - bg).mean(1); own = np.abs(A - B).max(1) > 1.0 * seen + 12; D3 = low[yy, xx] - bg; hot = D3[:, 2] - D3[:, 0] > 10 + .30 * np.maximum(d_, 0); seen = min(seen, 70.); fire = hot | (d_ > 2.0 * seen + 9) | (low[yy, xx].max(1) > 165); off_ = np.minimum(seen, np.maximum(d_, 0)) * np.clip(R + .8 - np.abs(c), 0, 1) * (s > -1) * (s < l + 1); keep_ = own | fire | (d_ < -10)
            new = np.where(keep_[:, None], o[yy, xx] - (off_ * ~fire)[:, None], new)
        o[yy, xx] = o[yy, xx] * (1 - e) + new * e
    base = cv2.GaussianBlur(o, (0, 0), 30 * K, borderType=cv2.BORDER_REPLICATE); light = np.maximum(base.reshape(-1, 3).mean(0), 26); light = light * .45 + light.mean() * .55     # the drops take the colour of the light around them
    more = [(k, nd, x0, y0, x1, y1, max(R, .55), 0.) for k, nd, x0, y0, x1, y1, R, z in more]
    for k, nd, x0, y0, x1, y1, R, seen in info + more:                           # 2. and draw water
        big = h01(np.array([k]), 61)[0]; f = h01(np.array([k]), 62)[0]; first = k < n0
        near = np.clip(1.6 / max(nd, .3), 0, 1.6); sg = (R * .62 + (2.6 * near + .55) * K) * (1 if first else .8); g = patch(o, (x0, y0, x1, y1), sg * 3 + 2, w, h)
        if g is None: continue
        yy, xx, s, c, l, _ = g
        if l < 3: continue
        v = np.clip(s / l, 0, 1); end = .10 + .22 * f; env = np.clip(v / end, 0, 1) * np.clip((1 - v) / (end * 1.5), 0, 1); env = env * env * (3 - 2 * env)
        ph = 6.283 * h01(np.array([k]), 63)[0]; n = 2.5 + 5 * h01(np.array([k]), 64)[0]; wob = .62 + .24 * np.sin(6.283 * n * v + ph) + .14 * np.sin(6.283 * n * 2.7 * v + 2.3 * ph)          # a falling drop trembles, and glints unevenly
        amp = ((.17 + .55 * big ** 2.5) if first else (.055 + .20 * big ** 3)) * e_t * min(1., R / (.62 * sg)) * np.clip((nd - .5) / 1.7, 0, 1)
        a = (amp * env * wob * np.exp(-.5 * (c / sg) ** 2))[:, None]; tgt = np.minimum(light * 2.1 + base[yy, xx] * .35 + 22, 236); o[yy, xx] += a * np.maximum(tgt - o[yy, xx], 8)
    r = np.random.default_rng(int(t * 1000)); return np.clip(o + r.random((h, w, 1)) - .5, 0, 255).astype("u1") if False else np.clip(np.rint(o), 0, 255).astype("u1"), len(info), sum(1 for i in info if i[-1] >= .8)

def one(a):
    f, out = a; b = os.path.basename(f); fid = int(b[1:6]); t = fid / 24 + ST.T0 - ST.start("ascent"); cv2.setNumThreads(1); im = cv2.imread(f); r, n, m = redo(im, t); cv2.imwrite(os.path.join(out, b), r); return "%s lines in view %d, visible and taken out %d, pixels changed %.2f %%" % (b, n, m, 100 * (np.abs(r.astype(int) - im).max(2) > 6).mean())

if __name__ == "__main__":
    src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); F = sorted(glob.glob(src + "/f*_ascent.png")); want = {int(x) for x in sys.argv[3:]}
    F = [f for f in F if not want or int(os.path.basename(f)[1:6]) in want]
    with ProcessPoolExecutor(3) as ex:
        for l in ex.map(one, [(f, out) for f in F]): print(l, flush=True)
