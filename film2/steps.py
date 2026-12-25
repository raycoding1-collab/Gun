"""Footfalls taken from the performance itself: python steps.py ASSETS -> steps.json [(story time, who, kind)]. A step is the frame a foot stops falling and starts carrying."""
import sys, json, os, numpy as np, story as ST, actors as AC
if __name__ == "__main__":
    c = AC.Cast(sys.argv[1]); out = []; F = 48.
    for shot in ST.NAMES:
        if shot in ("eye", "face", "gaze", "wide"): continue
        n = int(ST.LEN[shot] / 24 * F); tr = {(w, d): [] for w in ("mara", "ilo") for d in ("Left", "Right")}; act = {}
        for i in range(-3, n + 3):
            t = min(max(i / F, 0), ST.LEN[shot] / 24 - 1e-3); P = ST.people(shot, t); o, _ = c.pair(P, False)
            for (w, d), q in tr.items(): W, J, R, p = o[w]; q.append(R @ J[d + "Foot"] + p)
            for w in ("mara", "ilo"): act.setdefault(w, []).append(ST.doing(P[w][2]))
        for (w, d), q in tr.items():
            q = np.array(q); v = np.linalg.norm(np.gradient(q, axis=0), axis=1) * F; z = q[:, 2]; lo = np.percentile(z, 8); dn = (z < lo + .045) & (v < .55)
            for i in np.flatnonzero(dn[1:] & ~dn[:-1]) + 1:
                k = act[w][i]; t = (i - 3) / F
                if k in ("walk", "run", "stumble") and 0 <= t < n / F and v[max(i - 6, 0):i].max() > .9: out.append((round(ST.start(shot) + t, 3), w, "walk" if k == "walk" else "run"))
    out.sort(); json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "steps.json"), "w"))
    for shot in ST.NAMES:
        for w in ("mara", "ilo"):
            T = [t for t, a, _ in out if a == w and ST.start(shot) <= t < ST.start(shot) + ST.LEN[shot] / 24]
            if T: print("%-8s %-5s %2d steps, one every %.2f s" % (shot, w, len(T), np.diff(T).mean() if len(T) > 1 else 0))
