"""THE CARILLON - shared timeline: shots, cameras, creature kinematics, ballistics.
World: metres, Z up, sea level z=0. Creature axis at x=y=0. City on the -Y side, sun low on +Y."""
import numpy as np, math
FPS = 24
W, H = 1280, 536
SHOTS = [  # name, seconds
    ("still",   4.0), ("rise", 8.5), ("detail", 4.0), ("open", 5.0),
    ("volley",  7.0), ("under", 4.0), ("toll", 5.5), ("after", 5.0)]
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

# ---------------------------------------------------------------- creature dimensions
N_TUR, N_PET, N_GAT = 24, 36, 24
R_TUR, Z_TUR, L_TUR = 121.0, 21.0, 46.0
R_PET, Z_PET, L_PET = 84.0, -8.0, 132.0
R_GAT, Z_GAT, L_GAT = 58.0, -10.0, 62.0
L_CLAP, Z_CLAP = 235.0, -4.0

def state(shot, t):
    """creature pose at local time t (s)"""
    s = dict(z=300.0, yaw=0.0, ring=0.0, halo1=0.0, halo2=0.0, petal=0.0, iris=0.0, core=0.0,
             clap=0.0, clap_az=-90.0, vent=0.0, tur_el=8.0, recoil=0.0, sway=0.0)
    if shot == "still":
        s.update(z=lerp(-262, -196, ss(1.0, 5.0, t)), yaw=2 * t, core=0.35 + .1 * math.sin(t * 5))
    elif shot == "rise":
        s.update(z=lerp(-205, 262, (ss(-1.5, 10.5, t))), yaw=8 + 2.2 * t, ring=-2 * t,
                 halo1=5 * t, halo2=-4 * t, core=0.3)
    elif shot == "detail":
        s.update(z=300, yaw=1.2 * t, ring=0, halo1=20 + 5 * t, halo2=-30 - 4 * t, core=0.25,
                 tur_el=lerp(26, -7, ss(1.0, 3.0, t)))
    elif shot == "open":
        s.update(z=330, yaw=30 + 3 * t, ring=lerp(0, 60, ss(0.5, 5, t)), halo1=40 + 14 * t, halo2=-50 - 11 * t,
                 petal=ss(0.9, 3.9, t), iris=ss(2.2, 4.3, t), core=lerp(.3, 1.6, ss(2.2, 4.6, t)), vent=ss(3, 5, t) * .5)
    elif shot == "volley":
        s.update(z=360 + 3 * math.sin(t), yaw=45 + 5 * t, ring=60 + 9 * t, halo1=100 + 16 * t, halo2=-100 - 13 * t,
                 petal=1, iris=1, core=1.5, vent=.5, tur_el=-10)
    elif shot == "under":
        s.update(z=365, yaw=80 + 5 * t, ring=120 + 9 * t, halo1=200 + 16 * t, halo2=-200 - 13 * t,
                 petal=1, iris=1, core=1.5, vent=.6, tur_el=-12)
    elif shot == "toll":
        k = ss(0.0, 2.3, t); fire = 3.0
        kick = math.exp(-(t - fire) * 1.3) * math.cos((t - fire) * 3.0) if t > fire else 0
        s.update(z=375 + 10 * kick, yaw=100 + 1.0 * t, ring=150 + 2 * t, halo1=260 + 22 * t, halo2=-260 - 20 * t,
                 petal=1.0, iris=1, core=lerp(1.4, 3.2, ss(.8, 2.9, t)) if t < fire else 0.5 + 2.2 * math.exp(-(t - fire)),
                 clap=78 * k - 9 * max(kick, 0), clap_az=-62.0, vent=ss(0.6, 2.9, t) * 3.0 if t < fire else 3 * math.exp(-(t - fire) * .8),
                 tur_el=-5, recoil=16 * max(kick, 0), sway=-5 * kick)
    elif shot == "after":
        s.update(z=385 + 4 * math.sin(t * .6), yaw=120 + 1.5 * t, ring=170, halo1=30 + 4 * t, halo2=-20 - 3 * t,
                 petal=1 - .8 * ss(0, 5.5, t), iris=1 - ss(1.2, 4.2, t), core=1.3 * (1 - ss(1.2, 4.0, t)) + .02, clap=30 * (1 - ss(0, 4, t)), clap_az=-62)
    return s

def rotz(d):
    c, s_ = math.cos(math.radians(d)), math.sin(math.radians(d)); return np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.]])
def petal_angle(p, i=0, t=0): return lerp(-7.0, 74.0, p)          # degrees from straight down, outward positive

