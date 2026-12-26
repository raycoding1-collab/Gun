"""gazefix.py IN_DIR MASK_DIR OUT_DIR [frames...] : Gravemouth's four eyes in the stare, rebuilt in the finished pictures.
Lit up, they were white discs with a mustard slit. Each is computed again as a real eye from its exact place in the picture:
a burning iris with fibres and a dark rim, a black slit that tightens, a wet surface that mirrors the cold sky, and lids of
old hide. The eyes act: nearly shut, each snaps open on its own strike, they search, find us, and the lids come down."""
import sys, os, glob, math, numpy as np, cv2
D_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D_); sys.path.append(os.path.join(os.path.dirname(D_), "film"))
import story as ST, timeline as TL
from concurrent.futures import ProcessPoolExecutor
ss = ST.ss; EY = [(22.5, -43, 13, 3.3), (-22.5, -43, 13, 3.3), (15.5, -60, 6, 1.9), (-15.5, -60, 6, 1.9)]; ON = [.75, 1.21, 1.67, 2.13]; LOCK = 3.02
_r = np.random.default_rng(5); _T = {}
def tex(name, h, w, sy, sx, seed):
    """soft random pattern, 0..1, that wraps round left to right"""
    if name not in _T:
        q = np.random.default_rng(seed); a = sum(g * cv2.resize(cv2.GaussianBlur(np.tile(q.standard_normal((h, w)).astype("f4"), (1, 3)), (0, 0), sigmaX=sx * s, sigmaY=sy * s)[:, w:2 * w], (w, h)) * s * math.sqrt(sx * sy) for s, g in ((1, .5), (2.3, .35), (5, .3))); a -= a.mean(); a /= a.std(); _T[name] = np.clip(.5 + a * .22, 0, 1)
    return _T[name]
