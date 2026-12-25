"""ocrscan.py VIDEO OUT.tsv [step=1.0]: tesseract (swe+eng) on frames every STEP s; writes t, y_center(rel), conf, text per line."""
import sys, subprocess, json, os, tempfile
import numpy as np, cv2
v, out = sys.argv[1], sys.argv[2]; step = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","json",v],capture_output=True,text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; s = 720 / W; w, h = 720, int(H * s) // 2 * 2
pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",v,"-vf",f"fps=1/{step},scale={w}:{h}","-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
fo = open(out, "w"); i = 0
td = tempfile.mkdtemp()
while True:
    b = pr.stdout.read(w * h)
    if len(b) < w * h: break
    img = np.frombuffer(b, np.uint8).reshape(h, w)
    p = f"{td}/f.png"; cv2.imwrite(p, img)
    r = subprocess.run(["tesseract", p, "-", "-l", "eng", "--psm", "11", "tsv"], capture_output=True, text=True).stdout
    lines = {}
    for row in r.splitlines()[1:]:
        c = row.split("\t")
        if len(c) < 12 or not c[11].strip(): continue
        conf = float(c[10])
        if conf < 60: continue
        key = (c[2], c[3], c[4])
        y = (int(c[7]) + int(c[9]) / 2) / h
        lines.setdefault(key, []).append((int(c[6]), c[11], conf, y))
    for k, ws in lines.items():
        ws.sort(); txt = " ".join(x[1] for x in ws)
        if len(txt.replace(" ", "")) < 3: continue
        fo.write(f"{i*step:.1f}\t{np.mean([x[3] for x in ws]):.3f}\t{np.mean([x[2] for x in ws]):.0f}\t{txt}\n")
    i += 1
fo.close()