def muzzles(shot, t):
    """world muzzle positions + directions: dict group -> (P[n,3], D[n,3])"""
    s = state(shot, t); o = np.array([0, 0, s["z"]]); out = {}
    def ringpts(n, R, Z, L, ang_fn, rot, off=0.0):
        P, D = [], []
        for i in range(n):
            M = rotz(rot + 360.0 * i / n + off); a = ang_fn(i)
            d = M @ np.array([math.sin(a), 0, -math.cos(a)]); P.append(o + M @ np.array([R, 0, Z]) + d * L); D.append(d)
        return np.array(P), np.array(D)
    out["pet"] = ringpts(N_PET, R_PET, Z_PET, L_PET, lambda i: math.radians(petal_angle(s["petal"])), s["yaw"])
    out["tur"] = ringpts(N_TUR, R_TUR, Z_TUR, L_TUR, lambda i: math.radians(90 + s["tur_el"]), s["yaw"] + s["ring"])
    out["gat"] = ringpts(N_GAT, R_GAT, Z_GAT, L_GAT, lambda i: math.radians(12), s["yaw"], 7.5)
    a = math.radians(s["clap"]); M = rotz(s["clap_az"]); d = M @ np.array([math.sin(a), 0, -math.cos(a)])
    out["clap"] = (np.array([o + [0, 0, Z_CLAP] + d * (L_CLAP - s["recoil"])]), np.array([d]))
    return out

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
    if shot in ("toll", "after") and i in (0, 3): return (500, 0, 0)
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
        rad = r.uniform(260, 420 + 900 * prog) if kind != "pet" else r.uniform(330, 520 + 900 * prog)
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
    # petals: spiral wave running round the flower, accelerating
    t = T0; i = 0
    while t < T1:
        add(t, "pet", i % N_PET, "pet", .05); add(t, "pet", (i + 18) % N_PET, "pet", .05)
        if t > T0 + 2: add(t, "pet", (i + 9) % N_PET, "pet", .05)
        i += 5; t += lerp(.075, .042, np.clip((t - T0) / 3, 0, 1))
    # rim turrets: rippling broadsides
    t = T0 + .8
    while t < T1:
        for q in range(N_TUR):
            if r.random() < .42: add(t + r.uniform(0, .16), "tur", q, "tur", .05)
        t += .40
    # rotary guns: continuous rain of tracer
    t = T0 + .35
    while t < T1:
        for q in range(N_GAT):
            if r.random() < .62: add(t + r.uniform(0, .05), "gat", q, "gat", .5)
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
        q = np.array([0, 0, lerp(70, 262, ss(.02, 1.0, u))]); sh = .25 * ss(.1, .5, u)
    elif shot == "detail":
        a = math.radians(lerp(-124, -108, u)); p = np.array([262 * math.cos(a), 262 * math.sin(a), lerp(286, 316, u)])
        b = math.radians(lerp(-98, -86, u)); q = np.array([112 * math.cos(b), 112 * math.sin(b), lerp(333, 338, u)]); lens = 42; roll = -3
    elif shot == "open":
        p = np.array([lerp(118, 70, u), lerp(-285, -235, u), lerp(24, 34, u)]); q = np.array([0, 10, lerp(318, 330, u)]); lens = 21; roll = lerp(4, -5, u); sh = .3 * ss(.3, 1, u)
    elif shot == "volley":
        p = np.array([lerp(-300, -235, u), lerp(-1190, -1120, u), lerp(235, 218, u)]); q = np.array([lerp(20, 0, u), 0, lerp(262, 236, u)]); lens = 25
        sh = 1.0 * ss(.12, .2, u)
    elif shot == "under":
        p = np.array([lerp(16, 4, u), lerp(-1160, -1138, u), lerp(42, 47, u)]); q = np.array([0, 0, 236]); lens = 24; sh = 2.6
    elif shot == "toll":
        p = np.array([lerp(-1010, -960, u), lerp(-1010, -985, u), lerp(330, 350, u)]); q = np.array([95, -40, 330]); lens = 25
        sh = .25 + (3.2 * math.exp(-(t - 3.55) * 1.2) if t > 3.55 else 0)
    elif shot == "after":
        p = np.array([lerp(20, 6, u), lerp(-1010, -1060, u), lerp(16, 22, u)]); q = np.array([0, 0, lerp(250, 238, u)]); lens = 26
    d = np.linalg.norm(q - p)
    f = 3.2 if shot in ("volley", "under", "toll") else .35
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
    print(TOTAL, TOTAL / FPS, len(CITY)); v = volleys("volley"); print(len(v), sum(e["hit"] >= 0 for e in v)); print(len(volleys("under")))
