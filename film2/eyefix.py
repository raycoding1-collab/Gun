"""eyefix.py IN_DIR OUT_DIR : takes stray grey lines off the white of Ilo's eye in the finished pictures.
A thin lamp post is mirrored there so weakly that single pictures catch it as a scratch or a comb of faint
lines. Veins are red (they hardly darken the red channel), the lines are grey: whatever is long, straight,
thin and dark in RED is a line. Only that amount is given back, nothing is painted over or softened."""
import sys, os, glob, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor

def lines(r, m, axis):
    """how much a long thin line along `axis` (0 upright, 1 level) darkens the red channel"""
    if axis: return lines(r.T, m.T, 0).T
    r = r/np.maximum(cv2.GaussianBlur(r, (0, 0), 25), 8)               # share of the local brightness
    hp = cv2.GaussianBlur(r, (0, 0), 1.6) - cv2.blur(r, (41, 1))
    best = np.zeros_like(r); L = 90
    for k in np.linspace(-.22, .22, 9):                                 # the lines lean a little: try nine slants
        n = L//2; ker = np.zeros((L+1, 2*int(np.ceil(abs(k)*n))+3), np.float32); c = ker.shape[1]//2
        for j in range(-n, n+1):
            x = c+k*j; i = int(np.floor(x)); ker[j+n, i] += 1-(x-i); ker[j+n, i+1] += x-i
        a = cv2.filter2D(hp, -1, ker/ker.sum(), borderType=cv2.BORDER_REFLECT)
        best = np.where(np.abs(a) > np.abs(best), a, best)
    return best*m

def scratch(im, m, g, n):
    """a hard scratch (very dark, broken ends): fill it from both sides and give it the grain from beside it"""
    def dark(c):
        r = cv2.GaussianBlur(im[..., c], (0, 0), 1.2).astype(np.float32)
        r = cv2.blur(r, (1, 31))                                        # averaged along the line: grain cancels out
        return (cv2.morphologyEx(r, cv2.MORPH_CLOSE, np.ones((1, 31), np.uint8))-r)/np.maximum(g[..., c], 8)
    d = dark(2)                                                         # grey: red loses as much as green does
    s = cv2.morphologyEx(((d > .07) & (dark(1) < 1.5*d+.01) & (m > .5)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((41, 3), np.uint8))
    c, lab, st, _ = cv2.connectedComponentsWithStats(s); out = np.zeros_like(s)
    for i in range(1, c):
        x, y, w, h, a = st[i]
        if h > 90 and h > 5*w and 30 < x < im.shape[1]-60:                                        # tall and thin only, and drawn out past its ends
            out[max(0, y-45):y+h+45, max(0, x-7):x+w+7] = 1
    if not out.any(): return im, 0
    big = cv2.GaussianBlur(im, (0, 0), 1.6).astype(np.float32); y0, y1 = np.where(out.any(1))[0][[0, -1]]
    fill = big.copy()
    for y in range(y0, y1+1):                                           # straight across, row by row
        x = np.where(out[y])[0]
        if len(x): a, b = x[0]-3, x[-1]+3; t = ((np.arange(a, b+1)-a)/(b-a))[:, None]; fill[y, a:b+1] = big[y, a-6:a+1].mean(0)*(1-t)+big[y, b:b+7].mean(0)*t
    fill = np.where(out[..., None] > 0, cv2.GaussianBlur(fill, (0, 0), 3), fill); grain = im.astype(np.float32)-big
    w = np.clip(cv2.GaussianBlur(out.astype(np.float32), (0, 0), 2.5)*1.5, 0, 1)[..., None]
    return np.clip(np.rint(im*(1-w)+(fill+np.roll(grain, 40, 1))*w), 0, 255).astype(np.uint8), int(out.sum())

def fix(im, n=0):
    g = cv2.GaussianBlur(im.astype(np.float32), (0, 0), 14); mx, mn = g.max(2), g.min(2)
    m = ((mx > 48) & ((mx-mn)/(mx+1e-3) < .42)).astype(np.uint8)
    c, lab, st, _ = cv2.connectedComponentsWithStats(m)                 # the white: the largest pale part
    if c < 2: return im, 0., 0
    m = (lab == 1+st[1:, 4].argmax()).astype(np.uint8)
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((31, 31), np.uint8)).astype(np.float32), (0, 0), 9)
    im, k = scratch(im, m, g, n); f = im.astype(np.float32); tot = 0.
    for ax in (0, 1):
        a = lines(f[..., 2], m, ax); t = .010                           # below 1 % it is grain
        a = np.sign(a)*np.maximum(np.abs(a)-t*np.exp(-np.abs(a)/t), 0)
        f = f/(1+np.clip(a, -.45, .45))[..., None]; tot = max(tot, float(np.abs(a).max()))
    return np.clip(np.rint(f), 0, 255).astype(np.uint8), tot, k

if __name__ == "__main__":
    a, b = sys.argv[1:3]; os.makedirs(b, exist_ok=True); only = set(map(int, sys.argv[3:])) or set(range(639, 660))   # the lines only occur here
    def one(p):
        n = int(os.path.basename(p)[1:6])
        if only and n not in only: return
        im = cv2.imread(p); q, tot, k = fix(im, n); d = np.abs(q.astype(int)-im).max(2)
        cv2.imwrite(f"{b}/{os.path.basename(p)}", q); return n, tot, k, d.max(), (d > 3).mean()*100
    with ThreadPoolExecutor(2) as e:
        for r in e.map(one, sorted(glob.glob(a+"/f*_eye.png"))):
            if r: print("%d  strongest line %.3f  scratch pixels %d  largest change %d  changed %.2f %%" % r)
