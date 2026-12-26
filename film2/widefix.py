"""widefix.py IN_DIR OUT_DIR [frames...] : redraws the water that the shock wave throws past the lens in the wide shot.
Same fault and same cure as sprayfix.py: fx2.py drew 420 even lines with cut ends; each lies exactly where the formula
puts it, so it is filled from the clean picture beside it and drawn again as a soft, uneven drop."""
import sys, os, glob, math, numpy as np, cv2
D_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D_); sys.path.append(os.path.join(os.path.dirname(D_), "film"))
import story as ST, fx2 as FX, sprayfix as SF
from fx import h01
from concurrent.futures import ProcessPoolExecutor
T0 = 3.32; UP = np.array([0, 0, 1.])
def where(t, n0, n1):
    """the drops of fx2.compute_, word for word; beyond the first 420 the same rule gives finer ones"""
    c0 = np.asarray(ST.basis("wide", t)[0]); a = t - T0; k = np.arange(n0, n1); _, r, u, f, _ = ST.basis("wide", t); o = ORIGIN(t)
    P0 = c0 + f * (1.2 + 9 * h01(k, 95))[:, None] + r * ((h01(k, 96) - .5) * 11)[:, None] + u * ((h01(k, 97) - .5) * 6 - 1.5 + 2 * a)[:, None]
    v = (c0 - o) / np.linalg.norm(c0 - o) * 16 * math.exp(-a * 2.2) - UP * 5 * a; P = P0 + v * a * .4; return k, P, P + v / 48 + UP * .004, .0012 + .0042 * h01(k, 98) ** 3, .12 + .9 * h01(k, 99) ** 2
def ORIGIN(t): w = ST.where(ST.clock("wide", t)); return np.array([w[0], w[1], 0.]) + UP * w[2]
def lines(t, n0, n1, w, h):
    k, a, b, R, br = where(t, n0, n1); p = ST.basis("wide", t)[0]; d = (b - a) / np.linalg.norm(b - a, axis=1)[:, None]; nd = np.linalg.norm(np.cross(a - p, d), axis=1); keep = []
    for i in range(len(k)):
        q = FX.project(np.column_stack([a[i:i+1], b[i:i+1], R[i:i+1], np.ones((1, 3))]), "wide", t, w, h)
        if len(q): keep.append((k[i], nd[i], *q[0][:6]))
    return keep
def one(a):
    f, out = a; b = os.path.basename(f); t = int(b[1:6]) / 24 + ST.T0 - ST.start("wide"); cv2.setNumThreads(1); im = cv2.imread(f); q = t - T0
    if q <= 0: return b + " before the shock, untouched"
    h, w = im.shape[:2]; r, n, m = SF.redo(im, t, lines(t, 0, 420, w, h), lines(t, 420, 1700, w, h), 1.25 * math.exp(-q * .9), 420, True); cv2.imwrite(os.path.join(out, b), r)
    return "%s lines in view %d, visible and taken out %d, pixels changed %.2f %%" % (b, n, m, 100 * (np.abs(r.astype(int) - im).max(2) > 6).mean())
if __name__ == "__main__":
    src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); F = sorted(glob.glob(src + "/f*_wide.png")); want = {int(x) for x in sys.argv[3:]}; F = [f for f in F if not want or int(os.path.basename(f)[1:6]) in want]
    with ProcessPoolExecutor(int(os.environ.get("PROCS", 3))) as ex:
        for l in ex.map(one, [(f, out) for f in F]): print(l, flush=True)
