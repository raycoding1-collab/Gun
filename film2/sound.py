"""Soundtrack for the scene. python sound.py SFX_DIR OUT.wav  (recordings: Mixkit Sound Effects Free License; never stored in the repo)
Everything is placed from story.py, so picture and sound share one clock. Sound travels at 340 m/s."""
import numpy as np, sys, os, math, glob, subprocess, json, story as ST
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d as uniform_filter1d_
SR = 48000; T0 = ST.T0; D = T0 + ST.TOTAL / ST.FPS; N = int(ST.TOTAL / ST.FPS * SR); T = T0 + np.arange(N) / SR; r = np.random.default_rng(7); AT = {n: ST.start(n) for n in ST.NAMES}; SFX = sys.argv[1]; C = 340.0; C_ = {}
def filt(x, lo=None, hi=None, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos") if lo and hi else butter(o, lo or hi, "high" if lo else "low", fs=SR, output="sos"), x, axis=0)
def rec(i, a=0, b=None, speed=1.0, lo=None, hi=None, fi=.004, fo=.08, rev=False):
    """a recording, trimmed, played at another speed (slower = bigger), loudness-matched"""
    if i not in C_: f = glob.glob(f"{SFX}/{i}.*")[0]; x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, "f4").astype(float); C_[i] = filt(x, 18)
    x = C_[i][int(a * SR):int(b * SR) if b else None]; x = x[::-1] if rev else x
    if speed != 1: x = np.interp(np.arange(int(len(x) / speed)) * speed, np.arange(len(x)), x)
    if lo or hi: x = filt(x, lo, hi)
    n = int(.4 * SR); e = np.sqrt((lambda c: (c[n:] - c[:-n]).max() / n)(np.concatenate([[0], np.cumsum(x**2)])) if len(x) > n else (x**2).mean() + 1e-12); x = x / (e + 1e-9) * .2; k = np.ones(len(x)); q = min(int(fi * SR), len(x) // 2); p = min(int(fo * SR), len(x) // 2); k[:q] = np.linspace(0, 1, q) if q else 1; k[len(x) - p:] = np.linspace(1, 0, p) if p else 1; return x * k
def hit(x, pre=.012):
    """a recording cut so that it starts with its hit, not with the breath before it"""
    h = 240; n = len(x) // h; e = np.sqrt((x[:n * h].reshape(n, h)**2).mean(1)); x = x[max(0, int(np.argmax(e >= .6 * e.max())) * h - int(pre * SR)):].copy(); q = int(pre * SR); x[:q] *= np.linspace(0, 1, q)**2; return x
def loop(i, L, xf=.6, **k):
    x = rec(i, fi=.001, fo=.001, **k); f = int(xf * SR); f = min(f, len(x) // 3); out = np.zeros(int(L * SR) + len(x)); w = np.ones(len(x)); w[:f] = np.sqrt(np.linspace(0, 1, f)); w[-f:] = np.sqrt(np.linspace(1, 0, f)); p = 0
    while p < L * SR: out[p:p + len(x)] += x * w; p += len(x) - f
    return out[:int(L * SR)]
class Bus:
    def __init__(s): s.d, s.w = np.zeros((N, 2)), np.zeros((N, 2))
    def put(s, x, t, g=1., pan=0., send=.2, wide=0.):
        i = int(round((t - T0) * SR)); x = x[max(-i, 0):]; i = max(i, 0)
        if i >= N: return
        x = x[:N - i]; a = (np.clip(pan, -1, 1) + 1) * math.pi / 4; L, R = x * math.cos(a), x * math.sin(a)
        if wide: q = int(.017 * SR); R = R * (1 - wide) + np.pad(L, (q, 0))[:len(L)] * wide
        y = np.stack([L, R], 1) * g; s.d[i:i + len(x)] += y; s.w[i:i + len(x)] += y * send
def env(*p): t, v = zip(*p); return np.interp(T, t, v)
def bed(bus, x, e, wide=.5, send=.1): x = np.pad(x, (0, max(0, N - len(x))))[:N] * e; q = int(.019 * SR); y = np.stack([x, np.roll(x, q) * wide + x * (1 - wide)], 1); bus.d += y; bus.w += y * send
Pi, Bi, So, WL = AT["pier"], AT["birds"], AT["stop"], ST.LEN["wide"] / 24; day, world, near, beast, score = Bus(), Bus(), Bus(), Bus(), Bus(); H = ST.hits(); v = AT["volley"]
# ---- the normal day, stripped away layer by layer before anything is seen
bed(day, loop(1185, 22), env((T0, 0), (T0 + .6, .50), (Bi + .2, .55), (Bi + 1.0, .60), (Bi + 1.25, 0), (D, 0)))                      # gulls stop all at once
bed(day, loop(2932, 24, a=4), env((T0, .55), (Pi - .1, .45), (Pi + .1, .22), (Bi + 1, .20), (So + .8, .0), (D, 0)))                 # traffic thins out
bed(day, loop(375, 14), env((T0, .10), (Pi, .22), (Bi - .1, .18), (Bi + .2, 0), (D, 0)))
bed(day, loop(1208, 40, a=5), env((T0, .10), (Pi, .30), (Bi, .40), (Bi + .1, .75), (Bi + 2.2, .55), (So + .8, .12), (21, .03), (24, 0), (D, 0)), .7)
for i, k in enumerate((0, .09, .16, .22, .31, .42, .55)): day.put(rec(2432, .8, 2.2, 1 - .05 * (i % 3), lo=600), Bi + 1.0 + k, .35, -.5 + .12 * i, .2); day.put(rec(2653, 0, .7, 1.5 + .1 * i, lo=500, fo=.3), Bi + 1.02 + k, .16, -.6 + .1 * i)
day.put(rec(3126, 5, 9.5, .55, hi=900, fi=1.2, fo=1.4), Bi + 1.6, .55, -.3, .3); day.put(rec(1190, 95, 99, .5, hi=500, fi=1.5, fo=1.5, rev=True), Bi + 1.8, .40, .3, .3)      # the sea draws back
kf = (.5 + .5 * np.sin(6.283 * 11 * T + 3 * np.sin(6.283 * .7 * T))) * np.clip(.6 + .5 * np.sin(6.283 * .45 * T), 0, 1); bed(near, loop(2653, 60, lo=350), kf * env((0, 0), (Pi, 0), (Pi + .06, .42), (Pi + .9, .36), (Pi + 3.4, .13), (Bi, .10), (Bi + .1, .03), (So, .10), (So + 1, .07), (So + 3.2, 0), (40.4, 0), (42, .22), (46.4, .30), (47.5, 0), (AT["end"], 0), (AT["end"] + .4, .05), (D - .6, 0), (D, 0)), .3)
fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "steps.json"); steps = json.load(open(fn)) if os.path.exists(fn) else []
dn = lambda t: 1. if not Pi <= t < Bi else .22 + .78 * float(np.clip((t - Pi - .8) / 3.2, 0, 1))      # on the pier we start up beside the kite: their steps reach us as we come down its string
for t, who, kind in steps: k = int(r.integers(4)); w = who == "ilo"; dg = dn(t); near.put(rec(1269, .2 + 1.05 * k, .5 + 1.05 * k, 1.25 if w else .95, lo=140, fo=.12) + 0, t, dg * (.10 if kind == "walk" else .22) * (.7 if w else 1), .25 if w else -.25, .15); near.put(rec(1975, 0, .25, 1.6 if w else 1.2, fo=.15), t, dg * (.05 if kind == "walk" else .13) * (.6 if w else 1), 0, .1)
# ---- its voice comes first: a groan from far out, under the water, metal in it. It is why the boy stops and looks at the sea
beast.put(rec(90, .6, 1.38, .24, hi=210, fi=1.0, fo=1.0), So + .10, .62, .10, .9, .55); beast.put(rec(1972, 0, .66, .25, hi=320, fi=1.0, fo=1.0), So + .60, .26, .15, .9, .7)
# ---- it rises: seen at once, and its full voice reaches the pier 1.8 s later
R0 = AT["rise"]; far = lambda g: np.linalg.norm(ST.where(g) - ST.V(.5, 157, 4)) / C; a0 = R0 + far(R0) - (ST.clock("rise", 0) - R0)
score.put(rec(1177, 20, 34, .7, fi=3, fo=3), So + .4, .10, 0, .3, .6); score.put(rec(2297, 0, 7, .5, fi=2, fo=4), 21.0, .22, 0, .4, .6)
beast.put(rec(90, .6, 4.4, .30, fi=1.0, fo=2.5), a0, .62, .05, .8, .5); beast.put(rec(2958, 0, 6, .42, hi=260, fi=.6, fo=3), a0 + .4, .55, 0, .6, .6); beast.put(rec(2231, .4, 1.9, .28, hi=900, fi=.8, fo=1.6), a0 + 4.6, .30, 0, .9, .5); beast.put(rec(1972, 0, 4, .33, hi=420, fi=1.0, fo=4), 29.6, .60, .1, .9, .6); beast.put(rec(1976, .3, 4, .27, hi=350, fi=1.5, fo=4), 35.4, .45, -.1, .9, .6)
bed(world, loop(1190, 34, a=60, b=115, speed=.62, hi=1500), np.roll(env((0, 0), (a0 + .2, 0), (a0 + 2.5, .30), (29, .42), (32.5, .34), (33, .10), (36, .12), (40, .20), (46, .05), (48, .02), (D, 0)), 0), .8, .4)
bed(day, loop(2658, 70), env((T0, .05), (Pi, .12), (So, .10), (20, .05), (25, .07), (27.9, .30), (AT["over"] + .1, .22), (AT["shadow"] + 1.9, .30), (AT["shadow"] + 2.6, .015), (36, .02), (D, .0)), .7)          # the wind drops as the light goes
score.put(rec(2599, 0, 6.6, .62, hi=120, fi=2.5, fo=4), 27.6, .50, 0, .3, .6)
# ---- his eye: only his breath
E0, O0, Q0 = AT["eye"], AT["over"], AT["shadow"]; near.put(rec(2238, 0, 2.4, .95, lo=180, fo=.4), E0 + .50, .24, .05, .05); near.put(rec(2237, 0, 1.05, .9, lo=180, fo=.35), E0 + 1.95, .16, .05, .05); near.put(rec(494, .4, 3.2, 1, fo=.4), E0 + .1, .20, 0, 0)
# ---- the darkness comes over the roofs: wind and a low swell grow with it, one deep pulse as the sun is put out, then the air stands still
beast.put(rec(2231, .4, 1.9, .26, hi=700, fi=.5, fo=1.8), O0 + .05, .40, 0, .9, .6); beast.put(rec(1976, .3, 3.2, .30, hi=420, fi=.9, fo=2.4), O0 + 1.2, .42, 0, .9, .6); score.put(rec(1686, 0, 1.6, .22, hi=95, fi=.01, fo=3.5), Q0 + 2.35, .85, 0, .5, .4); world.put(rec(2658, 4, 9, .8, lo=120, hi=1400, fi=1.2, fo=.5), O0 - .1, .38, 0, .3, .7)
# ---- the city loses power, district by district, near to far
B0 = AT["blackout"]; hum = loop(2138, 5, a=5); e = env((0, 0), (B0 + .2, 0), (B0 + .5, .16), (B0 + 1.5, .16), (B0 + 3.3, 0), (D, 0)); bed(world, np.concatenate([np.zeros(int((B0 - T0) * SR)), hum]), e, .6, .2)
for i in range(9): world.put(rec((2595, 2594, 1455)[i % 3], 0, .9, 1.0 - .04 * i), B0 + .32 + .07 * i, .12, r.uniform(-.8, .8), .3)
for i in range(8): t = B0 + 1.5 + .235 * i; g = .62 * .86**i; q = (-1)**i * .55; world.put(rec(1686, 0, 1.6, .75 - .03 * i, fo=.8), t, g, q, .7); world.put(rec(2856, 0, .8, .45), t - .03, g * .35, q, .6); world.put(rec(2939, .2, 1.8, .7 - .03 * i, fo=1), t + .05, g * .20, q, .5)
# ---- flying up with the kite: the wind climbs, then nothing
A0 = AT["ascent"]; top = A0 + 6.55
for f0, f1, g in ((180, 700, .95), (500, 2200, .72)):
    x = loop(2658, 8.2, a=2) if f0 < 300 else loop(1175, 8.2); m = 12; out = np.zeros(len(x)); u = np.arange(len(x)) / SR / 6.55
    for k in range(m): fc = f0 * (f1 / f0)**(k / (m - 1)); y = filt(x, fc * .6, min(fc * 1.7, 20000)); out += y * np.exp(-((np.clip(u, 0, 1) * (m - 1) - k) / 1.1)**2)
    world.put(out * np.interp(u * 6.55, [0, .8, 3.6, 5.2, 6.35, 6.55, 6.66, 9], [0, .12, .5, .95, 1.2, 1.3, 0, 0]), A0, g, 0, .15, .7)
beast.put(rec(3117, 0, 2.5, .30, hi=1200, fi=1, fo=2), A0 + 2.4, .30, .3, .7, .4); beast.put(rec(1976, .3, 4, .36, hi=700, fi=.6, fo=1), A0 + 3.6, .42, 0, .5, .5)
gt = np.arange(0, 8, 1 / 8); gp = [(ST.basis("ascent", q), ST.where(ST.clock("ascent", q))) for q in gt]; close = lambda off: (T, A0 + gt, [min(1., (105 / np.linalg.norm(b[0] - c - np.array(off))) ** 2.2) for b, c in gp]); pan_ = lambda off, q: float(np.clip((lambda b, c: (c + np.array(off) - b[0]) @ b[1] / 110)(ST.basis("ascent", q), ST.where(ST.clock("ascent", q))), -1, 1)); ga = np.where((T > A0) & (T < top), 1, 0)          # each part of it is loud only as we pass
bed(beast, loop(1331, 10, speed=.45, hi=1400), np.interp(*close((0, -10, 40))) * ga * (.62 + .38 * np.sin(6.283 * (T - A0) * .95) ** 6), .6, .3); beast.put(rec(1296, .2, 2.6, .7, hi=300, fi=.3, fo=.9), A0 + 4.25, .60, pan_((0, -10, 40), 4.6), .4, .5)
beast.put(rec(2231, 0, 2.2, .42, hi=1800, fi=.25, fo=.7), A0 + 4.75, .62, pan_((0, -60, 78), 5.), .35, .4); beast.put(rec(3117, .2, 1.6, .24, hi=700, fi=.15, fo=.6), A0 + 5.0, .30, .2, .4, .4); score.put(rec(2297, 0, 3, .5, fi=.12, fo=.5), A0 + 5.55, .62, 0, .4, .5); beast.d[int((top - T0) * SR):int((A0 + 8 - T0) * SR)] *= .05; beast.w[int((top - T0) * SR):int((A0 + 8 - T0) * SR)] *= .05
near.put(rec(1175, 1, 2.3, 1.25, lo=260, fi=.40, fo=.55), AT["unfold"] + 2.75, .20, 0, .2)      # the camera whips up from the puddle
# ---- thunder, made from noise: a tearing crack when it is close, then a roll that wanders away. It follows its own flash by the distance
def thunder(dist, strength, L=6.):
    q = np.random.default_rng(int(dist)); n = int(L * SR); u = np.arange(n) / SR; near_ = np.clip((900 - dist) / 700, 0, 1); x = q.normal(0, 1, n); crack = np.zeros(n)
    for k in range(int(9 + 16 * near_)): i = int(q.exponential(.085) * SR); w = int(q.uniform(.004, .030) * SR); a = q.uniform(.3, 1) * math.exp(-i / SR / .30); m = min(w * 6, n - i); crack[i:i + m] += a * np.exp(-np.arange(m) / w) * q.normal(0, 1, m) if m > 0 else 0
    crack = filt(crack, 160, 7500) * near_; roll = np.zeros(n)
    for k in range(9): i = q.uniform(0, 2.6); roll += np.where(u > i, 1, 0) * q.uniform(.4, 1.) * (np.maximum(u - i, 0) / .10) * np.exp(1 - np.maximum(u - i, 0) / .10) * .5 + np.where(u > i, 1, 0) * q.uniform(.3, .8) * np.exp(-np.maximum(u - i, 0) / q.uniform(.5, 1.3)) * (1 - np.exp(-np.maximum(u - i, 0) / .05))
    body = filt(x, 24, 95) * 5.5 + filt(x, 70, 420) * 1.5 * np.exp(-u / 1.6); y = body * roll * np.exp(-u / 2.4) * .20 + crack * 1.5; y *= np.minimum(1, (L - u) / 1.2); return y / np.sqrt((y[:int(1.2 * SR)] ** 2).mean()) * .2 * strength
for sh, t, s_, d_ in ST.BOLT: world.put(thunder(d_, s_), AT[sh] + t + .16 + d_ / 1000., .50 if sh == "ascent" else .45, (-.35, .1, .3, -.2)[ST.BOLT.index((sh, t, s_, d_))], .45, .7)
# ---- wings: huge locks opening one after another, a street of people beneath
U0 = AT["unfold"]; d0 = .9
for i in range(15): t = U0 + .3 + d0 + 3.5 * (i / 15)**.85; s = (-1)**i * r.uniform(.3, .9); beast.put(rec((201, 2980, 200, 2857, 2858)[i % 5], 0, 2, r.uniform(.28, .46), hi=2600, fo=.6), t, r.uniform(.26, .42), s, .9); beast.put(rec(1975, 0, 1.2, .6, fo=.6), t, .30, s * .5, .6)
beast.put(rec(2958, 0, 6, .55, hi=700, fi=1, fo=2), U0 + 1.4, .34, 0, .8, .6); bed(world, loop(364, 9, a=6, hi=1500), env((0, 0), (U0, .10), (U0 + 2.5, .16), (U0 + 4.8, .05), (U0 + 6, 0), (D, 0)) * 0 + 0, .6); world.put(rec(364, 5, 11, 1, hi=1700, fi=.4, fo=1.6), U0, .13, 0, .3, .7); world.put(rec(349, 1.2, 4.2, 1, fi=.3, fo=1.4), U0 + 3.2, .11, -.4, .5, .6)
# ---- it looks at them: bone grinding round, four strikes as the eyes open, the throat gun running out on its slide, a hum that climbs
Gz, Fa, WD = AT["gaze"], AT["face"], AT["wide"]; far_ = Bus()
beast.put(rec(2958, 0, 6, .33, hi=420, fi=.3, fo=2), Gz - .3, .60, 0, .8, .5); beast.put(rec(2231, .4, 1.9, .24, hi=1100, fi=.3, fo=1.4), Gz + .1, .34, 0, .9, .5)
for k in range(4): t = Gz + .75 + .46 * k; q = (-.5, .5, -.25, .25)[k]; g_ = (1., 1.05, 1.15, 1.55)[k]; beast.put(hit(rec(1686, 0, 1.8, .62 - .03 * k, fo=1.0)), t - .010, .72 * g_, q, .7); beast.put(hit(rec(2856, 0, .8, .40 + .03 * k)), t - .012, .30 * g_, q, .6); beast.put(hit(rec(2594, 0, .9, .55)), t - .012, .10, q, .5); beast.put(hit(rec(2782, 0, 1.2, .52 - .03 * k, hi=3200, fi=.001, fo=.8), .004), t - .004, .36 * g_, q, .6)
for k, i in enumerate((2980, 200, 2857)): beast.put(rec(i, 0, 2, .34 + .05 * k, hi=3200, fo=.6), Gz + 2.25 + .38 * k, .40 + .05 * k, 0, .9)
hb = loop(2138, 6, a=5); u_ = np.arange(len(hb)) / SR; hb = np.interp(np.cumsum(.45 + .75 * np.clip(u_ / 2.4, 0, 1)**1.6) / SR, u_, hb); beast.put(hb * np.interp(u_, [0, 1.9, 2.4, 4.6], [0, .9, .45, 0]), Gz + 2.1, .34, 0, .6, .7)
# ---- her face: everything far away except her own breath and blood
near.put(rec(2238, 0, 2.4, .86, lo=160, fo=.4), Fa + .25, .24, 0, .04); near.put(rec(2237, 0, 1.7, .84, lo=160, fo=.4), Fa + 2.35, .20, 0, .04)
for t in np.arange(Fa + .5, AT["hands"] + .55, .52): b_ = float(np.interp(t, [Fa, Fa + 1.5, AT["hands"] + 2.6], [.10, .26, .05])); near.put(rec(1686, 0, .5, .95, hi=85, fo=.3), t, b_, 0, 0); near.put(rec(1686, 0, .4, 1.15, hi=95, fo=.3), t + .17, b_ * .62, 0, 0)
# ---- the harbour from a kilometre away: light with no sound, then the front arrives
hitw = WD + 3.32; bed(far_, loop(1190, 7, a=60, b=100, hi=900), env((0, 0), (WD, 0), (WD + .06, .10), (hitw - .5, .09), (hitw - .03, .02), (hitw, 0), (D, 0)), .7, .1); far_.put(rec(2658, 4, 9, .8, hi=1200, fi=.4, fo=.4), WD + .1, .07, 0, .1, .6)
for i, s_, g_, lo_, hi_ in ((1686, .34, 2.1, None, 120), (1562, .42, 1.7, None, None), (1703, .36, 1.5, None, 2600), (1693, .8, 1.1, 300, None), (2777, .38, 1.2, None, 1800)): far_.put(rec(i, 0, 3, s_, lo=lo_, hi=hi_, fi=.001, fo=1.6), hitw, g_, 0, .5, .5)
far_.put(rec(1190, 95, 99, 1.1, lo=700, fi=.02, fo=1.6), hitw + .05, .55, 0, .3, .8)
for i in range(26): t = hitw + .30 + 2.6 * (i / 26); far_.put(rec((1687, 1703, 1562, 1701, 2782, 1278)[i % 6], 0, 2.4, r.uniform(.38, .62), hi=float(r.uniform(700, 1700)), fi=.002, fo=1.0), t, r.uniform(.30, .62), float(r.uniform(-.8, .3)), .7)
for t_, i_, s_, g_ in ((4.02, 1703, .50, .80), (4.30, 1562, .44, .95), (4.52, 1686, .40, 1.15), (4.74, 1703, .38, 1.30)): far_.put(rec(i_, 0, 3, s_, hi=3400, fi=.001, fo=1.6), WD + t_, g_, -.35, .4, .5)     # the second wave arrives, each one nearer
# ---- near-silence: cloth, a breath, 162 guns settling
near.put(rec(2653, 1.6, 2.2, 1.7, lo=700, fo=.3), AT["hands"] + .55, .020, .1, 0); near.put(rec(2237, 0, 1.2, 1.05, lo=250, fo=.4), AT["hands"] + 1.0, .016, .1, 0); beast.put(rec(2858, 0, .5, .8, hi=3000), AT["hands"] + .35, .012, 0, .3)
# ---- the attack. rounds outrun their own sound: impact first, then the guns
EX = [1687, 1703, 1562, 1701, 2777, 2782, 1278, 1693]
NEAR = []
def blast(t, d, s, pan, k):
    """crack, body, low and debris, each delayed and dulled by distance"""
    q = t + d / C; g = min(1.15, 15 / (d + 9)) * (s / 4.5)**.5; NEAR.append((q, g)); hi = max(1200, 15000 * math.exp(-d / 55)); e = EX[k % 8]; near.put(rec(1693, 0, .5, r.uniform(.8, 1.1), lo=500, hi=hi, fo=.3), q, .75 * g, pan, .25); world.put(rec(e, .0, 4, r.uniform(.72, .95), hi=hi, fi=.001, fo=1.5), q, 1.15 * g, pan, .45); world.put(rec(1686, 0, 2, .55, hi=95, fi=.001, fo=.8), q, .95 * g, pan * .3, .2); world.put(rec((403, 402, 1703)[k % 3], (1.7, .2, 1.2)[k % 3], (5, 3, 5)[k % 3], r.uniform(.8, 1), lo=250, fi=.2, fo=1.5), q + .35, .24 * g, pan * .8, .3)
    if k % 2 == 0: world.put(rec((759, 1701)[k % 4 // 2], 0, 1.4 if k % 4 == 0 else 3, r.uniform(.9, 1.15), lo=1500, fo=.6), q + .06, .30 * g, pan, .35)
for k, (t, x, y, z, s) in enumerate(H):
    if WD - .05 < t < WD + WL: continue
    cp, rt, _, _, _ = ST.basis(*next(((n, t - AT[n]) for n in ST.NAMES if AT[n] <= t < AT[n] + ST.LEN[n] / 24))); q = ST.V(x, y, z + 3) - cp; d = np.linalg.norm(q); blast(t, d, s, float(q @ rt) / d * .9, k)
g0 = np.linalg.norm(ST.where(v) - ST.V(0, -76, 4)) / C; dur = AT["dust"] - v - g0 + 2.5                                        # the guns themselves arrive as a wall
for i in range(int(dur * 9)): t = v + g0 + i / 9 + r.uniform(0, .05); beast.put(rec(EX[i % 8], 0, 1.6, r.uniform(.45, .62), hi=1500, fi=.001, fo=.8), t, .30 * (1.7 if i < 4 else 1), r.uniform(-.8, .8), .6)
bed(beast, loop(1296, 22, a=.1, speed=.6), env((0, 0), (v + g0 - .02, 0), (v + g0 + .05, .50), (AT["tower"] + 3, .55), (AT["dust"] + 1, .30), (AT["found"], .10), (AT["end"], .06), (D, 0)) * 1.0, .7, .3); beast.put(rec(1972, 0, 4, .45, fi=.02, fo=2), v + g0 + .3, .60, 0, .8, .5)
world.put(rec(349, 1.2, 9, 1, fi=.05, fo=2), v + .5, .34, -.3, .3, .6); world.put(rec(376, 6, 16, 1, hi=5000, fi=1, fo=3), AT["run"] + .4, .20, .3, .4, .6); world.put(rec(1652, 2, 20, .92, hi=2200, fi=2, fo=5), AT["run"] + 3, .10, .5, .8, .5)
for t in np.arange(AT["run"] + .3, AT["tower"] + 2, .62): near.put(rec(2232, .1 + 1.2 * (int(t * 10) % 3), 1.0 + 1.2 * (int(t * 10) % 3), 1.35, lo=250, fo=.2), t, .22, -.1, .03)
# ---- 162 guns at once: it is felt before it is heard, so it lands on the flash itself
for i, s_, g_, lo_, hi_ in ((1686, .32, 3.0, None, 120), (1562, .42, 2.5, None, None), (1703, .40, 2.0, None, 5200), (1693, .75, 1.7, 260, None), (2777, .36, 1.7, None, 2400), (1687, .52, 1.8, 90, None)): world.put(rec(i, 0, 4, s_, lo=lo_, hi=hi_, fi=.0005, fo=2.4), v + .040, g_, (.0, .1, -.3, .25, 0, -.1)[(i * 7) % 6], .5, .6)
W0 = AT["tower"]
for i, s_, g_, lo_, hi_ in ((1686, .30, 2.4, None, 110), (1562, .36, 1.9, None, None), (1693, .7, 1.3, 250, None), (2777, .34, 1.4, None, 2200), (1703, .30, 1.2, None, 1500)): world.put(rec(i, 0, 4, s_, lo=lo_, hi=hi_, fi=.001, fo=2.2), W0 + .34, g_, .1, .6, .5)
beast.put(rec(1976, .3, 4, .22, hi=600, fi=.02, fo=2.5), W0 + .5, .8, 0, .9, .6)
world.put(rec(2958, 0, 6, .62, fi=.4, fo=1.5), W0 + .3, .95, .4, .5, .4); world.put(rec(2958, 0, 6, .38, hi=400, fi=.3, fo=3), W0 + .7, .90, 0, .5, .6)
for i in range(7): world.put(rec((1703, 1562, 403)[i % 3], .05, 5, .5 + .05 * i, fi=.01, fo=2), W0 + 1.9 + .36 * i, .55 + .08 * i, r.uniform(-.6, .6), .5, .4)
for q, a in ((1687, .0), (1278, .05), (2804, .10)): world.put(rec(q, 0, 4, .5, fi=.001, fo=2), W0 + 4.3 + a, 1.0, 0, .7, .5)
# ---- inside the dust: ears ringing, heart, one voice of breath
Du = AT["dust"]; world.put(rec(404, 0, 2, .6, fi=.3, fo=1), Du + .2, .22, .3, .2); near.put(rec(493, .1, 6.8, .92), Du + .1, .52, 0, .0)
for i, t in enumerate((.6, 1.7, 2.7, 4.3, 5.4)): near.put(rec(2232 if i < 3 else 2238, .1, 1.6, 1.15 if i < 3 else 1, lo=220, fo=.4), Du + t, .24 - .02 * i, -.1 if i < 3 else .2, .05)
bed(world, loop(1330, 14, a=2.8, lo=900), env((0, 0), (Du + 2, 0), (AT["found"], .07), (AT["end"], .16), (D, .16)), .7); bed(world, loop(1331, 16, hi=500), env((0, 0), (AT["found"] - 1, 0), (AT["end"], .20), (D, .22)), .6)
E0 = AT["end"]; beast.put(rec(2958, .5, 6, .30, hi=800, fi=.35, fo=1.4), E0 + .95, .62, 0, .8, .5); beast.put(rec(1976, .2, 3, .30, hi=1400, fi=.25, fo=1.2), E0 + 1.15, .22, 0, .8, .4); beast.put(rec(1686, 0, 2, .5, hi=130, fi=.002, fo=1.2), E0 + 3.05, .55, 0, .5); beast.put(rec(3117, 0, 2.5, .26, hi=900, fi=.6, fo=2), E0 + 1.2, .22, 0, .9, .4); beast.put(rec(90, .6, 4.4, .24, hi=500, fi=.5, fo=1), E0 + 2.0, .70, 0, .9, .5); score.put(rec(2297, 0, 7, .42, fi=.8, fo=1), E0 + 2.0, .60, 0, .4, .5)
# ---- point of view: the near miss deafens her, hearing returns slowly, the dust shuts it off again
mf = env((0, 0), (AT["run"] + .9, 0), (AT["run"] + .96, .97), (AT["run"] + 2.6, .85), (AT["run"] + 5.2, .15), (W0 + .4, 0), (W0 + 4.7, 0), (Du + .05, .96), (AT["found"], .80), (E0, .35), (E0 + 2, .1), (D, 0)); rq = np.random.default_rng(31); rg = filt(rq.standard_normal(N), 5200, 5900, 3) * .22 + filt(rq.standard_normal(N), 3080, 3150, 3) * 2.0 + filt(rq.standard_normal(N), 6170, 6290, 3) * .5; [r.standard_normal(N) for _ in (0, 1)]
def canyon(L, dcy, hi, seed): t = np.arange(int(L * SR)) / SR; q = np.random.default_rng(seed); i = q.standard_normal(len(t)) * np.exp(-t * dcy) * (1 - np.exp(-t * 90)); [i.__setitem__(slice(int(k * SR), int(k * SR) + 200), i[int(k * SR):int(k * SR) + 200] + q.standard_normal(200) * 2.2 * math.exp(-k * 3)) for k in q.uniform(.03, .5, 9)]; i = filt(i, 55, hi); return i / np.sqrt((i**2).sum())
IR = [canyon(3.6, 1.9, 3800, 90 + c) for c in (0, 1)]
def render(b, w): return np.stack([b.d[:, c] + w * fftconvolve(b.w[:, c], IR[c])[:N] for c in (0, 1)], 1)
def muffle(x, m, f=330): return x * (1 - m[:, None]) + filt(x, None, f, 3) * m[:, None] * .75
Ey = AT["eye"]; hush = env((0, 1), (Ey - .1, 1), (Ey + .45, .14), (Ey + 2.75, .14), (Ey + 3.0, 1), (U0, 1), (U0 + 1, .62), (Gz - .2, .55), (Gz + 1, .38), (Fa + .1, .38), (Fa + .9, .20), (AT["hands"] - .2, .10), (AT["hands"] + .25, .0), (v + .035, .0), (v + .04, 1), (WD - .01, 1), (WD, .0), (WD + WL - .02, .0), (WD + WL, 1), (AT["dust"], 1), (AT["dust"] + .7, .42), (AT["found"], .24), (AT["end"], .45), (AT["end"] + 2, .9), (D, .9)); mf = np.maximum(mf, env((0, 0), (Fa + .1, 0), (Fa + .8, .85), (AT["hands"], .9), (v, 0), (D, 0))); W_ = render(world, .8) + render(beast, .9) + render(score, .5); W_ *= hush[:, None]; W_ = muffle(W_, mf); n_ = render(near, .4); n_ = muffle(n_, mf * .45 * (T > v), 900) * np.where((T > WD) & (T < WD + WL), 0, 1)[:, None] + render(far_, .5); out = render(day, .4) * hush[:, None] + W_ + n_; tin = np.stack([rg, np.roll(rg, 900)], 1); out += tin * (mf**2 * env((0, 1), (AT["run"] + .98, 1), (AT["run"] + 1.10, 5.2), (AT["run"] + 2.4, 4.2), (AT["run"] + 3.4, 1), (Du + 3, 1), (E0, .5), (D, .2)))[:, None] * .062
room = filt(r.standard_normal((N, 2)), 60, 900) * .0009; out += room
# ---- shape of the attack: the bed breathes, every near hit opens out of a tiny gap, the near miss takes his hearing, the tower strike comes out of a held breath
R_, Si = AT["run"], AT["side"]; big = sorted([(q, min(g / .75, 1)) for q, g in NEAR if g > .30] + [(v + .04, 1.), (W0 + .34, 1.), (W0 + 4.3, 1.), (W0 + 2.6, .7)]); pulse = np.zeros(N); gap_ = np.ones(N)
for q, g in big:
    i = int((q - T0) * SR); m = min(int(1.6 * SR), N - i); pulse[i:i + m] = np.maximum(pulse[i:i + m], g * np.exp(-np.arange(m) / SR / .34)); w = int((.05 + .06 * g) * SR); j = max(i - w, 0); gap_[j:i] = np.minimum(gap_[j:i], 1 - .72 * g * np.linspace(0, 1, i - j) ** .5)
inside = env((0, 0), (v + .02, 0), (v + .06, 1), (WD - .02, 1), (WD - .01, 0), (WD + WL - .01, 0), (WD + WL, 1), (Du + .1, 1), (Du + .5, 0), (D, 0)); arc = env((0, 1), (v + .02, 1.7), (v + .9, 1.35), (v + 2.2, 1.05), (R_ + .90, 1.1), (R_ + .96, 1.1), (R_ + 1.10, .26), (R_ + 2.3, .30), (Si + .3, .55), (Si + 2.4, .95), (W0 - .25, .95), (W0 + .02, .22), (W0 + .33, .16), (W0 + .345, 1.35), (W0 + 1.1, .80), (W0 + 2.0, .50), (W0 + 3.6, .78), (W0 + 4.05, .95), (W0 + 4.28, .30), (W0 + 4.30, 1.35), (Du + .4, 1), (D, 1))
out *= (1 - inside + inside * (.40 + .72 * pulse) * uniform_filter1d_(gap_, int(.004 * SR)) * arc)[:, None]
# ---- master: ride the level gently, then a look-ahead limiter; the silence stays silent
out *= env((0, .74), (AT["hands"], .74), (v, 1), (D, 1))[:, None]                    # nothing before the attack may be as loud as the attack
out = filt(out, 22) * 1.15; n = int(.004 * SR); pk = np.abs(out).max(1); from scipy.ndimage import maximum_filter1d, uniform_filter1d; pk = np.sqrt(uniform_filter1d(out.mean(1)**2, int(.35 * SR)).clip(1e-12)); out /= np.maximum(1, pk / .20)[:, None]**.46; pk = maximum_filter1d(np.abs(out).max(1), 2 * n + 1); gn = uniform_filter1d(np.minimum(1, .80 / np.maximum(pk, 1e-9)), n); out *= gn[:, None]; out *= np.interp(T, [0, .5, D - .05, D], [0, 1, 1, 0])[:, None]; tp = max(np.abs(resample_poly(out[:, c], 4, 1)).max() for c in (0, 1)); out *= min(1, .86 / tp)
wavfile.write(sys.argv[2], SR, (out * 32767 + r.uniform(-.5, .5, out.shape)).astype(np.int16)); db = lambda a, b: 20 * np.log10(np.sqrt((out[int((a - T0) * SR):int((b - T0) * SR)]**2).mean()) + 1e-9)
print("true peak %.2f dB" % (20 * np.log10(min(tp, .86)))); print("silence %.1f dB (last 1.5 s before the volley), first volley %.1f dB, difference %.1f dB" % (db(v - 1.5, v - .02), db(v + .04, v + 1.2), db(v + .04, v + 1.2) - db(v - 1.5, v - .02)))
for n in ST.NAMES: print("%-9s %6.1f dB" % (n, db(AT[n], AT[n] + ST.LEN[n] / 24)))
