"""Stateless effects: every light, puff and streak is a closed-form function of time, so any frame renders alone."""
import numpy as np, math, functools, timeline as TL
V = TL.V_SHELL; UP = np.array([0, 0, 1.0]); G = 9.81; SHUT = .5 / TL.FPS; MAW = 3.0
h01 = lambda i, k: np.modf(np.abs(np.sin(np.asarray(i, float) * 12.9898 + k * 78.233) * 43758.5453))[0]
@functools.lru_cache(None)
def ev(shot):
    e = TL.volleys(shot)
    if not e: return None
    return dict(t0=np.array([a["t0"] for a in e]), t1=np.array([a["t1"] for a in e]), p=np.array([a["p"] for a in e]), d=np.array([a["d"] for a in e]), L=np.array([a["L"] for a in e]), pri=np.array([a["kind"] == "pri" for a in e]), hit=np.array([a["hit"] for a in e]))
@functools.lru_cache(None)
def sites():
    e = ev("volley"); i = np.flatnonzero(e["hit"] >= 0); r = np.random.default_rng(4); pts = (e["p"] + e["d"] * e["L"][:, None])[r.choice(i, 34, False)]; return np.concatenate([pts, [[-118, -885, 40], [128, -838, 60], [-205, -738, 120], [222, -678, 95]]])
class Acc:
    def __init__(s): s.L, s.P, s.S, s.R = [], [], [], []
    def light(s, p, c, I, soft=12):
        p = np.atleast_2d(p); I = np.broadcast_to(I, len(p)); s.L.append(np.column_stack([p, I[:, None] * np.array(c), np.full(len(p), soft)]))
    def puff(s, p, rad, dens, alb, temp=0, seed=0):
        p = np.atleast_2d(p); n = len(p); f = lambda v: np.broadcast_to(v, n); s.P.append(np.column_stack([p, f(rad), f(dens), np.broadcast_to(np.array(alb, float), (n, 3)), f(temp), f(seed)]))
    def streak(s, a, b, w, c): a, b = np.atleast_2d(a), np.atleast_2d(b); n = len(a); s.S.append(np.column_stack([a, b, np.broadcast_to(w, n), np.broadcast_to(np.array(c, float), (n, 3))]))
