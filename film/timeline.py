"""GRAVEMOUTH - shared timeline: shots, cameras, creature kinematics, ballistics.
World: metres, Z up, sea level z=0. Creature axis at x=y=0. City on the -Y side, sun low on +Y."""
import numpy as np, math
FPS = 24
W, H = 1280, 536
SHOTS = [  # name, seconds
    ("still",   4.0), ("rise", 7.0), ("ascend", 5.0), ("detail", 4.0), ("open", 6.0),
    ("volley",  7.0), ("under", 4.0), ("maw", 5.5), ("after", 5.0)]
NAMES = [s[0] for s in SHOTS]
LEN = {n: int(round(s * FPS)) for n, s in SHOTS}
TOTAL = sum(LEN.values())
def locate(f):
    for n in NAMES:
        if f < LEN[n]: return n, f
        f -= LEN[n]
    raise IndexError
def start(n): return sum(LEN[m] for m in NAMES[:NAMES.index(n)])

def ss(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1); return x * x * x * (x * (x * 6 - 15) + 10)
def lerp(a, b, t): return a + (b - a) * t

# ---------------------------------------------------------------- GRAVEMOUTH kinematics (faces -Y, root = chest)
N_PRI, N_COV = 15, 12
HEAD = np.array([0, -34, 96.0])
def state(shot, t):
    """creature pose at local time t (s)"""
    s = dict(z=300.0, yaw=0.0, wing=0.0, aim=0.0, ribs=0.0, jaw=0.0, core=.3, eyes=0.0, head=24.0, head_yaw=0.0, gun=0.0, charge=0.0, recoil=0.0, sway=0.0, t=t)
    br = math.sin(t * 1.1)
    if shot == "still": s.update(z=lerp(-300, -168, ss(.6, 4.6, t)), head=20)
    elif shot == "rise": s.update(z=lerp(-196, 190, ss(-1.4, 8.6, t)), head=26, core=.35)
    elif shot == "ascend": s.update(z=lerp(60, 306, .5 * t / 5 + .5 * ss(-1, 5.6, t)), head=lerp(27, 22, t / 5), core=.4 + .1 * t / 5, wing=.05 * ss(1, 5, t))
    elif shot == "detail": s.update(z=300 + br, head=lerp(30, 3, ss(.7, 3.3, t)), eyes=ss(1.7, 2.5, t), core=.4, jaw=.10 * ss(2.6, 3.8, t))
    elif shot == "open": s.update(z=312 + 2 * br, wing=ss(.2, 5.9, t), ribs=ss(2.2, 5.0, t), core=lerp(.4, 1.6, ss(2.2, 5.4, t)), eyes=1, head=lerp(8, -10, ss(.6, 4.4, t)), jaw=.55 * ss(3.0, 5.0, t))
    elif shot == "volley": s.update(z=330 + 3 * br, wing=1, aim=ss(-.4, .85, t), ribs=1, core=1.6, eyes=1, head=6, jaw=.35 + .05 * br, head_yaw=5 * math.sin(t * .7))
    elif shot == "under": s.update(z=332 + 3 * br, wing=1, aim=1, ribs=1, core=1.6, eyes=1, head=10, jaw=.4)
    elif shot == "maw":
        F = 3.0; k = math.exp(-(t - F) * 1.3) * math.cos((t - F) * 3) if t > F else 0
        s.update(z=340 + 9 * k, wing=1, aim=1 - ss(0, 1.8, t), ribs=1, eyes=1.4, head=lerp(4, 9, ss(0, 2, t)) - 14 * max(k, 0), jaw=lerp(.35, 1, ss(.2, 1.6, t)), gun=ss(.7, 2.2, t),
                 core=lerp(1.5, 3.2, ss(.8, 2.9, t)) if t < F else .5 + 2 * math.exp(-(t - F)), charge=ss(1.0, 2.9, t) if t < F else math.exp(-(t - F) * .8), recoil=26 * max(k, 0), sway=-5 * k)
    elif shot == "after": s.update(z=338 + 3 * math.sin(t * .6), wing=1 - .75 * ss(.2, 5.5, t), ribs=1 - ss(1, 4, t), core=1.2 * (1 - ss(1.2, 4.2, t)) + .05, eyes=1 - ss(3.4, 4.3, t), head=lerp(6, 24, ss(.8, 4, t)), jaw=.3 * (1 - ss(.5, 3, t)))
    return s

def rotz(d):
    c, s_ = math.cos(math.radians(d)), math.sin(math.radians(d)); return np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.]])
def rotx(d):
    c, s_ = math.cos(math.radians(d)), math.sin(math.radians(d)); return np.array([[1., 0, 0], [0, c, -s_], [0, s_, c]])
