"""GRAVEMOUTH, the scene: shots, blocking, creature performance and cameras.
World: metres, Z up. Sea is +Y, city is -Y, quay edge y=0, pier runs out along x=0. Every camera until the tower looks toward +Y, so left and right never flip."""
import numpy as np, math
FPS, W, H = 24, 1920, 804
SHOTS = [("city", 6), ("pier", 6), ("birds", 5), ("stop", 4), ("rise", 8), ("shadow", 4), ("eye", 3), ("blackout", 4), ("ascent", 8), ("unfold", 6), ("hands", 3), ("volley", 3), ("run", 8), ("tower", 5), ("dust", 4), ("found", 4), ("end", 5)]
NAMES = [n for n, _ in SHOTS]; LEN = {n: s * FPS for n, s in SHOTS}; TOTAL = sum(LEN.values())
def start(n): return sum(LEN[m] for m in NAMES[:NAMES.index(n)]) / FPS
def locate(f):
    for n in NAMES:
        if f < LEN[n]: return n, f / FPS
        f -= LEN[n]
def ss(a, b, x): x = min(max((x - a) / (b - a), 0), 1); return x * x * x * (x * (x * 6 - 15) + 10)
def lerp(a, b, u): return a + (b - a) * u
V = lambda *a: np.array(a, float)
SUN_EL, SUN_AZ = 15.0, 88.0
def sun_dir(): e, a = math.radians(SUN_EL), math.radians(SUN_AZ); return V(math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))
DECK, PIER_END, EYE = 3.0, 168.0, 1.52
CLOCK = dict(shadow=25.0, eye=30.2)                                        # these two cut back a few seconds so we see the shadow arrive
def clock(shot, t): return CLOCK.get(shot, start(shot)) + t
# ---------------------------------------------------------------- the creature: one continuous performance over film time g
RISE = 30.0
def where(g):
    zl = -250 + RISE * (g - start("rise")); s = 38.0; z = 330 - s * math.log1p(math.exp(min((330 - zl) / s, 40))); br = ss(40, 48, g); bk = ss(start('dust') - .5, start('end') + .5, g); return V(20 * ss(34, 50, g) - 8 * bk, 760 - 470 * ss(33, 51, g) + 170 * bk, z + br * 4 * math.sin(g * .55) - 150 * bk)
def state(g):
    """same fields as the first film's creature rig"""
    v, r, tw, en = start("volley"), start("run"), start("tower"), start("end"); p = where(g); fire = 1.0 if v + .02 < g < en - 1 else 0.0; kick = math.exp(-(g - v) * 2.2) if g > v else 0
    return dict(z=p[2], yaw=0., wing=ss(start("unfold") + .3, start("hands") + .6, g), aim=ss(start("hands") - .2, start("hands") + 1.3, g), ribs=ss(50, 55, g), jaw=.45 * ss(49, 54, g) + .2 * kick, core=.35 + 1.0 * ss(49, 56, g), eyes=ss(37, 40, g), head=lerp(26, 6, ss(42, 53, g)) + 12 * ss(en, en + 3, g), head_yaw=-14 * ss(en + .4, en + 3.4, g), gun=ss(r + 3, tw, g), charge=0., recoil=0., sway=-3 * kick, t=g, fire=fire)
# ---------------------------------------------------------------- people: position, heading (0 = facing the sea, 180 = facing the city), action
def people(shot, t):
    y0, d = dict(city=(20, 1), pier=(62, 1), birds=(104, 1)).get(shot, (0, 1)); w = 1.15
    if shot in ("city", "pier", "birds"): y = y0 + w * t; return dict(mara=(V(-.42, y, DECK), 0, "walk", t), ilo=(V(.36, y + .15, DECK), 0, "walk", t))
    if shot == "stop": return dict(mara=(V(-1.0, 152.5 + 1.0 * min(t, 2.6), DECK), 0, "walk" if t < 2.6 else "stand", min(t, 2.6)), ilo=(V(.55, 157.0 + .9 * min(t, .9), DECK), 0, "walk" if t < .9 else "stand", min(t, .9)))
    if shot in ("rise", "shadow", "eye", "blackout", "ascent"): return dict(mara=(V(-.55, 157.2, DECK), 0, "stand", t), ilo=(V(.55, 157.9, DECK), 0, "stand", t))
    if shot in ("unfold", "hands"): return dict(mara=(V(-.42, -74, DECK), 0, "stand", t), ilo=(V(.34, -73.8, DECK), 0, "stand", t))
    if shot == "volley": return dict(mara=(V(-.42, -74 - 3.3 * max(t - 1.1, 0), DECK), 180 * ss(.6, 1.3, t), "stand" if t < 1.1 else "run", max(t - 1.1, 0)), ilo=(V(.34, -73.8 - 3.3 * max(t - 1.2, 0), DECK), 180 * ss(.7, 1.4, t), "stand" if t < 1.2 else "run", max(t - 1.2, 0)))
    if shot == "run": y = -86 - 3.3 * t; return dict(mara=(V(-.34, y, DECK), 180, "run", t), ilo=(V(.29, y + .16, DECK), 180, "run", t))
    if shot == "tower": y = -118 - 3.3 * min(t, 2.0); return dict(mara=(V(-.34, y, DECK), 180, "run" if t < 2 else "stand", min(t, 2)), ilo=(V(.29, y + .16, DECK), 180, "run" if t < 2 else "stand", min(t, 2)))
    if shot == "dust": return dict(mara=(V(-.5, -126, DECK), 180, "stumble", t), ilo=(V(.5 + .5 * ss(1, 2.5, t), -125.4 + 1.6 * ss(1.0, 2.6, t), DECK), 180, "stumble", t))
    if shot == "found": return dict(mara=(V(-.75 + .62 * ss(1.0, 2.6, t), -127.9, DECK), 60, "stand", t), ilo=(V(.55, -127.3, DECK), 200, "stand", t))
    return dict(mara=(V(-.40, -131, DECK), 0, "stand", t), ilo=(V(.32, -130.9, DECK), 0, "stand", t))
