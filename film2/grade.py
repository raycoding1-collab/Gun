"""Lens and film: python grade.py IN OUT. Depth of field, camera motion blur, glare, tone curve, colour by story time, grain."""
import numpy as np, cv2, glob, os, sys, math, ctypes as ct, story as ST, look as LK
def ss(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def soft(a, s):
    """a wide blur holds no fine detail, so it is worked out on a smaller copy: same light, a fraction of the time"""
    f = int(s // 6)
    if f < 2: return cv2.GaussianBlur(a, (0, 0), s)
    h, w = a.shape[:2]; H, W = -(-h // f), -(-w // f); p = cv2.copyMakeBorder(a, 0, H * f - h, 0, W * f - w, cv2.BORDER_REPLICATE); q = cv2.GaussianBlur(cv2.resize(p, (W, H), interpolation=cv2.INTER_AREA), (0, 0), math.sqrt(max(s * s - f * f / 6, 1)) / f); return cv2.resize(q, (W * f, H * f), interpolation=cv2.INTER_CUBIC)[:h, :w]
def tone(x): x = np.maximum(x, 0); return np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)
BURN = [0.]                                                                 # share of the last picture that is bright and dead flat: above 240 with less than one step of detail nearby, before colour and grain
def shoulder(x, k=.62, s=.50):
    """film's long shoulder: above k, every doubling of light adds the same small step, so glare and fire keep their shape"""
    m = np.maximum(x.max(-1, keepdims=True), 1e-6); return x * np.where(m > k, (k + s * np.log1p(np.maximum(m - k, 0) / s)) / m, 1)
FOCUS = dict(gaze=(520, 0), face=("face", 2.4), wide=(900, 0), city=(120, 0), pier=("pair", 5.6), birds=(30, 5.6), stop=("ilo", 4.), rise=("pair", 5.6), over=(200, 0), shadow=(200, 0), eye=(.2166, 22), blackout=(120, 0), ascent=(60, 0), unfold=(6, 5.6), hands=(.57, 3.2), volley=(6, 4), run=("pair", 4), side=("pair", 4), tower=(6, 5.6), dust=("ilo", 2.8), found=("ilo", 2.8), end=("pair", 5.6))
def focus(shot, t):
    """distance the focus puller would set: on the actors where the shot is about them"""
    d, N = FOCUS[shot]
    if isinstance(d, str): p, r, u, f, _ = ST.basis(shot, t); P = ST.people(shot, t); D_ = {k: float((P[k][0] + np.array([0, 0, 1.0]) - p) @ f) for k in ("mara", "ilo")}; d = float((P["mara"][0] + np.array([0, .10, 1.56]) - p) @ f) if d == "face" else max(.6, D_[d] if d in D_ else .5 * (D_["mara"] + D_["ilo"]))
    return d, N
def dof(img, z, shot, lens, t=0., e=None, ek=None):
    """an outline pixel that is part sharp thing, part blurred background gets exactly that mix, so outlines stay smooth"""
    out = dof_(img, z, shot, lens, t); d, N = focus(shot, t)
    if not N or e is None or not len(e): return out
    w = z.shape[1]; co = lambda q: (lens / N) * (lens / 1000) / max(d - lens / 1000, .05) * np.abs(q - d) / q * w / 36 * .5; y, x = e[:, 0].astype(int), e[:, 1].astype(int); ek = ek.astype("f4"); s = (co(ek[:, 5]) > .8) & (co(ek[:, 4]) < 1.6)
    if not s.any(): return out
    m = np.ones(z.shape, "f4"); m[y, x] = 0; m[co(np.maximum(z, .05)) < .6] = 0; b, n = cv2.GaussianBlur(out * m[..., None], (0, 0), 1.6), cv2.GaussianBlur(m, (0, 0), 1.6); s &= n[y, x] > .02; y, x, ek = y[s], x[s], ek[s]; out = out.copy(); out[y, x] = ek[:, :3] + (1 - ek[:, 3:4]) * b[y, x] / n[y, x][:, None]; return out
def dof_(img, z, shot, lens, t=0.):
    """what is behind the focus never picks up the sharp thing in front of it, and what is nearer than the focus spreads softly over what is behind it"""
    d, N = focus(shot, t)
    if not N or shot == "eye": return img                                      # the eye is blurred by the renderer's own lens, so single lashes stay whole
    h, w = z.shape; zz = np.maximum(z, .05); sg = np.sign(zz - d); coc = (lens / N) * (lens / 1000) / max(d - lens / 1000, .05) * np.abs(zz - d) / zz * w / 36 * .5; coc = np.clip(coc, 0, w * .012).astype("f4"); RR = np.array([0, .7, 1.4, 2.4, 3.8, 5.8, 8.6, 12.5, 18, 26]); hot = np.minimum(img, 7 if shot in ("face", "hands") else 160); near = (sg < 0) & (coc > 1.2)
    def stack(c, W):
        """W = whose light may spread. Each radius is a blur of only the light allowed into it"""
        L = RR[RR < c.max() * 1.3 + 1]; out, cov = np.zeros_like(img), np.zeros((h, w), "f4")
        for i, r in enumerate(L):
            lo = L[i - 1] if i else -1; hi = L[i + 1] if i + 1 < len(L) else 1e9; wt = np.clip((c - lo) / max(L[i] - lo, 1e-3), 0, 1); wt = np.minimum(wt, np.clip((hi - c) / max(hi - L[i], 1e-3), 0, 1)) if i + 1 < len(L) else wt
            if i == 0: out += hot * wt[..., None]; continue
            k = int(math.ceil(r)); y, x = np.mgrid[-k:k + 1, -k:k + 1]; m = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype("f4"); m /= m.sum(); a = (W * np.clip(c / (.62 * r), .0, 1) ** 2 + 1e-5).astype("f4"); n = cv2.filter2D(a, -1, m, borderType=cv2.BORDER_REPLICATE); out += cv2.filter2D(hot * a[..., None], -1, m, borderType=cv2.BORDER_REPLICATE) / n[..., None] * wt[..., None]
        return out
    far_c = np.where(near, 0, coc); far = stack(far_c, (~near).astype("f4"))
    if near.mean() < 2e-5: return far
    out = far; K = np.where(near, coc, 0); al, cl = np.zeros((h, w), "f4"), np.zeros_like(img)                       # near things: spread the thing and its outline together, then lay it over
    L = RR[(RR > 0) & (RR < K.max() * 1.3 + 1)]
    for i, r in enumerate(L):
        lo = L[i - 1] if i else 0; hi = L[i + 1] if i + 1 < len(L) else 1e9; wt = np.clip((K - lo) / max(r - lo, 1e-3), 0, 1); wt = (np.minimum(wt, np.clip((hi - K) / max(hi - r, 1e-3), 0, 1)) if i + 1 < len(L) else wt).astype("f4") * near; k = int(math.ceil(r)); y, x = np.mgrid[-k:k + 1, -k:k + 1]; m = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype("f4"); m /= m.sum(); al += cv2.filter2D(wt, -1, m, borderType=cv2.BORDER_REPLICATE); cl += cv2.filter2D(hot * wt[..., None], -1, m, borderType=cv2.BORDER_REPLICATE)
    nz = near.astype("u1"); bg = far
    if al.max() > 0:                                                          # behind a near thing's soft edge we need what it hides: borrow the nearest far colour
        m0 = (~near).astype("f4"); s_ = max(float(K.max()), 1.) * .8; den = cv2.GaussianBlur(m0, (0, 0), s_); fill = cv2.GaussianBlur(far * m0[..., None], (0, 0), s_) / np.maximum(den, 1e-3)[..., None]; bg = np.where(near[..., None], fill, far)
    a = np.clip(al, 0, 1)[..., None]; return cl / np.maximum(al, 1e-4)[..., None] * a + bg * (1 - a)
_L = ct.CDLL(os.environ.get("VOL2_SO", os.path.dirname(os.path.abspath(__file__)) + "/vol2.so")); fp = lambda x: x.ctypes.data_as(ct.c_void_p)
def clean(vel, z):
    """a pixel on a silhouette holds one thing's distance and a mix of two things' speeds. Give it the speed of its nearest whole neighbours at the same distance"""
    k = np.ones((3, 3), "u1"); zc = np.minimum(z, 3e4); hi, lo = cv2.dilate(zc, k), cv2.erode(zc, k); edge = hi > lo * 1.06 + .03
    sp = np.linalg.norm(vel, axis=-1).astype("f4"); edge |= cv2.dilate(sp, k) - cv2.erode(sp, k) > .004 * zc + .02; good = ~edge; h, w = z.shape; s, n = np.zeros_like(vel, "f4"), np.zeros((h, w), "f4"); y, x = np.nonzero(edge); out = vel.copy(); a, m = np.zeros((len(y), 3)), np.zeros(len(y)); z0 = zc[y, x]
    for r in range(1, 5):
        todo = m == 0
        if not todo.any(): break
        for j in range(-r, r + 1):
            for i in range(-r, r + 1):
                if max(abs(i), abs(j)) != r: continue
                Y, X = np.clip(y + j, 0, h - 1), np.clip(x + i, 0, w - 1); ok = todo & good[Y, X] & (np.abs(zc[Y, X] - z0) < .05 * z0 + .03); a[ok] += vel[Y, X][ok]; m[ok] += 1
    out[y, x] = np.where(m[:, None] > 0, a / np.maximum(m, 1)[:, None], 0); return out
def shutter(img, z, shot, t, vel=None):
    """a 180 degree shutter: the camera's travel and every object's own travel, blurred with respect for who is in front"""
    op = float(os.environ.get('SHUT', 0)) or ST.SHUT.get(shot, .5); h, w = z.shape; vel = clean(vel, z) if vel is not None else None; p, r, u, f, le = ST.basis(shot, t); tx = 18 / le; ty = tx * h / w; X, Y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); Q = p + z[..., None] * (f + (X * tx)[..., None] * r + (Y * ty)[..., None] * u); q = []
    for s in (-.5, .5): p2, r2, u2, f2, l2 = ST.basis(shot, max(t + s * op / 24, 0)); d = Q - p2 + (vel * s * (op / .5) if vel is not None else 0); k = np.maximum(d @ f2, .02); q.append(np.stack([((d @ r2) / k / (18 / l2) + 1) * w / 2, (1 - (d @ u2) / k / (18 / l2 * h / w)) * h / 2], -1))
    v = (q[1] - q[0]).astype("f4"); L = np.linalg.norm(v, axis=-1); cap = w * .045; v = np.ascontiguousarray(v * np.minimum(1, cap / np.maximum(L, 1e-6))[..., None], "f4"); mx = float(np.minimum(L, cap).max())
    if mx < .5: return img
    zn = np.minimum(z, 3e4).astype("f4"); lo = cv2.erode(zn, np.ones((3, 3))); rim = zn > lo * 1.05 + .04                    # a pixel on the outline carries light of the near thing: it travels with it, or it stays behind as a bright thread
    if vel is not None and rim.any():
        yy, xx = np.nonzero(rim); bz, by_, bx_ = np.full(len(yy), 9e9), yy.copy(), xx.copy()
        for j in (-1, 0, 1):
            for i in (-1, 0, 1): Y, X = np.clip(yy + j, 0, h - 1), np.clip(xx + i, 0, w - 1); m = zn[Y, X] < bz; bz[m] = zn[Y, X][m]; by_[m], bx_[m] = Y[m], X[m]
        m = np.linalg.norm(v[by_, bx_] - v[yy, xx], axis=-1) > 1.5; yy, xx, by_, bx_ = yy[m], xx[m], by_[m], bx_[m]; vn, zv = v[by_, bx_], z[by_, bx_]; v = v.copy(); z = z.astype("f4").copy(); v[yy, xx] = vn; z[yy, xx] = zv
        # light grazing an outline sits in one pixel, in steps. Smeared sideways the steps become a comb: even it out along the outline first, near side only
        K = w / 3840; ks = np.ones((max(int(round(9 * K)) | 1, 3),) * 2, "u1"); l9 = cv2.erode(zn, ks); band = cv2.dilate(rim.astype("u1"), ks).astype(bool) & (L > .8 * K)
        if band.any():
            nr = ((zn < l9 * 1.05 + .04) | rim).astype("f4"); s_ = max(2.4 * K, .7); den = cv2.GaussianBlur(nr, (0, 0), s_); ev = cv2.GaussianBlur(np.minimum(img, 60).astype("f4") * nr[..., None], (0, 0), s_) / np.maximum(den, 1e-3)[..., None]; k = (band & (nr > 0)).astype("f4") * np.clip((L / K - .8) / 1.6, 0, 1); img = img * (1 - k[..., None]) + ev * k[..., None]
    a, o, zz = np.ascontiguousarray(img, "f4"), np.zeros_like(img, "f4"), np.ascontiguousarray(z, "f4"); v = np.ascontiguousarray(v, "f4"); _L.mblur(fp(a), fp(v), fp(zz), w, h, int(np.clip(mx, 9, 41)), ct.c_float(mx), fp(o)); return o
def streaks(img, z, q, shot, lens, t):
    """rain, sparks and rounds. They carry their own travel, so they go in after the shutter; out of focus they get wider and dimmer"""
    if q is None or not len(q): return img
    q = q.copy(); w = z.shape[1]; d, N = focus(shot, t)
    if N: c = np.minimum((lens / N) * (lens / 1000) / max(d - lens / 1000, .05) * np.abs(q[:, 5] - d) / q[:, 5] * w / 36 * .5, w * .012) * .7; R = np.hypot(np.maximum(q[:, 4], .55), c); q[:, 6:] *= (np.maximum(q[:, 4], .55) / R)[:, None] * np.minimum(1, q[:, 4:5] / .55); q[:, 4] = R
    a, o, zz, al = np.ascontiguousarray(q, "f4"), np.ascontiguousarray(img, "f4").copy(), np.ascontiguousarray(z, "f4"), np.ascontiguousarray(z < 2.99e4, "f4"); _L.splat(fp(a), len(a), fp(zz), fp(al), fp(o), w, z.shape[0]); return o
def sunglare(img, z, L, K):
    """the sun is a hundred thousand times brighter than the sky beside it, more than the picture can hold. What the lens does with that light is added here,
    from the part of the disc that is really uncovered: when a horn or the skull crosses it, the glare goes with it"""
    if L["disc"] < 8: return img
    m = np.clip((img[..., 0] - 40 * L["disc"] / 210) / (120 * L["disc"] / 210), 0, 1) * (z > 2.9e4)
    if m.sum() < 1: return img
    c = np.array([1.0, .80, .55], "f4"); f = L["disc"] / 210; a, k = m.astype("f4"), 1 / K ** 2                          # weights are per picture area, so every size gives the same look
    return img + sum((g * k * f) * soft(a, s * K)[..., None] * (c * (1 - b) + b * np.array([1., .9, .78], "f4")) for s, g, b in ((7, 30., .9), (18, 40., .8), (48, 62., .45), (130, 105., .2), (380, 230., .05))) * K ** 2
def plainsea(img, z, shot, t):
    """open water by day mirrors sky and sun, both nearly one colour. Faint green and pink patches there are noise in the renderer's colour, not light: keep every wave, smooth only the tint"""
    if shot not in ("city", "pier", "birds", "stop", "rise", "over", "shadow"): return img
    h, w = z.shape; p, r, u, f, le = ST.basis(shot, t); Y = 1 - (np.arange(h) + .5) / h * 2; X = (np.arange(w) + .5) / w * 2 - 1; tx = 18 / le; d = f[2] + (X * tx)[None] * r[2] + (Y * tx * h / w)[:, None] * u[2]; m = ((np.abs(p[2] + z * d + 1.6) < 2.8) & (z < 2.9e4)).astype("f4")
    if m.mean() < .002: return img
    y = (img @ np.array([.2126, .7152, .0722], "f4"))[..., None]; g = np.minimum(y, 4); K = w / 2560; b = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); c = b(img / np.maximum(y, 1e-4) * g * m[..., None], 34 * K) / np.maximum(b(g[..., 0] * m, 34 * K), 1e-4)[..., None]; k = b(m, 1.2)[..., None] * m[..., None]; return img * (1 - k) + c * y * k
