"""Light by story time: one sun, one sky, one darkness. All numbers in the renderer's linear units."""
import numpy as np, math, story as ST
A = lambda *v: np.array(v, float)
mixa = lambda a, b, u: np.asarray(a) * (1 - u) + np.asarray(b) * u
PUSH = dict(blackout=1.35, rise=.70, city=.78, stop=.80, birds=.90, shadow=.82, over=1.7, gaze=1.95, face=1.25, wide=1.25, ascent=1.75, unfold=1.6, hands=1.5, tower=1.9, pier=1.75, run=.80, side=.62, dust=1.05, volley=.55, found=1.5, end=1.2)                 # exposure the operator would set for the shot
def pale(c, k=.42):
    """fire bright enough to light a street is pale amber, not orange: keep its brightness, take out part of its colour"""
    y = c @ np.array([.2126, .7152, .0722]); return c * (1 - k) + k * y[:, None] * np.array([1.18, .97, .72])
EMBER = dict(tower=.60, side=.80, volley=.85, dust=.105, found=.125, end=.26)                                    # after the attack fire is an accent in cold ash, no longer the light of the whole street
def look(shot, t):
    c, g = ST.clock(shot, t), ST.start(shot) + t; d = .10 if shot == "over" else ST.ss(27.0, 33.4, c) if shot != "shadow" else .10 + .28 * ST.ss(0, 2.6, t + 1) + .50 * ST.ss(2.7, 4.0, t + 1); eye = ST.ss(31.8, 34.4, c); att = ST.ss(ST.start("volley"), ST.start("run") + 3, g); end = ST.ss(ST.start("dust"), ST.start("end"), g)
    zen = mixa(mixa(A(.050, .120, .285), A(.0085, .0155, .029), d), A(.012, .019, .037), att); hor = mixa(mixa(A(.27, .345, .42), A(.075, .110, .140), d), A(.060, .086, .128), att); am = mixa(A(.17, .235, .33), A(.034, .050, .072), d)
    if shot in ("rise", "over", "shadow"): am = mixa(am, A(.262, .243, .222) * (am.sum() / .727), .85)                      # spray in its shade takes its light from the wide warm haze around it, not from the blue above
    ash = {"dust": 1., "found": 1., "end": 1.}.get(shot, 0.); zen, hor, am = mixa(zen, A(.060, .094, .140), ash), mixa(hor, A(.135, .195, .272), ash), mixa(am, A(.105, .165, .250), ash)      # daylight finding its way back through dust
    fl = ST.flash(g); zen = zen + A(.085, .115, .170) * fl; hor = hor + A(.30, .37, .50) * fl; am = am + A(.10, .13, .19) * fl
    return dict(dark=d, bolt=fl, sun=5.0 * (1 - d)**1.3, sun_col=A(1., .80, .56), sunc=A(2.5, 1.95, 1.30) * max((1 - d)**1.2, .012), zen=zen, hor=hor, am=am, amb=1., glow=.8 - .35 * d, disc=210. * (1 - d) ** 2 + .01, fog=(mixa(.80, 1.55, d) + .25 * att + .15 * end) * (1 - .70 * ST.ss(-.8, 2.4, t) if shot == "end" else 1.25 if shot == "shadow" else .8 if shot == "over" else 1.), cover=.44, veil=.62 * ST.ss(24.5, 38, c), rveil=ST.lerp(-400, 7000, ST.ss(24.5, 40, c)), expo=ST.lerp(.92, 2.15, eye) * (1 - .30 * att) * (1 + (2.1 - .8 * ST.ss(1.6, 2.6, t)) * (1 - ST.ss(2.75, 3.6, t)) if shot == "unfold" else ST.lerp(.68, 1.06, ST.ss(1.6, 2.7, t)) * (1 - .42 * ST.ss(2.9, 3.7, t)) if shot == "tower" else 1.) * PUSH.get(shot, 1.) * ((1 + .6 * ST.ss(.35, 1.3, t)) if shot == "volley" else 1.) * ((1 + 2.2 * ST.ss(1.45, 2.7, t)) if shot == "eye" else 1.) * ((1 + .55 * ST.ss(3.6, 4.8, t)) if shot == "ascent" else 1.), power=1. if c < ST.start("blackout") + 1.4 else 0.)
def power_at(b, g):
    """window light of a building: people switch lamps on as it darkens; districts then drop out from the harbour inland"""
    r = np.random.default_rng(b["seed"]); B = ST.start("blackout"); on = ST.ss(B - 1.6 + 1.4 * r.random(), B - 1.0 + 1.5 * r.random(), g); off = ST.start("blackout") + 1.5 + 1.7 * min(abs(b["y"]) / 700, 1) + .15 * (int(abs(b["x"]) / 90) % 3); fl = (int(g * 24) % 3 != 0) if off - .28 < g < off else 1; return on * (g < off) * fl * r.uniform(.30, .95)
def last_lamp(g):
    """the lamp over the two of them outlives the others, stutters, and goes"""
    B = ST.start("blackout"); q = g - B
    if q < .25 or q > 3.12: return 0.
    if q < 1.0: return lamps_at(g)
    return 1. if q < 2.55 else (.15 if int(g * 24) % 4 in (1, 2) else .8) * (1 - .4 * ST.ss(2.55, 3.1, q))
def lamps_at(g): B = ST.start("blackout"); return 0. if g < B + .25 or g > B + 1.55 else (0. if g < B + 1.0 and int(g * 24 * .7) % 3 == 0 else 1.)
