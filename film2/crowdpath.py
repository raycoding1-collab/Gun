"""Where each runner of the crowd is, picture by picture. They part around Mara and Ilo and around the lens, and swerve round parked cars, lamp posts, bins and wreckage early enough to look like a choice."""
import numpy as np, math, story as ST
BODY = .40                                                                     # half a running person, elbows included
def solids(cars=(), lamps=(), clutter=()):
    """rows of x, y, half width, half length, and how far ahead a runner starts to swerve"""
    return np.array([(x, y, .95, 2.25, 3.4) for x, y in cars] + [(x, y, .22, .22, 1.8) for x, y in lamps] + [(x, y, a, b, 1.9) for x, y, a, b in clutter] or np.zeros((0, 5)), float)
def tune(CR): CR[25]["sp"] = 3.7; return CR                                       # this one ran through two others at the end of the street
def ease(k): k = np.clip(k, 0, 1); return k * k * (3 - 2 * k)
def turn(d): return ST.start("tower") + 2.45 + .09 * d["ph"]                       # when this one stops and runs back: the tower is down in front of them
def raw(d, i, g):
    """the straight run, before anything is in the way"""
    blast = ST.start("volley"); g0 = min(ST.start("unfold") + d["d"] + (5.2 if i % 4 else 0), blast + .15 + .7 * (d["ph"] / 12)); far = lambda q: (lambda m: m - .5 * (1 - math.exp(-2 * m)))(max(q - g0 - .35, 0)); r = max(g - g0, 0); m2 = far(g); y = d["y"] - d["sp"] * m2; lim = 14.7 - .7 * (i % 3); x = max(min(d["x"] + d["dr"] * d["sp"] * far(min(g, turn(d))), lim), -lim); fl = g - turn(d); back = 0.
    if fl > 0 and r > .35: b = max(fl - .45, 0); y += d["sp"] * min(fl, 9) - d["sp"] * .30 * (1 - math.exp(-fl * 3)) + 1.25 * d["sp"] * b; m2 += b * .25; back = ST.ss(.05, .5, fl)
    return x, y, r, m2, back
def swerve(d, i, shot, t, x, y, OB):
    P = ST.people(shot, t); mid = (P["mara"][0] + P["ilo"][0]) / 2; cam = ST.basis(shot, t)[0] if shot in ("volley", "run", "tower", "dust", "side") else mid; lo, hi = sorted((mid[1] + (.6 if mid[1] > cam[1] else -.6), cam[1])); f = min(max((y - cam[1]) / ((mid[1] - cam[1]) or 1), 0), 1); xc = cam[0] + (mid[0] - cam[0]) * f if shot != "side" else mid[0]; dy = max(lo - y, y - hi, 0); sd = 1 if d["x"] > mid[0] else -1
    x += sd * min(max(1.45 - sd * (x - xc), 0), 2.6) * math.exp(-(dy / 1.5) ** 2)
    if len(OB):                                                              # the side to pass on is fixed by the straight run, so nobody changes their mind in the middle; on the way back it is the side they are on
        q = OB[np.abs(OB[:, 1] - y) < OB[:, 3] + BODY + OB[:, 4]]; g = ST.start(shot) + t; T = turn(d); own = .04 + .60 * (i * .618 % 1)
        for cx, cy, a, b, L in q[np.argsort(-q[:, 2])]:
            xc = max(min(d["x"] + d["dr"] * max(d["y"] - cy, 0), 14.6), -14.6)
            if g > T: xt, yt = raw(d, i, T)[:2]; xc = xt if abs(cy - yt) > b + BODY + L else xc
            s = 1 if xc >= cx else -1; o = own if a > .5 else own * .3
            if abs(cx + s * (a + BODY + o)) > 15.4: s = -s
            x += s * max(a + BODY + o - s * (x - cx), 0) * float(ease(1 - (abs(cy - y) - b - BODY) / L))
    return x
def at(d, i, shot, t, OB):
    """x, y, seconds running, distance clock, heading in degrees"""
    g = ST.start(shot) + t; x0, y, r, m2, k = raw(d, i, g); x = swerve(d, i, shot, t, x0, y, OB); hd = (180 + math.degrees(-d["dr"])) * (1 - k)
    if r > .35: e = 1 / 24; x1, y1 = raw(d, i, g + e)[:2]; v = ((swerve(d, i, shot, t + e, x1, y1, OB) - x1) - (x - x0)) / e; a = max(min(math.degrees(math.atan2(v, max(abs(y1 - y) / e, 1.2))), 38), -38); hd += a * (2 * k - 1)      # the body turns with the swerve
    return x, y, r, m2, hd
def day(d, i, g):
    """a stroller on the pier: clear of the benches and rail lamps, walking round in a loop that is never seen closing"""
    dr = 1 if d["hd"] == 0 else -1; y = 6 + (d["y"] + (0 if d["still"] else dr * 1.05 * g) - 6) % 144; return math.copysign(min(abs(d["x"]), 3.4) - (.75 if i == 11 else 0), d["x"]), y       # number 11 would have walked through number 0
def walk(d, i, g, OB):
    """a stroller on the pavement: passes lamp posts, bins and boxes on the house side"""
    dr = 1 if d["hd"] == 0 else -1; x, y = d["x"], d["y"] + dr * 1.05 * g; s = 1 if x > 0 else -1; q = OB[(OB[:, 0] * s > 11) & (np.abs(OB[:, 1] - y) < 3)]
    for cx, cy, a, b, L in q[np.argsort(q[:, 2])]: x += s * max(a + BODY + .7 * (i * .618 % 1) - s * (x - cx), 0) * float(ease(1 - (abs(cy - y) - b - .3) / 1.4))
    return x, y