FIRE = (1.0, .37, .095)
# lightning: time, x, y, z, intensity, seed
BOLT = dict(still=[(1.5, 900, 2300, 760, 5e6, 1)], rise=[(1.7, -760, 1500, 740, 7e6, 2), (4.6, 620, 1100, 740, 7e6, 3)], ascend=[(1.6, -700, 900, 740, 5e6, 4), (3.7, 520, 1300, 760, 6e6, 5)], detail=[(1.25, -260, 900, 720, 6e6, 6)], open=[(4.1, 700, 1000, 740, 7e6, 7)], maw=[(1.5, 1200, 1500, 760, 6e6, 8)])
def compute(shot, t):
    A = Acc(); s = TL.state(shot, t); z = s["z"]; o = np.array([0, 0, z]); fl = 1 + .10 * math.sin(t * 31) + .07 * math.sin(t * 47)
    if z > -40: A.light(o + [0, -14, 22], FIRE, 1.6e5 * s["core"] * fl * (.25 + .75 * s["ribs"]), 26)
    if s["eyes"] > 0: hp, hr = TL.head_frame(s); M = TL.root_rot(s); A.light(o + M @ (hp + hr @ np.array([0, -62, 14.])), (1, .20, .03), 2.2e3 * s["eyes"], 14)
    E = ev(shot)
    if E is not None:
        tau = t - E["t0"]; q = E["pri"]; m = (tau >= 0) & (tau < .10)
        for sel, I, r, tp in ((m & q, 9.0e4, 19, 2.3), (m & ~q, 1.1e4, 7.5, 1.9)):
            if sel.any(): k = tau[sel] / .10; p, d = E["p"][sel], E["d"][sel]; A.light(p + d * 10, FIRE, I * (1 - k)**.7, 14); A.puff(p + d * (r * (.7 + 1.5 * k))[:, None], r * (.75 + .5 * k), .30 * (1 - .5 * k), (.5, .45, .4), tp * (1 - .55 * k), h01(np.flatnonzero(sel), 1) * 9); A.streak(p, p + d * (r * 2.6), r * .20, np.array([30, 14, 4.5]) * .8)
        sel = (tau > .03) & (tau < 2.6) & q
        if sel.any(): k = tau[sel]; i = np.flatnonzero(sel); A.puff(E["p"][sel] + E["d"][sel] * (14 + 48 * (1 - np.exp(-k * 3)))[:, None] + UP * (5 * k)[:, None], 11 + 24 * k**.6, .085 * (1 - k / 2.6)**1.4, (.17, .165, .17), .6 * np.exp(-k * 13), h01(i, 2) * 9)
        fly = (t > E["t0"]) & (t < E["t1"])
        for sel, w, c in ((fly & q, .80, (34, 12.0, 3.2)), (fly & ~q, .40, (19, 6.0, 1.3))):
            if sel.any(): x = V * tau[sel]; p, d = E["p"][sel], E["d"][sel]; A.streak(p + d * np.maximum(x - V * SHUT * 7.5, 0)[:, None], p + d * x[:, None], w, c); A.R.append(np.column_stack([p + d * np.maximum(x - 26, 0)[:, None], p + d * x[:, None]]))
        a = t - E["t1"]; X = E["p"] + E["d"] * E["L"][:, None]; sea = E["hit"] < 0
        for sel, H, r0, n, life in ((sea & q, 82, 10.5, 3, 3.0), (sea & ~q, 28, 4.6, 1, 1.6)):
            sel = sel & (a > 0) & (a < life)
            if sel.any():
                k = a[sel] / life; i = np.flatnonzero(sel); top = H * (.7 + .6 * h01(i, 3)) * np.clip(1 - ((k - .36) / .40)**2, 0, 1)
                for j in range(n): A.puff(X[sel] + UP * (top * (j + .55) / n + 1)[:, None], (r0 * (1.25 - .22 * j)) * (.55 + 1.5 * k**.55), .17 * (1 - k)**1.2, (.80, .84, .86), 0, h01(i, 4 + j) * 9)
        sel = sea & q & (a > 0) & (a < .10)
        if sel.any(): A.light(X[sel] + UP * 8, FIRE, 3.5e4 * (1 - a[sel] / .1), 12); A.puff(X[sel] + UP * 6, 13, .3, (.6, .5, .4), 2.2 * (1 - a[sel] / .1), 3)
        sel = ~sea & (a > 0) & (a < .42)
        if sel.any(): k = a[sel] / .42; b = np.where(q[sel], 1, .5); i = np.flatnonzero(sel); A.puff(X[sel] - E["d"][sel] * (8 * k + 3)[:, None] + UP * (9 * k)[:, None], b * (13 + 25 * k**.5), .24 * (1 - k * .6), (.35, .31, .28), 2.7 * (1 - k)**.8, h01(i, 5) * 9); A.light(X[sel] - E["d"][sel] * 9, FIRE, 8e4 * b * (1 - k)**2, 13)
        sel = ~sea & (a > .1) & (a < 3.6)
        if sel.any(): k = a[sel] / 3.6; b = np.where(q[sel], 1, .55); i = np.flatnonzero(sel); A.puff(X[sel] - E["d"][sel] * (12 + 26 * k**.5)[:, None] + UP * (22 * k - 14 * k * k)[:, None], b * (11 + 26 * k**.55), .075 * (1 - k)**1.2, (.33, .30, .27), 0, h01(i, 6) * 9)
        sel = ~sea & (a > 0) & (a < 1.3); i = np.flatnonzero(sel)
        for j in range(7):
            if len(i): v = np.stack([h01(i, 20 + j) - .5, h01(i, 30 + j) - .5, h01(i, 40 + j) * .9], -1) * 74 - E["d"][i] * 22; k = a[i][:, None]; P = X[i] + v * k - UP * (G * 1.3 * k * k); A.streak(P - (v - UP * 2.6 * G * k) * SHUT, P, .22, np.array([14, 5.5, 1.5]) * 1.0)
    if shot in ("still", "rise", "ascend"):
        cross = math.exp(-((z + 60) / 190)**2); i = np.arange(70); ph = np.modf(t * .33 + h01(i, 1))[0]; al = h01(i, 2) * 6.283; R = 48 + 46 * h01(i, 3) + 60 * ph; vis = TL.ss(2.4, 4, t) if shot == "still" else 1.0
        A.puff(np.stack([R * np.cos(al), R * np.sin(al), 4 + 24 * ph], -1), 15 + 34 * ph, .050 * cross * vis * np.sin(np.pi * ph), (.80, .84, .86), 0, h01(i, 4) * 9)
        F = TL.feathers(s); B = np.array([f[0] for f in F]) + o; D = np.array([f[1] for f in F]); Ln = np.array([f[2] for f in F]); wet = {"still": 1, "rise": 1 - .3 * TL.ss(4, 7, t), "ascend": .75 - .4 * TL.ss(1, 5, t)}[shot]
        for j in range(16):
            i = np.arange(len(F)) * 17 + j; ph = np.modf(t / 2.7 + h01(i, 7))[0]; k = ph * 2.7; p0 = B + D * (Ln * h01(i, 8))[:, None] + np.stack([h01(i, 9) - .5, h01(i, 10) - .5, 0 * k], -1) * 7; P = p0 - UP * (.5 * G * k * k)[:, None]; v = G * k; ok = (P[:, 2] > 0) & (h01(i, 11) < wet) & (p0[:, 2] > 2); A.streak((P + UP * (v * .045 + .8)[:, None])[ok], P[ok], .26, np.array([1.0, .80, .62]) * 1.1)
        i = np.arange(60); ph = np.modf(t / 3.4 + h01(i, 12))[0]; f = (h01(i, 13) * len(F)).astype(int); p0 = B[f] + D[f] * (Ln[f] * .9)[:, None]; P = p0 - UP * (.5 * G * .55 * (ph * 3.4)**2)[:, None]; ok = (P[:, 2] > 0) & (p0[:, 2] > 5); A.puff(P[ok], (5 + 12 * ph)[ok], (.030 * wet * np.sin(np.pi * ph))[ok], (.80, .84, .86), 0, (h01(i, 14) * 9)[ok])
    if shot in ("after", "under", "maw"):
        X = sites(); n = len(X); 
        for j in range(9):
            i = np.arange(n) * 9 + j; ph = np.modf(t * .055 + j / 9 + h01(np.arange(n), 15))[0]; A.puff(X + np.stack([26 * ph + 10 * np.sin(i), 60 * ph**1.2 + 0 * i, 150 * ph + 5], -1), 9 + 40 * ph, .030 * (1 - ph)**1.1 * np.clip(ph * 9, 0, 1), (.10, .095, .09), 0, h01(i, 16) * 9)
        for j in range(3): i = np.arange(n) * 3 + j; ph = np.modf(t * 1.3 + h01(i, 17))[0]; A.puff(X + np.stack([4 * np.sin(i * 2.), 0 * i, 13 * ph + 1], -1), 8.5 * (1.05 - .5 * ph), .22, (.3, .25, .2), 1.75 * (1 - .75 * ph), h01(i, 18) * 9)
        A.light(X[::3] + UP * 12, FIRE, 2.6e4 * (1 + .35 * np.sin(t * 13 + np.arange(len(X[::3])) * 2)), 14)
        i = np.arange(520); ph = np.modf(t * .16 + h01(i, 19))[0]; P = np.stack([(h01(i, 20) - .5) * 900 + 40 * ph + 6 * np.sin(t * 2 + i), -1080 + 760 * h01(i, 21) + 40 * ph, 190 * ph * (.4 + h01(i, 22)) + 3], -1); A.streak(P, P + np.array([.7, .5, .9]), .16, np.array([9, 3.4, .9]) * 1.0) if shot == "after" else None
    if shot in ("under", "maw", "after"):
        for (i0, t0) in ((0, 1.2), (3, 2.2)):
            b = TL.CITY[i0]; a = t - t0 if shot == "under" else t + 6; 
            if a > 0: i = np.arange(64) + 99 * i0; al = h01(i, 23) * 6.283; k = np.clip(a / (2.2 + 9 * h01(i, 24)), 0, 1); R = (b["w"] * .5 + (70 if shot == "under" else 120) * k**.6 * h01(i, 25)); top = b["h"] * h01(i, 26) if shot == "under" else 30; A.puff(np.stack([b["x"] + R * np.cos(al), b["y"] + R * np.sin(al), top * np.exp(-a * .35) + 6 + 26 * k], -1), 13 + 30 * k**.6, .060 * np.clip(a * 3, 0, 1) * (1 - .75 * k), (.34, .31, .28), 0, h01(i, 27) * 9)
    if shot == "maw":
        p, d = [a[0] for a in TL.muzzles(shot, t)["throat"]]; c = s["charge"]; a = t - MAW
        if a < 0:
            A.light(p + d * 8, (1, .56, .24), 5.5e5 * c**2 * fl, 16); A.puff(p + d * 5, 5 + 15 * c, .22 * c, (.6, .5, .4), 3.0 * c, t * .6); i = np.arange(420); ph = np.modf(t * (.55 + .5 * h01(i, 28)) + h01(i, 29))[0]; u = np.stack([h01(i, 30) - .5, h01(i, 31) - .8, h01(i, 32) - .5], -1); u /= np.linalg.norm(u, axis=1)[:, None]; R = 190 * (1 - ph)**1.6 + 6; f = lambda R: p + u * R[:, None]; A.streak(f(R + 9 * (1 - ph) + 1.5), f(R), .42, np.array([24, 11, 3.6]) * c * np.clip(ph * 3, 0, 1)[:, None])
        else:
            e = p + d * (p[2] / max(-d[2], .05)); g = math.exp(-a * 4.2); A.light(p + d * 30, (1, .66, .36), 4.5e6 * g, 30); A.light([e * .6 + p * .4 + [0, 0, 60]], (1, .60, .28), 1.1e7 * (math.exp(-max(a - .25, 0) * 1.0) if a > .18 else 0), 120)
            if a < .8: k = min(1, a / .10 + .12); [A.streak(p, p + (e - p) * k, w * (.25 + math.exp(-a * 4)), np.array(c_) * math.exp(-a * 5)) for w, c_ in ((15, (60, 28, 10)), (6, (420, 260, 140)))]
            A.puff(p + d * np.linspace(5, 120, 12)[:, None], 17 + 24 * a**.5, .16 * math.exp(-a * 1.5), (.45, .42, .40), 3.0 * math.exp(-a * 5), np.arange(12) * .7); x = np.cross(d, UP); x /= np.linalg.norm(x); y = np.cross(x, d)
            for j, L in enumerate((50, 190, 400)):
                b = a - L / 2200
                if b > 0: n = 74; al = np.arange(n) / n * 6.283 + j + .12 * (h01(np.arange(n), 60 + j) - .5); R = (26 + 250 * (1 - math.exp(-b * 1.5))) * (1 - .1 * j); R = R * (.90 + .22 * h01(np.arange(n), 50 + j))[:, None]; A.puff(p + d * (L + 40 * b) + (np.cos(al)[:, None] * x + np.sin(al)[:, None] * y) * R, (8 + 24 * b**.6) * (.6 + .9 * h01(np.arange(n), 70 + j)), .012 * math.exp(-b * 1.9) * (.3 + h01(np.arange(n), 80 + j)), (.62, .66, .70), 0, h01(np.arange(n), 33 + j) * 9)
            R = 360 * a + 20; n = 110; al = np.arange(n) / n * 6.283 + h01(np.arange(n), 40) * .05; A.puff(np.stack([R * np.cos(al), R * np.sin(al), 0 * al + 12], -1), 16 + 26 * a**.6, .034 * math.exp(-R / 900), (.80, .84, .86), 0, h01(np.arange(n), 41) * 9)
            i = np.arange(360); v = d * (90 + 260 * h01(i, 42))[:, None] + (np.stack([h01(i, 43), h01(i, 44), h01(i, 45)], -1) - .5) * 210; P = p + v * a * math.exp(-a * .3) - UP * (G * a * a); A.streak(P - v * SHUT, P, .5 * math.exp(-a * .5), np.array([26, 11, 3]) * math.exp(-a * 1.1))
    for t1, px, py, pz, I, sd in BOLT.get(shot, ()):
        a = t - t1
        if 0 <= a < .55:
            g = I * (math.exp(-a * 16) + .75 * math.exp(-((a - .16) / .035)**2) + .35 * math.exp(-((a - .30) / .05)**2)); A.light([px, py, pz], (.62, .78, 1.0), g, 130); r = np.random.default_rng(sd); n = 34; u = np.linspace(0, 1, n)[:, None]; q = np.array([px, py, pz + 60.]) * (1 - u) + np.array([px + r.uniform(-260, 260), py, 0.]) * u; q[:, :2] += np.cumsum(r.normal(0, 15, (n, 2)), 0) * (1 - u) ** .3; A.streak(q[:-1], q[1:], 1.7, np.array([55, 70, 96]) * g / I)
            for b in range(5): j = int(r.integers(5, 24)); m = 11; w = np.linspace(0, 1, m)[:, None]; e = q[j] + w * np.array([r.uniform(-240, 240), r.uniform(-60, 60), -r.uniform(80, 220)]) + np.cumsum(r.normal(0, 9, (m, 3)), 0); A.streak(e[:-1], e[1:], .8, np.array([20, 26, 36]) * g / I)
    cat = lambda x, n: np.concatenate(x) if x else np.zeros((0, n)); return cat(A.L, 7), cat(A.P, 10), cat(A.S, 10), cat(A.R, 6)
