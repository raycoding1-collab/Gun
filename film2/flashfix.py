"""flashfix.py IN_DIR OUT_DIR FROM TO : gives the bone its surface back while lightning hits it (ascent).
The flash pushed the lit bone close to white, where its cracks and stains are still there but too close together to see.
The exposure of those few pictures is pulled down with one smooth curve, steepest where it is brightest, and the finest
texture is lifted a little. A curve cannot draw rims. How much is used follows the lightning itself, so it fades with it."""
import sys, os, numpy as np, cv2
D_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D_)
import story as ST
from concurrent.futures import ThreadPoolExecutor
def fix(im, w, top=226., gam=1.42, gain=.9):
    c = im.astype("f4"); y = np.maximum(c @ np.array([.114, .587, .299], "f4"), 1); K = im.shape[1] / 3840; q = cv2.GaussianBlur(y, (0, 0), .9 * K)
    k = np.clip((y - 95) / 75, 0, 1); k = k * k * (3 - 2 * k); new = top * (y / 246) ** gam; new = y + (new - y) * (.25 + .75 * k)       # the dark city keeps most of its flash
    s = q - cv2.GaussianBlur(y, (0, 0), 4.5 * K); s = np.clip(s, -9, 9) * gain * k; new = np.clip(y + (new + s - y) * w, 0, 250); return np.clip(np.rint(c * (new / y)[..., None]), 0, 255).astype("u1")
if __name__ == "__main__":
    a, b, f0, f1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(b, exist_ok=True); cv2.setNumThreads(1)
    def one(n):
        p = [f for f in os.listdir(a) if f.startswith("f%05d" % n)][0]; fl = float(ST.flash(ST.clock("ascent", n / 24 + ST.T0 - ST.start("ascent")))); w = float(np.clip(fl / .55, 0, 1)); cv2.imwrite(f"{b}/{p}", fix(cv2.imread(f"{a}/{p}"), w)); return n, round(fl, 3), round(w, 2)
    with ThreadPoolExecutor(4) as ex: print(*ex.map(one, range(f0, f1 + 1)))
