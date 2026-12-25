"""A2 C5 header (static, 0-end): four lines in the Swedish geometry, sizes calibrated on the Swedish strings. usage: head_a2c5.py LANG"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf"; W = "/tmp/claude-0/s/088234394265/scratchpad/launch/rl"
CY, WH = (31, 192, 217), (255, 255, 255); OUT = (14, 22, 38)
# Swedish lines: (segments [(text, colour)], measured bbox y0,y1,x0,x1 incl. outline, letter spacing)
SV = [([("NORRTVÄTT", CY)], (119, 153, 240, 481), 0.08), ([("2-PACK ", WH), ("–40 %", CY)], (186, 246, 80, 640), 0.0),
      ([("SISTA CHANSEN", WH)], (289, 350, 46, 669), 0.0), ([("ENDAST ", WH), ("25 KR/TABLETT", CY)], (377, 427, 73, 649), 0.0)]
TX = {"de": [[("SCANDIWASH", CY)], [("2er-PACK ", WH), ("–45 %", CY)], [("LETZTE CHANCE", WH)], [("NUR ", WH), ("2,29 €/TABLETTE", CY)]],
      "nl": [[("SCANDIWASH", CY)], [("2-PACK ", WH), ("–40 %", CY)], [("LAATSTE KANS", WH)], [("MAAR ", WH), ("€ 2,50/TABLET", CY)]],
      "es": [[("SCANDIWASH", CY)], [("PACK DE 2 ", WH), ("–45 %", CY)], [("ÚLTIMA OPORTUNIDAD", WH)], [("SOLO ", WH), ("2,29 €/PASTILLA", CY)]]}
SW = 4
def width(segs, size, sp):
    f = ImageFont.truetype(F, int(round(size))); w = 0
    for t, _ in segs:
        for ch in t: w += f.getlength(ch) + sp * size
    return w - sp * size
def draw(img, segs, size, sp, cx, cy_cap):
    f = ImageFont.truetype(F, int(round(size))); d = ImageDraw.Draw(img)
    H = f.getbbox("H"); x = cx - width(segs, size, sp) / 2; y = cy_cap - (H[1] + H[3]) / 2
    for t, col in segs:
        for ch in t:
            d.text((x, y), ch, font=f, fill=col + (255,), stroke_width=SW, stroke_fill=OUT + (255,)); x += f.getlength(ch) + sp * size
lang = sys.argv[1]
img = Image.new("RGBA", (720, 900), (0, 0, 0, 0))
for (svsegs, (y0, y1, x0, x1), sp), segs in zip(SV, TX[lang]):
    s = 60.0
    while width(svsegs, s, sp) + 2 * SW < (x1 - x0): s += 0.5
    f = ImageFont.truetype(F, int(round(s))); H = f.getbbox("H")
    cap_c = y1 - SW - (H[3] - H[1]) / 2 if "Ä" in svsegs[0][0] else (y0 + y1) / 2
    size = s * (0.85 if 'Ä' in svsegs[0][0] else 1.0)
    while width(segs, size, sp) + 2 * SW > 660: size -= 0.5
    draw(img, segs, size, sp, (x0 + x1) / 2, cap_c)
sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); a = img.split()[3].filter(ImageFilter.GaussianBlur(6))
sh.putalpha(a.point(lambda v: int(v * 0.35))); sh.alpha_composite(img)
os.makedirs(f"{W}/ov/A2C5", exist_ok=True); fn = f"ov/A2C5/{lang}_head.png"; sh.save(f"{W}/{fn}")
sp_ = f"{W}/ov/A2C5/spec.json"; spec = json.load(open(sp_)) if os.path.exists(sp_) else dict(items=[])
spec["items"] = [i for i in spec["items"] if i.get("name") != f"{lang}_head"]
spec["items"].append(dict(kind="png", name=f"{lang}_head", file=fn, t0=0.0, t1=21.0)); json.dump(spec, open(sp_, "w"), indent=1); print(fn)