def unit(v): return v / np.linalg.norm(v, axis=-1, keepdims=True)

ARM = [((70, 0, 52), (95, 4, 12), (34, 4, -6)), ((78, 2, 10), (92, 4, -6), (30, 4, -8)), ((56, 4, -26), (62, 4, -32), (22, 4, -14))]
def wing_joints(s, side, k):
    """shoulder, elbow, wrist, tip in root space (closed shroud -> unfurled)"""
    w = float(ss(.12 * k, .70 + .12 * k, s["wing"])); flap = 5 * math.sin(s["t"] * 1.1 - k * .5) * w; sh = np.array([side * 25., 16, 52 - 25. * k]); J = [sh]
    for q, d in enumerate(ARM[k]): J.append(J[-1] + np.array([side * d[0], d[1], d[2] + flap * (q + 1) * .5]))
    C = [sh]
    for u in (.12, .58, 1.0): al = math.radians(-90 + side * (5 + 55 * k + 57 * u)); C.append(np.array([(47 + 7 * k) * math.cos(al), (43 + 7 * k) * math.sin(al) + 4, 74 - 15 * k - 10 * u]))
    mid = math.sin(math.pi * w); return [lerp(c, j, w) + np.array([side * 14 * mid, -26 * mid * (q > 0), 12 * mid * (q > 0)]) for q, (c, j) in enumerate(zip(C, J))], w
PHI = [(12, 118), (8, 94), (0, 64)]; PLEN = [(95, 190), (85, 165), (75, 130)]
def feathers(s):
    """every wing gun: base, direction, length, side, pair, layer (0 primary, 1 covert) in root space"""
    out = []
    for side in (-1, 1):
        for k in range(3):
            J, w = wing_joints(s, side, k); J = np.array(J); cum = np.array([0, .36, .82, 1.0])
            for layer, n in ((0, N_PRI), (1, N_COV)):
                for i in range(n):
                    u = (i + .35) / (n - .3); b = np.array([np.interp(u * .97 + .03, cum, J[:, c]) for c in range(3)]) + np.array([0, -4.5 * layer, 0])
                    ph = math.radians(lerp(*PHI[k], u ** 1.15) + 7 * layer); op = np.array([side * math.sin(ph), -.10 - .10 * layer, -math.cos(ph)])
                    al = math.radians(-90 + side * (5 + 55 * k + 57 * u)); cl = np.array([-.12 * math.cos(al), -.12 * math.sin(al), -1.0])
                    d = unit(lerp(unit(cl), unit(op), w)); a = float(ss(.25 * u, .75 + .25 * u, s["aim"])) if s["aim"] < 1 else 1.0
                    am = unit(np.array([side * (.02 + .62 * u), -1.0, -.34 - .10 * k + .22 * u + .10 * layer])); d = unit(lerp(d, am, a * (1.0 if layer else .93)))
                    L = lerp(*PLEN[k], math.sin(min(u * 1.25, 1) * math.pi / 2)) * (.52 if layer else 1); out.append((b, d, L, side, k, layer))
    return out
def root_rot(s): return rotz(s["yaw"]) @ rotx(-s["sway"])
def head_frame(s):
    """head origin (root space) and rotation; skull looks along local -Y"""
    return HEAD, rotz(s["head_yaw"]) @ rotx(s["head"])
def muzzles(shot, t):
    s = state(shot, t); o = np.array([0, 0, s["z"]]); M = root_rot(s); F = feathers(s); out = {}
    for name, ly in (("pri", 0), ("cov", 1)):
        q = [f for f in F if f[5] == ly]; out[name] = (np.array([o + M @ (f[0] + f[1] * f[2]) for f in q]), np.array([M @ f[1] for f in q]))
    hp, hr = head_frame(s); d = hr @ np.array([0, -1., -.06]); out["throat"] = (np.array([o + M @ (hp + hr @ np.array([0, -30, -11.]) + d * (28 + 62 * s["gun"]) - d * s["recoil"])]), np.array([M @ unit(d)])); return out
def tail_points(s, n=40):
    """vertebra centres from the pelvis down, slow serpentine sway"""
    u = np.linspace(0, 1, n); t = s["t"]; amp = 46 * u ** 1.25
    return np.stack([amp * np.sin(5.2 * u - t * .8), 8 + 34 * np.sin(u * 2.6) + .5 * amp * np.cos(4.1 * u - t * .6), -62 - 292 * u + 26 * u ** 3], 1)

