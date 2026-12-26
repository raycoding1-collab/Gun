"""Every effect as a closed-form function of story time, so any frame renders alone and picture and sound share one list of events."""
import numpy as np, math, story as ST, look as LK, timeline as TL
from fx import Acc, h01, merge_lights, cull
AIR = np.array([1, 1, 1, .13, .13, .13, 1.]); AIR_ = dict(run=.028, side=.022, volley=.030, wide=.085, tower=.045, dust=.36, found=.19, end=.18); air = lambda shot: np.array([1, 1, 1] + [AIR_.get(shot, .13)] * 3 + [1.])
EMIT = None                                                                  # points on the creature's skin, set by the renderer
UP = np.array([0, 0, 1.]); GR = 9.81; FIRE = (1., .40, .11); D = ST.DECK; ss = ST.ss; DUST = np.array([.33, .30, .27]); WIND = np.array([.9, -.5, .25])
S_ = ST.start; HIT = ST.hits(); HA = np.array(HIT); V0 = S_("volley"); TW = S_("tower")
FIRES = [(HA[i, 0] + .15, HA[i, 1] * 1.05, HA[i, 2], min(HA[i, 3], 9.) * (abs(HA[i, 1]) > 12), HA[i, 4]) for i in range(len(HA)) if i % 3 == 0 and HA[i, 4] > 2.9] + [(V0 + .6 + .35 * k, x, y, z, s) for k, (x, y, z, s) in enumerate(((-5.5, -101, 0, 4.2), (7.5, -93, 0, 5.0), (-23, -6, 0, 7), (30, -9, 2, 8), (-60, 6, 0, 6), (58, -30, 14, 9), (-40, -40, 12, 8), (11, -34, 0, 4), (-12, -52, 0, 4)))]
# the tower: hinged at its base, real pendulum speed, then broken in the air
FALL = dict(x=21., y=-204., w=26., d=28., h=118., th0=.30, om0=.20)
_n = 2400; _th = np.zeros(_n); _om = FALL["om0"]; _th[0] = FALL["th0"]
for _i in range(1, _n): _om += 1.5 * GR / FALL["h"] * math.sin(_th[_i - 1]) / 200; _th[_i] = _th[_i - 1] + _om / 200
theta = lambda t: float(np.interp(t, np.arange(_n) / 200, np.minimum(_th, 1.52))); T_HIT = float(np.interp(1.10, _th, np.arange(_n) / 200))   # when the upper part reaches the roofs across the street
def chunk_pose(c, t):
    """c = dict(p=centre (3), s=height along tower, tb=break time, v=extra velocity, w=spin axis*rate, r=half size). returns centre, angle about Y, spin vector"""
    if t <= 0: th = FALL["th0"] * ss(-1.2, 0, t) if t > -1.2 else 0.
    lag = .16 * (c["s"] / FALL["h"]) ** 2; f = lambda q: theta(max(q - lag, 0)) if q > 0 else (FALL["th0"] * ss(-1.2, 0, q)); piv = np.array([FALL["x"], c["p"][1], D])
    def at(q): a = f(q); r = c["p"] - piv; return piv + np.array([r[0] * math.cos(a) - r[2] * math.sin(a), 0, r[2] * math.cos(a) + r[0] * math.sin(a)]), a
    if t <= c["tb"]: p, a = at(t); return p, a, np.zeros(3)
    p, a = at(c["tb"]); q0, _ = at(c["tb"] - .02); v = (p - q0) / .02 * .92 + c["v"]; q = t - c["tb"]; zf = D + c["r"] * c["pile"]; zq = p[2] + v[2] * q - .5 * GR * q * q
    if zq < zf: ql = (v[2] + math.sqrt(max(v[2]**2 + 2 * GR * (p[2] - zf), 0))) / GR; sl = 1 - math.exp(-(q - ql) * 5); return p + np.array([v[0], v[1], 0]) * (ql + .10 * sl) * [1, 1, 0] + np.array([0, 0, zf - p[2]]), a, c["w"] * (ql + .06 * sl)
    return p + v * q - .5 * GR * q * q * UP, a, c["w"] * q
OUTL = {}
def outline(c, al):
    """how far from its middle the creature breaks the surface, at story time c in direction al: a table made once, smooth in time, so a burst of water stays where it was thrown up"""
    if not OUTL:
        from scipy.ndimage import gaussian_filter
        cs = np.arange(19., 49., .25); an = np.linspace(-np.pi, np.pi, 25); G_ = np.full((len(cs), 25), 17.)
        for n, q in enumerate(cs):
            s = ST.state(q); w = ST.where(q); F = TL.feathers(s); b, d, l = (np.array([f[k] for f in F]) for k in (0, 1, 2)); p = np.concatenate([EMIT] + [b + d * (l * k)[:, None] for k in np.linspace(0, 1, 14)]); p = p[np.abs(p[:, 2] + w[2] - 6) < 15]
            if len(p) > 12:
                ea, er = np.arctan2(p[:, 1], p[:, 0]), np.hypot(p[:, 0], p[:, 1])
                for m in range(25):
                    k = np.abs((ea - an[m] + np.pi) % (2 * np.pi) - np.pi) < .30
                    if k.any(): G_[n, m] = np.percentile(er[k], 92)
        G_ = gaussian_filter(G_, (1.6, .6), mode=("nearest", "wrap")); G_[:, -1] = G_[:, 0]; OUTL.update(c=cs, a=an, g=G_)
    x = np.clip((c - OUTL["c"][0]) / .25, 0, len(OUTL["c"]) - 1.001); y = np.clip((al + np.pi) / (2 * np.pi) * 24, 0, 23.999); i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; g = OUTL["g"]; return (g[i, j] * (1 - v) + g[i, j + 1] * v) * (1 - u) + (g[i + 1, j] * (1 - v) + g[i + 1, j + 1] * v) * u
