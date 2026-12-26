"""GRAVEMOUTH, the scene: shots, blocking, creature performance and cameras.
World: metres, Z up. Sea is +Y, city is -Y, quay edge y=0, pier runs out along x=0. Every camera until the tower looks toward +Y, so left and right never flip."""
import numpy as np, math
FPS, W, H = 24, 1920, 804
SHOTS = [("city", 5), ("pier", 5), ("birds", 4), ("stop", 3.5), ("rise", 7), ("eye", 3), ("over", 2), ("shadow", 3), ("blackout", 4), ("ascent", 8), ("unfold", 5), ("gaze", 4), ("face", 4), ("hands", 2.5), ("volley", 3), ("wide", 5), ("run", 3), ("side", 3.5), ("tower", 5), ("dust", 3), ("found", 3.5), ("end", 4)]
T0 = 3.5                                                                    # story time of the first picture; the rise starts at 21 s on this clock whatever the opening does
NAMES = [n for n, _ in SHOTS]; LEN = {n: int(s * FPS) for n, s in SHOTS}; TOTAL = sum(LEN.values())
def start(n): return T0 + sum(LEN[m] for m in NAMES[:NAMES.index(n)]) / FPS
def frame(n, t=0.): return int(round((start(n) - T0 + t) * FPS))             # picture number in the film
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
CLOCK = dict(rise=22.0, eye=27.3, over=28.6, shadow=30.0)                                        # the light leaves his eye, then the whole city: both step back a little so we see the shadow arrive
CLOCK["wide"] = start("volley") - .2                          # the first volley again, seen from a kilometre away
def clock(shot, t): return CLOCK.get(shot, start(shot)) + t
# ---------------------------------------------------------------- the creature: one continuous performance over film time g
RISE = 30.0
def where(g):
    zl = -250 + RISE * (g - start("rise")); s = 52.0; z = 330 - s * math.log1p(math.exp(min((330 - zl) / s, 40))); br = ss(40, 48, g); bk = ss(start('dust') - .5, start('end') + 2.6, g); return V(20 * ss(34, 50, g) - 8 * bk, 760 - 470 * ss(33, 51, g) + 170 * bk, z + br * 4 * math.sin(g * .55) - 150 * bk)
def state(g):
    """same fields as the first film's creature rig"""
    v, r, tw, en = start("volley"), start("run"), start("tower"), start("end"); z0 = start("gaze"); p = where(g); fire = 1.0 if v + .02 < g < en - 1 else 0.0; kick = math.exp(-(g - v) * 2.2) if g > v else 0
    return dict(z=p[2], yaw=0., wing=ss(start("unfold") + .3, start("gaze") + .4, g), aim=ss(start("hands") - .2, start("hands") + 1.3, g), ribs=ss(50, 55, g), jaw=.30 * ss(49, 54, g) + .55 * ss(z0 + 2.0, z0 + 3.7, g) + .15 * kick, core=.35 + 1.0 * ss(49, 56, g), eyes=.12 * ss(37, 40, g), head=lerp(26, 6, ss(42, 53, g)) + 11 * ss(z0 - .6, z0 + 1.7, g) + 12 * ss(en, en + 3, g), head_yaw=31 * ss(start("dust"), start("found"), g) * (1 - ss(en + 1.1, en + 3.2, g)), gun=ss(r + 3, tw, g), charge=.8 * ss(z0 + 2.2, z0 + 3.9, g) + .5 * fire * (1 - ss(start("found") - .2, start("found") + 2.1, g)), recoil=0., sway=-3 * kick, t=g, fire=fire)
# ---------------------------------------------------------------- people: position, heading (0 = facing the sea, 180 = facing the city), action
def setoff(t, t0, dur):
    """seconds' worth of travel when speed grows smoothly from nothing at t0 to full at t0 + dur"""
    x = min(max((t - t0) / dur, 0), 1); return dur * (x ** 3 - x ** 4 / 2) + max(t - t0 - dur, 0)
