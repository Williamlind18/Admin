"""Per-frame static_label for an animated white card: writes DIR/%04d.png + DIR/spec.json (overlay_bake format)."""
import json, os, subprocess, sys
src, t0, t1, roi, sv, new, od = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[7]
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=r_frame_rate","-of","json",src],capture_output=True,text=True).stdout)["streams"][0]
a, b = o["r_frame_rate"].split("/"); fps = float(a)/float(b)
os.makedirs(od, exist_ok=True); f0 = int(round(t0*fps)); f1 = int(round(t1*fps)); n = 0
for f in range(f0, f1):
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "static_label.py"), src, f"{(f+0.5)/fps:.4f}", roi, sv, new, f"{od}/{n:04d}.png"] + sys.argv[8:], capture_output=True, text=True)
    if r.returncode: print("fail", f, r.stderr[-200:]); break
    n += 1
rel = os.path.relpath(od, os.path.dirname(os.path.dirname(od)))
json.dump(dict(items=[dict(kind="seq", pattern=f"{rel}/%04d.png", n=n, t0=round(f0/fps, 3), t1=round(f1/fps, 3))]), open(f"{od}/spec.json", "w"))
print("seq", od, n, "frames from", round(f0/fps, 3))