def kite(shot, t):
    """kite position; None when it is out of the story"""
    g = clock(shot, t); fl = V(.5 * math.sin(g * 1.7) + .2 * math.sin(g * 4.1), .4 * math.sin(g * 1.1), .4 * math.sin(g * 2.3)); p = people(shot, t)["ilo"][0]
    if shot in ("city", "pier"): return p + V(1.3, 6.5, 6.3) + fl
    if shot == "birds": return p + V(1.3, 6.5, 6.3 - 1.0 * ss(3, 5, t)) + fl * .6
    if shot == "stop": k = ss(.8, 3.4, t); return p + V(1.2, 6.2, lerp(5.3, 1.0, k)) + fl * .4 * (1 - k)
    if shot in ("rise", "eye", "blackout", "shadow"): return p + V(1.25, 2.3, .72) + .12 * fl
    if shot == "ascent":
        c = where(g); u = ss(.5, 8.3, t); a = math.radians(lerp(-96, -38, u)); r = lerp(150, 118, u); ring = V(c[0] + r * math.cos(a), c[1] + r * math.sin(a), lerp(8, c[2] + 235, u ** .92)); k = ss(.5, 3.4, t); return (p + V(1.25, 2.3, .9)) * (1 - k) + ring * k + fl * (1 + 3 * k)
    if shot == "end": return V(1.9 - .5 * t + .4 * math.sin(t * 2.1), -126.5 - .25 * t, DECK + 5.4 - .95 * t)
    return None
# ---------------------------------------------------------------- camera: position, target, lens, roll, handheld amount, step rate
def camera(shot, t):
    u = t / (LEN[shot] / FPS); g = clock(shot, t); P = people(shot, t); m, i = P["mara"][0], P["ilo"][0]; c = where(g)
    if shot == "city": return V(lerp(-13, -9, u), lerp(-168, -158, u), lerp(47, 44, u)), V(lerp(3, 1, u), 40, lerp(24, 25, u)), 27, 0, .10, 0
    if shot == "pier": return V(.85, m[1] - 4.3, DECK + 1.10), V(.0, m[1] + 6, DECK + 1.75 + .35 * ss(1, 4, t)), 30, 0, .8, 1.8
    if shot == "birds": return V(-7.6, 118, 1.0), V(-1.5, 140, 1.9), 28, 0, 0, 0
    if shot == "stop": return V(.75, lerp(153.2, 155.2, ss(0, 4, t)), DECK + 1.12), V(.45, 175, DECK + 2.0), 45, 0, .25, 0
    if shot == "rise": return V(.05, lerp(153.3, 153.8, u), DECK + .92), V(.05, 760, lerp(78, 122, ss(.5, 7.5, t))), 33, 0, .22, 0
    if shot == "shadow": return V(lerp(46, 40, u), lerp(-64, -52, u), 88), V(lerp(-4, 0, u), lerp(180, 92, ss(0, 4, t)), 0), 28, lerp(-2, 1, u), .2, 0
    if shot == "eye": e = i + EYE_ILO; return e + V(.077, .215, -.002), e + V(.004, 0, -.0075), 120, 0, .035, 0
    if shot == "blackout": return V(-10, 186, 4.6), V(6, -60, 34), 30, 0, 0, 0
    if shot == "ascent":
        k = kite(shot, t); q = ss(.2, 2.8, t); a = V(.2, 153.6, DECK + 1.3); b = k + V(9, -27, lerp(5, -13, ss(1.5, 4, t))); return a * (1 - q) + b * q, lerp(V(.6, 175, DECK + 3.2), V(c[0], c[1], k[2] + 22 - 60 * ss(6, 8, t)), q), lerp(32, 24, q), lerp(0, 5, ss(2, 6, t)) - 4 * ss(6, 8, t), .3 + .5 * q, 0
    if shot == "unfold": return V(1.3, -79.5, DECK + 1.35), V(c[0] * .6, c[1], lerp(14, 372, ss(.6, 5.4, t))), 24, 0, .3, 0
    if shot == "hands": h = HAND + V(-.02, -73.9, DECK); return h + V(.10, lerp(-.80, -.70, u), -.34), h + V(-.02, 1.0, .235), 24, 0, .22, 0
    if shot == "volley": k = ss(.26, .72, t); return V(1.0, -78.6 + 1.0 * ss(.05, .5, t), DECK + 1.1), V(4, 60, DECK + lerp(92, lerp(34, 26, u), k)), lerp(18, 24, k), 0, 1.0 + 3.0 * math.exp(-max(t - .04, 0) * 2.5) * (t > .04), 0
    if shot == "run": return V(1.5 + .3 * math.sin(t), m[1] - 4.4 - .7 * math.sin(t * .8), DECK + 1.15), V(-.1, m[1] + 14, DECK + 3.6 + 1.0 * math.sin(t * .9)), 26, 2 * math.sin(t * 1.3), 2.0, 2.9
    if shot == "tower": k = ss(.75, 1.25, t); a = V(-.1, m[1] + 8, DECK + 1.4); b = V(9, m[1] - 70, DECK + 34); return V(1.7, m[1] + 5.0, DECK + .75), lerp(V(-8, m[1] - 14, DECK + 2), b, k), 24, -4 * k, 1.8, 2.9 if t < 2 else 0
    if shot == "dust": return V(lerp(.1, .3, u), m[1] - 1.7, DECK + 1.0), V(.15, m[1] + 1, DECK + .85), 40, 5 * math.sin(t * 1.1), 2.2, 0
    if shot == "found": return V(-.5, lerp(-131.6, -130.4, ss(0, 4, t)), DECK + 1.0), V(.55, -127.2, DECK + .72), 50, 0, .4, 0
    e = ss(-.4, 5.2, t); y = lerp(-134.4, -141.5, e); return V(.35, y, DECK + .50), V(lerp(5, 8, e), 60, DECK + .5 + .305 * (60 - y)), lerp(21, 19, e), 0, .2, 0
