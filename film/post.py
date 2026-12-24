"""Film finish: camera motion blur, bloom, halation, anamorphic streaks, filmic grade, grain. python post.py IN OUT [--at] """
import numpy as np, cv2, glob, os, sys, math, timeline as TL
EXPO = dict(still=1.0, rise=1.0, ascend=1.2, detail=1.7, open=1.35, volley=1.05, under=.84, maw=1.35, after=1.25)
SHAD = np.array([.80, .98, 1.24]); HIGH = np.array([1.05, .975, .93])
def tonemap(x): x = np.maximum(x, 0); return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1)
def blur_cam(img, z, shot, t, n=9):
    h, w = z.shape; dt = .5 / TL.FPS; p, r, u, f, lens = TL.cam_basis(shot, t); tx = 18 / lens; ty = tx * h / w; X, Y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); P = p + z[..., None] * (f + (X * tx)[..., None] * r + (Y * ty)[..., None] * u); q = []
    for s in (-.5, .5): p2, r2, u2, f2, l2 = TL.cam_basis(shot, t + s * dt); d = P - p2; k = np.maximum(d @ f2, 1); q.append(np.stack([((d @ r2) / k / (18 / l2) + 1) * w / 2 - .5, (1 - (d @ u2) / k / (18 / l2 * h / w)) * h / 2 - .5], -1))
    v = (q[1] - q[0]).astype(np.float32); m = np.abs(v).max()
    if m < .35: return img
    v = cv2.GaussianBlur(np.clip(v, -40, 40), (0, 0), 2.5); g = np.stack(np.meshgrid(np.arange(w), np.arange(h)), -1).astype(np.float32); o = np.zeros_like(img)
    for s in np.linspace(-.5, .5, n): m_ = (g + v * np.float32(s)).astype(np.float32); o += cv2.remap(img, m_[..., 0], m_[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return o / n
def finish(img, z, shot, t, fid, OW=1920, OH=804):
    img = blur_cam(img.astype(np.float32), z.astype(np.float32), shot, t); img *= EXPO[shot]; img = np.expm1(np.maximum(cv2.resize(np.log1p(np.minimum(img, 60)), (OW, OH), interpolation=cv2.INTER_CUBIC), 0)); k = np.minimum(img, 40)
    hot = np.maximum(k - .9, 0); b = sum(w * cv2.GaussianBlur(hot, (0, 0), s) for s, w in ((3, .10), (9, .075), (28, .055), (80, .035))); st = cv2.GaussianBlur(cv2.resize(np.maximum(k - 5, 0), (OW // 4, OH // 4), interpolation=cv2.INTER_AREA), (0, 0), sigmaX=52, sigmaY=2.2); b += cv2.resize(st, (OW, OH)) * np.array([.018, .026, .045], np.float32); hal = cv2.GaussianBlur(hot[..., :1] * 1.0, (0, 0), 5); b[..., 0] += hal * .05; img = img + b
    u = cv2.GaussianBlur(img, (0, 0), 1.1); img = np.maximum(img + .45 * (img - u), 0)
    if shot == "maw" and t >= 3.0: a = t - 3.0; img = img * (1 + 1.1 * math.exp(-a * 9)) + np.array([1.0, .82, .62], np.float32) * 1.6 * math.exp(-a * 11)
    y, x = np.mgrid[0:OH, 0:OW].astype(np.float32); vg = 1 - .42 * (((x / OW - .5) * 1.9)**2 + ((y / OH - .5) * 1.25)**2)**1.2; img *= vg[..., None]; lm = (img @ np.array([.2126, .7152, .0722], np.float32))[..., None]; ov = np.clip(np.log2(np.maximum(lm, 1e-4)) / 4 + .10, 0, .55); img = img * (1 - ov) + lm * np.array([1.12, .97, .86], np.float32) * ov; c = tonemap(img * .85); l = (c @ np.array([.2126, .7152, .0722]))[..., None]; c = l + (c - l) * 1.08; c = c * (SHAD * (1 - l) + HIGH * l); c = np.clip(c, 0, 1)**(1 / 2.2); c = c + .055 * (c - .5) * (1 - np.abs(2 * c - 1)) * 2; r = np.random.default_rng(fid); g = cv2.GaussianBlur(r.standard_normal((OH, OW, 1)).astype(np.float32), (0, 0), .75); c = c + g[..., None] * .020 * (1 - .55 * l) if g.ndim == 2 else c + g * .02
    tt = fid / TL.FPS; fade = min(1, tt / 1.4) * float(1 - TL.ss(TL.TOTAL / TL.FPS - 1.5, TL.TOTAL / TL.FPS - .25, tt)); return np.clip(c * fade * 255 + r.random((OH, OW, 1)) - .5, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    i, o = sys.argv[1:3]; os.makedirs(o, exist_ok=True)
    for f in sorted(glob.glob(i + "/*.npz")):
        b = os.path.basename(f)[:-4]; d = np.load(f)
        if b[0] == "f" and b[1:].isdigit(): fid = int(b[1:]); n, k = TL.locate(fid); t = k / TL.FPS
        else: n, t = b.split("_"); t = float(t); fid = TL.start(n) + int(t * TL.FPS) + 40
        cv2.imwrite(f"{o}/{b}.png", finish(d["img"], d["z"], n, t, fid)[..., ::-1])