def slow(t, t1, dur): return t - setoff(t, t1 - dur / 2, dur)                 # full speed, then to rest, having travelled t1
def doing(act): return act if isinstance(act, str) else (act[1] if act[2] > .5 else act[0])
def hold(shot, t):
    """how firmly they hold hands, 0 to 1. In the volley she lets go as she turns and takes his other hand"""
    if shot in ("stop", "rise", "over", "shadow", "eye", "blackout", "ascent", "unfold", "gaze", "face", "dust"): return 0.
    if shot == "hands": return float(ss(.02, .86, t))                          # apart since the sea drew back; now her hand finds his
    if shot == "volley": return float(1 - ss(.50, .85, t) + ss(1.32, 1.72, t))
    return -float(ss(1.75, 2.75, t)) if shot == "found" else 1.                  # below zero: not hands but an embrace
def look(shot, t): return lerp(0, 24, ss(1.5, 6, t)) if shot == "rise" else 26 if shot in ("over", "shadow", "eye", "ascent") else 30 * ss(1, 5, t) if shot == "unfold" else 18 if shot == "end" else 0
def tight(shot, t): return ss(.80, 1.06, t) if shot == "hands" else 1.
def people(shot, t):
    y0, d = dict(city=(20, 1), pier=(62, 1), birds=(104, 1)).get(shot, (0, 1)); w = 1.15
    if shot in ("city", "pier", "birds"): y = y0 + w * t; return dict(mara=(V(-.42, y, DECK), 0, "walk", t), ilo=(V(.36, y + .15, DECK), 0, "walk", t))
    if shot == "stop": a, b = slow(t, 2.6, .8), slow(t, .9, .7); return dict(mara=(V(-1.0, 152.5 + 1.0 * a, DECK), 0, ("stand", "walk", 1 - ss(2.25, 3.0, t), t, a, 0), t), ilo=(V(.55, 157.0 + .9 * b, DECK), 0, ("stand", "walk", 1 - ss(.60, 1.3, t), t, b, 0), t))
    if shot in ("rise", "over", "shadow", "eye", "blackout", "ascent"): return dict(mara=(V(-.55, 157.2, DECK), 0, "stand", t), ilo=(V(.55, 157.9, DECK), 0, "stand", t))
    if shot in ("unfold", "gaze", "face", "hands"): return dict(mara=(V(-.42, -74, DECK), 0, "stand", t), ilo=(V(.34, -73.8, DECK), 0, "stand", t))
    if shot == "wide": return dict(mara=(V(-.42, -82, DECK), 180, "run", t), ilo=(V(.34, -81.6, DECK), 180, "run", t))
    if shot == "volley": q = lambda d: ("stand", "run", ss(.85 + d, 1.35 + d, t), t, setoff(t, .85 + d, .3), 12 * ss(.85 + d, 1.3 + d, t) * (1 - .75 * ss(1.6 + d, 2.6 + d, t))); return dict(mara=(V(-.42, -74 - 3.3 * setoff(t, .90, .8), DECK), 180 * ss(.50, 1.25, t), q(0), t), ilo=(V(.34, -73.8 - 3.3 * setoff(t, 1.0, .8), DECK), 180 * ss(.62, 1.40, t), q(.1), t))
    if shot in ("run", "side"): t = t + (4 if shot == "side" else 1); y = -86 - 3.3 * t; return dict(mara=(V(-.34, y, DECK), 180, "run", t), ilo=(V(.24 if shot == "side" else .29, y + (.60 if shot == "side" else .16), DECK), 180, "run", t))
    if shot == "tower": a = slow(t, 2.0, .9); y = -118 - 3.3 * a; q = lambda d: ("stand", "run", 1 - ss(1.70 + d, 2.45 + d, t), t, a, -7 * ss(1.6, 2.0, t) * (1 - ss(2.2, 2.9, t))); return dict(mara=(V(-.34, y, DECK), 180, q(0), t), ilo=(V(.29, y + .16, DECK), 180, q(.08), t))
    if shot == "dust": k = ss(.75, 1.25, t); return dict(mara=(V(-.5 - .22 * ss(.5, 2.2, t), -126 + .10 * ss(.8, 2.4, t), DECK), 180 + 26 * math.sin(max(t - .5, 0) * 1.7), ("stand", "walk", .30 * ss(.5, .9, t), t, t * .35, 9 * ss(0, .5, t)), t), ilo=(V(.5 + .5 * ss(.8, 2.6, t), -125.4 + 1.6 * ss(.8, 2.6, t), DECK), 180 - 150 * ss(.45, 1.35, t), ("stand", "walk", .92 * k, t, 1.25 * setoff(t, .75, .5), 7), t))
    if shot == "found": k, q = ss(.9, 2.35, t), ss(1.3, 2.4, t); return dict(mara=(V(lerp(-.78, .10, k), lerp(-127.98, -127.75, k), DECK), 60 + 10 * (1 - k), ("stand", "walk", .92 * ss(.8, 1.2, t) * (1 - ss(1.95, 2.5, t)), t, 1.0 * setoff(t, .8, .5), 0), t), ilo=(V(lerp(.62, .405, q), lerp(-127.28, -127.575, q), DECK), 205 + 35 * q, ("stand", "walk", .6 * ss(1.25, 1.6, t) * (1 - ss(2.0, 2.45, t)), t, .8 * setoff(t, 1.25, .4), 0), t))
    return dict(mara=(V(-.40, -131, DECK), 0, "stand", t), ilo=(V(.32, -130.9, DECK), 0, "stand", t))
