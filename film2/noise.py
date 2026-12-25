"""Two proofs from raw frames.
python noise.py noise DIR_A DIR_B   the same pictures rendered twice with different random numbers: what differs is noise. Compared, after the full finish, with the film grain laid over it (A9.5)
python noise.py sun DIR_WITH DIR_WITHOUT   the same pictures with and without the sun: how much brighter sunlit ground is than its own shade (A7.6)"""
import sys, glob, os, numpy as np, cv2, story as ST, grade as G
def finish(d, shot, fid, seed): return G.finish(d["img"], d["z"], shot, fid / 24 + ST.T0 - ST.start(shot), seed, d["v"].astype("f4"), d["s"], d["e"], d["ek"]).astype("f4")
mode, A, B = sys.argv[1:4]
for f in sorted(glob.glob(A + "/f*.npz")):
    b = os.path.basename(f); fid, shot = int(b[1:6]), b[7:-4]
    if not os.path.exists(B + "/" + b): continue
    a, c = np.load(f), np.load(B + "/" + b)
    if mode == "noise":
        p, q, r = finish(a, shot, fid, fid), finish(c, shot, fid, fid), finish(a, shot, fid, fid + 1); hp = lambda x: x - cv2.GaussianBlur(x, (0, 0), 3)
        n, g = np.abs(hp(p - q).mean(2)) / 2**.5, np.abs(hp(p - r).mean(2)) / 2**.5; low = cv2.GaussianBlur((p - q).mean(2), (0, 0), 8) / 2**.5; T = 64; h, w = n.shape; t = lambda x: x[:h // T * T, :w // T * T].reshape(h // T, T, w // T, T).mean((1, 3)); N, R = t(n), t(g)
        print(f"{shot:9s} render noise {n.mean():.2f}, film grain {g.mean():.2f} (of 255); noise stays under the grain in {100 * (N < R).mean():.0f} % of tiles; slow blotches {np.abs(low).mean():.2f}, worst 1 % {np.percentile(np.abs(low), 99):.2f}", flush=True)
    else:                                                                       # only the ground near the lens: one flat surface, part in sun, part in shade
        lum = np.array([.2126, .7152, .0722]); y, x = a["img"] @ lum, c["img"] @ lum; z = a["z"]; h, w = z.shape; P, r, u, f_, le = ST.basis(shot, fid / 24 + ST.T0 - ST.start(shot)); X, Y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); H = P[2] + z * (f_[2] + X * 18 / le * r[2] + Y * 18 / le * h / w * u[2]); m = (z < 25) & (np.abs(H - ST.DECK) < .06) & (x > 1e-4);
        k = (y / np.maximum(x, 1e-4))[m]; lit = k[k > 1.25]; print(f"{shot:9s} lit share {100 * (k > 1.25).mean():.0f} %, sun side : shade  median {np.median(lit) if len(lit) else 1:.1f}:1, middle half {np.percentile(lit, 25) if len(lit) else 1:.1f} to {np.percentile(lit, 75) if len(lit) else 1:.1f}", flush=True)
