"""Last touches on finished pictures that were rendered before two later fixes: python touch.py IN_DIR OUT_DIR. Only for `unfold` of run c7: smoother outlines, a white awning that shone in a city without power, and more light until the lightning strikes, most of it as the wings open."""
import sys, os, glob, cv2, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import story as ST, grade as G
def sa(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)          # story.ss takes one number, this takes a row of them
def one(f, out):
    b = os.path.basename(f); t = (int(b[1:6]) - ST.frame("unfold", 0)) / 24; k = ST.lerp(ST.lerp(1.12, 1.42, ST.ss(1.3, 2.5, t)), 1., ST.ss(2.84, 2.87, t))      # handed over in the picture where the main stroke hits
    a = G.edges(cv2.imread(f)[..., ::-1].astype("f4") / 255)
    if t < 2.70:                                                              # until the lightning, which may light it up: only the awning's own bright patch, found by its brightness
        h, w = a.shape[:2]; X, Y = (np.arange(w) + .5) / w, (np.arange(h) + .5) / h; box = np.outer((Y > .04) & (Y < .42), (X > .07) & (X < .24)); l = cv2.GaussianBlur(a.max(-1), (0, 0), 1.5); n, lab, st, _ = cv2.connectedComponentsWithStats(((l > .30) & box).astype("u1")); m = np.zeros((h, w), "f4")
        if n > 1: m = cv2.GaussianBlur(cv2.dilate((lab == 1 + st[1:, 4].argmax()).astype("f4"), np.ones((25, 25))), (0, 0), 8)
        g = np.where(l > .19, (.19 / np.maximum(l, 1e-4)) ** .8, 1.).astype("f4"); a = a * (1 - m + m * g)[..., None]
    a = a * k / (1 + (k - 1) * np.clip(a.max(-1, keepdims=True), 0, 1)); r = np.random.default_rng(int(b[1:6])); cv2.imwrite(f"{out}/{b}", np.clip(a * 255 + r.random(a.shape[:2] + (1,)) - .5, 0, 255).astype("u1")[..., ::-1]); return round(float(a.mean() * 255), 1)
if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True)
    for f in sorted(glob.glob(sys.argv[1] + "/*_unfold.png")): print(os.path.basename(f), one(f, sys.argv[2]), flush=True)
