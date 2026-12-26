"""printlook.py IN_DIR OUT_DIR SHOT [top strength] : deeper darks and more body for the finished street pictures of the attack.
Smoke left the night air there a flat grey. The curve darkens the haze, lifts faces and fire a little and adds some
large-scale contrast. How much is used follows how hazy each picture is (its darkest tenth), smoothed over the shot, so a
picture that is dark already is left alone and nothing pumps. The curve is read from a slightly blurred copy: grain and skin stay as they are."""
import sys, os, glob, numpy as np, cv2
from scipy.interpolate import PchipInterpolator as P
from concurrent.futures import ProcessPoolExecutor
W = np.array([.0722, .7152, .2126], "f4"); LUT = P([0, .05, .10, .16, .25, .40, .60, .80, 1.], [0, .026, .066, .133, .246, .428, .650, .843, 1.])(np.linspace(0, 1, 4096)).astype("f4")
def look(im, k, seed=0):
    if k < .004: return im
    K = im.shape[1] / 3840; h, w = im.shape[:2]; c = im.astype("f4") / 255; y = c @ W; b = cv2.GaussianBlur(y, (0, 0), 3.0 * K)
    s = cv2.resize(cv2.GaussianBlur(cv2.resize(y, (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), 90 * K / 8), (w, h), interpolation=cv2.INTER_CUBIC); d = np.clip(b - s, -.12, .12) * .20 * np.clip(b * 6, 0, 1) * np.clip((1 - b) * 4, 0, 1)
    n = LUT[(np.clip(b + d, 0, 1) * 4095).astype("i4")]; r = 1 + ((n + 1e-3) / (b + 1e-3) - 1) * k; o = c * r[..., None]; g = (o @ W)[..., None]; o = g + (o - g) * (1 + .06 * k)
    return np.clip(np.floor(o * 255 + np.random.default_rng(seed).random((h, w, 1), "f4")), 0, 255).astype("u1")
def dark(f): y = cv2.imread(f, cv2.IMREAD_REDUCED_GRAYSCALE_4); return float(np.percentile(y, 10))
def one(a):
    f, out, k = a; cv2.setNumThreads(1); b = os.path.basename(f); im = cv2.imread(f); o = look(im, k, int(b[1:6])); cv2.imwrite(os.path.join(out, b), o); return float((o.max(-1) <= 2).mean() * 100)
if __name__ == "__main__":
    src, out, shot = sys.argv[1:4]; top = float(sys.argv[4]) if len(sys.argv) > 4 else 1.; os.makedirs(out, exist_ok=True); F = sorted(glob.glob(f"{src}/f*_{shot}.png")); n = np.array([int(os.path.basename(f)[1:6]) for f in F])
    with ProcessPoolExecutor(4) as ex:
        d = np.array(list(ex.map(dark, F))); k = np.clip((d - 9) / 9, 0, 1); near = np.abs(n[:, None] - n[None]) <= 2; k = np.where(near, k[None], 9.).min(1); w = np.exp(-(n[:, None] - n[None]) ** 2 / (2 * 1.6 ** 2)); k = top * (w @ k) / w.sum(1)
        p = list(ex.map(one, [(f, out, float(q)) for f, q in zip(F, k)]))
    print(shot, len(F), "pictures  darkest tenth %.0f..%.0f  strength %.2f..%.2f  largest step %.3f  pure black at most %.2f %%" % (d.min(), d.max(), k.min(), k.max(), np.abs(np.diff(k)).max() if len(k) > 1 else 0, max(p)))
