"""Finishing step for `shadow`: while the day goes out the sun is still seen through haze, so it keeps a soft halo. The light comes only from the part of the disc that is
really uncovered and fades with it. python sunhalo.py IN_DIR OUT_DIR"""
import sys, os, re, glob, numpy as np, cv2, story as ST
from concurrent.futures import ThreadPoolExecutor
def sunpx(shot, t, w, h): p, r, u, f, l = ST.basis(shot, t); d = ST.sun_dir(); k = d @ f; return ((d @ r) / k / (18 / l) + 1) * w / 2, (1 - (d @ u) / k / (18 / l * h / w)) * h / 2, l
def one(f, out):
    n = int(re.match(r"f(\d+)", os.path.basename(f))[1]); t = n / 24 + ST.T0 - ST.start("shadow"); im = cv2.imread(f); h, w = im.shape[:2]; x, y, l = sunpx("shadow", t, w, h); R = np.tan(np.radians(.2665)) * l / 18 * w / 2
    a = im.astype("f4"); Y, X = np.mgrid[:h, :w]; d = np.hypot(X + .5 - x, Y + .5 - y).astype("f4"); lum = cv2.GaussianBlur(a.mean(2), (0, 0), 1.6); ring = (d > R * 1.7) & (d < R * 3.2) & (Y < y + R * .3); disc = d < R * 1.02
    if not disc.any() or not ring.any(): cv2.imwrite(os.path.join(out, os.path.basename(f)), im); return n, 0., 0.
    sky = np.percentile(lum[ring], 70); m = np.where(disc, np.clip((lum - sky - 4) / 14, 0, 1), 0).astype("f4"); vis = float(m.sum() / disc.sum()); con = float((lum[disc] - sky)[m[disc] > .5].mean()) if (m > .5).any() else 0.
    k = con * float(ST.ss(710, 719, n)); g = np.zeros((h, w), "f4"); q = 4; ms = cv2.resize(m, (w // q, h // q), interpolation=cv2.INTER_AREA)                                              # before 710 the lens still sees full glare
    for s, amp in ((.55, .62), (1.5, .50), (4.2, .34), (11., .20)): b = cv2.GaussianBlur(ms, (0, 0), s * R / q, borderType=cv2.BORDER_CONSTANT); g += amp * cv2.resize(b * (2 * np.pi * (s * R) ** 2 / (np.pi * R * R) if s > .8 else 1.), (w, h), interpolation=cv2.INTER_CUBIC) * (.5 if s > .8 else 1.)
    g = g * k * (1 - .75 * cv2.GaussianBlur(m, (0, 0), .22 * R)); a = a + g[..., None] * np.array([.80, .95, 1.03], "f4") * np.clip((262 - a) / 70, 0, 1); cv2.imwrite(os.path.join(out, os.path.basename(f)), np.clip(a + .5, 0, 255).astype("u1"), [cv2.IMWRITE_PNG_COMPRESSION, 3]); return n, vis, con
if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True); fs = sorted(glob.glob(sys.argv[1] + "/f*_shadow.png"))
    with ThreadPoolExecutor(3) as e: [print("%d  uncovered %.2f  contrast %.0f" % r) for r in e.map(lambda f: one(f, sys.argv[2]), fs)]