# ---------------------------------------------------------------- drowned city
def city():
    """list of dict(x,y,w,d,h,arch,rot)"""
    r = np.random.default_rng(11); T = []
    def ok(x, y, rad): return all((x - b["x"])**2 + (y - b["y"])**2 > (rad + max(b["w"], b["d"]) * .75)**2 for b in T)
    hero = [(-118, -905, 44, 40, 150, 0), (128, -860, 40, 46, 118, 1), (-205, -760, 48, 44, 205, 3), (222, -700, 46, 46, 176, 2),
            (-92, -1085, 38, 38, 96, 2), (108, -1050, 36, 40, 136, 0), (-265, -590, 42, 42, 132, 1), (300, -560, 40, 48, 110, 3)]
    for x, y, w, d, h, a in hero: T.append(dict(x=x, y=y, w=w, d=d, h=h, arch=a, rot=0.0))
    k = 0
    while len(T) < 135 and k < 9000:
        k += 1; x = r.uniform(-1500, 1500); y = r.uniform(-1900, -330)
        if abs(x) < 165 + 0.10 * abs(y + 330) * 0 : continue
        if math.hypot(x, y) < 460: continue
        w, d = r.uniform(26, 52, 2)
        if not ok(x, y, max(w, d) * .75 + 6): continue
        h = r.uniform(35, 120) * (1.0 + 1.1 * math.exp(-((abs(x) - 420) / 330)**2)) * (1.25 if r.random() < .15 else 1)
        T.append(dict(x=x, y=y, w=w, d=d, h=h, arch=int(r.integers(0, 4)), rot=float(r.choice([0, 0, 0, 90])) + r.uniform(-4, 4)))
    return T
CITY = city()

def collapse(shot, t, i):
    """tower i pose offsets (sink, tilt_x_deg, tilt_y_deg)"""
    if shot == "under" and i == 0:
        k = max(0, t - 1.25); return (4.0 * k * k, 0.0, 3.3 * k * k)
    if shot == "under" and i == 3:
        k = max(0, t - 2.3); return (5.0 * k * k, 2.0 * k * k, -2.0 * k * k)
    if shot in ("maw", "after") and i in (0, 3): return (500, 0, 0)
    return (0, 0, 0)

def hit_city(p, d, L):
    """first tower intersection of ray p + d*s, s<L -> (s, idx)"""
    best = (L, -1)
    for i, b in enumerate(CITY):
        hw = np.array([b["w"] / 2, b["d"] / 2])
        with np.errstate(divide="ignore", invalid="ignore"):
            a0 = (np.array([b["x"], b["y"]]) - hw - p[:2]) / d[:2]; a1 = (np.array([b["x"], b["y"]]) + hw - p[:2]) / d[:2]
            z0 = -p[2] / d[2]; z1 = (b["h"] - p[2]) / d[2]
        lo = max(min(a0[0], a1[0]), min(a0[1], a1[1]), min(z0, z1)); hi = min(max(a0[0], a1[0]), max(a0[1], a1[1]), max(z0, z1))
        if lo < hi and 0 < lo < best[0]: best = (lo, i)
    return best

# ---------------------------------------------------------------- ballistics
V_SHELL = 820.0
def volleys(shot):
    """list of rounds: dict(t0,p,d,L,t1,kind,idx,hit)"""
    out = []; r = np.random.default_rng(5 if shot == "volley" else 9)
    if shot not in ("volley", "under"): return out
    T0 = 0.9 if shot == "volley" else -2.5; T1 = LEN[shot] / FPS
    cam_bias = shot == "under"
    def add(t, g, i, kind, spread):
        P, D = MZ(t)[g]; p, d = P[i], D[i].copy()
        az = math.atan2(d[1], d[0]) + r.normal(0, spread)
        prog = np.clip((t - T0) / 5.0, 0, 1)
        rad = r.uniform(260, 420 + 900 * prog) if kind != "pri" else r.uniform(330, 520 + 900 * prog)
        tgt = np.array([math.cos(az) * rad, math.sin(az) * rad, 0.0])
        if cam_bias and r.random() < .30 and d[1] < -.2: tgt = np.array([r.uniform(-330, 330), r.uniform(-1050, -520), 0])
        v = tgt - p; L = np.linalg.norm(v); d = v / L
        s, b = hit_city(p, d, L)
        out.append(dict(t0=t, p=p, d=d, L=s, t1=t + s / V_SHELL, kind=kind, idx=i, hit=b))
    cache = {}
    def MZ(t):
        k = round(t * FPS)
        if k not in cache: cache[k] = muzzles(shot, max(t, 0))
        return cache[k]
    NP, NC = 6 * N_PRI, 6 * N_COV
    # primaries: a wave running from the body out to the wing tips, both sides, accelerating
    t = T0; i = 0
    while t < T1:
        for sd in (0, 1):
            for k in range(3):
                if k == 0 or t > T0 + .7 * k: add(t + .012 * k + r.uniform(0, .02), "pri", sd * 3 * N_PRI + k * N_PRI + (i + 5 * k) % N_PRI, "pri", .05)
        i += 1; t += lerp(.085, .045, np.clip((t - T0) / 3, 0, 1))
    # coverts: continuous rain of tracer
    t = T0 + .5
    while t < T1:
        for q in range(NC):
            if r.random() < .32: add(t + r.uniform(0, .05), "cov", q, "cov", .09)
        t += .05
    return sorted(out, key=lambda e: e["t0"])