def kite(shot, t):
    """kite position; None when it is out of the story"""
    g = clock(shot, t); fl = V(.5 * math.sin(g * 1.7) + .2 * math.sin(g * 4.1), .4 * math.sin(g * 1.1), .4 * math.sin(g * 2.3)); p = people(shot, t)["ilo"][0]
    if shot == "pier": return p + V(1.0, 3.4, 8.0) + fl
    if shot == "city": return p + V(1.3, 6.5, 6.3) + fl
    if shot == "birds": return p + V(1.3, 6.5, 6.3 - 1.0 * ss(3, 5, t)) + fl * .6
    if shot == "stop": k = ss(.8, 3.4, t); return p + V(1.2, 6.2, lerp(5.3, 1.0, k)) + fl * .4 * (1 - k)
    if shot in ("rise", "eye", "blackout", "over", "shadow"): return p + V(1.25, 2.3, .72) + .12 * fl
    if shot == "ascent":
        c = where(g); u = ss(.5, 8.3, t); a = math.radians(lerp(-96, -60, u)); r = 152 - 40 * math.sin(math.pi * min(u * 1.05, 1)) ** 2; ring = V(c[0] + r * math.cos(a), c[1] + r * math.sin(a), lerp(8, c[2] + 238, u ** .92)); k = ss(.5, 3.4, t); return (p + V(1.25, 2.3, .9)) * (1 - k) + ring * k + fl * (1 + 1.6 * k)
    if shot == "end": return V(1.9 - .5 * t + .4 * math.sin(t * 2.1), -126.5 - .25 * t, DECK + 5.4 - .95 * t)
    return None
# ---------------------------------------------------------------- lightning: when, how strong, how far away (metres, for the thunder)
BOLT = [("ascent", 3.30, .75, 420), ("ascent", 4.98, 1.0, 260), ("ascent", 7.02, .70, 700), ("unfold", 2.70, .85, 900)]
def flash(g):
    """0..1. Each strike is a leader, a main stroke and a slow afterglow in the cloud: never more than two peaks a second"""
    f = 0.
    for sh, t, s, _ in BOLT:
        q = g - start(sh) - t
        if q > 0: f += s * (.45 * math.exp(-q / .045) * (q < .16) + (q > .16) * (math.exp(-(q - .16) / .13) + .38 * math.exp(-(q - .16) / .42)))
    return min(f, 1.25)
def eye_push(t): return lerp(.90, .36, ss(.55, 3.1, t))
def eye_focus(t): return float(np.linalg.norm(V(.055, .175, -.018))) * eye_push(t) - .0008
def fright(t):
    """his eye: awake in the sun, then it sees. Gaze (right, up), pupil, turn, how wide the lids are"""
    j = ss(.62, .70, t); tr = .35 * ss(.7, 1., t) * (math.sin(t * 41) * .6 + math.sin(t * 67 + 1) * .4); return (2.5 - 2.7 * j + .9 * ss(1.55, 1.60, t) + tr, -3 + 5 * j + 1.6 * ss(1.55, 1.60, t) + 1.2 * ss(2.3, 2.36, t) + .5 * tr), .24 - .03 * ss(.66, .8, t) + .24 * ss(1.0, 2.6, t), math.pi, .72 * ss(.66, .84, t) + .28 * ss(1.0, 2.2, t) + .012 * math.sin(t * 37) * ss(.8, 1.1, t)