def merge_lights(L, n, cam=None):
    """cluster many small flashes into n lights that preserve energy and centroid"""
    if len(L) <= n: return L
    I = L[:, 3:6].sum(1); keep = np.argsort(-I)[:n]; C = L[keep].copy(); k = np.argmin(np.linalg.norm(L[:, None, :3] - C[None, :, :3], axis=-1), 1); out = np.zeros((n, 7))
    for j in range(n): m = k == j; w = I[m] / I[m].sum(); out[j, :3] = (L[m, :3] * w[:, None]).sum(0); out[j, 3:6] = L[m, 3:6].sum(0); out[j, 6] = 14 + np.sqrt((w * np.sum((L[m, :3] - out[j, :3])**2, 1)).sum()) * .5
    return out
def cull(P, cam, n=1500):
    p, r, u, f, lens = cam; q = P[:, :3] - p; z = q @ f; tx = 18 / lens; d = np.maximum(np.linalg.norm(q, axis=1), 1); ok = (z > -P[:, 3]) & (np.abs(q @ r) < np.maximum(z, 0) * tx * 1.05 + P[:, 3] * 1.3) & (np.abs(q @ u) < np.maximum(z, 0) * tx * .46 + P[:, 3] * 1.3) & (P[:, 4] > 1e-4); P, d = P[ok], d[ok]; return P[np.argsort(-P[:, 3] / d * np.sqrt(P[:, 4]))[:n]]
def project(S, cam, w, h):
    p, r, u, f, lens = cam; tx = 18 / lens; k = w / 2 / tx; a, b = S[:, :3] - p, S[:, 3:6] - p; za, zb = a @ f, b @ f; ok = (za > 2) & (zb > 2); a, b, za, zb, S = a[ok], b[ok], za[ok], zb[ok], S[ok]; X = lambda q, z: (w / 2 + (q @ r) / z * k, h / 2 - (q @ u) / z * k); (x0, y0), (x1, y1) = X(a, za), X(b, zb); zm = (za + zb) / 2; T = np.exp(-zm / 5200)[:, None]
    ok = (np.maximum(x0, x1) > -20) & (np.minimum(x0, x1) < w + 20) & (np.maximum(y0, y1) > -20) & (np.minimum(y0, y1) < h + 20); return np.column_stack([x0, y0, x1, y1, S[:, 6] / zm * k, np.minimum(za, zb), S[:, 7:10] * T])[ok]