# ---------------------------------------------------------------- cameras
def noise1(t, seed, f=1.0):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 5); am = np.array([1, .6, .4, .25, .15]); fr = f * np.array([.37, .83, 1.7, 3.1, 5.9])
    return float(np.sum(am * np.sin(6.283 * fr * t + ph)) / 1.6)

def camera(shot, t):
    """pos, target, lens_mm (36mm sensor width), roll deg, shake"""
    u = t / (LEN[shot] / FPS); sh = 0.0; roll = 0
    if shot == "still":
        p = np.array([-14, lerp(-1185, -1150, u), 7.0]); q = np.array([4, 0, lerp(38, 44, u)]); lens = 32
    elif shot == "rise":
        p = np.array([lerp(38, 12, u), lerp(-985, -940, u), 11.0]); lens = 25
        q = np.array([0, 0, lerp(66, 196, ss(.02, 1.0, u))]); sh = .25 * ss(.1, .5, u)
    elif shot == "ascend":
        a = math.radians(lerp(-66, -8, ss(-.1, 1.15, u))); zc = state("ascend", t)["z"]; e = ss(-.15, 1.05, u); p = np.array([lerp(355, 300, u) * math.cos(a), lerp(355, 300, u) * math.sin(a), zc + lerp(-58, 150, e)])
        q = np.array([lerp(0, -40, e), lerp(-14, -60, e), zc + lerp(108, 26, e)]); lens = 22; roll = lerp(-7, 3, u); sh = .7
    elif shot == "detail":
        p = np.array([lerp(-150, -96, u), lerp(-318, -300, u), lerp(352, 366, u)]); q = np.array([lerp(6, 0, u), -58, lerp(398, 404, u)]); lens = 42; roll = lerp(-4, -1, u)
    elif shot == "open":
        p = np.array([lerp(70, 10, u), lerp(-500, -640, u), lerp(110, 84, u)]); q = np.array([0, 0, lerp(352, 366, u)]); lens = lerp(27, 22, ss(0, 1, u)); roll = lerp(3, -2, u); sh = .3 * ss(.3, 1, u)
    elif shot == "volley":
        p = np.array([lerp(-300, -235, u), lerp(-1190, -1120, u), lerp(235, 218, u)]); q = np.array([lerp(20, 0, u), 0, lerp(290, 276, u)]); lens = 25
        sh = 1.0 * ss(.12, .2, u)
    elif shot == "under":
        p = np.array([lerp(16, 4, u), lerp(-1160, -1138, u), lerp(42, 47, u)]); q = np.array([0, 0, 268]); lens = 23; sh = 2.6
    elif shot == "maw":
        p = np.array([lerp(-1010, -960, u), lerp(-1010, -985, u), lerp(330, 350, u)]); q = np.array([70, -60, 345]); lens = 33
        sh = .25 + (3.2 * math.exp(-(t - 3.55) * 1.2) if t > 3.55 else 0)
    elif shot == "after":
        p = np.array([lerp(20, 6, u), lerp(-1010, -1060, u), lerp(16, 22, u)]); q = np.array([0, 0, lerp(306, 296, u)]); lens = 24
    d = np.linalg.norm(q - p)
    f = 3.2 if shot in ("volley", "under", "maw") else .35
    q = q + d * .0035 * (sh + .10) * np.array([noise1(t, 1, f), 0, noise1(t, 2, f)])
    roll += (sh * .35 + .05) * noise1(t, 3, f)
    return p, q, lens, roll

def cam_basis(shot, t):
    p, q, lens, roll = camera(shot, t); f = (q - p) / np.linalg.norm(q - p)
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f); a = math.radians(roll)
    r2 = r * math.cos(a) + u * math.sin(a); u2 = -r * math.sin(a) + u * math.cos(a)
    return p, r2, u2, f, lens

SUN_EL, SUN_AZ = 5.5, 86.0     # degrees; azimuth from +X
def sun_dir():
    e, a = math.radians(SUN_EL), math.radians(SUN_AZ); return np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
if __name__ == "__main__":
    print(TOTAL, TOTAL / FPS, len(CITY)); v = volleys("volley"); print(len(v), sum(e["hit"] >= 0 for e in v), len(volleys("under"))); print(len(feathers(state("open", 2))))
