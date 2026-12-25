"""Finished pictures + sound -> film: python assemble.py PNG_DIR SOUND.wav OUT.mp4 [--crf 15] [--range 0-2159] [--w 3840]. Stops if a picture is missing, doubled or the wrong size; afterwards compares the film with the pictures."""
import sys, os, glob, argparse, subprocess, collections, cv2, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import story as ST
p = argparse.ArgumentParser(); p.add_argument("png"); p.add_argument("wav"); p.add_argument("out"); p.add_argument("--crf", type=float, default=15); p.add_argument("--range", default="0-2159"); p.add_argument("--w", type=int, default=3840); p.add_argument("--preset", default="medium"); a = p.parse_args()
lo, hi = map(int, a.range.split("-")); W, H = a.w, round(a.w * 1608 / 3840 / 2) * 2; by = collections.defaultdict(list)
for f in glob.glob(a.png + "/**/f*_*.png", recursive=True): by[int(os.path.basename(f)[1:6])].append(f)
own = {}
for s in ST.LEN: own.update({n: s for n in range(ST.frame(s, 0), ST.frame(s, 0) + ST.LEN[s])})
want = range(lo, hi + 1); miss = [n for n in want if n not in by]; dbl = [n for n in want if len(by[n]) > 1]; wrong = [n for n in want if len(by[n]) == 1 and not by[n][0].endswith("_%s.png" % own[n])]
if miss or dbl or wrong: sys.exit("STOP: %d missing %s, %d doubled %s, %d with the wrong shot name %s" % (len(miss), miss[:12], len(dbl), dbl[:6], len(wrong), wrong[:6]))
F = [by[n][0] for n in want]; dur = len(F) / 24
cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-ss", str(lo / 24), "-t", str(dur), "-i", a.wav, "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int", "-c:v", "libx264", "-preset", a.preset, "-tune", "grain", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "384k", "-movflags", "+faststart", a.out]
q = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i, f in enumerate(F):
    x = cv2.imread(f)
    if x is None or x.shape != (H, W, 3): q.kill(); sys.exit("STOP: %s is broken or %s" % (f, None if x is None else x.shape))
    q.stdin.write(x.tobytes())
    if i % 100 == 0: print("picture", i, "of", len(F), flush=True)
q.stdin.close()
if q.wait(): sys.exit("STOP: the encoder failed")
c = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.out, "-vf", "scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); n = 0; low = []; P = []; S_ = []      # exact colours: opencv's own reader is about a level too dark and pink
while True:
    y = c.stdout.read(W * H * 3)
    if len(y) < W * H * 3: break
    y = np.frombuffer(y, "u1").reshape(H, W, 3)
    if n % 12 == 0 and n < len(F): d = y.astype("f4") - cv2.imread(F[n]).astype("f4"); S_.append(np.abs(d.mean((0, 1))).max()); P.append(10 * np.log10(255 ** 2 / max(float((d * d).mean()), 1e-6))); low.append((round(float(P[-1]), 1), n + lo))
    n += 1
print("film has %d of %d pictures, %dx%d, %.0f MB, %.0f Mbit/s; likeness to the originals %.1f dB on average, lowest %s; colour off by at most %.2f of 255" % (n, len(F), W, H, os.path.getsize(a.out) / 1e6, os.path.getsize(a.out) * 8e-6 / dur, np.mean(P), min(low), max(S_))); sys.exit(n != len(F))
