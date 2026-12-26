"""lampfix.py IN_DIR OUT_DIR : steadies the out-of-focus headlights and lamps behind Mara (shot `face`).
Each is a tiny lamp far away that the lens spreads into a large disc, so the few light paths that find it decide how bright the whole
disc is: from picture to picture it jumped by 13 to 40 percent, a nervous twinkle. Every lamp is found again in every picture by its
direction in the world, its brightness is read, smoothed over time, and only the difference is given to its disc.
Where the face covers part of a disc, only the part that can be seen is read."""
import sys, os, glob, numpy as np, cv2
D_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D_); import story as ST
from concurrent.futures import ThreadPoolExecutor
FAR = 25.                                                                    # metres; all of them stand 15 to 60 m away, so the few centimetres the camera moves hardly shift them
def cam(n): t = n / 24 + ST.T0 - ST.start("face"); return [np.asarray(v, float) for v in ST.basis("face", t)]
def todir(x, y, n, w, h): p, r, u, f, le = cam(n); d = f + (x / w * 2 - 1) * 18 / le * r + (1 - y / h * 2) * 18 / le * h / w * u; return p + FAR * d / (d @ f)
def topix(Q, n, w, h): p, r, u, f, le = cam(n); d = Q - p; k = d @ f; return ((d @ r) / k / (18 / le) + 1) * w / 2, (1 - (d @ u) / k / (18 / le * h / w)) * h / 2
lin = lambda a: (a.astype("f4") / 255) ** 2.2
def lamps(im):
    """discs of nearly colourless light: skin and fire are orange, so the blue channel tells them apart"""
    a = lin(cv2.GaussianBlur(im, (0, 0), 3)); b, g, r = a[..., 0], a[..., 1], a[..., 2]; k = ((g > .022) & (b > .38 * r) & (g > .6 * r)).astype("u1"); k = cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((9, 9), "u1")); n, l, s, c = cv2.connectedComponentsWithStats(k); return [(c[i], s[i]) for i in range(1, n) if 700 < s[i, 4] < 30000 and .4 < s[i, 2] / s[i, 3] < 2.5]
def main(src, out):
    F = sorted(glob.glob(src + "/*_face.png")); N = [int(os.path.basename(f)[1:6]) for f in F]; os.makedirs(out, exist_ok=True); h, w = cv2.imread(F[0]).shape[:2]
    with ThreadPoolExecutor(3) as ex: L = list(ex.map(lambda f: lamps(cv2.imread(f)), F))
    T = []                                                                   # one entry per lamp: place in the world, sizes, pictures
    for n, l in zip(N, L):
        for c, s in l:
            if s[0] <= 2 or s[1] <= 2 or s[0] + s[2] >= w - 2 or s[1] + s[3] >= h - 2: continue
            for q in T:
                x, y = topix(np.mean(q["P"], 0), n, w, h)
                if np.hypot(x - c[0], y - c[1]) < 45: q["P"].append(todir(*c, n, w, h)); q["R"].append(np.sqrt(s[4] / np.pi)); q["n"].append(n); break
            else: T.append(dict(P=[todir(*c, n, w, h)], R=[np.sqrt(s[4] / np.pi)], n=[n]))
    T = [q for q in T if len(q["n"]) >= max(3, len(N) * .08)]; print("lamps", len(T), [(len(q["n"]), round(float(np.median(q["R"])))) for q in T]); V = np.full((len(T), len(N)), np.nan)
    def pos(q, n): i = np.argsort(np.abs(np.array(q["n"]) - n))[:7]; return topix(np.mean(np.array(q["P"])[i], 0), n, w, h), float(np.median(q["R"]))
    def read(j):
        im = lin(cv2.imread(F[j])); o = []
        for q in T:
            (x, y), R = pos(q, N[j]); R *= .72; x0, x1, y0, y1 = max(int(x - R), 0), min(int(x + R) + 1, w), max(int(y - R), 0), min(int(y + R) + 1, h)
            if x1 - x0 < 6 or y1 - y0 < 6: o.append(np.nan); continue
            a = im[y0:y1, x0:x1]; Y, X = np.mgrid[y0:y1, x0:x1]; m = (np.hypot(X - x, Y - y) < R) & (a[..., 0] > .30 * a[..., 2]); o.append(float(a[..., 1][m].mean()) if m.sum() > .30 * np.pi * R * R else np.nan)
        return o
    with ThreadPoolExecutor(3) as ex:
        for j, o in enumerate(ex.map(read, range(len(F)))): V[:, j] = o
    G = np.ones_like(V); n = np.array(N, float)
    for i in range(len(T)):
        ok = np.isfinite(V[i])
        if ok.sum() < 3: continue
        k = np.exp(-(n[:, None] - n[None, ok]) ** 2 / (2 * 5. ** 2)); m = np.array([np.exp((a * np.log(V[i, ok])).sum() / a.sum()) for a in k]); G[i, ok] = np.clip(m[ok] / V[i, ok], .5, 2.)
        s = lambda v: 100 * np.nanmedian(np.abs(np.diff(v[ok])) / v[ok][:-1]); print("  lamp %d  step from picture to picture %.0f %% -> %.0f %%" % (i, s(V[i]), s(V[i] * G[i])))
    def fix(j):
        im = cv2.imread(F[j]); g = np.zeros((h, w), "f4"); top = np.full((h, w), 9., "f4"); any_ = False
        for i, q in enumerate(T):
            if abs(G[i, j] - 1) < .004: continue
            (x, y), R = pos(q, N[j]); B = R * 3; x0, x1, y0, y1 = max(int(x - B), 0), min(int(x + B) + 1, w), max(int(y - B), 0), min(int(y + B) + 1, h)
            if x1 <= x0 or y1 <= y0: continue
            Y, X = np.mgrid[y0:y1, x0:x1]; d = np.hypot(X - x, Y - y).astype("f4"); g[y0:y1, x0:x1] += np.log(G[i, j]) * np.clip((2.6 * R - d) / (1.35 * R), 0, 1) ** 2 * (3 - 2 * np.clip((2.6 * R - d) / (1.35 * R), 0, 1)); top[y0:y1, x0:x1] = np.minimum(top[y0:y1, x0:x1], np.where(d < 2.6 * R, V[i, j], 9.)); any_ = True
        if any_: a = lin(im); s = lin(cv2.GaussianBlur(im, (0, 0), 2)); own = np.clip((s[..., 0] - .22 * s[..., 2]) / np.maximum(.16 * s[..., 2], 1e-4), 0, 1); share = np.clip((s[..., 1] / top - .10) / .35, 0, 1); a *= np.exp(g * own * share)[..., None]; im = np.where((g != 0)[..., None], np.clip(np.clip(a, 0, 1) ** (1 / 2.2) * 255 + .5, 0, 255).astype("u1"), im)
        cv2.imwrite(os.path.join(out, os.path.basename(F[j])), im)
    with ThreadPoolExecutor(3) as ex: list(ex.map(fix, range(len(F))))
if __name__ == "__main__": main(*sys.argv[1:3])
