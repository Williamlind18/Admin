#!/usr/bin/env python3
"""Swap Swedish text inside an ROI using the text-free source: ink = where the Swedish frame differs from tf; the ink
(Swedish and any English left in tf) is inpainted on the Swedish frame and the new lines are written at the Swedish
line positions, ink height and colour; typed text is revealed with the Swedish ink width.
Overlay = the processed ROI of the Swedish frame. usage (cwd nodk6):
inkdiff6.py KEY LANG NAME T0 T1 x0,y0,x1,y1 'L1|L2' [--font F] [--order-split T] [--thr 40] [--bold]
--order-split T: before T a single text line is line 1, after T it is the last line (bubbles that appear one by one)."""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
k, lang, name, t0, t1, roi, txt = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), sys.argv[6], sys.argv[7]
def opt(n, d): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
FONT = opt("--font", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if "--bold" in sys.argv else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf")
SPLIT = float(opt("--order-split", "-1")); THR = int(opt("--thr", 40))
X0, Y0, X1, Y1 = map(int, roi.split(",")); NEW = txt.split("|")
def probe(p):
    o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate","-of","json",p],capture_output=True,text=True).stdout)["streams"][0]
    a, b = o["r_frame_rate"].split("/"); return o["width"], o["height"], float(a) / float(b)
W, H, fps = probe(f"sv/{k}.mp4")
f0 = int(round(t0 * fps)); n = int(round((t1 - t0) * fps))
PADF = 3
def grab(p, a, m):
    pr = subprocess.Popen(["ffmpeg","-nostdin","-v","error","-ss",f"{(a + 0.01) / fps:.4f}","-i",p,"-frames:v",str(m),"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    out = []
    while True:
        b = pr.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        out.append(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
    return out
SA = grab(f"sv/{k}.mp4", f0 - PADF, n + 2 * PADF); T = [x[Y0:Y1, X0:X1].copy() for x in grab(f"tf/{k}.mp4", f0, n)]
TF = grab(f"tf/{k}.mp4", f0, n)
# align: for each tf frame pick the Swedish frame (within +-PADF) that matches best outside the ROI
def outside(x):
    g = cv2.cvtColor(cv2.resize(x, (W // 4, H // 4)), cv2.COLOR_BGR2GRAY).astype(int); m = np.ones_like(g, bool)
    m[Y0 // 4:Y1 // 4, X0 // 4:X1 // 4] = False; return g, m
S = []
for j, tfr in enumerate(TF):
    gt, m = outside(tfr); best = None
    for i in range(j, j + 2 * PADF + 1):
        if i >= len(SA): break
        gs, _ = outside(SA[i]); dd = np.abs(gs - gt)[m].mean()
        if best is None or dd < best[0]: best = (dd, i)
    S.append(SA[best[1]][Y0:Y1, X0:X1].copy())
del SA, TF
info = []
for s, t in zip(S, T):
    gs, gt = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY).astype(int), cv2.cvtColor(t, cv2.COLOR_BGR2GRAY).astype(int)
    d = np.abs(s.astype(int) - t.astype(int)).max(2) > THR
    DK = int(opt("--dark", 130))
    if "--base-sv" in sys.argv:
        lt = cv2.morphologyEx((gs > 150).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
        nq, lq, sq, _ = cv2.connectedComponentsWithStats(lt)
        if nq > 1:
            jq = 1 + np.argmax(sq[1:, 4]); lt = (lq == jq).astype(np.uint8)
            ff = lt.copy(); hm = np.zeros((lt.shape[0] + 2, lt.shape[1] + 2), np.uint8); cv2.floodFill(ff, hm, (0, 0), 1); lt = lt | (1 - ff)
        inside = cv2.erode(lt, np.ones((7, 7), np.uint8)).astype(bool)
        sink = (gs < DK) & inside; info_m = (gs < 160) & inside
    else:
        sink = d & (gs < gt - 25) & (gs < DK)
    eink = (np.abs(s.astype(int) - t.astype(int)).max(2) > 8) & (gt < gs - 5)
    sink = cv2.morphologyEx(sink.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
    rows = np.where(sink.sum(1) > 3)[0]; lines = []
    if len(rows):
        cur = [rows[0]]
        for r in rows[1:]:
            if r - cur[-1] > 4: lines.append(cur); cur = [r]
            else: cur.append(r)
        lines.append(cur)
    L = []
    for ln in lines:
        if len(ln) < 7: continue
        cols = np.where(sink[ln[0]:ln[-1] + 1].any(0))[0]
        L.append(dict(top=ln[0], bot=ln[-1], left=int(np.percentile(cols, 1)), right=int(cols.max()),
                      col=np.median(s[ln[0]:ln[-1] + 1][sink[ln[0]:ln[-1] + 1]], 0)))
    info.append(dict(d=d, sink=sink, eink=eink, L=L, m=(info_m if "--base-sv" in sys.argv else sink)))
# track lines over frames: a line keeps its index while it moves smoothly; a new line below the known ones gets the next index
ASG = []; last = {}
for i in range(len(info)):
    L = info[i]["L"]; a = []
    for ln in L:
        c = (ln["top"] + ln["bot"]) / 2
        near = [(abs(c - y), j) for j, y in last.items() if j not in a]
        if near and min(near)[0] < 18: j = min(near)[1]
        else:
            below = [j for j, y in last.items() if y < c]
            j = (max(below) + 1) if below else (min(last) - 1 if last and min(last) > 0 else (0 if not last else max(last) + 1))
            j = max(0, min(len(NEW) - 1, j))
        a.append(j); last[j] = c
    ASG.append(a)
def assign(i): return ASG[i]
fin, HS = {}, {}
for i in range(len(info)):
    for L, j in zip(info[i]["L"], assign(i)): HS.setdefault(j, []).append(L["bot"] - L["top"] + 1)
for i in range(len(info)):
    for L, j in zip(info[i]["L"], assign(i)):
        w = L["right"] - L["left"]; h = L["bot"] - L["top"] + 1
        if h > 1.3 * np.median(HS[j]): continue
        if j not in fin or w > fin[j]["w"]: fin[j] = dict(w=w, h=int(np.median(HS[j])))
out = os.path.join("ovl", lang, "ov", k, name); os.makedirs(out, exist_ok=True)
for f in os.listdir(out): os.remove(os.path.join(out, f))
FC = {}
def fnt(sz):
    if sz not in FC: FC[sz] = ImageFont.truetype(FONT, sz)
    return FC[sz]
def size_for(h, has_desc):
    for sz in range(80, 8, -1):
        b = fnt(sz).getbbox("Hg" if has_desc else "H")
        if b[3] - b[1] <= h: return sz
    return 9
SVT = opt("--sv", "").split("|")
for i, (s, inf) in enumerate(zip(S, info)):
    if "--base-sv" in sys.argv:
        gS = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY).astype(int)
        m = cv2.dilate(inf["m"].astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
        clean = cv2.inpaint(s, m, 5, cv2.INPAINT_TELEA)
    else:
        m = cv2.dilate((inf["eink"]).astype(np.uint8) * 255, np.ones((7, 7), np.uint8))
        clean = cv2.inpaint(T[i], m, 5, cv2.INPAINT_TELEA)
    pil = Image.fromarray(cv2.cvtColor(clean, cv2.COLOR_BGR2RGB)); dr = ImageDraw.Draw(pil)
    for L, j in zip(inf["L"], assign(i)):
        if j >= len(NEW): continue
        ref = fin[j]; frac = min(1.0, (L["right"] - L["left"]) / max(1, ref["w"]))
        svdesc = any(c in (SVT[j] if j < len(SVT) else "gjpqy") for c in "gjpqy,")
        sz = size_for(ref["h"], svdesc); ft = fnt(sz); full = NEW[j]
        maxw = min((X1 - X0) - 8 - L["left"], ref["w"] * float(opt("--wmax", "1.10")))
        while ft.getlength(full) > maxw and sz > 9: sz -= 1; ft = fnt(sz)
        nch = len(full) if frac > 0.95 else max(1, int(round(len(full) * frac)))
        bb = ft.getbbox("Hg" if svdesc else "H"); col = tuple(int(v) for v in L["col"][::-1])
        dr.text((L["left"] - ft.getbbox(full)[0], L["top"] - bb[1]), full[:nch], font=ft, fill=col)
    patch = cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2BGR)
    img = np.zeros((H, W, 4), np.uint8); img[Y0:Y1, X0:X1, :3] = patch; img[Y0:Y1, X0:X1, 3] = 255
    cv2.imwrite(os.path.join(out, f"{i:04d}.png"), img)
sp = os.path.join("ovl", lang, "ov", k, "spec.json")
spec = json.load(open(sp)) if os.path.exists(sp) else dict(items=[])
pat = f"ov/{k}/{name}/%04d.png"
spec["items"] = [it for it in spec["items"] if it.get("pattern") != pat]
spec["items"].append(dict(kind="seq", pattern=pat, n=len(S), t0=round(f0 / fps, 3), t1=round((f0 + len(S)) / fps, 3)))
json.dump(spec, open(sp, "w"), indent=1)
if "--debug" in sys.argv:
    for i,x in enumerate(info): print(round(t0+i/fps,2), [(L["top"],L["bot"],L["left"],L["right"]) for L in x["L"]])
print(k, lang, name, "frames", len(S), "lines/frame", [len(x["L"]) for x in info[::max(1, len(info) // 10)]], "final", {j: (v["w"], v["h"]) for j, v in fin.items()})
