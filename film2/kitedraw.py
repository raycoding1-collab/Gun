"""kitedraw.py IN_DIR OUT_DIR SHOT [frames...] : Ilo's drawing on the kite: their house, his mother, himself, the sun.
The kite's place, turn and bow are known for every picture (story.kite, final.do_kite), so each pixel's ray is followed back to the
cloth and picks up the paint that lies there. The paint takes its light from the cloth under it, so folds, grain, sun and fire stay as they are."""
import sys, os, glob, math, numpy as np, cv2
D_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D_); sys.path.append(os.path.join(os.path.dirname(D_), "film"))
import story as ST, grade as G
from concurrent.futures import ProcessPoolExecutor
PX = 2400; X0, X1, Z0, Z1 = -.40, .40, -.60, .64                              # texture pixels a metre, and the part of the cloth it covers
GAIN = dict(pier=1.28, stop=1.12, rise=1.12, birds=1.12, city=1.2, ascent=1.35, end=1.45, blackout=1.3, over=1.2, shadow=1.2)
def noise(h, w, s, seed): r = np.random.default_rng(seed); a = cv2.GaussianBlur(cv2.resize(r.standard_normal((max(int(h / s), 2) + 3, max(int(w / s), 2) + 3)).astype("f4"), (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), s * .3); return a / a.std()
def texture():
    """brush strokes of a six year old: wobbly, unevenly loaded, never quite closed"""
    w, h = int((X1 - X0) * PX), int((Z1 - Z0) * PX); a = np.zeros((h, w), "f4"); r = np.random.default_rng(8)
    def line(P, wd=.0135, seed=0):
        P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(int(d[-1] / .004), 6); q = np.linspace(0, d[-1], n); Q = np.stack([np.interp(q, d, P[:, i]) for i in (0, 1)], 1); k = np.ones(7) / 7; Q = np.stack([np.convolve(np.pad(Q[:, i], 3, mode="edge"), k, "valid") for i in (0, 1)], 1); Q += np.cumsum(r.normal(0, .00042, Q.shape), 0) * np.sin(np.linspace(0, np.pi, n))[:, None]; m = np.zeros_like(a)
        for i in range(n - 1):
            t = i / n; wi = wd * (1 + .20 * math.sin(i * .21 + seed) + .12 * math.sin(i * .57 + 2 * seed)) * (1 - .35 * t); cv2.line(m, tuple(int(v * 8) for v in ((Q[i, 0] - X0) * PX, (Z1 - Q[i, 1]) * PX)), tuple(int(v * 8) for v in ((Q[i + 1, 0] - X0) * PX, (Z1 - Q[i + 1, 1]) * PX)), 1. - .22 * t, max(int(wi * PX), 1), cv2.LINE_AA, 3)
        np.maximum(a, m, out=a)
    ring = lambda x, z, rx, rz, a0=100, a1=480: [(x + rx * math.cos(math.radians(k)), z + rz * math.sin(math.radians(k))) for k in range(a0, a1, 12)]
    line([(-.262, -.105), (-.258, .075)], seed=1); line([(-.262, -.107), (-.055, -.112)], seed=2); line([(-.058, -.115), (-.052, .070)], seed=3); line([(-.285, .062), (-.158, .205)], .015, 4); line([(-.165, .208), (-.026, .056)], .015, 5); line([(-.282, .066), (-.030, .062)], seed=6)
    line([(-.190, -.105), (-.188, -.012), (-.146, -.010), (-.143, -.106)], .011, 7); line(ring(-.155, -.058, .004, .004), .006, 8); line([(-.112, -.030), (-.112, .022), (-.072, .024), (-.073, -.028), (-.114, -.031)], .010, 9); line([(-.092, -.028), (-.092, .022)], .007, 10); line([(-.112, -.003), (-.073, -.003)], .007, 11)
    line([(-.228, .130), (-.229, .192), (-.200, .194), (-.199, .162)], .011, 12); line([(-.214, .212), (-.196, .232), (-.214, .250), (-.190, .268), (-.170, .262)], .008, 13)
    for x, z, k, s in ((.095, .100, 1., 21), (.205, .000, .74, 31)):              # his mother, and himself
        line(ring(x, z, .030 * (1 if k == 1 else .95), .033 * (1 if k == 1 else .95)), .011, s); line([(x, z - .036), (x - .034 * k, z - .136 * k), (x + .036 * k, z - .138 * k), (x + .002, z - .036)], .011, s + 1); line([(x - .015 * k, z - .138 * k), (x - .017 * k, z - .205 * k)], .010, s + 2); line([(x + .016 * k, z - .138 * k), (x + .018 * k, z - .205 * k)], .010, s + 3)
        for e in (-.010, .011): line(ring(x + e, z + .006, .0022, .0022), .005, s)
        line([(x - .013, z - .010), (x, z - .018), (x + .014, z - .009)], .0055, s)
    line([(.098, .046), (.150, -.012), (.202, -.050)], .010, 41); line([(.090, .044), (.052, .006)], .010, 42); line([(.208, -.050), (.246, -.026)], .009, 43); line(ring(.085, .295, .030, .030), .012, 44)
    for k in range(9): c, s = math.cos(k * .698 + .2), math.sin(k * .698 + .2); line([(.085 + .045 * c, .295 + .045 * s), (.085 + (.068 + .008 * (k % 2)) * c, .295 + (.068 + .008 * (k % 2)) * s)], .009, 50 + k)
    line([(-.262, -.122), (-.18, -.117), (-.05, -.124), (.08, -.116), (.18, -.158), (.240, -.150)], .010, 70)
    yy, xx = np.mgrid[0:h, 0:w].astype("f4"); a = cv2.remap(a, xx + 2.2 * noise(h, w, 16, 1) + 1.0 * noise(h, w, 5, 2), yy + 2.2 * noise(h, w, 16, 3) + 1.0 * noise(h, w, 5, 4), cv2.INTER_LINEAR); dry = np.clip(.86 + .13 * noise(h, w, 7, 5) + .10 * noise(h, w, 60, 6) - .20 * np.clip(noise(h, w, 3, 7) - 1.1, 0, 1), .25, .97); return cv2.GaussianBlur(a, (0, 0), 1.1) * dry
TEX = None
def turn(e):
    """the same turn Blender makes of three angles: first x, then y, then z"""
    (a, b), (c, d), (g, h) = [(math.cos(v), math.sin(v)) for v in e]; return np.array([[g, -h, 0], [h, g, 0], [0, 0, 1]]) @ np.array([[c, 0, d], [0, 1, 0], [-d, 0, c]]) @ np.array([[1, 0, 0], [0, a, -b], [0, b, a]])
def cover(shot, t, w, h, box=None, dt=0.):
    """how much paint each pixel sees at one moment of the open shutter. As in the film's own motion blur the cloth flies and the camera moves while the shutter is open; its small wobble stands still"""
    k = ST.kite(shot, t); k = None if k is None else ST.kite(shot, max(t + dt, 0))
    if k is None: return None
    g = ST.clock(shot, t)
    M = turn(((1.10 if shot == "pier" else -.5) + .25 * math.sin(g * 3), .25 * math.sin(g * 2.2), .25 * math.sin(g * 1.7))); p, r, u, f, le = [np.asarray(v, float) for v in ST.basis(shot, max(t + dt, 0))]; le = float(le); k = np.array(k); s = w * le / 36
    C = k + np.array([(x, 0, z + .02) for x, z in ((0, .58), (.38, 0), (0, -.58), (-.38, 0))]) @ M.T - p; d = C @ f
    if d.min() < .05: return None
    cx, cy = w / 2 + (C @ r) / d * s, h / 2 - (C @ u) / d * s
    if box is None: return cx, cy, s / d.mean(), d.mean(), le
    x0, x1, y0, y1 = box; X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); D = (f + ((X - w / 2) / s)[..., None] * r - ((Y - h / 2) / s)[..., None] * u) @ M; O = (p - k) @ M; y = np.zeros(X.shape)
    for _ in range(5): q = (y - O[1]) / D[..., 1]; x, z = O[0] + q * D[..., 0], O[2] + q * D[..., 2] - .02; y = .05 * (np.minimum(np.abs(x), .4) / .38) - .035 * np.exp(-(x * x + z * z) * 12)
    m = ((X1 - X0) * PX / 2 * 0 + (x - X0) * PX).astype("f4"), ((Z1 - z - .02) * PX).astype("f4"); lv = max(int(math.log2(max(PX / (s / d.mean()), 1))), 0); T = TEX[min(lv, len(TEX) - 1)]; f_ = 2 ** min(lv, len(TEX) - 1); return cv2.remap(T, m[0] / f_, m[1] / f_, cv2.INTER_LINEAR, borderValue=0) * (q > 0)