HAND, EYE_ILO = V(0, 0, .80), V(0, .10, 1.13)                                # set by the cast once bodies are loaded
def hand(t, seed, f): r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 6); return sum(a * math.sin(6.283 * q * t + p) for a, q, p in zip((1, .55, .30, .16, .07), (.23, .61, 1.07, 1.9, 3.3), ph)) / 1.5
def basis(shot, t):
    """camera position, right, up, forward, lens. Handheld = breathing and sway plus footfalls, never white noise"""
    p, q, lens, roll, a, st = camera(shot, t); d = np.linalg.norm(q - p); k = .0062 * a * 35 / max(lens, 24); g = clock(shot, t); foot = (abs(math.sin(math.pi * st * t)) - .6) if st else 0; p = p + V(.012 * a * hand(g, 7, 1), 0, (.030 * foot + .008 * hand(g, 8, 1)) * a); q = q + d * k * V(hand(g, 1, 1) + (.5 * math.sin(math.pi * st * t) if st else 0), 0, hand(g, 2, 1) + .9 * foot); f = (q - p) / np.linalg.norm(q - p); r = np.cross(f, V(0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); w = math.radians(roll + .5 * a * hand(g, 3, 1)); return p, r * math.cos(w) + u * math.sin(w), u * math.cos(w) - r * math.sin(w), f, lens
def hits():
    """every impact near the camera: (time, x, y, height, size). Shared by picture and sound"""
    r = np.random.default_rng(12); v, n, w = start("volley"), start("run"), start("tower"); H = [(v + .04 + .06 * i, r.uniform(-15, 15), r.uniform(-52, -8) if i % 2 else r.uniform(-60, -30), r.uniform(0, 20), r.uniform(3, 6)) for i in range(14)]; g = v + 1
    while g < w + 3: u = (g - v) / 14; y = -86 - 3.3 * (g - n) if g > n else -80; sd = r.choice([-1, 1]); H.append((g, sd * r.uniform(9, 17), y + r.uniform(6, 46) * (1 if r.random() < .8 else -.7), r.uniform(0, 14), r.uniform(2.5, 6))); g += lerp(.34, .13, u)
    return H
if __name__ == "__main__":
    print("shots", len(SHOTS), "frames", TOTAL, "seconds", TOTAL / FPS); sd = sun_dir(); eye = V(.5, 157.9, DECK + EYE); el = lambda h, g: math.degrees(math.atan2(where(g)[2] + h - eye[2], where(g)[1] - eye[1]))
    for g in np.arange(21, 41, 1.0): p = where(g); tip = p[1] - max(p[2] + 246, 0) / math.tan(math.radians(SUN_EL)); print("%.0f s root z %5.0f  horns %5.1f deg  skull %5.1f..%5.1f deg (sun 15)  shadow tip y %6.0f" % (g, p[2], el(246, g), el(75, g), el(140, g), tip))
    v = [np.linalg.norm(where(g + .5) - where(g - .5)) for g in np.arange(22, 60, .5)]; print("creature speed m/s max %.1f, biggest change per 0.5 s %.1f" % (max(v), max(abs(np.diff(v)))))
