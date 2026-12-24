"""Digital extras: CC0 body meshes driven by CMU motion capture. World: metres, Z up, characters face -Y."""
import numpy as np, os, math
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])                       # BVH (Y up, faces +Z) -> world (Z up, faces -Y)
BONES = ["Hips", "LowerBack", "Spine", "Spine1", "Neck", "Head"] + [s + b for s in ("Left", "Right") for b in ("UpLeg", "Leg", "Foot", "ToeBase", "Shoulder", "Arm", "ForeArm", "Hand")]
PAR = dict(LowerBack="Hips", Spine="LowerBack", Spine1="Spine", Neck="Spine1", Head="Neck")
for s in ("Left", "Right"): PAR.update({s + "UpLeg": "Hips", s + "Leg": s + "UpLeg", s + "Foot": s + "Leg", s + "ToeBase": s + "Foot", s + "Shoulder": "Spine1", s + "Arm": s + "Shoulder", s + "ForeArm": s + "Arm", s + "Hand": s + "ForeArm"})
TIP = dict(Hips="LowerBack", LowerBack="Spine", Spine="Spine1", Spine1="Neck", Neck="Head")
for s in ("Left", "Right"): TIP.update({s + "UpLeg": s + "Leg", s + "Leg": s + "Foot", s + "Foot": s + "ToeBase", s + "Shoulder": s + "Arm", s + "Arm": s + "ForeArm", s + "ForeArm": s + "Hand"})
def rot(ax, a):
    c, s = np.cos(a), np.sin(a); R = np.zeros(a.shape + (3, 3)); i, j, k = {"X": (0, 1, 2), "Y": (1, 2, 0), "Z": (2, 0, 1)}[ax]; R[..., i, i] = 1; R[..., j, j] = c; R[..., k, k] = c; R[..., j, k] = -s; R[..., k, j] = s; return R
def between(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c + 1e-9)
class Clip:
    """parsed BVH: world rotation per joint, root path, rest offsets"""
    def __init__(s, path):
        head, mot = open(path).read().split("MOTION"); st, s.off, s.par, ch, order = [], {}, {}, {}, []; name = None
        for l in head.split("\n"):
            w = l.split()
            if not w: continue
            if w[0] in ("ROOT", "JOINT"): name = w[1]; s.par[name] = st[-1] if st else None; order.append(name)
            elif w[0] == "End": name = None
            elif w[0] == "{": st.append(name or "End")
            elif w[0] == "}": st.pop()
            elif w[0] == "OFFSET" and st[-1] != "End": s.off[st[-1]] = np.array(list(map(float, w[1:4])))
            elif w[0] == "CHANNELS": ch[st[-1]] = w[2:]
        L = mot.strip().split("\n"); s.fps = 1 / float(L[1].split()[2]); M = np.array([list(map(float, x.split())) for x in L[2:] if x.strip()])[1:]; s.n = len(M); s.R, s.P = {}, {}; k = 0
        for j in order:
            R = np.broadcast_to(np.eye(3), (s.n, 3, 3)); p = np.broadcast_to(s.off[j], (s.n, 3)).copy()
            for c in ch[j]:
                v = M[:, k]; k += 1
                if c.endswith("position"): p[:, "XYZ".index(c[0])] = v
                else: R = R @ rot(c[0], np.radians(v))
            q = s.par[j]
            if q: s.P[j] = s.P[q] + np.einsum("nij,nj->ni", s.R[q], p); R = s.R[q] @ R
            else: s.P[j] = p
            s.R[j] = R
        rest = {}; 
        for j in order: rest[j] = s.off[j] * (0 if s.par[j] is None else 1) + (rest[s.par[j]] if s.par[j] else 0)
        s.rest = rest
class Body:
    def __init__(s, npz): d = np.load(npz, allow_pickle=True); s.v, s.f, s.w = d["v"], [tuple(x) for x in d["f"].tolist()], d["w"]; s.J = {b: d["j"][i] for i, b in enumerate(BONES)}
    def scaled(s, k, head=1.0, leg=1.0):
        """child proportions: overall scale, larger head, shorter legs"""
        import copy; o = copy.copy(s); hz = s.J["Neck"][2]; hip = s.J["LeftUpLeg"][2]; f = lambda p: np.column_stack([p[:, 0], p[:, 1], np.where(p[:, 2] < hip, p[:, 2] * leg, p[:, 2] - hip + hip * leg)]); v, J = f(s.v), {b: f(p[None])[0] for b, p in s.J.items()}
        w = s.w[:, BONES.index("Head")][:, None]; c = J["Head"]; v = v + w * (v - c) * (head - 1); o.v = v * k; o.J = {b: p * k for b, p in J.items()}; return o
