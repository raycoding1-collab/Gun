"""Measurements on finished pictures: python measure.py DIR [every]. Brightness per shot, drop into the dark, pure white and black, flicker in still areas."""
import sys, glob, os, cv2, numpy as np, story as ST
D, ev = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1; F = {}
for f in sorted(glob.glob(D + "/f*.png")): b = os.path.basename(f)[:-4]; F.setdefault(b[7:], []).append((int(b[1:6]), f))
lin = lambda im: ((im[..., ::-1] / 255.) ** 2.2) @ [.2126, .7152, .0722]; ATT = {"volley", "wide", "run", "side", "tower"}; M = {}; bad = []
print("shot       mean light   pure white %   pure black %   frame-to-frame jumps in light   shimmer in still parts (steps of 255)")
for s in ST.NAMES:
    if s not in F: continue
    L, W, B, sm = [], [], [], []; keep = []
    for i, f in F[s]:
        im = cv2.imread(f); l = lin(im); L.append(l.mean()); W.append(100 * (im.min(-1) >= 254).mean()); B.append(100 * (im.max(-1) <= 2).mean()); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype("f4"); sm.append(cv2.resize(cv2.GaussianBlur(g, (0, 0), 6 * im.shape[1] / 1280), (320, 134), interpolation=cv2.INTER_AREA))
    M[s] = np.array(L); d2 = np.abs(np.diff(M[s], 2)) / M[s][1:-1] * 100 if len(L) > 2 else np.zeros(1); A = np.stack(sm); still = np.nan
    if len(A) > 4:                                                            # still = places whose slow change is tiny; shimmer = what is left after taking the slow change away
        j = np.abs(A[1:-1] - (A[:-2] + A[2:]) / 2); mv = np.abs(A[2:] - A[:-2]); m = mv < 1.5; still = float(np.percentile(j[m], 99)) if m.mean() > .02 else np.nan
    print("%-9s  %.3f..%.3f   %5.2f (max %.2f)  %5.2f (max %.2f)   %5.1f %%   %.2f" % (s, M[s].min(), M[s].max(), np.mean(W), max(W), np.mean(B), max(B), np.percentile(d2, 98), still))
    if np.mean(W) > 1 and s not in ATT: bad.append(s + " white")
    if np.mean(B) > 5: bad.append(s + " black")
    if still > 1.0: bad.append(s + " shimmer")
if "blackout" in M:
    day = np.mean([M[s].mean() for s in ("city", "pier", "birds", "stop") if s in M]); print("daylight %.3f, dark %.3f: a drop of %.0f %%" % (day, np.r_[M["blackout"], M["ascent"][:len(M["ascent"]) // 3]].mean(), 100 * (1 - np.r_[M["blackout"], M["ascent"][:len(M["ascent"]) // 3]].mean() / day)))
print("faults:", bad or "none")
