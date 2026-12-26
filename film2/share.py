"""One machine's share of a render job: python share.py JOB.json PART OF ASSETS OUT. The job lists frames as numbers and ranges ("400-520/3") and shots at a time ("run:1.5")."""
import sys, os, json, subprocess, time; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import story as ST
job, part, of, assets, out = json.load(open(sys.argv[1])), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]; F = []
for x in job["frames"]:
    x = str(x)
    if ":" in x: s, t = x.split(":"); F.append(ST.frame(s, float(t)))
    elif "-" in x: r, _, k = x.partition("/"); a, b = map(int, r.split("-")); F += range(a, b + 1, int(k or 1))
    else: F.append(int(x))
os.environ.update({"OLD_SET": "1"} if job.get("old") else {}); F = sorted(set(F))[part::of]; n = job.get("procs", 2); P = []; t0 = time.time(); print("part", part, "has", len(F), "frames", flush=True)
for i in range(min(n, len(F))): P.append(subprocess.Popen([sys.executable, "-W", "ignore", D + "/final.py", assets, out + "/hdr", "--list", ",".join(map(str, F[i::n])), "--w", str(job["w"]), "--spp", str(job["spp"]), "--threads", str(4 // n), "--budget", str(job.get("minutes", 300) * 60)]))
os.makedirs(out + "/png", exist_ok=True); import glob
while F:                                                                     # finish each picture as soon as it is whole, then drop its raw file: a raw 4K picture is about 90 MB
    live = any(p.poll() is None for p in P)
    for f in sorted(glob.glob(out + "/hdr/f*.npz")):
        if not live or time.time() - os.path.getmtime(f) > 20: import grade; grade.one(f, out + "/png"); sys.stdout.flush(); os.remove(f)
    if not live: break
    time.sleep(5)
bad = [p.wait() for p in P]
got = len([f for f in os.listdir(out + "/png") if f.endswith(".png")]) if F else 0; print("made %d of %d frames in %.0f min" % (got, len(F), (time.time() - t0) / 60)); sys.exit(1 if any(bad) else 0)