def raised(body, deg=36):
    """same body with the arms lifted clear of the sides, so sleeves never fuse with the coat"""
    import copy; W = {b: np.eye(3) for b in BONES}; ry = lambda d: np.array([[math.cos(d), 0, math.sin(d)], [0, 1, 0], [-math.sin(d), 0, math.cos(d)]])
    for s, q in (("Left", -1), ("Right", 1)):
        W[s + "Shoulder"] = ry(q * math.radians(deg * .2))
        for b in ("Arm", "ForeArm", "Hand"): W[s + b] = ry(q * math.radians(deg))
    P = {"Hips": body.J["Hips"]}
    for b in BONES[1:]: P[b] = P[PAR[b]] + W[PAR[b]] @ (body.J[b] - body.J[PAR[b]])
    o = copy.copy(body); o.v = skin(body, {k: v[None] for k, v in W.items()}, {k: v[None] for k, v in P.items()}, 0); o.J = P; return o
def retarget(clip, body, t, loop=None):
    """joint world rotations/positions for body at clip times t (s)"""
    x = np.clip(np.asarray(t, float) * clip.fps, 0, clip.n - 1.001); i = x.astype(int); f = (x - i)[:, None]; k = (body.J["LeftUpLeg"][2] - body.J["LeftFoot"][2]) / np.median(np.linalg.norm(clip.P["LeftUpLeg"] - clip.P["LeftLeg"], axis=1) + np.linalg.norm(clip.P["LeftLeg"] - clip.P["LeftFoot"], axis=1)); W, P = {}, {}
    for b in BONES:
        R = C @ clip.R[b][i] @ C.T; R2 = C @ clip.R[b][i + 1] @ C.T; M = R * (1 - f[..., None]) + R2 * f[..., None]; U, _, Vt = np.linalg.svd(M); R = U @ Vt
        if b in TIP and not b.endswith("Shoulder") and b not in ("Hips", "LowerBack", "Spine", "Spine1", "Neck"): m = body.J[TIP[b]] - body.J[b]; q = C @ (clip.rest[TIP[b]] - clip.rest[b]); A = between(m, q) if np.linalg.norm(q) > 1e-6 else np.eye(3)
        elif b.endswith("Hand"): A = W_A[b[:-4] + "ForeArm"]
        elif b.endswith("ToeBase"): A = W_A[b[:-7] + "Foot"]
        else: A = np.eye(3)
        if b.endswith("Foot"): A = np.eye(3)
        W_A[b] = A; W[b] = R @ A
    hip = clip.P["Hips"][i] * (1 - f) + clip.P["Hips"][i + 1] * f; P["Hips"] = (hip @ C.T) * k
    for b in BONES[1:]: P[b] = P[PAR[b]] + np.einsum("nij,j->ni", W[PAR[b]], body.J[b] - body.J[PAR[b]])
    g = np.minimum(P["LeftToeBase"][:, 2] - body.J["LeftToeBase"][2], P["RightToeBase"][:, 2] - body.J["RightToeBase"][2]); lift = np.percentile(g, 10)
    for b in BONES: P[b][:, 2] -= lift
    return W, P
W_A = {}
def ik_feet(W, P, body, plant=.055, fps=24):
    """lock planted feet: two-bone IK pulls each ankle to its contact point; returns slide per contact (cm) before/after"""
    rep = []; n = len(P["Hips"])
    for s in ("Left", "Right"):
        a, toe = P[s + "Foot"], P[s + "ToeBase"]; h = toe[:, 2] - body.J[s + "ToeBase"][2]; sp = np.linalg.norm(np.gradient(toe[:, :2], axis=0), axis=1) * fps; c = (h < plant) & (sp < .75); tgt = a.copy(); w = np.zeros(n); i = 0
        while i < n:
            if c[i]:
                j = i
                while j + 1 < n and c[j + 1]: j += 1
                if j - i >= 1: m = np.median(toe[i:j + 1, :2], 0); rep.append((100 * np.linalg.norm(toe[i:j + 1, :2].max(0) - toe[i:j + 1, :2].min(0)), s, i, j)); tgt[i:j + 1, :2] = a[i:j + 1, :2] + (m - toe[i:j + 1, :2]); w[i:j + 1] = 1
                i = j + 1
            else: i += 1
        d = (tgt - a) * w[:, None]; idx = np.flatnonzero(w)
        if len(idx):                                                       # ease corrections in and out over 3 frames
            for q in np.flatnonzero(w == 0): k = idx[np.argmin(abs(idx - q))]; d[q] = d[k] * max(0, 1 - abs(k - q) / 4)
        up, kn, an = P[s + "UpLeg"], P[s + "Leg"], a + d; L1, L2 = np.linalg.norm(body.J[s + "Leg"] - body.J[s + "UpLeg"]), np.linalg.norm(body.J[s + "Foot"] - body.J[s + "Leg"]); v = an - up; D = np.clip(np.linalg.norm(v, axis=1), .1, (L1 + L2) * .9995); u = v / np.linalg.norm(v, axis=1)[:, None]; pole = (kn - up) - u * np.sum((kn - up) * u, 1)[:, None]; pole /= np.linalg.norm(pole, axis=1)[:, None] + 1e-9
        x = (L1**2 - L2**2 + D**2) / (2 * D); y = np.sqrt(np.maximum(L1**2 - x**2, 0)); nk = up + u * x[:, None] + pole * y[:, None]; na = up + u * D[:, None]
        for t in range(n): W[s + "UpLeg"][t] = between(kn[t] - up[t], nk[t] - up[t]) @ W[s + "UpLeg"][t]; W[s + "Leg"][t] = between(a[t] - kn[t], na[t] - nk[t]) @ W[s + "Leg"][t]
        off = toe - a; P[s + "Leg"], P[s + "Foot"], P[s + "ToeBase"] = nk, na, na + off
    after = [100 * np.linalg.norm(P[s + "ToeBase"][i:j + 1, :2].max(0) - P[s + "ToeBase"][i:j + 1, :2].min(0)) for _, s, i, j in rep]; return [r[0] for r in rep], after