# ---------------------------------------------------------------- camera: position, target, lens, roll, handheld amount, step rate
def acting(t):
    """Mara's face over four seconds: awe, then fear, then her eyes find Ilo and she decides"""
    k = lambda *p: float(np.interp(t, p[::2], p[1::2])); e = lambda a, b: float(ss(a, b, t)); dn = e(2.16, 2.34); bl = max(0, 1 - abs(t - 2.14) / .085); br = math.sin(6.283 * (t * .62 + .1)); s1 = 1.6 * (e(.70, .74) - e(1.32, 1.36)); fear = .45 + .55 * e(.5, 1.5) - .22 * e(2.6, 3.4)
    return dict(dart=(-(2.0 + s1) * (1 - dn) - 12 * dn - 1.2 * e(3.0, 3.05), 15 * (1 - dn) - 15.5 * dn + .8 * e(1.02, 1.06)), pupil=.36 + .08 * e(.2, 1.4), tilt=(9 + 1.6 * e(.2, 1.4) - 15 * e(2.22, 2.95), -5.5 * e(2.2, 2.9)), ex=dict(jaw=1.2 + 2.1 * e(.35, 1.3) + .5 * br * (1 - e(2.6, 3.2)) - 1.9 * e(2.7, 3.4), wide=5 + 5 * e(.3, 1.2) - 30 * bl - 5.5 * dn, lowlid=2.5 * e(.6, 1.5) + 2.5 * e(2.9, 3.5), fear=fear, knit=.25 * e(.8, 1.6) + .40 * e(2.7, 3.4), stretch=.35 * e(.4, 1.4) + .25 * e(2.8, 3.4)), rise=.0035 * br)
