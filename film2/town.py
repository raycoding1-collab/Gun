"""The harbour city: one deterministic list of everything built, shared by the rough cut and the final scene."""
import numpy as np, math
DECK = 3.0
def layout(seed=8):
    r = np.random.default_rng(seed); L = []; add = lambda k, x, y, w, d, h, **q: L.append(dict(kind=k, x=x, y=y, w=w, d=d, h=h, seed=int(r.integers(1e6)), **q))
    for sd in (-1, 1):                                                       # the avenue: shoulder-to-shoulder fronts with side streets
        y = -27.0; n = 0
        while y > -640:
            w = r.uniform(11, 23); d = r.uniform(14, 24); h = r.choice([11, 14.5, 18, 21.5, 25]) + r.uniform(0, 1.5) + (8 if y < -260 else 0); 
            if not (sd > 0 and -222 < y - w / 2 < -186): add("shop", sd * (16 + d / 2), y - w / 2, d, w, h)
            y -= w; n += 1
            if n % 4 == 0: y -= 10
        x = 44.0
        while x < 420: w = r.uniform(14, 30); d = r.uniform(14, 22); add("shop", sd * (x + w / 2), -27 - d / 2, w, d, min(r.uniform(12, 34), 20 if sd < 0 and x < 130 else 40)); x += w + (9 if r.random() < .25 else 0)
    add("fall", 34, -204, 26, 28, 118)
    T = [(b["x"], b["y"], max(b["w"], b["d"])) for b in L]; k = 0
    while k < 210:
        x, y = r.uniform(-900, 900), -abs(r.normal(60, 480)) - 62; w, d = r.uniform(22, 44, 2); k += 1
        if abs(x) < 46 + w / 2 or any(abs(x - a) < (w + c) * .5 + 3 and abs(y - b) < (d + c) * .5 + 3 for a, b, c in T): continue
        h = r.uniform(38, 95) * (1 + 1.5 * math.exp(-((abs(x) - 230) / 210)**2) * math.exp(-((y + 420) / 330)**2)); add("tower", x, y, w, d, h); T.append((x, y, max(w, d)))
    for x in (-150, -196, 128, 176, 232): add("crane", x, -7, 12, 16, 46)
    for x, y, w, h in ((-215, 330, 54, 12), (180, 520, 38, 9), (-420, 780, 70, 14), (95, 250, 16, 5), (-60, 420, 14, 5)): add("ship", x, y, w, w * .2, h)
    for i in range(46): add("car", (5.2 if i % 2 else -5.2) + (3.0 if i % 4 > 1 else 0) * (1 if i % 2 else -1), -34 - 11.5 * (i // 2) + r.uniform(-2.5, 2.5), 1.85, 4.4, 1.45)
    for y in range(-34, -600, -26): add("lamp", 12.2, y, .2, .2, 8.2); add("lamp", -12.2, y - 13, .2, .2, 8.2)
    for y in range(8, 166, 22): add("lamp", 4.5, y, .16, .16, 5.4); add("lamp", -4.5, y + 11, .16, .16, 5.4)
    return L