def skin(body, W, P, i):
    out = np.zeros_like(body.v)
    for k, b in enumerate(BONES):
        w = body.w[:, k]; m = w > 1e-4
        if m.any(): out[m] += w[m, None] * ((body.v[m] - body.J[b]) @ W[b][i].T + P[b][i])
    return out
def build_body(blend, name, out):
    """find joints from cross-sections, bind with Blender's heat weights, save npz"""
    import bpy; from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(blend, link=False) as (a, b): b.objects = [o for o in a.objects if o == name]
    o = bpy.data.objects[name]; bpy.context.scene.collection.objects.link(o); o.parent = None; o.location = (0, 0, 0); o.modifiers.clear(); v = np.array([x.co for x in o.data.vertices]); H = v[:, 2].max()
    sl = lambda z, lo, hi, d=.012: v[(abs(v[:, 2] - z * H) < d) & (v[:, 0] > lo) & (v[:, 0] < hi)].mean(0)
    arm = v[(v[:, 0] > .20 * H / 1.64) & (v[:, 2] > .4 * H)]; tip = arm[np.argmax(arm[:, 0] - .6 * arm[:, 2])]; sh = np.array([.098 * H, .012, .822 * H]); ax = tip - sh; L = np.linalg.norm(ax); ax /= L; s_ = (v - sh) @ ax
    def ring(q): m = (abs(s_ - q * L) < .014) & (v[:, 0] > .05) & (np.linalg.norm(v - sh - s_[:, None] * ax, axis=1) < .13); return (v[m].max(0) + v[m].min(0)) / 2
    J = dict(Hips=(0, .01, .555 * H), LowerBack=(0, .02, .60 * H), Spine=(0, .022, .675 * H), Spine1=(0, .02, .755 * H), Neck=(0, .022, .855 * H), Head=(0, .008, .905 * H)); kn, an = sl(.272, .02, .25), sl(.048, .02, .3); foot = v[(v[:, 2] < .05) & (v[:, 0] > 0)]; toe = foot[foot[:, 1] < np.percentile(foot[:, 1], 30)].mean(0)
    el, wr = ring(.44), ring(.755); X = dict(UpLeg=(.052 * H, .008, .525 * H), Leg=kn, Foot=(an[0], an[1], .048 * H), ToeBase=(toe[0], toe[1] + .02, .018), Shoulder=(.02 * H, .015, .825 * H), Arm=sh, ForeArm=el, Hand=wr)
    for k, p in X.items(): J["Left" + k] = np.array(p, float); J["Right" + k] = np.array(p, float) * [-1, 1, 1]
    ar = bpy.data.objects.new("rig", bpy.data.armatures.new("rig")); bpy.context.scene.collection.objects.link(ar); bpy.context.view_layer.objects.active = ar; bpy.ops.object.mode_set(mode="EDIT"); ext = {"Head": (0, 0, .11 * H), "Hand": tuple(ax * .09), "ToeBase": (0, -.06, 0)}
    for b in BONES: e = ar.data.edit_bones.new(b); e.head = J[b]; e.tail = J[TIP[b]] if b in TIP else Vector(J[b]) + Vector(next((np.array(q) * ([-1, 1, 1] if b.startswith("Right") else [1, 1, 1]) for k, q in ext.items() if b.endswith(k))))
    bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(True); ar.select_set(True); bpy.context.view_layer.objects.active = ar; bpy.ops.object.parent_set(type="ARMATURE_AUTO"); w = np.zeros((len(v), len(BONES))); gi = {g.index: g.name for g in o.vertex_groups}
    for x in o.data.vertices:
        for g in x.groups: w[x.index, BONES.index(gi[g.group])] = g.weight
    t = w.sum(1); print(name, "H %.3f" % H, "unweighted", int((t < 1e-3).sum()), "of", len(v)); w[t < 1e-3, 0] = 1; w /= w.sum(1)[:, None]; f = np.empty(len(o.data.polygons), object); f[:] = [tuple(p.vertices) for p in o.data.polygons]; np.savez(out, v=v, f=f, w=w, j=np.array([np.array(J[b], float) for b in BONES]))