def camera(shot, t):
    u = t / (LEN[shot] / FPS); g = clock(shot, t); P = people(shot, t); m, i = P["mara"][0], P["ilo"][0]; c = where(g)
    if shot == "city": return V(lerp(-13, -9, u), lerp(-168, -158, u), lerp(47, 44, u)), V(lerp(3, 1, u), 40, lerp(24, 25, u)), 27, 0, .10, 0
    if shot == "pier":                                                         # from behind his kite, straight down: two small people, and their long shadows walking hand in hand. We never see a face; their hands are the story
        k = ss(-.4, 4.2, t); n_ = ss(2.2, 6.4, t); a = kite(shot, t) + V(.55, 1.15, 1.55); c_ = .5 * (m + i); b = V(c_[0] + .35, c_[1] + .1, DECK + 11.8 - 2.5 * n_); return lerp(a, b, k), lerp(i + V(.2, -1.0, .9), V(c_[0] + .25, c_[1] - 2.45, DECK), k), lerp(24, 22, k), lerp(-13, 4, ss(-.3, 5.6, t)), .30, 0
    if shot == "birds": return V(-7.6, 118, 1.0), V(-1.5, 140, 1.9), 28, 0, 0, 0
    if shot == "stop": return i + V(lerp(.62, .52, u), lerp(-2.75, -2.10, ss(0, 3.4, t)), .17), i + V(lerp(.50, .62, u), 6, lerp(2.35, 1.95, ss(.6, 3.2, t))), 20, lerp(-3.5, -1, u), .16, 0      # flat on the planks behind his boots: he is a giant here, for the last time
    if shot == "rise": return V(.05, lerp(153.3, 153.8, u), DECK + .92), V(.05, 760, lerp(78, 122, ss(.5, 7.5, t))), 33, 0, .22, 0
    if shot == "over": return V(lerp(-16, -14, u), lerp(-172, -166, u), lerp(112, 109, u)), V(-20, lerp(118, 62, ss(-.4, 2.3, t)), 0), 29, lerp(-1.2, .8, u), .22, 0      # high in the city, towards the sun: only the shadow, its horns running at us over the bright harbour
    if shot == "shadow": t = t + 1; u = t / 4; return V(lerp(-9, -8, u), lerp(-168, -164, u), lerp(41, 42, u)), V(lerp(1, 4, u), 40, lerp(33, 51, ss(.3, 3.6, t))), 23, lerp(0, 1.2, ss(2.2, 4, t)), .16 + .35 * ss(2.6, 3.6, t), 0      # the first view of the film again: the same roofs, the same street, and now this in front of the sun
    if shot == "eye": e = i + EYE_ILO; k = eye_push(t); return e + V(-.0007, .0091, 0) + V(.055, .175, -.018) * k, e + V(.0012 * k - .0007, .0091, -.0030 * k + .0010), 120, lerp(-2.5, 1.5, ss(0, 3, t)), .030, 0      # into his iris, until the thing rising is inside it
    if shot == "blackout": return V(-10, 186, .92), V(6, -60, 19), 27, 0, 0, 0      # at the waterline: every light goes out twice
    if shot == "ascent":
        k = kite(shot, t); q = ss(.2, 2.8, t); a = V(.2, 153.6, DECK + 1.3); o = V(k[0] - c[0], k[1] - c[1], 0); o /= np.linalg.norm(o); up = ss(4.9, 7.7, t); d2 = V(-95, 95, 0) - k * [1, 1, 0]; d2 /= np.linalg.norm(d2); e = d2 * up - o * (1 - up); e /= np.linalg.norm(e); s_ = V(e[1], -e[0], 0); b = k - e * lerp(9.5, 9, up) + s_ * lerp(4, 2.5, up) + V(0, 0, lerp(-4, 9.5, ss(4.7, 6.3, t))); ax = V(c[0], c[1], 0)
        b2 = ax * .42 + (k * [1, 1, 0]) * .58 + V(0, 0, k[2] + lerp(26, 6, ss(1.5, 4, t))); b2 = b2 * (1 - up) + (V(-95, 95, 60) * .55 + (c + V(0, -60, 88)) * .45) * up; return a * (1 - q) + b * q, lerp(V(.6, 175, DECK + 3.2), b2, q), lerp(32, 21, q), lerp(0, 6, ss(2, 6, t)) - 5 * ss(6, 8, t), .3 + .5 * q, 0
    if shot == "unfold": k = ss(2.80, 3.85, t); a = math.radians(lerp(-40 + 1.2 * t, 41, k)); p = V(1.3, -79.5, DECK + lerp(1.15, 1.35, k)); f_ = lerp(V(.06, 2.05, 0), V(c[0] * .6 - 1.3, c[1] + 79.5, 0), k ** 2.2); f_ = f_ / np.linalg.norm(f_); return p, p + (f_ * math.cos(a) + V(0, 0, math.sin(a))) * 100, lerp(22, 24, k), lerp(-3, 1.5, k), .22, 0      # its wings open upside down in a puddle; lightning shows us what they are; then we dare to look up
    if shot == "hands": h = HAND + V(-.02, -73.9, DECK); return h + V(.055, lerp(-.56, -.43, ss(-.2, 1.7, t)), -.215), h + V(.035, 1.0, lerp(.40, .60, ss(.1, 1.0, t))), 32, 0, .22, 0
    if shot == "gaze": h = where(start(shot) + t); e = ss(-.6, 4.4, t); return V(h[0] - 30 + 16 * e, h[1] - 262 + 52 * e, h[2] + 58 - 6 * e), V(h[0], h[1] - 34, h[2] + 106 - 12 * e), 37, lerp(-13, 0, ss(.2, 3.1, t)), .35, 0
    if shot == "face": e = ss(-.5, 4.5, t); return m + V(.36 - .12 * e, lerp(1.36, 1.16, e), 1.505), m + V(.015, .10, 1.537), 85, 0, .30, 0
    if shot == "wide": e = ss(-1, 7, t); return V(lerp(930, 900, e), lerp(424, 398, e), 12 + 3 * e), V(-13, lerp(52, 40, e), 262), 16.5, 0, .25, 0
    if shot == "volley": k = ss(.28, .86, t); y = m[1] * .55 + i[1] * .45; a = V(1.0, -78.6 + .7 * ss(.05, .5, t), DECK + 1.1); b = V(.62 - .25 * ss(1, 3, t), y - 3.75, DECK + 1.02 + .10 * math.sin(t * 5.2)); d = b * k + a * (1 - k); return d, V(lerp(4, -.10, k), lerp(60, y, k ** 1.6), DECK + lerp(92, 1.58 + .05 * math.sin(t * 3.1), k ** .55)), lerp(18, 27, k), -2.5 * k, 1.0 + 3.0 * math.exp(-max(t - .04, 0) * 2.5) * (t > .04), 0
    if shot == "run":                                                          # low in front of them; the operator tips up, sees it, cannot hold it, and comes back to them
        k = ss(.25, 1.05, t) - .55 * ss(2.25, 2.9, t); p = V(.95 + .22 * math.sin(t), m[1] - 3.7 - .35 * math.sin(t * .8), DECK + .62); a = math.radians(lerp(9, 27.5, k)); return p, p + V(-.045 + .03 * math.sin(t * .9), math.cos(a), math.sin(a)) * 60, lerp(19, 16, k), lerp(2, -5, k) + 1.5 * math.sin(t * 1.3), 2.0, 2.9
    if shot == "side": y = lerp(m[1], i[1], .5) - .15 + .45 * math.sin(t * 1.1 + .4); return V(3.55 - .25 * math.sin(t * .9), y - .35, DECK + 1.12), V(-.2, y + .25 + .3 * math.sin(t * 1.4), DECK + 1.18), 27, 1.5 * math.sin(t * 1.7), 2.2, 2.9
    if shot == "tower": k = ss(.26, .80, t); a = V(-.1, m[1] + 8, DECK + 1.4); b = V(9, m[1] - 70, DECK + 34); d = ss(2.35, 3.35, t); b = lerp(b, V(-3, m[1] - 70, DECK + 10.5), d); return V(1.7, m[1] + 5.0, DECK + lerp(.75, 1.05, d)), lerp(V(-8, m[1] - 14, DECK + 2), b, k), 24, -15 * ss(.9, 3.0, t) * (1 - .55 * ss(3.4, 4.6, t)), 1.8, 2.9 if t < 2 else 0
    if shot == "dust": return V(lerp(.1, .3, u), m[1] - 1.7, DECK + 1.0), V(.15, m[1] + 1, DECK + .85), 40, 5 * math.sin(t * 1.1), 2.2, 0
    if shot == "found":                                                        # round them, closing in, until there is nothing else
        k = ss(-.3, 3.6, t); a = math.radians(lerp(-106, -62, k)); r = lerp(4.3, 3.1, k); o = V(.28, -127.65, DECK); return o + V(r * math.cos(a), r * math.sin(a), lerp(.85, 1.22, k)), o + V(0, 0, lerp(1.02, 1.20, k)), 38 + 9 * k, lerp(-2, 0, k), .4, 0
    e = ss(-.4, 4.3, t); y = lerp(-134.4, -141.5, e); return V(.35, y, DECK + .50), V(lerp(5, 8, e), 60, DECK + .5 + .305 * (60 - y)), lerp(21, 19, e), 0, .2, 0
