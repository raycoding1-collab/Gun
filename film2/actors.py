"""Performance: seamless gait cycles from motion capture, hand-holding, and posed garment meshes."""
import numpy as np, os, math
import people as PP, wardrobe as WD, hands as HD
B = PP.BONES
HT = -36.                                                                     # how far she turns her cheek to him
SP = 21.                                                                     # how far she folds over him
HF = dict(mara=(-.96, .24), ilo=(-.06, -.99))                              # which way each hand's fingers point: (up, toward him)
GRIP = (.034, -.010)                                                         # where his palm sits against hers: up, sideways
def orth(M): U, _, Vt = np.linalg.svd(M); return U @ Vt
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
class Cycle:
    """best loop inside a clip, travelling along -Y at its own speed"""
    def __init__(s, clip, body, lo=.55, hi=1.6, fps=60):
        t = np.arange(0, clip.n / clip.fps - .02, 1 / fps); W, P = PP.retarget(clip, body, t); s.slide = PP.ik_feet(W, P, body, fps=fps); F = np.concatenate([W[b].reshape(len(t), -1) for b in B if "Hand" not in b], 1); dF = np.gradient(F, axis=0) * 6; X = np.concatenate([F, dF], 1); best = (1e9, 0, 0); n = len(t)
        for a in range(int(.12 * fps), n):
            for b in range(a + int(lo * fps), min(a + int(hi * fps), n - 2)):
                e = np.linalg.norm(X[a] - X[b])
                if e < best[0]: best = (e, a, b)
        s.err, s.a, s.b = best; s.L = s.b - s.a; s.fps, s.W, s.P = fps, W, P; D = P["Hips"][s.b] - P["Hips"][s.a]; D[2] = 0; s.R = rz(-math.pi / 2 - math.atan2(D[1], D[0])); s.D = D; s.speed = np.linalg.norm(D) / s.L * fps; s.body = body; s.m = min(int(.2 * s.L), s.a)
    def pose(s, t, speed=None):
        x = (t * s.fps * ((speed / s.speed) if speed else 1)) % s.L; i = s.a + int(x); f = x - int(x); g = lambda A, i: A[i] * (1 - f) + A[i + 1] * f; w = max(0, (x - (s.L - s.m)) / max(s.m, 1)); w = w * w * (3 - 2 * w); W, P = {}, {}
        for b in B: M = g(s.W[b], i) * (1 - w) + (g(s.W[b], i - s.L) if w > 0 else 0) * w; W[b] = s.R @ orth(M)
        h = lambda i, x: g(s.P["Hips"], i) - s.P["Hips"][s.a] * [1, 1, 0] - s.D * x / s.L; q = h(i, x) * (1 - w) + (h(i - s.L, x - s.L) if w > 0 else 0) * w; P["Hips"] = s.R @ q; return fk(s.body, W, P["Hips"])
def mix(A, C, w):
    """part of the way from one rotation to another, along the shortest turn"""
    if w <= 0 or w >= 1: return A if w <= 0 else C
    D = A.T @ C; a = math.acos(min(max((np.trace(D) - 1) / 2, -1), 1))
    if a < 1e-5: return A
    x = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]); n = np.linalg.norm(x)
    if n < 1e-6: return orth(A * (1 - w) + C * w)
    return A @ HD.rodr(x / n, np.array([a * w]))[0]
def fk(body, W, hip):
    P = {"Hips": hip}
    for b in B[1:]: P[b] = P[PP.PAR[b]] + W[PP.PAR[b]] @ (body.J[b] - body.J[PP.PAR[b]])
    return W, P
def stand(body, t, seed=0, look=0., lean=0.):
    """relaxed standing with breath and weight shift; look = head pitch up in degrees"""
    rx = lambda d: np.array([[1, 0, 0], [0, math.cos(math.radians(d)), -math.sin(math.radians(d))], [0, math.sin(math.radians(d)), math.cos(math.radians(d))]]); ry = lambda d: np.array([[math.cos(math.radians(d)), 0, math.sin(math.radians(d))], [0, 1, 0], [-math.sin(math.radians(d)), 0, math.cos(math.radians(d))]]); br = math.sin(t * 1.7 + seed); W = {b: np.eye(3) for b in B}; chest = rx(lean + .8 * br)
    for b in ("Spine", "Spine1"): W[b] = chest
    W["Neck"] = rx(-look * .45) @ chest; W["Head"] = rx(-look) @ chest
    for s, q in (("Left", 1), ("Right", -1)):
        W[s + "Shoulder"] = chest; ax = body.J[s + "Hand"] - body.J[s + "Arm"]; A = PP.between(ax, np.array([q * .10, .02, -1.])); W[s + "Arm"] = A; W[s + "ForeArm"] = rx(-14 - 2 * br) @ A; W[s + "Hand"] = W[s + "ForeArm"]
    return fk(body, W, body.J["Hips"] + [.012 * math.sin(t * .6 + seed), 0, .003 * br])
