"""Cloth for every shot in world space, so running, turning, wind and blasts all act on it: python cloth_shots.py ASSETS shot,shot,..."""
import sys, os, math, tempfile, time, numpy as np; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import bpy, story as ST, actors as AC, wardrobe as WD, people as PP
A, shots = sys.argv[1], sys.argv[2].split(","); B = PP.BONES; OUT = A + "/cloth"; os.makedirs(OUT, exist_ok=True); cast = AC.Cast(A); Q = 16000.
WIND = dict(pier=130, stop=110, rise=150, ascent=420, unfold=60, hands=45, volley=90, run=60, side=60, tower=90, dust=160, found=60, end=80); OFF = np.array([0, 0, .024])
def holds(shot, t): return shot not in ("stop", "rise", "shadow", "eye", "blackout", "ascent", "dust") and not (shot == "found" and t < 2.5)
def lookup(shot, t): return ST.lerp(0, 24, ST.ss(1.5, 6, t)) if shot == "rise" else 26 if shot in ("shadow", "eye", "ascent") else 30 * ST.ss(1, 5, t) if shot == "unfold" else 18 if shot == "end" else 0
if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for shot in shots:
        n = ST.LEN[shot] if shot != "ascent" else 72; tr = {w: ([], []) for w in ("mara", "ilo")}; miss = 0; R0 = {}
        for i in range(n):
            t = i / 24; tight = ST.ss(.55, 1.05, t) * .8 + .2 if shot == "hands" else 1.; o, gap = cast.pair(ST.people(shot, t), holds(shot, t), lookup(shot, t), tight, shot in ("pier", "stop")); miss = max(miss, np.nan_to_num(gap))
            for w, (W, J, R, p) in o.items(): R0.setdefault(w, R); tr[w][0].append({b: R @ W[b] for b in B}); tr[w][1].append({b: R @ J[b] + p for b in B})
        hits = [h for h in ST.hits() if ST.start(shot) <= h[0] < ST.start(shot) + n / 24]
        for w in tr:
            fn = f"{OUT}/{shot}_{w}.npz"
            if os.path.exists(fn): continue
            t0 = time.time(); W = {b: np.stack([x[b] for x in tr[w][0]]) for b in B}; P = {b: np.stack([x[b] for x in tr[w][1]]) for b in B}; W2, P2, skip = WD.preroll(cast.b[w], W, P, base=R0[w])
            sh = [(int((h[0] - ST.start(shot)) * 24), min(1500., 5200. * h[4] / max(np.hypot(P["Hips"][0][0] - h[1], P["Hips"][0][1] - h[2]), 5) ** 1.35), tuple(np.array([P["Hips"][0][0] - h[1], P["Hips"][0][1] - h[2], 1.5]))) for h in hits if np.hypot(P["Hips"][0][0] - h[1], P["Hips"][0][1] - h[2]) < 26]; keep, last = [], -99
            for s in sh:
                if s[0] - last >= 10: keep.append(s); last = s[0]
            with tempfile.TemporaryDirectory() as td: g = {k: v for k, v in cast.g[w].items() if k in ("coat", "trousers", "hood")}; r = WD.simulate(cast.b[w], g, W2, P2, skip, td, f"{shot}{w}", WIND.get(shot, 60), keep)
            hip = P["Hips"]; bad = 0; out = dict(p=hip.astype("f4"))
            for k, a in r.items(): ref = np.stack([WD.lbs(g[k][0], g[k][2], cast.b[w].J, W, P, i) for i in (0, n // 2, n - 1)]); d = np.linalg.norm(a[[0, n // 2, n - 1]] - ref, axis=2); bad = max(bad, float(np.percentile(d, 99))); q = (a - hip[:, None]) * Q; assert np.isfinite(q).all() and np.abs(q).max() < 32760, (shot, w, k, "cloth left the body"); out[k] = np.round(q).astype("i2")
            np.savez(fn, **out); print(shot, w, n, "frames %.0fs" % (time.time() - t0), "p99 distance from plain skinning %.1f cm" % (100 * bad), "gusts", len(keep), "hand miss mm %.1f" % (1000 * miss), flush=True)
