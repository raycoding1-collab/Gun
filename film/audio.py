"""Fully synthesized soundtrack, driven by the same events as the picture. python audio.py OUT.wav"""
import numpy as np, sys, math, timeline as TL, fx
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; D = TL.TOTAL / TL.FPS; N = int(D * SR); T = np.arange(N) / SR; r = np.random.default_rng(1); AT = lambda n: TL.start(n) / TL.FPS
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], "band", fs=SR, output="sos")
    elif lo: s = butter(o, lo, "high", fs=SR, output="sos")
    else: s = butter(o, hi, "low", fs=SR, output="sos")
    return sosfilt(s, x, axis=0)
def env(pts): t, v = zip(*pts); return np.interp(T, t, v)
def noise(n=N): return r.standard_normal(n)
dry = np.zeros((N, 2)); wet = np.zeros((N, 2))
def put(x, t, g=1.0, pan=0.0, send=.3):
    i = int(t * SR); 
    if i >= N: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:N - i]; a = (pan + 1) * math.pi / 4; s = np.stack([x * math.cos(a), x * math.sin(a)], 1) * g; dry[i:i + len(x)] += s; wet[i:i + len(x)] += s * send
def bed(x, g, w=.35, send=.2): d = int(.013 * SR); y = np.stack([x, np.roll(x, d) * w + x * (1 - w)], 1) * (g[:, None]); dry[:] += y; wet[:] += y * send
rise, asc, det, opn, vol, und, maw, aft = (AT(n) for n in ("rise", "ascend", "detail", "open", "volley", "under", "maw", "after")); FIRE_ = maw + fx.MAW
# --- world: sea, wind, low storm
lfo = lambda f, p=0: .5 + .5 * np.sin(6.283 * f * T + p); sea = filt(noise(), 90, 900) * (.55 + .45 * lfo(.13) * lfo(.31, 1)); wind = filt(noise(), 250, 1400) * (.3 + .7 * lfo(.09, 2) * lfo(.23))
bed(sea, env([(0, .0), (1.2, .16), (rise + 2, .22), (asc, .16), (asc + 4, .04), (vol, .05), (FIRE_, .03), (FIRE_ + 1, .10), (D, .16)])); bed(wind, env([(0, .02), (rise, .04), (asc, .10), (asc + 2.5, .34), (det, .16), (opn, .16), (vol, .10), (maw, .10), (FIRE_, .06), (aft, .16), (D, .08)]), .6)
# --- score: dread drone in low D with a grinding minor second, swelling to the attack
def tone(f, det_=.0, h=(1, .5, .33, .22, .16, .1)): return sum(a * np.sin(6.283 * f * (k + 1) * (1 + det_ * (k + 1) * .0004) * T + k) for k, a in enumerate(h))
dr = tone(36.7) + .7 * tone(36.95, 1) + .45 * tone(55.0) ; dr = filt(dr, None, 420); bed(dr * (.8 + .2 * lfo(.21)), env([(0, 0), (3, .05), (rise, .08), (rise + 6, .13), (asc + 4.6, .17), (det, .08), (det + 3.6, .12), (opn + 5.6, .19), (opn + 5.9, .02), (vol + .9, .02), (vol + 1.1, .16), (maw - .1, .17), (maw + .4, .07), (FIRE_ - .25, .20), (FIRE_ - .2, 0), (FIRE_ + 1.4, .02), (aft + 1, .10), (D - 1, .05), (D, 0)]), .5, .4)
def choir(f0, seed):
    q = np.random.default_rng(seed); x = np.zeros(N)
    for k in range(5): v = f0 * (1 + q.normal(0, .004)); ph = 6.283 * v * T + 2.2 * np.sin(6.283 * (4.6 + q.random()) * T + q.random() * 6) * .6; x += sum(np.sin(ph * h) / h * math.exp(-((v * h - 520) / 420)**2) for h in range(1, 12))
    return x