HAND, EYE_ILO = V(0, 0, .80), V(0, .10, 1.13)                                # set by the cast once bodies are loaded
def hand(t, seed, f): r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 6); return sum(a * math.sin(6.283 * q * t + p) for a, q, p in zip((1, .55, .30, .16, .07), (.23, .61, 1.07, 1.9, 3.3), ph)) / 1.5
_J = []
def jolt(shot, t, p):
    """how hard the ground kicks the camera now: every blast, when its shock front gets here"""
    if shot == "wide": q = t - 3.32; return (1.5 * math.exp(-q * 1.5) * (1 - math.exp(-q * 40)), q) if q > 0 else (0., 0.)
    if shot not in ("volley", "run", "side", "tower", "dust"): return 0., 0.
    if not _J: _J.append(np.array(hits()))
    H, g = _J[0], start(shot) + t; d = np.hypot(H[:, 1] - p[0], H[:, 2] - p[1]); q = g - H[:, 0] - d / 340; e = np.where((q > 0) & (q < 1.2), H[:, 4] / (d + 9) * np.exp(-np.clip(q, 0, 9) * 6.5), 0); a = 1.9 * float(np.sqrt((e**2).sum()))
    k = g - start("tower") - .34; a += .95 * math.exp(-k * 3.2) if 0 < k < 3 and shot == "tower" else 0                       # the throat gun's own shock
    if shot in ("tower", "dust"): k = g - start("tower") - 2.95; a += .75 * math.exp(-k * 1.1) if k > 0 else 0
    return min(a, 1.), g