def compute_(shot, t):
    A = Acc(); g, c = S_(shot) + t, ST.clock(shot, t); L = LK.look(shot, t); day = 1 - L["dark"]; s = ST.state(c); w = ST.where(c); o = np.array([w[0], w[1], 0.]) + UP * w[2]; W = np.array([.80, .84, .87]); sky = np.asarray(L["am"]); sunl = np.asarray(L["sunc"]); fl = 1 + .10 * math.sin(g * 31) + .07 * math.sin(g * 47)
    if s["core"] > .4 and w[2] > 60: A.light(o + [0, -14, 22], FIRE, 1.5e5 * (.4 if shot == "tower" else 1) * (s["core"] - .3) * fl * (.3 + .7 * s["ribs"]), 26)
    # ---- water: it comes up carrying the sea with it
    if 20.5 < c < 47 and w[2] > -260:
        cross = ss(20.8, 23, c) * (1 - ss(33, 43, c)); i = np.arange(80); ph = np.modf(c * .30 + h01(i, 1))[0]; al = h01(i, 2) * 6.283; R = 40 + 58 * h01(i, 3) + 58 * ph; A.puff(np.stack([w[0] + R * np.cos(al), w[1] + R * np.sin(al), 3 + 26 * ph], -1), 13 + 34 * ph, .017 * cross * np.sin(np.pi * ph) * (.35 + 1.3 * h01(i, 6)), W, 0, h01(i, 4) * 9)
        # white water: bursts along the outline of whatever is breaking the surface now, thrown up and falling back at true speed
        if EMIT is not None:
            i = np.arange(210); T_ = 3.0 + 2.4 * h01(i, 201); u_ = c / T_ + h01(i, 202); ph = np.modf(u_)[0]; id_ = i * 131 + np.floor(u_).astype(int); a_ = ph * T_; big = h01(id_, 203) ** 1.7; v_ = 11 + 21 * big + 3 * h01(id_, 204); z_ = v_ * a_ - .5 * GR * .82 * a_ ** 2; al = -np.pi + 2 * np.pi * h01(id_, 205); R = outline(c - a_, al) * (.94 + .20 * h01(id_, 206)) + (1.5 + 6 * h01(id_, 207)) * a_; ok = z_ > -4
            A.puff(np.stack([w[0] + R * np.cos(al), w[1] + R * np.sin(al), np.maximum(z_, .5)], -1)[ok], ((4.6 + 7.5 * big) * (1 + .42 * a_))[ok], (.62 * cross * np.minimum(ph * 12, 1) * (1 - ph) ** 1.1 / (1 + .75 * a_))[ok], (np.array([.90, .92, .94]) * np.minimum((.56 + .75 * h01(id_, 209) ** 1.4) * (.74 + .36 * np.clip(z_ / 30, 0, 1)), 1.05)[:, None])[ok], 0, (h01(id_, 208) * 9)[ok])
        F = TL.feathers(s); B = np.array([f[0] for f in F]) + o; Dn = np.array([f[1] for f in F]); Ln = np.array([f[2] for f in F]); wet = max(1 - max(c - 27, 0) / 16, .06); n = 460; k = np.arange(n); f = (h01(k, 13) * len(F)).astype(int); along = h01(k, 14) ** .6; q0 = o + EMIT[(h01(k, 13) * len(EMIT)).astype(int)] if EMIT is not None else B[f] + Dn[f] * (Ln[f] * along)[:, None] + np.stack([h01(k, 15) - .5, h01(k, 16) - .5, 0 * k], -1) * 5; hv = h01(k, 17) ** 3
        for j in range(17):                                                  # one falling sheet, cut into pieces that stretch, thin and tear
            a = j * .23 + .23 * np.modf(c / .23 + h01(k, 18))[0]; b = a + .20; z = lambda q: q0[:, 2] + (ST.RISE * .6) * 0 - .5 * GR * q * q / (1 + q * .22); p0, p1 = q0.copy(), q0.copy(); dx = (h01(k * 31 + np.floor(c / .23 + h01(k, 18)).astype(int) - j, 19) - .5); p0[:, 2], p1[:, 2] = z(a), z(b); p0[:, 0] += dx * a * 1.2; p1[:, 0] += dx * b * 1.2; tear = h01(k * 17 + np.floor(c / .23 + h01(k, 18)).astype(int) - j, 20) < (.95 - .10 * a) * wet * (.35 + .9 * hv); ok = tear & (p1[:, 2] > 0) & (q0[:, 2] > 3)
            if ok.any(): br = (.20 + 1.1 * hv[ok]) * (1 - a[ok] / 4.4) * (1 - .93 * ss(5.4, 6.5, t) if shot == "ascent" else 1); col = (sky * .30 + sky.mean() * .45 + sunl * .12) * .85; rw = (.16 + .55 * hv[ok]) * (1 + .5 * a[ok]); rn = np.minimum(rw, .0007 * np.linalg.norm((p0[ok] + p1[ok]) / 2 - ST.basis(shot, t)[0], axis=1)) if shot == "ascent" else rw; A.streak(p0[ok], p1[ok], rn, col[None] * (br * np.sqrt(rn / rw))[:, None])
        k2 = np.arange(70); ph = np.modf(c / 3.3 + h01(k2, 12))[0]; f = (h01(k2, 21) * len(F)).astype(int); p0 = B[f] + Dn[f] * (Ln[f] * .9)[:, None]; P = p0 - UP * (.5 * GR * .5 * (ph * 3.3)**2)[:, None]; ok = (P[:, 2] > 0) & (p0[:, 2] > 5); A.puff(P[ok], (5 + 15 * ph)[ok], (.032 * wet * np.sin(np.pi * ph))[ok], W, 0, (h01(k2, 14) * 9)[ok])
    if shot in ("city", "over", "shadow"):                                                        # chimneys and laundries at work, lit from behind by the sun
        for j, (x, y, z, w) in enumerate(((-22, -52, 21.5, 1.), (30, -68, 24.5, .8), (-57, -36, 22.5, 1.3), (70, -40, 21.5, 1.1), (27, -114, 29, .55), (-30, -122, 28, .5), (96, -34, 24, 1.2))):
            k = np.arange(16) + 40 * j; T_ = 7.5; ph = np.modf(g / T_ + h01(k, 120))[0]; age = ph * T_; A.puff(np.stack([x + 2.1 * age + .35 * age * np.sin(k + .7 * g), y - .5 * age + .3 * age * (h01(k, 121) - .5), D + z + 2.3 * age ** .8], -1), w * (.8 + 1.05 * age ** .8), .16 / w * np.minimum(ph * 14, 1) * (1 - ph) ** 1.6, (.86, .86, .87), 0, h01(k, 122) * 9)
    if shot == "wide": wide(A, g, t, s, o, sky); return pack(A)
    if shot == "ascent":                                                     # spray and low cloud that the camera climbs through
        r = np.random.default_rng(3)
        for q in np.linspace(1.2, 7.8, 17): p, R_, U_, F_, _ = ST.basis(shot, q); s_ = r.uniform(6, 15); A.puff(p + F_ * r.uniform(9, 34) + R_ * r.uniform(-13, 13) + UP * r.uniform(-2, 16), s_, r.uniform(.020, .055) * (1 - .72 * ss(3.8, 4.8, q)), W, 0, r.uniform(0, 9))
        for q in np.linspace(3.6, 6.4, 7): p = ST.basis(shot, q)[0]; A.puff(p + np.array([r.uniform(-34, 34), r.uniform(0, 60), r.uniform(5, 18)]), r.uniform(18, 34), r.uniform(.005, .010), W, 0, r.uniform(0, 9))
        k = np.arange(240); p, R_, U_, F_, _ = ST.basis(shot, t); vel = (ST.basis(shot, t + .02)[0] - ST.basis(shot, max(t - .02, 0))[0]) / .04; cell = np.array([24., 24., 24.]); q = np.stack([h01(k, 40), h01(k, 41), h01(k, 42)], -1) * cell - np.outer(np.full(240, t), [0, 0, 7.]); q = p + np.mod(q - p + cell / 2, cell) - cell / 2; rel = np.array([0, 0, -7.]) / 24 * .5; e = ss(.8, 2, t) * (1 - .6 * ss(5, 8, t)); nd = np.linalg.norm(np.cross(q - p, rel / np.linalg.norm(rel)), axis=1); A.streak(q, q + rel, np.minimum(.0022 + .0040 * h01(k, 43) ** 2, .0008 * nd), (np.full(3, sky.mean()) * .8 + sky * .5 + sunl * .1)[None] * ((.4 + h01(k, 44)) * np.clip((nd - .5) / 1.7, 0, 1))[:, None] * e)
    if shot == "blackout":                                                     # the lamps along the pier throw real pools of light on the deck, until they do not
        for sx, y0 in ((1, 8), (-1, 19)):
            for y in range(y0, 166, 22):
                last = (sx, y) == (1, 162); k = LK.last_lamp(g) if last else LK.lamps_at(g)
                if k > 0 and y > 40: A.light(np.array([sx * 3.8, y, D + 5.02]), np.array([1., .60, .27]), (150 if last else 95) * k, .5)
    if g < V0: 
        if shot in ("unfold", "gaze", "face", "hands"): k = np.arange(150); ph = np.modf(g / 5 + h01(k, 50))[0]; P = np.stack([-15 + 30 * h01(k, 51) + .8 * np.sin(g + k), -72 + 34 * h01(k, 52) - 3 * h01(k, 53), D + 13 - 14 * ph], -1); A.streak(P, P + UP * .03, .008, np.array([.12, .13, .14])[None] * (.4 + h01(k, 54))[:, None])
        return pack(A)
    # ---- the guns: a new handful of the 162 barrels fires on every frame
    if s["fire"]:
        F = TL.feathers(s); fr = int(g * 24); r = np.random.default_rng(fr); n = 44 if g - V0 < .5 else int(ST.lerp(12, 30, ss(V0 + 1.0, TW, g))); q_ = float(1 - ss(S_('found') - .2, S_('found') + 2.1, g)); n = int(round(n * q_)); q_ *= .10 if shot == 'found' else 1      # while the two find each other the guns fall silent one by one, as in the sound
        for age in range(4):
            rr = np.random.default_rng(fr - age); 
            if fr - age < int(V0 * 24): continue
            for i in rr.integers(0, len(F), n if age == 0 else n // 2): f = F[i]; m = f[0] + f[1] * f[2] + o; sz = 1.0 if f[5] == 0 else .55; k = age / 4; A.puff(m + f[1] * sz * 13 * (1 + 1.6 * k), sz * 12 * (.8 + .6 * k), .34 * (1 - .6 * k), (.4, .36, .33), 3.0 * (1 - k) ** 1.3, float(rr.uniform(0, 9))); A.light(m + f[1] * 10, FIRE, 1.1e5 * q_ * sz * (1 - k) ** 2, 16) if age < 2 else None; A.streak(m, m + f[1] * sz * 34, sz * 1.9, np.array([24, 11, 3.4]) * (age == 0)) if age == 0 else None
        k = np.arange(90); ph = np.modf(g / 6 + h01(k, 60))[0]; f = (h01(k, 61) * len(F)).astype(int); m = np.array([F[j][0] + F[j][1] * (F[j][2] + 14) for j in f]) + o; A.puff(m + UP * (26 * ph)[:, None] + WIND * (22 * ph)[:, None], 13 + 34 * ph, .024 * np.sin(np.pi * ph) * ss(V0 + .2, V0 + 3, g) * (1 - ss(S_('found') - .2, S_('found') + 2.1, g)), (.20, .19, .185), 0, h01(k, 62) * 9)
    # ---- impacts: flash, fireball, dust that rolls outward and up, sparks
    q = g - HA[:, 0]; on = np.flatnonzero((q >= 0) & (q < 8.5))
    for i in on:
        _, x, y, h, S = HA[i]; a = q[i]; wall = abs(x) > 12; X = np.array([math.copysign(15.6, x) if wall else x, y, D + (h if wall else 0) + .6]); nrm = np.array([-np.sign(x) * .8, 0, .35]) if wall else UP * .9; e = h01(i, 5)
        if a < .75: A.light(X + nrm * S * .8, FIRE, 5.5e3 * S * (.30 if shot == "side" else .62) * (.45 * math.exp(-a / .05) + .55 * math.exp(-a / .24)) * (1 - a / .75), 4)      # a hard edge, then the fireball's own slow fade: it glows, it does not blink
        if a < .60: u = a / .60; A.puff(X + nrm * S * (.3 + 1.5 * u ** .5), S * (.45 + 1.25 * u ** .45), .85 * (1 - u) ** .7 + .05, (.16, .13, .11), 2.5 * (1 - u) ** 1.25, e * 9)
        for j in range(7):
            th = 6.283 * h01(i * 7 + j, 6); up = h01(i * 7 + j, 7); d = np.array([math.cos(th), math.sin(th), .25 + 1.1 * up]); d = d * (1 if not wall else .8) + nrm * (.7 if wall else .2); R = S * (1.5 + 1.5 * h01(i * 7 + j, 8)) * (1 - math.exp(-a * (2.6 - up))); rad = S * (.55 + .85 * a ** .5) * (.7 + .6 * h01(i * 7 + j, 9)); P = X + d * R + WIND * .5 * a + UP * (.5 * a if up > .5 else -.12 * a * a * (h if wall else 0) * .3); P[2] = max(P[2], D + rad * .35); A.puff(P, rad, min(a / .06, 1) * .42 * math.exp(-a / 1.9) * (1 - ss(6.5, 8.5, a)), DUST * (.62 + .5 * h01(i * 7 + j, 10)), 0, h01(i * 7 + j, 11) * 9)
        if a < 1.5:
            k = np.arange(15) + i * 50; v = np.stack([h01(k, 20) - .5, h01(k, 21) - .5, h01(k, 22) * .9], -1) * (15 + 26 * h01(k, 25))[:, None] + nrm * 9; P = X + v * a * (1 - .16 * a) - UP * .5 * GR * a * a; ok = (P[:, 2] > D) & (h01(k, 23) * 1.5 > a); vv = v - UP * GR * a; A.streak((P - vv / 48)[ok], P[ok], .013, np.array([13, 4.6, 1.0])[None] * (1 - a / 1.6) * (.3 + h01(k, 24)[ok])[:, None])
        # shock ring: the street dust jumps as the front passes at 340 m/s
        if a < .5 and not wall: k = np.arange(16); th = k / 16 * 6.283 + e; R = 3 + 60 * a; A.puff(np.stack([x + R * np.cos(th), y + R * np.sin(th), np.full(16, D + .5)], -1), 1.6 + 3 * a, .16 * (1 - a / .5), DUST, 0, h01(k + i, 3) * 9)
    # ---- glass: fronts let go one after another down the street
    k = np.arange(1500); y = -14 - 250 * h01(k, 70); tb = V0 + .22 + np.abs(y + 40) / 150 + 1.2 * h01(k, 71) ** 3 + 7 * (h01(k, 72) > .55) * h01(k, 73); a = g - tb; z0 = 4.5 + 15 * h01(k, 74); sx = np.where(h01(k, 75) > .5, 1, -1); P = np.stack([sx * (15.7 - (1.5 + 4 * h01(k, 76)) * np.clip(a, 0, 3)), y + (h01(k, 77) - .5) * 2 * a, D + z0 + 1.5 * a - .5 * GR * a * a], -1); ok = (a > 0) & (P[:, 2] > D + .05); tw = np.abs(np.sin(g * (9 + 20 * h01(k, 78)) + k)) ** 6
    if ok.any(): lit = np.array([.30, .20, .12]) * (1.5 if s["fire"] else .3); A.streak(P[ok], P[ok] - UP * (GR * a[ok] / 48)[:, None], .005 + .013 * h01(k, 79)[ok] ** 2, lit[None] * (.05 + .85 * tw[ok])[:, None])
    # ---- fires that stay, with smoke that climbs and leans
    for j, (t0, x, y, h, S) in enumerate(FIRES):
        a = g - t0
        if a < 0: continue
        up = min(a / 1.2, 1); k = np.arange(5); ph = np.modf(g * (1.1 + .3 * h01(k + j * 9, 1)) + h01(k + j * 9, 2))[0]; X = np.array([math.copysign(15.3, x) if h > 0 else x, y, D + h]); A.puff(X + np.stack([(h01(k + j, 3) - .5) * S * .5, (h01(k + j, 4) - .5) * S * .5, S * (.15 + 1.0 * ph)], -1), S * (.36 - .16 * ph) * (.6 + .4 * up), .55 * up * (1 - ph) ** .6, (.3, .26, .22), 2.1 * (1 - .75 * ph) * up, h01(k + j, 5) * 9 + np.floor(g * 1.1 + h01(k + j * 9, 2)) * 1.7); A.light(X + UP * S * .6, FIRE, (60 if shot == "tower" and y > -121 else 260) * S * up * (1 + .25 * math.sin(g * 17 + j) + .16 * math.sin(g * 29 + 2 * j)), 2.5 + 1e-6 * (j + 1))   # the last digits of the radius carry the fire's number, so lamps() can keep it in one group
        n = 9; k = np.arange(n); T_ = 9.; ph = np.modf(g / T_ + h01(k + j * 13, 6))[0]; age = ph * T_; ok = age < a; A.puff((X + UP * S * 1.2 + WIND * (age ** 1.25)[:, None] * 1.0 + UP * (4.2 * age ** .85)[:, None])[ok], (S * (.45 + .20 * age))[ok], (.13 * np.sin(np.pi * np.minimum(ph * 1.6, 1) * .5 + .0) * (1 - ph) ** .8 * np.minimum(ph * 9, 1))[ok], (.085, .078, .072), 0, (h01(k + j * 13, 7) * 9)[ok])
    # ---- the throat gun: one round over their heads into the foot of the tower. everything turns white, then the tower starts to go
    q = g - TW - .10; TB = np.array([FALL["x"] - 2., FALL["y"] + 15., D + 15.])
    if shot == "tower" and -.05 < q < 9:
        m_ = o + np.array([0, -60, 88.]); dr = (TB - m_) / np.linalg.norm(TB - m_)
        if -.045 < q <= .045: s0 = np.linalg.norm(TB - m_) * np.clip((q + .045) / .09, 0, 1); A.streak(m_ + dr * max(s0 - 160, 0), m_ + dr * s0, 1.5, np.array([60, 30, 11.])); [A.light(m_ + dr * f, FIRE, 7e4, 14) for f in np.linspace(max(s0 - 150, 0), s0, 4)]
        if q > .02:
            a = q - .02
            if a < .5: A.light(TB + np.array([-9, 6, 4]), (1., .55, .22), 9e4 * (1 - a / .5)**2, 16)
            if a < 2.4:
                for j in range(9): u = a / 2.4; th = j * .7; d = np.array([math.cos(th) * .9, .45 + .5 * h01(j, 61), .30 + .75 * h01(j, 62)]); A.puff(TB + d * 21 * (1 - math.exp(-a * 3.2)) + UP * 4 * a, 5.5 + 9.5 * u**.5 * (.7 + .5 * h01(j, 63)), .34 * (1 - u)**.8 + .02, (.15, .12, .10), 2.7 * (1 - u)**1.5 * (.6 + .5 * h01(j, 64)), 3.1 * j)
            k = np.arange(26); th = 6.283 * h01(k, 65); R = 46 * (1 - math.exp(-a * 1.5)) * (.3 + .8 * h01(k, 66)); A.puff(np.stack([TB[0] + R * np.cos(th), TB[1] + R * np.sin(th) * .8, D + 3 + 16 * h01(k, 67) * (1 - math.exp(-a))], -1), (3.5 + 6 * a**.5) * (.7 + .6 * h01(k, 68)), .11 * math.exp(-a / 3.0), DUST * .8, 0, h01(k, 69) * 9)
            if a < 1.9: k = np.arange(120); v = np.stack([h01(k, 70) - .5, .15 + h01(k, 71), h01(k, 72) * 1.1], -1); v = v / np.linalg.norm(v, axis=1)[:, None] * (18 + 52 * h01(k, 73) ** 2)[:, None]; P = TB + v * a * (1 - .10 * a) - UP * .5 * GR * a * a; ok = (P[:, 2] > D) & (h01(k, 74) * 1.9 > a); vv = v - UP * GR * a; A.streak((P - vv / 48)[ok], P[ok], .035 + .05 * h01(k, 75)[ok], np.array([14, 4.6, .9])[None] * ((1 - a / 2) * (.2 + h01(k, 76)[ok]))[:, None])
    # ---- the tower: dust shed as it bends, then the wave that fills the street
    q = g - TW
    if shot in ("run", "volley"): A.P = [np.column_stack([p[:, :4], p[:, 4] * (1 - .80 * ss(10, 34, 1.) * 0 - .82 * np.clip((p[:, 2] - 22) / 25, 0, 1)), p[:, 5:]]) for p in A.P]      # the sky over the street stays open: it has to be seen
    if shot == "tower": A.P = [np.column_stack([p[:, :4], p[:, 4] * .16, p[:, 5:]]) for p in A.P]   # wind clears the avenue so the fall is seen
    if q > -.8 and q < 24:
        k = np.arange(70); s0 = 8 + 108 * h01(k, 30); tb = .2 + 2.6 * h01(k, 31); a = q - tb; ok = (a > 0) & (a < 5)
        if ok.any(): th = np.array([theta(max(x, 0)) for x in tb]); P = np.stack([FALL["x"] + 6 * h01(k, 32) - s0 * np.sin(th) + 0 * k, FALL["y"] + (h01(k, 33) - .5) * 28, D + s0 * np.cos(th)], -1) - UP * (1.4 * np.clip(a, 0, 5) ** 1.5)[:, None] - np.array([5., 0, 0]) * np.clip(a, 0, 2)[:, None]; A.puff(P[ok], (4 + 5.5 * np.clip(a, 0, 5) ** .7)[ok], (.20 * np.exp(-np.clip(a, 0, 9) / 2.2) * np.minimum(a * 4, 1))[ok], DUST * .85, 0, (h01(k, 34) * 9)[ok])
        a = q - T_HIT
        if a > 0:
            k = np.arange(230); dly = .5 * h01(k, 35); b = np.clip(a - dly, 0, None); sg = np.where(h01(k, 36) < .72, 1, -1); R = 118 * (1 - np.exp(-b * .62)) * (.35 + .70 * h01(k, 37) ** .6); rad = (4.5 + 7.5 * b ** .5) * (.6 + .7 * h01(k, 38)); P = np.stack([-13 + 26 * h01(k, 39) + .5 * b, FALL["y"] + (h01(k, 33) - .5) * 20 + sg * R, D + rad * .45 + (2 + 15 * h01(k, 45) ** 1.3) * (1 - np.exp(-b * 1.1))], -1); dn = .30 * np.exp(-b / 7.0) * np.minimum(b * 5, 1) * (1 - .55 * ss(S_("found"), S_("end") + 2, g)) * dict(tower=1., dust=.10, found=.07, end=.045 - .035 * ss(-.4, 2.2, t)).get(shot, 1.)
            if shot == "tower":                                                  # the front itself: a cliff of rolling dust, wall to wall, lit from inside by what burns in it
                dn = dn * 0; yf = -192 + 30 * a - 2.2 * a * a; H = 8 + 9.5 * a + 3.2 * a * a; k2 = np.arange(520); hz = h01(k2, 101) ** .85; ph = 6.283 * h01(k2, 102); hw = lambda q: 1 - .30 * np.sin(q * 3.1 + 1) * np.sin(q * 1.7)     # lobes, not a plane
                X = (h01(k2, 103) - .5) * 35; lob = 3.2 * np.sin(X * .36 + 1.3) + 2.0 * np.sin(X * .83 + hz * 5 + .8 * a); back = 13 * h01(k2, 104) ** 1.7; nose = -9 * ((hz - .30) / .70) ** 2 * np.sign(1) + 0.; roll = ph + (2.2 - .6 * hz) * a
                rr = (2.0 + 2.6 * h01(k2, 105) + 2.2 * hz) * (.75 + .16 * a); Pw = np.stack([X + .9 * np.sin(roll), yf + lob + nose - back - rr * .8 + 1.5 * np.cos(roll), D + rr * .35 + H * hz * hw(X * .1) + 1.5 * np.sin(roll)], -1); up_ = min(a * 3, 1); A.puff(Pw, rr, (.72 - .30 * hz) * up_ * (.6 + .6 * h01(k2, 106)), np.array([[.64, .56, .47]]) * (.45 + .75 * h01(k2, 107) ** 1.4)[:, None], 0, h01(k2, 108) * 9)
                A.light(np.array([-13.5, yf + 9, D + 3.5]), FIRE, 2.4e3 * up_ * fl, 2.); A.light(np.array([6.5, yf + 4.5, D + 2.2]), FIRE, 2.6e3 * up_ * (2 - fl), 1.6); A.light(np.array([-5.5, yf + 5.5, D + 1.8]), FIRE, 1.9e3 * up_ * fl, 1.4); A.light(np.array([1., yf - 3.5, D + .45 * H]), FIRE, 3.2e3 * up_ * fl, 2.); [A.puff(np.array([x_, yf + 3.2 + .4 * math.sin(5 * a + x_), D + z_ + .5 * math.sin(7 * a + 2 * x_)]), r_, .5 * up_, (.3, .24, .2), 1.5 * up_, x_ + math.floor(a * 9) * .3) for x_, z_, r_ in ((6.2, 1.2, 1.5), (7.6, 2.6, 1.2), (5., 2.2, 1.0), (-5.8, 1.0, 1.3), (-4.6, 2.0, .9), (.6, .8, .9), (11.5, 1.4, 1.2))]; A.light(np.array([-22., yf - 6, D + H + 16]), (.50, .68, 1.), 5.0e3 * up_, 5.)      # wreckage burning inside it
                k3 = np.arange(90); q3 = np.mod(a * (1.1 + .5 * h01(k3, 110)) + h01(k3, 111), 1.); Ps = np.stack([(h01(k3, 112) - .5) * 30, yf + 2 + 15 * q3 * (.4 + h01(k3, 113)), D + .3 + 9 * h01(k3, 114) * (1 + q3) * (1 - .55 * q3 ** 2)], -1); A.puff(Ps, .5 + 1.4 * q3 + .5 * h01(k3, 115), .16 * (1 - q3) * up_, DUST * .8, 0, h01(k3, 116) * 9)                 # what it pushes ahead along the ground
            C_ = ST.basis(shot, t)[0]; clear = np.linalg.norm(P - C_, axis=1) > rad * (0 if shot in ("tower", "dust") else .8); A.puff(P[clear], rad[clear], dn[clear], DUST * (.8 + .3 * h01(3, 1)), 0, (h01(k, 46) * 9)[clear])
    if shot in ("dust", "found", "end"):                                     # what hangs in the air around them
        C_, R_, U_, F_, _ = ST.basis(shot, t); r = np.random.default_rng(21); n = 46; X = np.array([0, -127., D]) + r.uniform(-1, 1, (n, 3)) * [11, 20, 0] + np.outer(np.ones(n), WIND * .35 * (g - S_("dust"))) + UP * r.uniform(.4, 5.5, n)[:, None]; dens = {"dust": .115 - .04 * ss(1, 4, t), "found": .070 - .035 * ss(0, 3.6, t), "end": .020}[shot]; rad = r.uniform(2.6, 6.0, n); A.puff(X, rad, dens * r.uniform(.35, 1.1, n), DUST * r.uniform(.8, 1.15), 0, r.uniform(0, 9, n))
        k = np.arange(170); P = np.stack([-9 + 18 * h01(k, 80) + .7 * np.sin(g * .9 + k), -136 + 24 * h01(k, 81) + .5 * np.sin(g * 1.3 + 2 * k), D + np.mod(7 * h01(k, 82) + (.35 + .5 * h01(k, 83)) * g, 7)], -1); v = np.stack([.7 * .9 * np.cos(g * .9 + k), .5 * 1.3 * np.cos(g * 1.3 + 2 * k), .35 + .5 * h01(k, 83)], -1); A.streak(P, P - v / 48, .005 + .007 * h01(k, 84) if shot == 'dust' else .0022 + .0105 * h01(k, 84) ** 2.4, np.array([9., 3.2, .7])[None] * ((.25 + .75 * np.sin(g * 5 * h01(k, 85) + k) ** 2) * (1 if shot == 'dust' else .05 + .85 * h01(k, 86) ** 2.6))[:, None])   # ash that still glows: most of it faint, a few bright
    if shot == "end": L_, P_, S_2 = pack(A); return L_, part(P_, t), S_2
    return pack(A)
# ---------------------------------------------------------------- the whole city under fire, for the wide shot
WD = S_("wide"); FAR = []; _r = np.random.default_rng(33)
for _j, _o in enumerate(_r.permutation(9)):
    _x, _dr, _t, _y = -640 + 1230 * _j / 8 + _r.uniform(-40, 40), _r.uniform(-.20, .20), WD + .85 + .16 * _o, -36.
    while _y > -1250: FAR.append((_t + (-36 - _y) / 265, _x + _dr * (-36 - _y) + _r.normal(0, 9), _y, _r.uniform(4, 85) if _r.random() < .45 else _r.uniform(3, 20), _r.uniform(14, 25) * (1.6 if _r.random() < .10 else 1))); _y -= 21 * _r.uniform(.7, 1.35)
FAR1 = np.array(sorted(FAR)); TOP = {}; _r = np.random.default_rng(71)
for n2_ in range(38):                                                         # the second wave: it walks along the waterfront towards us, and every blast is bigger than the last
    u2_ = n2_ / 37; x2_ = -110 + 720 * u2_ + _r.normal(0, 7); t2_ = WD + 2.80 + 2.1 * u2_ ** .92 + _r.uniform(-.05, .05); FAR.append((t2_, x2_, -37 - 16 * _r.random(), _r.uniform(2, 30), (13 + 12 * u2_) * (.75 + 1.1 * _r.random() ** 2.2)))
    if n2_ % 2: FAR.append((t2_ + .13, x2_ + _r.normal(0, 12), -95 - 70 * _r.random(), _r.uniform(28, 92), (15 + 13 * u2_) * (.7 + 1.0 * _r.random() ** 2)))
FAR = np.array(sorted(FAR))
def choose_towers(BLD):
    """tall blocks that a line of fire runs into; each gives way at its base and drops into its own dust"""
    for i, (o, b) in enumerate(BLD):
        if b["kind"] != "tower" or b["h"] < 62 or b["y"] < -760: continue
        d = np.hypot(FAR1[:, 1] - b["x"], (FAR1[:, 2] - b["y"]) * .6); k = int(np.argmin(d))
        if d[k] < 26: TOP[i] = (float(FAR1[k, 0]) + .15, b, float(np.sign(math.sin(b["x"] * 7 + b["y"]))))
def topple(i, g):
    """(lean angle, sideways direction, drop in metres) of building i"""
    t0, b, sd = TOP[i]; q = max(g - t0, 0); f = max(q - .35, 0); return min(.020 * q**2.2, .5), sd, .5 * 6.2 * f * f
def wide(A, g, t, s, o, sky):
    F = TL.feathers(s); M = np.array([f[0] + f[1] * f[2] for f in F]) + o; Fd = np.array([f[1] for f in F]); q = g - FAR[:, 0]; c0 = ST.basis("wide", t)[0]
    for i in np.flatnonzero((q >= 0) & (q < 6)):
        _, x, y, h, S = FAR[i]; a = q[i]; X = np.array([x, y, D + h]); e = h01(i, 5)
        if a < .22: A.light(X + UP * S, FIRE, 6.5e4 * (S / 13)**2 * (1 - a / .24), 14)
        if a < 1.15:
            u = a / 1.15
            for j in range(2): A.puff(X + UP * S * (.2 + (.9 + .5 * j) * u**.6) + np.array([h01(i, 6 + j) - .5, h01(i, 8 + j) - .5, 0]) * S * (.4 + 1.1 * u), S * (.55 + 1.05 * u**.5) * (1 - .25 * j), .16 * (1 - u)**.6 + .02, (.17, .14, .12), 2.7 * (1 - u)**1.2, e * 9 + j)
        A.puff(X + UP * (S * .4 + 9 * a**.8) + WIND * a * 1.6, S * (.75 + .85 * a**.55), .034 * min(a * 3, 1) * math.exp(-a / 4.5), DUST * (.5 + .3 * e), max(.42 - .16 * a, 0), e * 7 + 3)
        if a > .4: A.light(X + UP * 6, FIRE, (5200 if h01(i, 11) < .55 else 1500) * (S / 13) * (.8 + .2 * math.sin(g * 19 + i) + .1 * math.sin(g * 31 + 2 * i)), 10)
        if a > .5 and h01(i, 11) < .55:                                        # it goes on burning
            for j in range(2): ph = math.modf(g * (.9 + .3 * h01(i, 12 + j)) + j * .5 + e)[0]; A.puff(X + UP * S * (.10 + .85 * ph) + WIND * 2.4 * ph + np.array([h01(i, 14 + j) - .5, h01(i, 16 + j) - .5, 0]) * S * .7, S * (.34 + .26 * ph), .15 * ss(.5, 1.1, a) * math.sin(math.pi * min(ph * 1.15 + .1, 1)), (.16, .13, .11), 2.1 * (1 - ph)**.8, e * 5 + j * 3 + math.floor(g * .9 + j * .5 + e))
    fr = int(g * 24); r = np.random.default_rng(fr)                          # rounds in flight, each on its way to a blast that is about to happen
    nx = np.flatnonzero((q < 0) & (q > -1.35))
    for i in nx:
        T = FAR[i, 1:4] + [0, 0, D]; m = M[(i * 37) % len(M)]; L = np.linalg.norm(T - m); tf = L / 880; k = 1 + q[i] / tf
        if 0 < k < 1: P = m + (T - m) * k; v = (T - m) / L; e = h01(i, 21); A.streak(P - v * (14 + 16 * e), P + v * 4, .42 + .5 * h01(i, 22) ** 2, np.array([15, 6.2 - 1.6 * e, 1.5 - .6 * e]) * (.35 + 1.5 * h01(i, 23) ** 2))
    if s["fire"]:
        t1 = t - .22; n = 90 if t1 < .3 else 46
        for age in range(3):
            if t1 - age / 24 < 0: continue
            for i in np.random.default_rng(fr - age).integers(0, len(F), n if age == 0 else n // 2): k = age / 3; A.puff(M[i] + Fd[i] * 14 * (1 + k), 14 * (.8 + .6 * k), .16 * (1 - .6 * k), (.4, .36, .33), 2.4 * (1 - k)**1.3, float(h01(i + fr, 3) * 9)); A.light(M[i] + Fd[i] * 12, FIRE, 3.2e4 * (1 - k)**2 * (1.8 if t1 < .3 else 1), 18); A.streak(M[i], M[i] + Fd[i] * 42, 2.2, np.array([12, 5.2, 1.5])) if age == 0 else None
        k = np.arange(80); ph = np.modf(t / 7 + h01(k, 60))[0]; j = (h01(k, 61) * len(F)).astype(int); A.puff(M[j] + Fd[j] * 18 + UP * (24 * ph)[:, None] + WIND * (20 * ph)[:, None], 16 + 34 * ph, .016 * np.sin(np.pi * ph) * ss(.3, 2.5, t), (.20, .19, .185), 0, h01(k, 62) * 9)
    for i, (t0, b, sd) in TOP.items():                                        # dust that swallows each falling block from below
        a = g - t0 - .2
        if a <= 0: continue
        k = np.arange(9) + i * 9; th = 6.283 * h01(k, 1); R = b["w"] * .6 + 13 * a**.75; A.puff(np.stack([b["x"] + R * np.cos(th), b["y"] + R * np.sin(th), D + 5 + (10 + .30 * b["h"] * h01(k, 2)) * (1 - np.exp(-a * .7))], -1), (11 + 11 * a**.6) * (.7 + .6 * h01(k, 3)), .060 * min(a * 2.5, 1), DUST * .9, 0, h01(k, 4) * 9)
    qs = t - .22; R2 = (340 * qs)**2 - (o[2] + 10)**2                             # the shock front skates over the harbour and lifts the water as it goes
    if R2 > 0:
        R = math.sqrt(R2); k = np.arange(260); th = math.atan2(c0[1] - o[1], c0[0] - o[0]) + (h01(k, 90) - .5) * 1.9; rr = R - 26 * h01(k, 91)**2; P = np.stack([o[0] + rr * np.cos(th), o[1] + rr * np.sin(th), 1.5 + 4 * h01(k, 92)], -1); ok = P[:, 1] > 4; A.puff(P[ok], (4 + 5 * h01(k, 93))[ok], .085, (.62, .66, .70), 0, (h01(k, 94) * 9)[ok])
    if t > 3.32: a = t - 3.32; k = np.arange(420); _, r_, u_, f_, _ = ST.basis("wide", t); P0 = c0 + f_ * (1.2 + 9 * h01(k, 95))[:, None] + r_ * ((h01(k, 96) - .5) * 11)[:, None] + u_ * ((h01(k, 97) - .5) * 6 - 1.5 + 2 * a)[:, None]; v = (c0 - o) / np.linalg.norm(c0 - o) * 16 * math.exp(-a * 2.2) - UP * 5 * a; P = P0 + v * a * .4; A.streak(P, P + v / 48 + UP * .004, .0012 + .0042 * h01(k, 98) ** 3, (np.asarray(sky) * 1.5 + np.array([.16, .085, .035]))[None] * (.12 + .9 * h01(k, 99) ** 2)[:, None] * math.exp(-a * 1.1))
cat = lambda x, n: np.concatenate(x) if x else np.zeros((0, n))
def pack(A): return cat(A.L, 7), cat(A.P, 10), cat(A.S, 10)
def part(P, t):
    """in the last shot the smoke drifts apart in front of its face"""
    p, r, u, f, le = ST.basis("end", t); h = ST.where(ST.clock("end", t)) + np.array([0, -30, 100.]); s = lambda X: (lambda q: ((q @ r) / np.maximum(q @ f, .1), (q @ u) / np.maximum(q @ f, .1), q @ f))(X - p); hx, hy, _ = s(h[None]); x, y, z = s(P[:, :3]); d = np.hypot((x - hx) * .75, (y - hy + .03) * .9) - .35 * P[:, 3] / np.maximum(z, 1); k = ss(.7, 2.7, t); P = P.copy(); P[:, 4] *= np.where(P[:, 8] > 0, 1, 1 - .94 * k * (1 - np.clip((d - .16) / .16, 0, 1))); return P
def compute(shot, t):
    L, P, S = compute_(shot, t)
    if shot == "tower" and len(L): b = L[:, 1] > -121; L[b, 3:6] *= ST.lerp(1, .28, ss(1.8, 3.2, t))                   # once they stop and stare, the light is in front of them
    if shot in FRONT and len(L):                                                # lit like a film: the fire is behind them and draws their edge, what faces the lens stays in the cold light of the sky
        p, _, _, f, _ = ST.basis(shot, t); q = ST.people(shot, t); z = min((q[k][0] - p) @ f for k in ("mara", "ilo")); d = (L[:, :3] - p) @ f - z; L = L.copy(); L[:, 3:6] *= ST.lerp(FRONT[shot], 1, np.clip((d + 1.) / 5., 0, 1))[:, None] if t > FROM.get(shot, 0) else 1
    return L, P, S
FRONT = dict(volley=.16, run=.16, side=.26); FROM = dict(volley=.95)
def project(S, shot, t, w, h, near=.35):
    """start of each streak seen by the camera as the shutter opens, end of it as the shutter closes: the line a real camera would draw"""
    p, r, u, f, lens = ST.basis(shot, max(t - .25 / 24, 0)); p2, r2, u2, f2, l2 = ST.basis(shot, max(t - .25 / 24, 0) + .5 / 24); k, k2 = w * lens / 36, w * l2 / 36; a, b = S[:, :3] - p, S[:, 3:6] - p2; za, zb = a @ f, b @ f2; ok = (za > near) & (zb > near); a, b, za, zb, S = a[ok], b[ok], za[ok], zb[ok], S[ok]; (x0, y0), (x1, y1) = (w / 2 + (a @ r) / za * k, h / 2 - (a @ u) / za * k), (w / 2 + (b @ r2) / zb * k2, h / 2 - (b @ u2) / zb * k2); zm = (za + zb) / 2; T = np.exp(-zm / 3800)[:, None]; ok = (np.maximum(x0, x1) > -20) & (np.minimum(x0, x1) < w + 20) & (np.maximum(y0, y1) > -20) & (np.minimum(y0, y1) < h + 20); return np.column_stack([x0, y0, x1, y1, np.minimum(S[:, 6] / zm * k, w * .02), np.minimum(za, zb), S[:, 7:10] * T])[ok]
_FG = {}
def fire_groups(ref, n):
    """every fire of the film gets its group once per shot, from a fixed point of view, so a group never jumps from one frame to the next"""
    key = (tuple(np.round(ref, 2)), n)
    if key not in _FG:
        X = np.array([(math.copysign(15.3, x) if h > 0 else x, y, D + h + S * .6) for _, x, y, h, S in FIRES]); S_n = np.array([f[4] for f in FIRES]); d = np.linalg.norm(X - ref, axis=1); left = np.ones(len(X), bool); lead = []
        for _ in range(min(n, len(X))): q = np.where(left, S_n / (d + 10) ** 1.6, -1); i = int(np.argmax(q)); lead.append(i); left &= np.linalg.norm(X - X[i], axis=1) > .16 * (d + 10)
        lead = np.unique(lead); _FG[key] = np.argmin(np.linalg.norm(X[:, None] - X[lead][None], axis=-1) / (np.minimum(d[:, None], d[lead][None]) + 12), 1), len(lead)
    return _FG[key]
def merge(K, k, n, I):
    out = np.zeros((n, 7))
    for j in range(n):
        m = k == j
        if m.any(): w = I[m] / max(I[m].sum(), 1e-9); q = (K[m, :3] * w[:, None]).sum(0); out[j] = [*q, *K[m, 3:6].sum(0), math.sqrt((w * (K[m, 6] ** 2 + .5 * ((K[m, :3] - q) ** 2).sum(1))).sum())]
    return out[out[:, 6] > 0]
def lamps(L, cam, n, ref=None):
    """the lights that matter most from here. Fires that burn on are grouped once per shot and never regrouped; flashes share what is left: the strongest seen from the lens lead, the rest
    join the leader nearest to them, measured against how far away they are. So a fire in the street never melts into gun flashes 400 m behind it, and no energy is lost"""
    if not len(L): return L
    d = np.linalg.norm(L[:, :3] - cam, axis=1); L, d = L[d < 2500], d[d < 2500]; fid = np.round((L[:, 6] - 2.5) * 1e6).astype(int) - 1; fire = (fid >= 0) & (fid < len(FIRES)); F = np.zeros((0, 7))
    if fire.any(): k, m = fire_groups(cam if ref is None else ref, n * 2 // 3); F = merge(L[fire], k[fid[fire]], m, L[fire, 3:6].sum(1)); L, d, n = L[~fire], d[~fire], n - len(F)
    if len(L) > n: I = L[:, 3:6].sum(1); o = np.argsort(-I / (d + 14) ** 1.6)[:n]; gap = np.linalg.norm(L[:, None, :3] - L[o][None, :, :3], axis=-1) / (np.minimum(d[:, None], d[o][None]) + 12); k = np.argmin(gap, 1); k[o] = np.arange(n); L = merge(L, k, n, I)
    return np.concatenate([F, L])
if __name__ == "__main__":
    print("tower reaches the far roofs %.2f s into its shot; flat at %.2f s" % (T_HIT, float(np.interp(1.5, _th, np.arange(_n) / 200))), "hits", len(HIT), "fires", len(FIRES))
    for sh, t in (("rise", 4), ("ascent", 4), ("volley", .1), ("volley", 1.6), ("run", 4), ("tower", 3.5), ("dust", 2), ("end", 3)): L, P, S = compute(sh, t); print(sh, t, "lights", len(L), "puffs", len(P), "streaks", len(S), "finite", all(np.isfinite(x).all() for x in (L, P, S)))