def reach(body, W, P, side, target):
    """two-bone arm IK to a world-space (body-local) wrist target"""
    a, e, h = [P[side + k] for k in ("Arm", "ForeArm", "Hand")]; L1, L2 = np.linalg.norm(body.J[side + "ForeArm"] - body.J[side + "Arm"]), np.linalg.norm(body.J[side + "Hand"] - body.J[side + "ForeArm"]); v = target - a; D = min(np.linalg.norm(v), (L1 + L2) * .998); u = v / np.linalg.norm(v); pole = np.array([0, .6, -.5]); pole -= u * (pole @ u); pole /= np.linalg.norm(pole); x = (L1**2 - L2**2 + D**2) / (2 * D); y = math.sqrt(max(L1**2 - x * x, 0)); ne = a + u * x + pole * y; nh = a + u * D
    W[side + "Arm"] = PP.between(e - a, ne - a) @ W[side + "Arm"]; W[side + "ForeArm"] = PP.between(h - e, nh - ne) @ W[side + "ForeArm"]; W[side + "Hand"] = W[side + "ForeArm"]; P[side + "ForeArm"], P[side + "Hand"] = ne, nh; return np.linalg.norm(nh - target)
class Cast:
    """both leads with cached wardrobe"""
    def __init__(s, A):
        s.A = A; s.g, s.b, s.c = {}, {}, {}; w = PP.raised(PP.Body(A + "/woman.npz")); s.b = dict(mara=w, ilo=WD.child(PP.Body(A + "/man.npz")))
        for who, b in s.b.items():
            fn = f"{A}/wardrobe2_{who}.npz"
            if not os.path.exists(fn):
                import bpy
                bpy.ops.wm.read_factory_settings(use_empty=True); g = WD.make(WD.Field(b), who); np.savez(fn, g=np.array([g], object))
            s.g[who] = WD.tidy(np.load(fn, allow_pickle=True)["g"][0], b); s.c[who] = {k: Cycle(PP.Clip(f"{A}/bvh/{n}.bvh"), b) for k, n in (("walk", "35_01" if who == "mara" else "07_01"), ("run", "09_01" if who == "mara" else "09_05"))}
        s.h = {w: {d: HD.Hand(*s.g[w]["skin"][:2], s.b[w].J, d) for d in ("Left", "Right")} for w in s.b}; s.pose = {}; s.fist = {}
        for w in s.h:
            for h in s.h[w].values(): q = h.v[h.ids]; a = (q - h.w) @ h.fwd; k = .54 if w == "mara" else .40; m = (a > .20 * h.L) & (a < .36 * h.L); c = q[m].mean(0); h.hp = np.percentile((q[m] - c) @ h.palm, 80); h.pc = c + h.fwd * (k - .28) * h.L; h.rest = np.stack([h.fwd, np.cross(h.palm, h.fwd), h.palm], 1)
        s.mark = {}
        for w in s.h: s.g[w]["skin"], s.mark[w] = HD.nails(s.g[w]["skin"], list(s.h[w].values()))
    def lay(s, who, W, J, side, fwd, palm, c, thick=0.):
        """put a hand: finger direction, palm direction and the point its palm touches (all body-local); half the wrist twist goes to the forearm"""
        h = s.h[who][side]; f = fwd / np.linalg.norm(fwd); p = palm - f * (palm @ f); p /= np.linalg.norm(p); Q = np.stack([f, np.cross(p, f), p], 1) @ h.rest.T; w = c - p * (h.hp + thick) - Q @ (h.pc - h.w); reach(s.b[who], W, J, side, w); e = w - J[side + "Hand"]; A = W[side + "ForeArm"]; ax = J[side + "Hand"] - J[side + "ForeArm"]; ax /= np.linalg.norm(ax); D = Q @ A.T; tw = 2 * math.atan2(np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]) @ ax, 1 + np.trace(D)); W[side + "ForeArm"] = HD.rodr(ax, np.array([.5 * tw]))[0] @ A; W[side + "Hand"] = Q; return e
    SPEED = dict(walk=1.15, run=3.3, stumble=1.1)
    def eye(s):
        """Ilo's right-eye centre in body space, from the base model's own eye position"""
        m = PP.Body(s.A + "/man.npz"); hip = m.J["LeftUpLeg"][2]; f = lambda p: np.array([p[0], p[1], p[2] * .9 if p[2] < hip else p[2] - hip + hip * .9]); c = f(m.J["Head"]); k = 1.27 / (c[2] + (f(m.v[m.v[:, 2].argmax()])[2] - c[2]) * 1.24); return (c + (f(np.array([.033, -.122, 1.574])) - c) * 1.24) * k
    def joints(s, who, act, t, look=0.):
        b = s.b[who]
        if not isinstance(act, str):                                          # between two actions: every joint travels, and the body leans into it
            p, q, w, tp, tq, lean = act; (W0, P0), (W1, P1) = s.joints(who, p, tp, look), s.joints(who, q, tq, look); W = {k: mix(W0[k], W1[k], w) for k in B}; h = P0["Hips"] * (1 - w) + P1["Hips"] * w
            if lean: c_, s_ = math.cos(math.radians(lean)), math.sin(math.radians(lean)); L = np.array([[1, 0, 0], [0, c_, -s_], [0, s_, c_]]); W = {k: L @ v for k, v in W.items()}
            return fk(b, W, h)
        if act == "stand": return stand(b, t, 0 if who == "mara" else 2, look)
        return s.c[who]["run" if act in ("run", "stumble") else "walk"].pose(t, s.SPEED[act])
    def pair(s, P, hold=True, look=0., tight=1., kite=False):
        """world joints for both; P = story.people(). Holding: her palm faces back, his faces forward, her fingers close over the back of his hand"""
        out = {}; s.mid = None; s.pose = {w: {d: HD.RELAX for d in ("Left", "Right")} for w in P}; s.fist = {}
        for who in ("mara", "ilo"): p, hd, act, t = P[who]; W, J = s.joints(who, act, t, look); W, J = dict(W), dict(J); out[who] = [W, J, rz(math.radians(180 - hd)), p]
        gap = np.nan; east = "mara" if P["mara"][0][0] > P["ilo"][0][0] else "ilo"; side = {}
        for who in out: W, J, R, p = out[who]; q = 1 if who != east else -1; side[who] = max(("Left", "Right"), key=lambda k: q * (R @ J[k + "Arm"])[0])
        hold = float(hold)
        if hold < 0: s.hug(out, -hold)
        if hold > 0:
            sh = {w: out[w][2] @ out[w][1][side[w] + "Arm"] + out[w][3] for w in out}; a, c = sh["mara"], sh["ilo"]; mid = np.array([(a[0] * .40 + c[0] * .60), (a[1] + c[1]) / 2, min(a[2] - .60, c[2] - .12)]); Rm = out["mara"][2]; F = Rm @ np.array([0, -1., 0]); E = np.array([c[0] - a[0], c[1] - a[1], 0]); E -= F * (E @ F); E /= np.linalg.norm(E); U = np.array([0, 0, 1.]); n = F * .95 - E * .30; n /= np.linalg.norm(n); sep = .002 + .030 * (1 - tight); base = {w: ({k: v.copy() for k, v in out[w][0].items()}, {k: v.copy() for k, v in out[w][1].items()}) for w in out}
            for it in range(9):
                miss = []
                for who, fw, pm in (("mara", U * HF["mara"][0] + E * HF["mara"][1], -n), ("ilo", U * HF["ilo"][0] + E * HF["ilo"][1], n)): R, p = out[who][2:]; W, J = ({k: v.copy() for k, v in q.items()} for q in base[who]); out[who][0], out[who][1] = W, J; miss.append(R @ s.lay(who, W, J, side[who], R.T @ fw, R.T @ pm, R.T @ (mid + (U * GRIP[0] + E * GRIP[1] if who == "ilo" else 0) - p), sep))
                gap = max(map(np.linalg.norm, miss)); s.mid = mid; s.miss = [round(1000 * float(np.linalg.norm(m)), 1) for m in miss]
                if gap < .0005: break
                mid = mid - (miss[0] + miss[1]) * .9
            s.pose["mara"][side["mara"]] = HD.mixp(HD.OPEN, HD.WRAP, tight); s.pose["ilo"][side["ilo"]] = HD.mixp(HD.RELAX, HD.CLING, tight)
            if hold < 1:                                                      # reaching for, or letting go of, the hand
                gap = np.nan
                for who in out:
                    d = side[who]; W, J = out[who][:2]; b = s.b[who]; s.pose[who][d] = HD.mixp(HD.RELAX, s.pose[who][d], hold)
                    for k in ("Arm", "ForeArm", "Hand"): W[d + k] = mix(base[who][0][d + k], W[d + k], hold); J[d + k] = J[PP.PAR[d + k]] + W[PP.PAR[d + k]] @ (b.J[d + k] - b.J[PP.PAR[d + k]])
        if kite:
            W, J, R, p = out["ilo"]; o = "Left" if side["ilo"] == "Right" else "Right"; sx = np.sign(J[o + "Arm"][0]); c = J[o + "Arm"] + np.array([sx * .015, -.235, -.075]); s.lay("ilo", W, J, o, np.array([-sx * .55, -.45, .70]), np.array([-sx * .75, .45, -.2]), c); s.pose["ilo"][o] = HD.FIST; h = s.h["ilo"][o]; s.fist["ilo"] = R @ (W[o + "Hand"] @ (h.pc - h.w + h.palm * .012) + J[o + "Hand"]) + p
        return out, gap
    def hug(s, out, w):
        """she folds over him, one hand behind his hood, one on his back; he holds on to her jacket, cheek against her, face turned out"""
        U = np.array([0, 0, 1.]); rx = lambda d: np.array([[1, 0, 0], [0, math.cos(math.radians(d)), -math.sin(math.radians(d))], [0, math.sin(math.radians(d)), math.cos(math.radians(d))]]); pm, pi = out["mara"][3], out["ilo"][3]; d = (pi - pm) * [1, 1, 0]; d /= np.linalg.norm(d); l = np.array([-d[1], d[0], 0])
        for who in out:
            W, J, R, p = out[who]; b = s.b[who]; W0 = {k: v.copy() for k, v in W.items()}
            for k in B:
                if k in ("Spine", "Spine1") or k.endswith(("Shoulder", "Arm", "Hand")): W[k] = rx((SP if who == "mara" else 7) * w * (.5 if k == "Spine" else 1)) @ W[k]
            W["Neck"] = rx((20 if who == "mara" else 6) * w) @ W["Neck"]; W["Head"] = (rx(24 * w) @ rz(math.radians(HT * w)) if who == "mara" else rz(math.radians(58 * w)) @ rx(4 * w)) @ W["Head"]; J = fk(b, W, J["Hips"])[1]; free = {k: v.copy() for k, v in W.items()}
            if who == "mara": T = {"Right": (pi + d * .085 - l * .045 + U * .900, l * .93 - U * .10 + d * .12, -d * .95 + l * .1), "Left": (pi + d * .026 + l * .062 + U * 1.150, -l * .20 + U * .95 + d * .12, -d * .80 - l * .55)}
            else: T = {k: (pm + d * .045 + sg * l * .175 + U * .955, -d * .93 + U * .25, -sg * l) for k, sg in (("Right", 1), ("Left", -1))}
            for side, (c, f, m) in T.items():
                s.lay(who, W, J, side, R.T @ f, R.T @ m, R.T @ (c - p), .012); s.pose[who][side] = HD.mixp(HD.RELAX, HD.OPEN if who == "mara" else HD.CLING, w)
                for k in ("Arm", "ForeArm", "Hand"): W[side + k] = mix(free[side + k], W[side + k], w)
            out[who][1] = fk(b, W, J["Hips"])[1]
    def mesh(s, who, o):
        W, J, R, p = o; b = s.b[who]; W1, P1 = {k: v[None] for k, v in W.items()}, {k: v[None] for k, v in J.items()}; r = {}
        for n, (v, f, w, pin) in s.g[who].items():
            if n == "skin": [v := h.bend(v, s.pose.get(who, {}).get(d, HD.RELAX)) for d, h in s.h[who].items()]
            r[n] = (WD.lbs(v, w, b.J, W1, P1, 0) @ R.T + p, f)
        return r
