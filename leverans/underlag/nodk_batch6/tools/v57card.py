"""NO/DA Facebook comment card for video57 (234.8-242.9 s), built from caption-free Swedish card frames (temporal medians):
text in the bubbles and the action rows is cleared and redrawn; highlights (cyan) drawn behind the same phrases.
usage: v57card.py LANG  -> ec/out/v57_card_nohl_LANG.png, ec/out/v57_card_hl_LANG.png (full-frame RGBA, card only)"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
L = sys.argv[1]
FR = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"; FB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
TX = {"no": dict(eder="Jeg har faktisk hørt rørleggere snakke om de tablettene. De sa at de fleste midler bare skyller over skitten, men disse bryter den faktisk ned",
                 lucia="Jeg har brukt dem i noen måneder, og forskjellen er helt vill",
                 ligia="Kan bekrefte. Maskinen min luktet alltid innestengt, uansett hva jeg gjorde. Testet disse tablettene, og til slutt forsvant det",
                 marcelo="Utgjør hele forskjellen!", like="Lik", reply="Svar", hl=["de tablettene", "noen måneder", "til slutt forsvant det"]),
      "da": dict(eder="Jeg har faktisk hørt VVS'ere tale om de tabletter. De sagde, at de fleste midler bare skyller hen over snavset, men de her nedbryder det faktisk",
                 lucia="Jeg har brugt dem i nogle måneder, og forskellen er helt vild",
                 ligia="Kan bekræfte. Min maskine lugtede altid indelukket, uanset hvad jeg gjorde. Prøvede de her tabletter, og til sidst forsvandt det",
                 marcelo="Gør hele forskellen!", like="Synes godt om", reply="Svar", hl=["de tabletter", "nogle måneder", "til sidst forsvandt det"])}[L]
CYAN = (40, 214, 210)
def build(src, out, hl):
    A = cv2.imread(src); g = cv2.cvtColor(A, cv2.COLOR_BGR2GRAY)
    eyes = A[402:430, 452:486].copy()                       # the 👀 emoji after Eder's text
    icon = A[455:485, 372:430].copy()                        # count + like icon (Eder row), reused per row
    # 1) caption band on the card: white card + thread line, Ligia's action row redrawn below
    A[818:868, 76:644] = 255; A[818:868, 117:120] = (230, 230, 230)
    # caption remnants on Marcelo's bubble top edge and next to it
    band = A[866:880, 76:644]; gb = cv2.cvtColor(band, cv2.COLOR_BGR2GRAY)
    bub = np.zeros_like(gb, bool); bub[:, 225 - 76:515 - 76] = True
    dark = gb < 200
    band[dark & bub] = (245, 240, 239); band[dark & ~bub] = 255
    # 2) clear text: dark/grey ink in bubbles and action rows, and the cyan highlights
    hsv = cv2.cvtColor(A, cv2.COLOR_BGR2HSV)
    m = np.zeros(g.shape, np.uint8)
    for (x0, y0, x1, y1) in [(176, 300, 626, 436), (176, 532, 626, 603), (176, 703, 626, 800), (238, 903, 512, 935),
                             (174, 455, 372, 486), (174, 624, 372, 654), (174, 958, 500, 992)]:
        reg = (g[y0:y1, x0:x1] < 200) | ((hsv[y0:y1, x0:x1, 1] > 60) & (hsv[y0:y1, x0:x1, 0] > 75) & (hsv[y0:y1, x0:x1, 0] < 105))
        m[y0:y1, x0:x1] = reg
    # the counts+icons are pasted back fresh; clear their old places too
    for (x0, y0) in [(372, 453), (372, 622), (372, 822), (430, 956)]: m[y0:y0 + 34, x0:x0 + 74] = 1
    A = cv2.inpaint(A, cv2.dilate(m * 255, np.ones((3, 3), np.uint8)), 3, cv2.INPAINT_TELEA)
    # flatten bubble interiors to the bubble colour where the inpaint left texture
    pil = Image.fromarray(cv2.cvtColor(A, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    def wrap(text, n, x0=184, maxw=438, size=23):
        while size > 15:
            f = ImageFont.truetype(FR, size); words = text.split(); lines = [""]
            for w in words:
                t = (lines[-1] + " " + w).strip()
                if f.getlength(t) <= maxw: lines[-1] = t
                else: lines.append(w)
            if len(lines) <= n: return f, lines
            size -= 0.5
        return f, lines
    def para(text, tops, hlword, emoji=False):
        f, lines = wrap(text, len(tops), maxw=438 - (36 if emoji else 0))
        hb = f.getbbox("Hg")
        for i, (ln, top) in enumerate(zip(lines, tops)):
            y = top - f.getbbox("H")[1] + 1
            if hl and hlword:
                # highlight a phrase that may wrap over lines: mark the part on this line
                full = " ".join(lines); s0 = full.find(hlword); s1 = s0 + len(hlword)
                off = sum(len(l) + 1 for l in lines[:i])
                a0, a1 = max(s0, off), min(s1, off + len(ln))
                if s0 >= 0 and a0 < a1:
                    xa = 184 + f.getlength(ln[:a0 - off]); xb = 184 + f.getlength(ln[:a1 - off])
                    d.rectangle([xa - 1, top - 4, xb + 1, top + (hb[3] - hb[1]) + 1], fill=CYAN)
            d.text((184, y), ln, font=f, fill=(28, 30, 33))
        return f, lines
    para(TX["eder"], [305, 338, 372, 406], TX["hl"][0], emoji=True)
    f, lines = wrap(TX["eder"], 4, maxw=402)
    ex = 184 + f.getlength(lines[-1]) + 8
    A2 = cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2BGR); A2[402:430, int(ex):int(ex) + 34] = eyes
    pil = Image.fromarray(cv2.cvtColor(A2, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    para(TX["lucia"], [538, 574], TX["hl"][1]); para(TX["ligia"], [708, 741, 775], TX["hl"][2])
    fm = ImageFont.truetype(FR, 23); d.text((246, 909 - fm.getbbox("H")[1]), TX["marcelo"], font=fm, fill=(28, 30, 33))
    # action rows: "5 d  Lik  Svar  4 (icon)"
    fr, fb = ImageFont.truetype(FR, 19), ImageFont.truetype(FB, 19)
    rows = []
    for (x, ycap, day) in [(179, 463, "5 d"), (179, 632, "5 d"), (179, 830, "3 d"), (242, 966, "2 d")]:
        xx = x; d.text((xx, ycap - fr.getbbox("5")[1]), day, font=fr, fill=(101, 103, 107)); xx += fr.getlength(day) + 28
        d.text((xx, ycap - fb.getbbox("L")[1]), TX["like"], font=fb, fill=(101, 103, 107)); xx += fb.getlength(TX["like"]) + 24
        d.text((xx, ycap - fr.getbbox("S")[1]), TX["reply"], font=fr, fill=(101, 103, 107)); xx += fr.getlength(TX["reply"]) + 26
        rows.append((int(max(xx, x + 193)), ycap - 8))
    A3 = cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2BGR)
    counts = ["4", "11", "3", "4"]
    for (xx, yy), c in zip(rows, counts):
        # count text + icon: draw the count, paste the icon (right 30 px of the stored patch)
        ic = icon[:, 28:]; A3[yy:yy + 30, xx + 20:xx + 50] = ic
    pil = Image.fromarray(cv2.cvtColor(A3, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    for (xx, yy), c in zip(rows, counts): d.text((xx + 16 - fr.getlength(c), yy + 8 - fr.getbbox("4")[1]), c, font=fr, fill=(101, 103, 107))
    img = np.asarray(pil.convert("RGBA")).copy()
    mask = Image.new("L", (720, 1280), 0); ImageDraw.Draw(mask).rounded_rectangle([73, 218, 646, 1002], radius=26, fill=255)
    img[..., 3] = np.asarray(mask)
    Image.fromarray(img).save(out); print(out)
build("ec/v57_card_nohl_sv.png", f"ec/out/v57_card_nohl_{L}.png", False)
build("ec/v57_card_hl_sv.png", f"ec/out/v57_card_hl_{L}.png", True)
