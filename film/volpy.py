"""ctypes bridge to vol.cpp"""
import ctypes as ct, numpy as np, os, math, timeline as TL
LIB = ct.CDLL(os.environ.get("VOL_SO", os.path.join(os.path.dirname(os.path.abspath(__file__)), "vol.so")))
F3 = ct.c_float * 3; F2 = ct.c_float * 2
class P(ct.Structure): _fields_ = [("cam", F3), ("r", F3), ("u", F3), ("f", F3), ("tanx", ct.c_float), ("tany", ct.c_float), ("sun", F3), ("sunc", F3)] + [(n, ct.c_float) for n in ("time", "hole", "swirl", "fog", "cover", "flash")] + [("sr", F3), ("su", F3), ("smin", F2), ("smax", F2), ("amb", ct.c_float)] + [(n, ct.c_int) for n in ("w", "h", "sw", "sh", "nl", "np", "frame", "env")] + [("pad", ct.c_float)]
fp = lambda a: None if a is None else a.ctypes.data_as(ct.c_void_p)
SW, SH = 2048, 1100
LOOK = dict(still=dict(fog=1.5, cover=.60, sun=1.0, amb=.85), rise=dict(fog=1.45, cover=.62, sun=1.15, amb=.85), ascend=dict(fog=1.15, cover=.62, sun=1.15, amb=.85), detail=dict(fog=.9, cover=.62, sun=1.1, amb=1.0), open=dict(fog=1.1, cover=.64, sun=.95, amb=.8),
            volley=dict(fog=1.0, cover=.66, sun=.8, amb=.62), under=dict(fog=1.1, cover=.66, sun=.75, amb=.6), maw=dict(fog=.9, cover=.68, sun=.7, amb=.55), after=dict(fog=1.7, cover=.60, sun=1.2, amb=.75))
SUNC = np.array([1.22, .40, .135])
def params(shot, t, w, h, frame, env=False):
    q = P(); L = LOOK[shot]; p, r, u, f, lens = TL.cam_basis(shot, t); q.cam, q.r, q.u, q.f = F3(*p), F3(*r), F3(*u), F3(*f); q.tanx = 18.0 / lens; q.tany = q.tanx * h / w; s = TL.sun_dir(); q.sun = F3(*s); q.sunc = F3(*(SUNC * L["sun"])); q.amb = L["amb"]
    sr = np.cross([0, 0, 1.], s); sr /= np.linalg.norm(sr); su = np.cross(s, sr); q.sr, q.su = F3(*sr), F3(*su); q.smin, q.smax = F2(-1250, -220), F2(1250, 1120); q.sw, q.sh = SW, SH
    q.time = TL.start(shot) / TL.FPS + t; q.swirl = {"still": .2, "rise": .5 + .05 * t, "ascend": .85}.get(shot, 1.0 + .04 * t); q.fog, q.cover = L["fog"], L["cover"]; q.hole = 0
    if shot == "maw" and t > 3.0: q.hole = 60 + 900 * (1 - math.exp(-(t - 3.0) * .9))
    if shot == "after": q.hole = 900 + 25 * t
    q.w, q.h, q.frame, q.env = w, h, frame, int(env); return q
def render(q, rgba, depth, shad, lights, puffs):
    out = np.zeros((q.h, q.w, 3), np.float32); tr = np.zeros((q.h, q.w), np.float32); lights = np.ascontiguousarray(lights, np.float32).reshape(-1, 7); puffs = np.ascontiguousarray(puffs, np.float32).reshape(-1, 10); q.nl, q.np = len(lights), len(puffs)
    LIB.render_vol(ct.byref(q), fp(rgba), fp(depth), fp(shad), fp(lights), fp(puffs), fp(out), fp(tr)); return out, tr
def splat(S, depth, alpha, img): S = np.ascontiguousarray(S, np.float32).reshape(-1, 9); LIB.splat(fp(S), len(S), fp(depth), fp(alpha), fp(img), img.shape[1], img.shape[0])
def shadow(q, geo, imesh, imat): sm = np.zeros((SH, SW), np.float32); LIB.raster_shadow(fp(geo["v"]), fp(geo["tri"]), fp(geo["ms"]), fp(geo["mc"]), fp(imesh), fp(imat), len(imesh), ct.byref(q), fp(sm)); return sm