def look(name, u, v, *k):
    t = tex(name, *k); h, w = t.shape; return cv2.remap(t, np.mod(u, 1).astype("f4") * (w - 1), np.clip(v, 0, 1).astype("f4") * (h - 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def act(k, t):
    """eye k at shot time t: upper and lower lid edge (degrees above and below straight ahead), glow 0..1, burst of the strike, slit width, where it looks (right, up in degrees away from us)"""
    q = t - ON[k]; o = float(ss(-.10, .09, q)); over = math.exp(-max(q - .13, 0) * 7) * (q > .13); found = float(ss(LOCK + .10 + .05 * k, LOCK + .52 + .05 * k, t)); br = .8 * math.sin(t * 2.1 + k)
    up = ST.lerp(1, 50 + 13 * over, o) - 25 * found + br * (1 - .5 * found); lo = ST.lerp(13, 50 + 5 * over, o) - 19 * found
    glow = ST.lerp(.30, 1, float(ss(-.05, .0, q))); burst = math.exp(-max(q, 0) * 7) * (q > 0); pup = (.55 + .85 * float(ss(-.06, .06, q)) - .60 * float(ss(.08, .45, q))) * ST.lerp(1, .66, found)
    pts = [(-9, (-7, -13)), (1.32, (16, -7)), (1.98, (-19, 5)), (2.52, (13, -12)), (LOCK, (0, 0))]; g = np.array(pts[0][1], float)                      # quick jumps and holds, the way eyes really move
    for a, b in pts[1:]: g = g + (np.array(b, float) - g) * float(ss(0, .085, t - a - .012 * k))
    return up, lo, glow, burst, pup, g
def eye(k, t, xs, ys, B, K):
    """colour (linear, 1 = white) and nothing else, for the picture points xs, ys. B = place, size and axes"""
    P, q, p, r, u, f, kk, hr, w, h = B; d = f + ((xs - w / 2) / kk)[..., None] * r - ((ys - h / 2) / kk)[..., None] * u; d /= np.linalg.norm(d, axis=-1, keepdims=True); oc = p - P; b = d @ oc
    def hit(R): D = b * b - (oc @ oc - R * R); s = -b - np.sqrt(np.maximum(D, 0)); return (p + d * s[..., None] - P) / R, D                             # past the rim: the nearest point of the rim
    n, _ = hit(q); up, lo, glow, burst, pup, g = act(k, t); sg = 1 if k % 2 == 0 else -1; big = k < 2
    z0 = -(P - p); z0 /= np.linalg.norm(z0); hx, hy, hz = hr[:, 0], hr[:, 1], hr[:, 2]; hz2 = hz - (hz @ z0) * z0; hz2 /= np.linalg.norm(hz2); hx2 = np.cross(hz2, z0)            # looking at us: z0 towards the lens, hz2 up along its skull
    a, c = math.radians(g[0]), math.radians(g[1]); F = z0 * math.cos(a) * math.cos(c) + hx2 * math.sin(a) * math.cos(c) + hz2 * math.sin(c); X = np.cross(hz2, F); X /= np.linalg.norm(X); Z = np.cross(F, X)
    x, y, z = n @ X, n @ F, n @ Z; ang = np.arccos(np.clip(y, -1, 1)); th = np.arctan2(z, x) / (2 * math.pi); R1 = 1.30; e = ang / R1                  # iris: out to 75 degrees, then the dark rim
    fib = look("fib", th + .012 * np.sin(e * 9 + k), e * .9, 256, 2048, 26, 1.6, 11 + k); cr = look("cr", th * 1. + .2, e, 256, 1024, 14, 9, 21 + k); fi2 = look("fi2", th, e * .8, 256, 2048, 9, 4.5, 31 + k)
    base = np.stack([np.interp(e, [0, .22, .45, .75, 1, 1.25], v) for v in ([1.00, 1.00, .92, .60, .22, .03], [.62, .50, .26, .085, .018, .002], [.17, .10, .030, .008, .002, .0])], -1)
    tex_ = .22 + 1.35 * np.clip(fib * 1.5 - .25, 0, 1) ** 1.6 + .55 * np.clip(fi2 * 1.6 - .5, 0, 1); tex_ *= .55 + .75 * cr; hot = 1.15 * glow * (1 + 1.6 * burst)
    slit = np.abs(x) / np.maximum(.150 * pup * np.sqrt(np.clip(1 - (z / .74) ** 2, 1e-4, 1)), 1e-3); inside = np.clip((1.06 - slit) / .13, 0, 1) * (np.abs(z) < .74); inside = inside * inside * (3 - 2 * inside); rim = np.exp(-np.clip(slit - 1.05, 0, 9) * 1.5) * (np.abs(z) < .80)
    c_ = base * (tex_ * hot)[..., None] * (1 + .9 * rim[..., None] * np.array([1., .8, .45])); c_ = c_ * (1 - inside[..., None]) + np.array([.012, .003, .001]) * glow * inside[..., None]
    c_ *= (.35 + .65 * np.clip((n @ z0) * 1.6, 0, 1))[..., None]                                                                       # falls away at the edge of the ball
    v = -d; nz = np.sum(n * v, -1); rf = 2 * nz[..., None] * n - v; fr = .03 + .97 * (1 - np.clip(nz, 0, 1)) ** 5; win = np.exp(-(((rf @ hx2) + .34 * 1) ** 2 / .030 + ((rf @ hz2) - .66) ** 2 / .020)); wob = .75 + .5 * look("fi2", rf @ hx2 * .3, rf @ hz2 * .5 + .3, 256, 2048, 9, 4.5, 31 + k); sky = np.clip(rf @ np.array([0, 0, 1.]), 0, 1) ** 2
    c_ += (win * .62 * wob)[..., None] * np.array([.62, .80, 1.]) + (fr * sky * .22)[..., None] * np.array([.35, .5, .8])
    # ---- lids: a shell of old hide over the ball, hinged at the corners
    m, _ = hit(q * 1.05); tl = math.radians(12 if big else 9) * sg; lx, ly, lz = m @ hx2, m @ z0, m @ hz2; cx, cz = lx * math.cos(tl) - lz * math.sin(tl), lx * math.sin(tl) + lz * math.cos(tl); el = np.degrees(np.arctan2(cz, ly)); arch = 1.6 * np.sin(cx * 2.3 + k) + .8 * np.sin(cx * 5.1 + 2 * k); du, dl = el - (up + arch), -el - (lo + arch * .6)
    s = np.maximum(du, dl); wr = look("wr", cx * .13 + .3 * k, .5 + s / 130, 512, 1024, 2.0, 15, 41 + k); pore = look("po", cx * .5, .5 + s / 90, 512, 2048, 1.5, 1.5, 51); fold = .5 + .5 * np.sin(np.clip(s, 0, 90) * .62 + 5 * wr + k); deep = np.exp(-np.clip(s, 0, 90) / 22.); skin = (.45 + .75 * wr) * (1 - (.30 * (1 - fold)) * deep) * (.75 + .5 * pore) * (.30 + .70 * deep); shell_ = np.clip(1 - np.hypot(lx, lz), 0, 1)
    lit = np.exp(-np.clip(s - 1.2, 0, 90) / 4.2) * glow * (1 + 1.2 * burst); thr = np.exp(-np.clip(s, 0, 90) / 15.) * glow * (1 + burst); side = np.clip(m @ (hz2 * .85 + z0 * .35), 0, 1) ** 1.5; shell = .10 + .90 * np.clip(shell_ * 2.6, 0, 1) ** .8
    L = (skin * shell)[..., None] * (lit[..., None] * np.array([.50, .115, .014]) + thr[..., None] * np.array([.115, .020, .0026]) + np.array([.0030, .0026, .0028]) + (side * .007)[..., None] * np.array([.45, .7, 1.])); wet = np.exp(-((s - 1.1) / .75) ** 2); L += (wet * (.25 + .75 * wr) * .10)[..., None] * (np.array([1., .42, .10]) * glow + np.array([.10, .14, .2]))
    sh = 1 - .62 * np.exp(-np.clip(-du, 0, 90) / 7.) * (du < 0) - .28 * np.exp(-np.clip(-dl, 0, 90) / 4.) * (dl < 0); c_ = c_ * sh[..., None]                                    # the lid throws its shadow on the ball
    al = np.clip(s / .9 + .5, 0, 1)[..., None]; return c_ * (1 - al) + L * al, np.concatenate([al, np.clip(np.hypot(lx, lz) / .99, 0, 1)[..., None]], -1)
def tone(c):
    c = np.maximum(c, 0); l = c @ np.array([.2126, .7152, .0722]); c = c + np.clip(l - .75, 0, 3)[..., None] * np.array([0, .10, .16]); c = np.where(c > .55, .55 + .45 * (1 - np.exp(-(c - .55) / .45)), c); return c ** (1 / 2.2)
def redo(im, mask, t, fid):
    h, w = im.shape[:2]; o = im.astype("f4"); g = ST.start("gaze") + t; s = ST.state(g); wh = ST.where(g); M = TL.root_rot(s); hp, hr = TL.head_frame(s); hr = M @ hr; p, r, u, f, lens = ST.basis("gaze", t); r_ = np.random.default_rng(fid); K = w / 3840; loss = np.zeros((h, w), "f4")
    for k, (X, Y, Z, q) in enumerate(EY):
        P = wh + M @ (hp + TL.head_frame(s)[1] @ np.array([X, Y, Z])); d = P - p; zz = d @ f; kk = w * lens / 36; x, y, R = w / 2 + d @ r / zz * kk, h / 2 - d @ u / zz * kk, q / zz * kk
        x0, x1, y0, y1 = max(0, int(x - R - 16)), min(w, int(x + R + 17)), max(0, int(y - R - 16)), min(h, int(y + R + 17)); mk = mask[y0:y1, x0:x1].astype("f4") / 255
        if mk.max() <= 0: continue
        S = 3; ys, xs = np.mgrid[0:(y1 - y0) * S, 0:(x1 - x0) * S]; c = eye(k, t, x0 + (xs + .5) / S, y0 + (ys + .5) / S, (P, q, p, r, u, f, kk, hr, w, h), K); c, ex = c; ex = cv2.resize(ex.astype('f4'), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA); c = cv2.resize(np.minimum(c, 6).astype("f4"), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
        old = o[y0:y1, x0:x1, ::-1].copy(); ring = cv2.dilate((mk > .02).astype("u1"), np.ones((3, 3), "u1")); mk = np.clip(cv2.GaussianBlur(mk, (0, 0), .7 * K), 0, 1)
        pd = int(60 * K); Y0, Y1, X0, X1 = max(0, y0 - pd), min(h, y1 + pd), max(0, x0 - pd), min(w, x1 + pd); a_ = im[Y0:Y1, X0:X1, ::-1].astype('f4'); fr_ = (cv2.dilate(mask[Y0:Y1, X0:X1], np.ones((9, 9), 'u1')) < 3).astype('f4'); bl = lambda v: cv2.GaussianBlur(v, (0, 0), 20 * K); near = (bl(a_ * fr_[..., None]) / np.maximum(bl(fr_), 1e-3)[..., None])[y0 - Y0:y0 - Y0 + (y1 - y0), x0 - X0:x0 - X0 + (x1 - x0)]          # the socket right beside it
        al, rho = ex[..., :1], ex[..., 1:]; e_ = np.clip((rho - .52) / .46, 0, 1); e_ = e_ * e_ * (3 - 2 * e_)
        n = 255 * tone(c); veil = act(k, t)[2]; n = n + np.array([26., 9., 2.]) * veil * (1 - n / 255)                                       # the glow in the air in front of it stays
        n = n * (1 - al) + (n * (1 - .88 * e_) + near * (.20 + .66 * e_)) * al                                                 # the lid grows out of the socket and takes on its light
        l = n.mean(-1, keepdims=True) / 255; gr = cv2.GaussianBlur(r_.standard_normal((y1 - y0, x1 - x0)).astype("f4"), (0, 0), .52 * w / 1920); gr /= gr.std() * 2.6; n = n + gr[..., None] * .021 * 255 * (1 - .6 * l)
        yy, xx = np.mgrid[y0:y1, x0:x1]; dist = np.hypot(xx + .5 - x, yy + .5 - y); seam = np.clip((dist - R + 6 * K) / (2.5 * K), 0, 1) * np.clip((R + 8 * K - dist) / (3 * K), 0, 1) * cv2.GaussianBlur(cv2.dilate((mk > .3).astype('f4'), np.ones((9, 9), 'u1')), (0, 0), 1.2 * K); seam = (seam[..., None] * al)          # nothing of the old ball's edge may shine through
        new = old * (1 - mk[..., None]) + n * mk[..., None]; hole = 1 - np.clip(seam * 1.6, 0, 1); bb = lambda v, s_: cv2.GaussianBlur(v.astype('f4'), (0, 0), s_ * K).reshape(v.shape); fill = (bb(new * hole, 6) + 1e-3 * near) / (bb(hole, 6) + 1e-3); new = new * (1 - seam) + (fill + gr[..., None] * .021 * 255) * seam; o[y0:y1, x0:x1] = new[..., ::-1]; lum = lambda a: (np.clip(a, 0, 255) / 255.) ** 2.2 @ np.array([.55, .35, .10]); loss[y0:y1, x0:x1] += np.maximum(lum(old) - lum(n), 0) * (mk > .5) * mask[y0:y1, x0:x1] / 255
    return o, loss
def halo(o, loss, mask, K):
    """light that the lids now hold back no longer spills over the bone round the eye"""
    S = 4; a = cv2.resize(loss, None, fx=1 / S, fy=1 / S, interpolation=cv2.INTER_AREA); m = cv2.resize(mask.astype("f4") / 255, None, fx=1 / S, fy=1 / S, interpolation=cv2.INTER_AREA); b = lambda q: sum(g * cv2.GaussianBlur(q, (0, 0), s * K / S) for s, g in ((14, .4), (40, .35), (110, .25))); f = np.clip(b(a) / np.maximum(b(m), 2e-3) * .75, 0, .62); f = cv2.resize(f, (o.shape[1], o.shape[0]), interpolation=cv2.INTER_CUBIC); near = cv2.resize(np.clip(b(m) * 6, 0, 1), (o.shape[1], o.shape[0]), interpolation=cv2.INTER_CUBIC); k = (f * near * (1 - mask.astype("f4") / 255))[..., None]; warm = np.clip((o[..., 2:3] - o[..., 0:1] * 1.1) / 60, 0, 1); k = k * warm; o = o * (1 - k); o[..., 1:2] *= 1 - .42 * k; o[..., 0:1] *= 1 - .30 * k; return o
def one(a):
    f, md, out = a; cv2.setNumThreads(1); b = os.path.basename(f); fid = int(b[1:6]); t = fid / 24 + ST.T0 - ST.start("gaze"); im = cv2.imread(f); mask = cv2.imread(f"{md}/m{fid:05d}.png", 0); o, loss = redo(im, mask, t, fid); o = halo(o, loss, mask, im.shape[1] / 3840); cv2.imwrite(os.path.join(out, b), np.clip(np.rint(o), 0, 255).astype("u1")); return b
if __name__ == "__main__":
    a, md, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); want = {int(x) for x in sys.argv[4:]}; F = [f for f in sorted(glob.glob(a + "/f*_gaze.png")) if not want or int(os.path.basename(f)[1:6]) in want]
    with ProcessPoolExecutor(3) as ex: print("made", len(list(ex.map(one, [(f, md, out) for f in F]))))