def crisp(c, K):
    """what a good lens and a careful scan give back: the finest detail, lifted, but never past what is already there beside it, so outlines get no bright or dark halo"""
    c = c.astype("f4"); y = c @ np.array([.2126, .7152, .0722], "f4"); s = .62 * K; b = lambda r: cv2.GaussianBlur(y, (0, 0), r); d = 1.05 * (y - b(s)) + .42 * (b(s) - b(2.6 * s)); k = np.ones((max(int(round(1.5 * K)) | 1, 3),) * 2, "u1"); lo, hi = cv2.erode(y, k), cv2.dilate(y, k); m = .10 * (hi - lo) + .004; return np.clip(c + (np.clip(y + d, lo - m, hi + m) - y)[..., None], 0, 1)
def edges(c):
    """outlines against fire or sky come out as stairs one pixel high: average along the outline, never across it. Only where there is a strong, straight edge"""
    y = (c @ np.array([.2126, .7152, .0722])).astype("f4"); b = lambda x: cv2.GaussianBlur(x, (0, 0), 1.1); q = cv2.GaussianBlur(y, (0, 0), .7); gx, gy = cv2.Sobel(q, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(q, cv2.CV_32F, 0, 1, ksize=3) / 8; A, B, D = b(gx * gx), b(gx * gy), b(gy * gy); th = .5 * np.arctan2(2 * B, A - D) + np.pi / 2; tx, ty = np.cos(th), np.sin(th); tr = A + D; co = np.sqrt((A - D) ** 2 + 4 * B * B) / (tr + 1e-9); k = np.clip((np.sqrt(tr) - .018) / .030, 0, 1) * np.clip((co - .55) / .30, 0, 1)
    if k.max() <= 0: return c
    h, w = y.shape; X, Y = np.meshgrid(np.arange(w, dtype="f4"), np.arange(h, dtype="f4")); c = c.astype("f4"); out = c * .26; tot = .26
    for d, g in ((.8, .20), (1.7, .12), (2.7, .05)):
        for sg in (-1, 1): out += g * cv2.remap(c, X + (sg * d * tx).astype("f4"), Y + (sg * d * ty).astype("f4"), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        tot += 2 * g
    k = k[..., None].astype("f4"); return c * (1 - k) + out / tot * k
def ember(img, dark):
    """glowing metal and coals are orange right up to white heat; the raw picture gave their hottest parts too much green, which the tone curve turns to lime"""
    if dark < .4: return img
    r, g, b = img[..., 0], img[..., 1], img[..., 2]; k = ss(.8, 2.5, r) * ss(.60, .42, b / np.maximum(r, 1e-4)) * min((dark - .4) / .3, 1); lim = np.maximum(r * (.34 + .20 * ss(3, 40, r)), 1.9 * b); out = img.copy(); out[..., 1] = g + (np.minimum(g, lim + .10 * np.maximum(g - lim, 0)) - g) * k; return out
def finish(img, z, shot, t, fid, vel=None, q=None, e=None, ek=None):
    img, z = img.astype("f4"), z.astype("f4"); img = plainsea(img, z, shot, t); h, w = z.shape; K = w / 1920; L = LK.look(shot, t); le = ST.basis(shot, t)[4]; img = sunglare(streaks(shutter(dof(img, z, shot, le, t, e, ek), z, shot, t, vel), z, q, shot, le, t), z, L, K) * L["expo"]; img = ember(img, L["dark"]); img = img * .925 + .035 * soft(np.minimum(img, 40), 9 * K) + .040 * soft(np.minimum(img, 40), 48 * K); hot = np.minimum(np.maximum(img - 1.0, 0), 130); img = img + sum(g * soft(hot, s * K) for s, g in ((3, .07), (10, .045), (32, .030), (95, .018))); img[..., 0] += .03 * cv2.GaussianBlur(hot[..., 0], (0, 0), 6 * K); y, x = np.mgrid[0:h, 0:w].astype("f4"); img *= (1 - .30 * (((x / w - .5) * 1.8)**2 + ((y / h - .5) * 1.1)**2)**1.3)[..., None]
    lm = (img @ np.array([.2126, .7152, .0722], "f4"))[..., None]; ov = np.clip(np.log2(np.maximum(lm, 1e-4)) / 8, 0, .38); img = img * (1 - ov) + lm * np.array([1.05, 1., .93], "f4") * ov; c = tone(shoulder(img * .80)); l = (c @ np.array([.2126, .7152, .0722], "f4"))[..., None]; e = 255 * l[..., 0].astype("f4") ** (1 / 2.2); kk = np.ones((max(int(9 * K), 5),) * 2, "u1"); BURN[0] = 100 * float(((e > 240) & (cv2.dilate(e, kk) - cv2.erode(e, kk) < .75)).mean()); d = L["dark"]; sh = LK.mixa([.95, 1.0, 1.07], [.82, .98, 1.18], d); hi = LK.mixa([1.03, .995, .92], [1.05, .99, .93], d); c = l + (c - l) * (1.06 - .06 * d); c = np.clip(c * (sh * (1 - l) + hi * l) * (1 - np.array([0, .035, .15], "f4") * l ** 5), 0, 1)**(1 / 2.2); c = c + .045 * (c - .5) * (1 - np.abs(2 * c - 1)) * 2; c = edges(crisp(c, K)); r = np.random.default_rng(fid); gr = cv2.GaussianBlur(r.standard_normal((h, w)).astype("f4"), (0, 0), .52 * max(K, .7)); gr /= gr.std() * 2.6; c = c + (gr[..., None] * .021 * (1 - .6 * l)); return np.clip(c * 255 + r.random((h, w, 1)) - .5, 0, 255).astype("u1")
def one(f, out):
    """finish one rendered picture"""
    if True:
        b = os.path.basename(f)[:-4]; fid, shot = int(b[1:6]), b[7:]; d = np.load(f); im = finish(d["img"], d["z"], shot, fid / 24 + ST.T0 - ST.start(shot), fid, d["v"].astype("f4") if "v" in d else None, d["s"] if "s" in d else None, *((d["e"], d["ek"]) if "e" in d else ())); cv2.imwrite(f"{out}/{b}.png", im[..., ::-1]); l = (im / 255.)**2.2 @ [.2126, .7152, .0722]; print(b, "mean %.3f  bright and flat %.2f%%  black %.2f%%" % (l.mean(), BURN[0], 100 * (im.max(-1) <= 2).mean()))

if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True); [one(f, sys.argv[2]) for f in sorted(glob.glob(sys.argv[1] + "/f*.npz"))]