def one(a):
    global TEX
    f, out = a; b = os.path.basename(f); fid, shot = int(b[1:6]), b[7:-4]; im = cv2.imread(f); h, w = im.shape[:2]; t = fid / 24 + ST.T0 - ST.start(shot); c = cover(shot, t, w, h); dst = os.path.join(out, b)
    if TEX is None:
        TEX = [texture()]
        while min(TEX[-1].shape) > 40: TEX.append(cv2.resize(TEX[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    if c is None or c[2] < 6 * w / 3840 or c[0].max() < 0 or c[0].min() > w or c[1].max() < 0 or c[1].min() > h: cv2.imwrite(dst, im); return fid, 0.
    pad = 90 * w // 3840 + 4; x0, x1, y0, y1 = max(int(c[0].min()) - pad, 0), min(int(c[0].max()) + pad, w), max(int(c[1].min()) - pad, 0), min(int(c[1].max()) + pad, h)
    if x1 - x0 < 4 or y1 - y0 < 4: cv2.imwrite(dst, im); return fid, 0.
    op = ST.SHUT.get(shot, .5); e_ = [cover(shot, t, w, h, None, s * op / 24) for s in (-.5, .5)]; far = math.hypot(*[(e_[1][i] - e_[0][i]).mean() for i in (0, 1)]) if all(q is not None for q in e_) else 0; m, n = 0., int(np.clip(far / 2, 9, 33))
    for s in np.linspace(-.5, .5, n): q = cover(shot, t, w, h, (x0, x1, y0, y1), s * op / 24); m = m + (q if q is not None else 0) / n
    d, N = G.focus(shot, t); le, z = c[4], c[3]
    if N: rad = min((le / N) * (le / 1000) / max(d - le / 1000, .05) * abs(z - d) / z * w / 36 * .5, w * .012); m = cv2.GaussianBlur(m.astype("f4"), (0, 0), rad * .55) if rad > .6 else m
    P = (im[y0:y1, x0:x1].astype("f4") / 255) ** 2.2; soft = cv2.GaussianBlur(P, (0, 0), 1.2 * w / 3840 + .3); R, G_, B = soft[..., 2], soft[..., 1], soft[..., 0]; red = np.clip((R - 1.7 * np.maximum(G_, B) + (.55 * G_ if shot in ("pier", "stop", "rise", "end", "city", "birds") else 0)) / np.maximum(R, 1e-4) / .22, 0, 1) * np.clip(R / .004, 0, 1); a_ = (m * red)[..., None]; L = P[..., 2:3]; g_ = GAIN.get(shot, 1.2); lit = L * g_ / (1 + .25 * L * g_) * 1.12; pt = lit * np.array([.60, .80, .96], "f4"); O = P * (1 - a_) + pt * a_; im[y0:y1, x0:x1] = np.clip(np.clip(O, 0, 1) ** (1 / 2.2) * 255 + .5, 0, 255).astype("u1"); cv2.imwrite(dst, im); return fid, float((a_ > .3).mean())
if __name__ == "__main__":
    src, out, shot = sys.argv[1:4]; os.makedirs(out, exist_ok=True); F = sorted(glob.glob(f"{src}/*_{shot}.png")); w_ = set(map(int, sys.argv[4:])); F = [f for f in F if not w_ or int(os.path.basename(f)[1:6]) in w_]
    with ProcessPoolExecutor(3) as ex:
        for n, k in ex.map(one, [(f, out) for f in F]): print(n, "paint %.3f" % k, flush=True)