SHUT = dict(volley=.27, wide=.33, run=.25, side=.27, tower=.30)                                                                       # part of each frame the shutter stays open; .5 = the film standard of 180 degrees. In the attack about half of that, as war films do it: harder, crisper, every stone and every face readable
def basis(shot, t):
    """camera position, right, up, forward, lens. Handheld = breathing and sway plus footfalls, never white noise"""
    p, q, lens, roll, a, st = camera(shot, t); d = np.linalg.norm(q - p); k = .0062 * a * 35 / max(lens, 24); g = clock(shot, t); foot = (abs(math.sin(math.pi * st * t)) - .6) if st else 0; p = p + V(.012 * a * hand(g, 7, 1), 0, (.030 * foot + .008 * hand(g, 8, 1)) * a); q = q + d * k * V(hand(g, 1, 1) + (.5 * math.sin(math.pi * st * t) if st else 0), 0, hand(g, 2, 1) + .9 * foot); a_, s_ = jolt(shot, t, p); p = p + a_ * V(.020 * math.sin(s_ * 61), 0, .034 * math.sin(s_ * 73 + 1)); q = q + d * a_ * 24 / max(lens, 20) * V(.010 * math.sin(s_ * 67 + 2) + .006 * math.sin(s_ * 41), 0, .015 * math.sin(s_ * 83) + .008 * math.sin(s_ * 37 + 1)); f = (q - p) / np.linalg.norm(q - p); r = np.cross(f, V(0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); w = math.radians(roll + .5 * a * hand(g, 3, 1)); return p, r * math.cos(w) + u * math.sin(w), u * math.cos(w) - r * math.sin(w), f, lens
def hits():
    """every impact near the camera: (time, x, y, height, size). Shared by picture and sound"""
    r = np.random.default_rng(12); v, n, w = start("volley"), start("run"), start("tower"); H = [(v + .04 + .06 * i, r.uniform(-15, 15), r.uniform(-52, -8) if i % 2 else r.uniform(-60, -30), r.uniform(0, 20), r.uniform(3, 6)) for i in range(14)]; g = v + 1
    while g < w + 3: u = (g - v) / 14; y = -86 - 3.3 * (g - n + 1) if g > n else -80; sd = r.choice([-1, 1]); H.append((g, sd * r.uniform(9, 17), y + r.uniform(6, 46) * (1 if r.random() < .8 else -.7), r.uniform(0, 14), r.uniform(2.5, 6))); g += lerp(.34, .13, u)
    q, s0 = np.random.default_rng(8), start("side"); H += [(s0 + .10 + .42 * k + q.uniform(-.06, .06), -q.uniform(14, 16), -86 - 3.3 * (s0 + .42 * k - n + 1) + q.uniform(.6, 6.5), q.uniform(2.5, 11), q.uniform(2.8, 4.8)) for k in range(8)]; O = []
    for h in sorted(H): sh, t = locate(int((h[0] - T0) * FPS)); c = camera(sh, t)[0]; O.append((*h[:4], min(h[4], .27 * float(np.hypot(c[0] - h[1], c[1] - h[2])))))       # nothing bigger than a third of its distance to the lens
    return O
if __name__ == "__main__":
    print("shots", len(SHOTS), "frames", TOTAL, "seconds", TOTAL / FPS); sd = sun_dir(); eye = V(.5, 157.9, DECK + EYE); el = lambda h, g: math.degrees(math.atan2(where(g)[2] + h - eye[2], where(g)[1] - eye[1]))
    for g in np.arange(21, 41, 1.0): p = where(g); tip = p[1] - max(p[2] + 246, 0) / math.tan(math.radians(SUN_EL)); print("%.0f s root z %5.0f  horns %5.1f deg  skull %5.1f..%5.1f deg (sun 15)  shadow tip y %6.0f" % (g, p[2], el(246, g), el(75, g), el(140, g), tip))
    v = [np.linalg.norm(where(g + .5) - where(g - .5)) for g in np.arange(22, 60, .5)]; print("creature speed m/s max %.1f, biggest change per 0.5 s %.1f" % (max(v), max(abs(np.diff(v)))))
