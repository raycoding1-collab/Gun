"""Flash count by the broadcast rule: python strobe.py DIR [every]. A flash is a pair of opposite swings of 10% of full brightness over a quarter of the picture where the darker side is below 80%; more than 3 in any second fails."""
import sys, glob, cv2, numpy as np, os
F = sorted(glob.glob(sys.argv[1] + "/f*.png")); ev = int(sys.argv[2]) if len(sys.argv) > 2 else 1; fps = 24 / ev; A = np.stack([cv2.resize(cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY), (64, 27), interpolation=cv2.INTER_AREA) for f in F]).astype("f4"); A = (A / 255) ** 2.2; n, h, w = A.shape; ext = A[0].copy(); d = np.zeros((h, w)); T = np.zeros((n, h, w), "i1")
for i in range(1, n):                                                         # each cell: when does it complete a swing of .10 against its last extreme
    up, dn = A[i] - ext >= .10, ext - A[i] >= .10; lowU, lowD = ext < .80, A[i] < .80; u, v = up & (d <= 0) & lowU, dn & (d >= 0) & lowD; T[i][u] = 1; T[i][v] = -1; c = (up & (d > 0)) | (dn & (d < 0)); d[u] = 1; d[v] = -1; ext = np.where(u | v | c, A[i], np.where(d > 0, np.maximum(ext, A[i]), np.where(d < 0, np.minimum(ext, A[i]), ext)))
up, dn = (T == 1).mean((1, 2)), (T == -1).mean((1, 2)); k = int(fps); worst = []
for i in range(n - k):
    seq = [(1 if up[j] > dn[j] else -1) for j in range(i, i + k) if max(up[j], dn[j]) >= .25]; q = sum(1 for a, b in zip(seq, seq[1:]) if a != b) + bool(seq); worst.append(q / 2)
worst = np.array(worst); names = [os.path.basename(f)[:-4] for f in F]; print("worst second: %.1f flashes at %s; seconds over 3: %d" % (worst.max(), names[int(worst.argmax())], (worst > 3).sum()))
sh = np.array([x.split("_")[1] for x in names[:len(worst)]]); print("  ".join("%s %.1f" % (s, worst[sh == s].max()) for s in dict.fromkeys(sh)))