cs = env([(0, 0), (rise + 1, 0), (rise + 6, .030), (asc, .034), (asc + 4.4, .085), (det + .5, .02), (opn, .02), (opn + 5.4, .095), (opn + 5.75, 0), (vol + 1.5, 0), (vol + 6, .06), (maw, .05), (maw + .5, 0), (FIRE_ + 1.5, 0), (aft + 1.5, .045), (D - .6, .02), (D, 0)])
for f, s_ in ((146.8, 1), (155.6, 2), (220.0, 3), (110.0, 4), (293.7, 5)): bed(choir(f, s_), cs * (.9 if f < 200 else .6), .7, .9)
# --- hits
def boom(L=2.4, f0=78, f1=26, dr_=6, n=.6): t = np.arange(int(L * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t * dr_); b = np.sin(6.283 * np.cumsum(f) / SR) * np.exp(-t * 2.4 / L * 1.6); c = filt(noise(len(t)), None, 900) * np.exp(-t * 9) * n * 3; return np.tanh((b * 1.5 + c) * 1.4)
def crack(L=.35, lo=700, hi=7000, d=26): t = np.arange(int(L * SR)) / SR; return filt(noise(len(t)), lo, hi) * np.exp(-t * d)
def thunder(L=5): t = np.arange(int(L * SR)) / SR; a = sum(np.exp(-((t - q) / w)**2) * g for q, w, g in ((.05, .05, 1.3), (.35, .2, .8), (.9, .35, .7), (1.7, .6, .5), (2.7, .9, .3))); return filt(noise(len(t)), None, 260) * a * 3.2 + crack(L, 500, 6000, 7) * .35
def groan(L, f0, f1, seed): q = np.random.default_rng(seed); t = np.arange(int(L * SR)) / SR; f = f0 + (f1 - f0) * t / L + 3 * np.sin(6.283 * .7 * t); ph = 6.283 * np.cumsum(f) / SR; x = np.sign(np.sin(ph)) * .4 + np.sin(ph * 1.51) + np.sin(ph * 2.37) * .6; x *= .6 + .4 * np.sin(6.283 * (11 + 7 * t / L) * t); x += filt(noise(len(t)), 120, 700) * 1.1; return filt(np.tanh(x), None, 850) * np.sin(math.pi * t / L)**.7
def metal(L, f, seed): q = np.random.default_rng(seed); t = np.arange(int(L * SR)) / SR; return sum(np.sin(6.283 * f * m * t + q.random() * 6) * math.exp(-i * .35) * np.exp(-t * (1.2 + i * .8)) for i, m in enumerate((1, 1.47, 2.09, 2.56, 3.39, 4.08, 5.6))) * (1 - np.exp(-t * 400))
for shot, B in fx.BOLT.items():
    for b in B: put(thunder(), AT(shot) + b[0] + .22, .55, np.clip(b[1] / 1200, -1, 1), .5)
put(boom(3.5, 50, 22, 3, .2), 2.6, .55); put(groan(5, 34, 44, 1), rise - .6, .32, 0, .6); put(groan(5, 30, 52, 2), rise + 3.2, .36, -.2, .6); put(groan(4.6, 40, 66, 3), asc + .2, .34, .2, .6)
for t0, g in ((rise + .2, .7), (rise + 3.1, .8), (asc, .9), (det, .7), (opn, .75)): put(boom(3.4, 62, 24, 3.5, .35), t0, g, 0, .5)
fall = filt(noise(), 1200, 9000); bed(fall, env([(0, 0), (3, .0), (rise + 1, .05), (rise + 6, .10), (asc + 1, .13), (asc + 4.8, .05), (det + 1, 0), (D, 0)]), .8)
put(boom(2.2, 90, 30, 5, .4), det + 1.75, .9, 0, .5); put(metal(3.5, 73, 4), det + 1.75, .16, 0, .9)                      # eyes ignite
for i in range(54): t0 = opn + .7 + 4.6 * (i / 54)**.9; put(metal(.9, r.uniform(140, 420), 10 + i), t0, .05 + .05 * i / 54, r.uniform(-.9, .9), .4); put(crack(.10, 900, 6000, 60), t0, .20, r.uniform(-.9, .9), .2)     # wings unlocking
for q_ in range(3): put(groan(1.8, 48 + 9 * q_, 80 + 9 * q_, 20 + q_), opn + .8 + 1.1 * q_, .30, (-1)**q_ * .4, .5)
def riser(L, a, b): t = np.arange(int(L * SR)) / SR; u = t / L; f = a * (b / a)**u; return (np.sin(6.283 * np.cumsum(f) / SR) + .6 * np.sin(6.283 * np.cumsum(f * 1.06) / SR)) * u**2.2 + filt(noise(len(t)), 800, 8000) * u**3 * .7
put(riser(5.3, 60, 520), opn + .45, .22, 0, .5)
# --- the barrage: one report per round, taken from the simulation, then impacts with distance delay
KP = [boom(.9, 120 + 12 * i, 34, 14, 1.0) + np.pad(crack(.3, 500, 6500, 22), (0, int(.9 * SR) - int(.3 * SR))) * 1.1 for i in range(6)]; KC = [crack(.16, 500 + 120 * i, 5200, 42) + np.sin(6.283 * 105 * np.arange(int(.16 * SR)) / SR) * np.exp(-np.arange(int(.16 * SR)) / SR * 40) * .8 for i in range(6)]; KI = [boom(1.6, 70 + 8 * i, 26, 7, 1.2) for i in range(5)]
for shot in ("volley", "under"):
    E = fx.ev(shot); L_ = TL.LEN[shot] / TL.FPS; c = TL.cam_basis(shot, 1)[0]; near = 1.0 if shot == "volley" else 1.15
    for i in range(len(E["t0"])):
        t0, t1, p = E["t0"][i], E["t1"][i], E["p"][i]; pan = float(np.clip(p[0] / 330, -.9, .9))
        if 0 <= t0 < L_: put(KP[i % 6], AT(shot) + t0, .20 * near, pan, .25) if E["pri"][i] else (put(KC[i % 6], AT(shot) + t0, .085 * near, pan, .15) if i % 2 == 0 else None)
        if 0 <= t1 < L_ and (E["pri"][i] or E["hit"][i] >= 0): X = p + E["d"][i] * E["L"][i]; d = np.linalg.norm(X - c); put(KI[i % 5], AT(shot) + t1 + min(d / 3400, .4), min(.34, 120 / (d + 90)) * (1.5 if E["hit"][i] >= 0 else 1), float(np.clip((X[0] - c[0]) / 600, -.9, .9)), .3)
        if shot == "under" and 0 <= t0 < L_ and i % 23 == 0: k = np.arange(int(.35 * SR)) / SR; put(np.sin(6.283 * np.cumsum(2600 * np.exp(-k * 4.2)) / SR) * np.exp(-((k - .12) / .06)**2), AT(shot) + t0, .07, r.uniform(-1, 1), .2)     # near-miss whistles
put(boom(3, 95, 22, 3, 1), vol + .9, 1.1, 0, .5); put(groan(3.2, 70, 30, 40) + filt(noise(int(3.2 * SR)), None, 500) * np.linspace(.2, 1, int(3.2 * SR)), und + 1.2, .40, -.5, .3); put(boom(3, 60, 20, 3, 1.4), und + 2.9, .8, -.4, .5)
# --- throat gun: charge, a breath of silence, the shot, a ringing aftermath
put(riser(2.75, 45, 900), maw + .05, .42, 0, .4); put(groan(2.6, 44, 88, 41), maw + .1, .38, 0, .5); duck = np.ones(N); a, b = int((FIRE_ - .22) * SR), int(FIRE_ * SR); duck[a:b] = np.linspace(1, 0, b - a)**3
dry *= duck[:, None]; wet *= duck[:, None]; put(boom(6, 130, 17, 2.2, 2.2), FIRE_, 2.0, 0, .9); put(crack(1.6, 200, 9000, 4), FIRE_, 1.0, 0, .8); put(boom(5, 60, 18, 2, 2), FIRE_ + .55, 1.3, .5, .9); put(thunder(6), FIRE_ + .6, .9, .3, .9); k = np.arange(int(4 * SR)) / SR; put(np.sin(6.283 * 3150 * k) * np.exp(-k * 1.2), FIRE_ + .25, .030, 0, .1)
put(groan(4.2, 46, 26, 50), aft + .8, .30, 0, .8); put(boom(4, 46, 20, 2, .2), aft + 3.9, .8, 0, .7); ember = (r.random(N) < .00022) * r.random(N); bed(filt(ember * 60, 1200, 9000), env([(0, 0), (maw, .1), (aft, .32), (D - .6, .25), (D, 0)]), .9)
# --- space + master
L = int(4.2 * SR); t = np.arange(L) / SR; out = dry.copy()
for c in (0, 1): ir = np.random.default_rng(70 + c).standard_normal(L) * np.exp(-t * 1.65) * (1 - np.exp(-t * 60)); ir = filt(ir, 60, 4200); ir /= np.sqrt((ir**2).sum()); out[:, c] += fftconvolve(wet[:, c], ir)[:N] * .85
out = filt(out, 22); lv = np.sqrt(filt(np.mean(out**2, 1), None, 3, 1).clip(1e-9)); out /= np.maximum(1, lv / .23)[:, None]**.55; out = np.tanh(out * 1.25) * .93; f = np.minimum(1, np.minimum(T / .4, (D - T) / 1.1).clip(0)); out *= f[:, None]; hush = np.interp(T, [0, FIRE_ - .42, FIRE_ - .16, FIRE_ - .004, FIRE_, D], [1, 1, .02, .02, 1, 1]); out *= hush[:, None]; pk = np.abs(out).max(); out *= min(1, .66 / pk)
wavfile.write(sys.argv[1], SR, (out * 32767).astype(np.int16)); w = int(SR); print("peak %.2f" % np.abs(out).max(), "rms/s", [round(float(np.sqrt((out[i:i + w]**2).mean())), 3) for i in range(0, N - w, w)])
