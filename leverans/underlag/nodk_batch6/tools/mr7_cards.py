#!/usr/bin/env python3
"""NO/DA versions of the Facebook post and comment cards in mr7tvatt (112.3-141.9 s): text patches in template coordinates
(the median card images mr7w/med_*.png), rendered at 3x. Imported by mr7_fb.py."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
S = 3
REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
BLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
INK, GREY = (28, 30, 33), (101, 103, 107)
YEL, ORA = (200, 226, 30), (214, 112, 18)
TXT = {
 "no": dict(
  name="Lena Mathisen",
  p1=["Ville bare vise hva vi fant i maskinen vi har KUN for kjæledyreiere... {E}",
      "Maskinen har bare vært i drift i 60 dager. En tekniker måtte ta fra hverandre hele maskinen for å få bort alt belegget. Mengden dyrehår, vaskemiddelgugge og rester var helt sykt.",
      "Vi har 18 maskiner, og denne får mest hundesenger, håndklær osv. Er det flere som har sett dette etter bare 2 måneder? Prøver å finne en måte å hindre at det skjer igjen. Alle tips settes pris på!"],
  p2=["Her er en kjapp video fra dagens demontering av en av kjæledyrmaskinene våre... dette fant vi bak trommelen. {E}",
      "Maskinen har bare gått i 2 måneder, og mengden belegg er helt vill. Vi kjører rengjøringsprogram jevnlig, men det blir likevel så ille. Har noen andre opplevd det samme?"],
  comments="68 kommentarer  12 delinger", like="Lik", comment="Kommenter", send="Send", share="Del", rel="Mest relevante",
  clike="Lik", reply="Svar", mik="Mikkel Andersen",
  c1="Vi begynte å [1 bruke {B} {B} tabletter] [4 mot dyrehår] for noen måneder siden, og de har forandret alt. De har enzymer som bryter ned hår, oljer og all gugge. Maskinene lukter så mye bedre, og vi ser ikke det samme belegget.",
  c2="[2 +1 for {B} {B}]. Vi kjører store volumer og masse [5 dyretepper.] Enzymformelen hjelper virkelig med å holde maskinene friske og fjerner den innestengte lukten.",
  c3="[3 Vi har brukt {B} {B}] en stund (den med enzymer) i alle maskinene våre, spesielt de vi kjører med [6 kjæledyrvask.] Fungerer så bra! Mye mindre hår og ingen ekle lukter lenger. Anbefales på det varmeste."),
 "da": dict(
  name="Lene Mortensen",
  p1=["Ville bare vise, hvad vi fandt i maskinen, som vi KUN bruger til kæledyrsejere... {E}",
      "Maskinen har kun været i drift i 60 dage. En tekniker måtte skille hele maskinen ad for at få al belægningen ud. Mængden af dyrehår, vaskemiddelsnask og rester var helt vild.",
      "Vi har 18 maskiner, og den her får mest hundesenge, håndklæder osv. Er der andre, der har set det her efter kun 2 måneder? Prøver at finde en måde at forhindre, at det sker igen. Alle tips modtages gerne!"],
  p2=["Her er en hurtig video fra dagens adskillelse af en af vores kæledyrsmaskiner... det her fandt vi bag tromlen. {E}",
      "Maskinen har kun kørt i 2 måneder, og mængden af belægning er vanvittig. Vi kører rengøringsprogram jævnligt, men det bliver alligevel så slemt. Er der andre, der har oplevet det?"],
  comments="68 kommentarer  12 delinger", like="Synes godt om", comment="Kommenter", send="Send", share="Del", rel="Mest relevante",
  clike="Synes godt om", reply="Svar", mik="Mikkel Andersen",
  c1="Vi begyndte at [1 bruge {B} {B} tabletter] [4 mod dyrehår] for nogle måneder siden, og de har ændret alt. De har enzymer, der nedbryder hår, olier og alt snasket. Maskinerne lugter så meget bedre, og vi ser ikke den samme belægning.",
  c2="[2 +1 for {B} {B}]. Vi kører store mængder og masser af [5 dyretæpper.] Enzymformlen hjælper virkelig med at holde maskinerne friske og mindsker den indelukkede lugt.",
  c3="[3 Vi har brugt {B} {B}] et stykke tid (den med enzymer) i alle vores maskiner, især dem vi kører [6 kæledyrsvask] i. Virker så godt! Meget mindre hår og ingen ulækre lugte længere. Anbefales varmt."),
}
def font(p, s): return ImageFont.truetype(p, max(4, int(round(s * S))))
def fit_size(path, text, width):
    lo, hi = 6.0, 40.0
    for _ in range(30):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if ImageFont.truetype(path, 100).getlength(text) * m / 100 < width else (lo, m)
    return lo
SZ_POST = fit_size(REG, "Maskinen har bara varit i drift i 60 dagar. En tekniker fick plocka", 505)
SZ_COM = fit_size(REG, "några månader sedan och de har ändrat allt. De har enzymer", 565)
SZ_NAME = fit_size(BLD, "Mikael Andersson", 170)
SZ_PNAME = fit_size(BLD, "Lena Mattsson", 137)
SZ_ACT = fit_size(BLD, "Kommentera", 100)
SZ_ROW = fit_size(BLD, "Svara", 54)
SZ_REL = fit_size(BLD, "Mest relevanta", 138)
def crop3(img, r):
    x0, y0, x1, y1 = r
    return cv2.resize(img[y0:y1, x0:x1], ((x1 - x0) * S, (y1 - y0) * S), interpolation=cv2.INTER_CUBIC)
class Patch:
    def __init__(self, tmpl):
        self.t = tmpl; H, W = tmpl.shape[:2]
        self.im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def fill(self, r, col=None):
        x0, y0, x1, y1 = r
        if col is None:   # the background colour around the rect
            ring = np.concatenate([self.t[y0 - 2, x0:x1], self.t[y1 + 1, x0:x1]])
            col = tuple(int(v) for v in np.median(ring, 0)[::-1])
        self.d.rectangle((x0 * S, y0 * S, x1 * S - 1, y1 * S - 1), fill=col + (255,)); return col
    def copy(self, r, dst=None):
        x0, y0, x1, y1 = r; dx, dy = dst if dst else (x0, y0)
        c = crop3(self.t, r)[:, :, ::-1]
        self.im.alpha_composite(Image.fromarray(c).convert("RGBA"), (int(dx * S), int(dy * S)))
    def text(self, x, base, s, t, path=REG, col=INK, anchor="ls", maxw=None):
        if maxw:
            while ImageFont.truetype(path, 100).getlength(t) * s / 100 > maxw: s *= 0.96
        self.d.text((x * S, base * S), t, font=font(path, s), fill=col + (255,), anchor=anchor)
    def paras(self, x, base0, width, pitch, gap, paras, s, stamps, maxbase):
        """wrap paragraphs; {E} = stamp image (template crop rect). Shrinks the font until the last baseline fits."""
        while True:
            f = ImageFont.truetype(REG, 100); sc = s / 100
            lines = []   # (para index, [words])
            for pi, p in enumerate(paras):
                cur = []
                for w in p.split(" "):
                    trial = " ".join(cur + [w]).replace("{E}", "  ")
                    if cur and f.getlength(trial) * sc > width: lines.append((pi, cur)); cur = [w]
                    else: cur.append(w)
                lines.append((pi, cur))
            base = base0; out = []; prev = None
            for pi, ws in lines:
                if prev is not None and pi != prev: base += gap
                out.append((base, ws)); base += pitch; prev = pi
            if out[-1][0] <= maxbase or s < 10: break
            s *= 0.97; pitch *= 0.985
        fo = font(REG, s); fs = ImageFont.truetype(REG, 100)
        for b, ws in out:
            xx = x
            for i, w in enumerate(ws):
                if w == "{E}":
                    r = stamps["E"]; h = r[3] - r[1]
                    self.copy(r, (xx + 2, b - h + 4)); xx += (r[2] - r[0]) + 4
                else:
                    self.d.text((xx * S, b * S), w, font=fo, fill=INK + (255,), anchor="ls")
                    xx += fs.getlength(w + " ") * s / 100
        return s
def post1(lang, tm):
    T = TXT[lang]; P = Patch(tm)
    P.fill((138, 251, 330, 270)); P.text(140, 266.5, SZ_PNAME, T["name"], BLD)
    stamp = {"E": (231, 326, 254, 349)}
    e = crop3(tm, stamp["E"]).copy()
    P.fill((92, 303, 626, 530))
    P.e_img = e
    P.paras(96, 320, 520, 21.6, 15.5, T["p1"], SZ_POST, {"E": stamp["E"]}, 521)
    P.copy((86, 1001, 630, 1033))       # the reactions row (smeared by the caption LaMa in the clean frames)
    return P.im
def post2(lang, tm):
    T = TXT[lang]; P = Patch(tm)
    P.fill((138, 279, 330, 297)); P.text(141, 294.5, SZ_PNAME, T["name"], BLD)
    stamp = {"E": (535, 352, 558, 374)}
    P.copy(stamp["E"], (0, 0)); P.fill((0, 0, 30, 30), (0, 0, 0))   # (placeholder overwritten below)
    P.im.paste((0, 0, 0, 0), (0, 0, 30 * S, 30 * S))
    P.fill((96, 328, 628, 462))
    P.paras(102, 346, 520, 21.4, 19.5, T["p2"], SZ_POST, {"E": stamp["E"]}, 455)
    # rows below the video (in the caption band: rebuilt from the median)
    P.copy((92, 895, 632, 1030))
    P.fill((360, 899, 628, 919)); P.text(605, 914.5, SZ_POST * 0.93, T["comments"], REG, GREY, "rs")
    for (x0, x1, key) in [(158, 242, "like"), (276, 400, "comment"), (436, 525, "send"), (564, 628, "share")]:
        P.fill((x0, 944, x1, 965)); P.text(x0 + 2, 960, SZ_ACT, T[key], BLD, GREY, maxw=x1 - x0 - 6)
    P.fill((96, 978, 630, 1016)); P.text(101, 1000, SZ_REL, T["rel"], BLD)
    w = ImageFont.truetype(BLD, 100).getlength(T["rel"]) * SZ_REL / 100
    P.copy((222, 988, 234, 1003), (101 + w + 3, 988))
    return P.im
def tokens(s):
    """'[n words...]' spans -> list of (word, span id or 0); {B} = blurred brand block"""
    out = []; span = 0
    for w in s.split(" "):
        if w.startswith("["): span = int(w[1:]); continue
        if "]" in w:
            a, b = w.split("]", 1)
            if a.startswith("{B}"): out.append((a + b, span, True))   # block + tail outside the span
            else:
                out.append((a, span, False))
                if b: out.append(("\x00" + b, 0, False))             # glued suffix
            span = 0; continue
        out.append((w, span, False))
    return out
CSPECS = {   # comment: text rect, first baseline, blurred blocks (template rects), Swedish name rect
 1: dict(r=(96, 413, 706, 516), base=432, blocks=[(285, 417, 361, 433), (367, 417, 418, 433)]),
 2: dict(r=(96, 600, 706, 671), base=617, blocks=[(157, 604, 228, 619), (237, 604, 291, 619)]),
 3: dict(r=(96, 772, 706, 868), base=789, blocks=[(227, 778, 301, 794), (307, 778, 361, 794)]),
}
def comments_layout(lang):
    T = TXT[lang]; f = ImageFont.truetype(REG, 100); sc = SZ_COM / 100; L = {}
    for k, cs in CSPECS.items():
        toks = tokens(T[f"c{k}"]); x0 = 100; width = 600; bi = 0
        atoms = []
        for w, sp, tailout in toks:
            if w.startswith("{B}"):
                r = cs["blocks"][bi % 2]; bi += 1
                atoms.append(dict(kind="b", r=r, w=r[2] - r[0], sp=sp, tail=w[3:]))
            elif w.startswith("\x00"):
                atoms[-1]["tail"] = atoms[-1].get("tail", "") + w[1:]
                if atoms[-1]["kind"] == "w": atoms[-1]["hlw"] = atoms[-1]["w"]; atoms[-1]["t"] += w[1:]; atoms[-1]["w"] = f.getlength(atoms[-1]["t"]) * sc
            else:
                atoms.append(dict(kind="w", t=w, w=f.getlength(w) * sc, sp=sp))
        sw = f.getlength(" ") * sc
        # greedy wrap that keeps highlight spans together
        groups = []
        for a in atoms:
            if groups and a["sp"] and groups[-1][0]["sp"] == a["sp"]: groups[-1].append(a)
            else: groups.append([a])
        lines = [[]]; xx = 0
        for g in groups:
            gw = sum(a["w"] + (f.getlength(a.get("tail", "")) * sc if a["kind"] == "b" else 0) for a in g) + sw * (len(g) - 1)
            if lines[-1] and xx + gw > width: lines.append([]); xx = 0
            lines[-1].extend(g); xx += gw + sw
        pos = []
        for li, ln in enumerate(lines):
            xx = x0; b = cs["base"] + 25 * li
            for a in ln:
                a = dict(a); a["x"] = xx; a["base"] = b
                tw = f.getlength(a.get("tail", "")) * sc if a["kind"] == "b" else 0
                a["x1"] = xx + a["w"] + tw; a["hx1"] = xx + a.get("hlw", a["w"]); pos.append(a); xx = a["x1"] + sw
        L[k] = dict(atoms=pos, nlines=len(lines))
    return L
def comments(lang, tm, frac=None):
    """frac: {span id: 0..1} highlight progress (None = no highlights)"""
    T = TXT[lang]; P = Patch(tm); L = comments_layout(lang); fo = font(REG, SZ_COM)
    P.copy((0, 325, 720, 934))     # the whole card is opaque: hides any second (cross-faded) Swedish layer in the zooms
    P.fill((4, 338, 175, 361)); P.text(10, 356, SZ_REL, T["rel"], BLD)
    w = ImageFont.truetype(BLD, 100).getlength(T["rel"]) * SZ_REL / 100
    P.copy((156, 345, 169, 357), (10 + w + 4, 345))
    P.fill((96, 574, 300, 595)); P.text(100, 590.5, SZ_NAME, T["mik"], BLD)
    for y in (538, 697, 894):          # "3 d  Gilla  Svara" rows: keep the age, swap the words
        P.fill((146, y, 330, y + 21))
        P.text(150, y + 16, SZ_ROW, T["clike"], BLD, GREY)
        wl = ImageFont.truetype(BLD, 100).getlength(T["clike"]) * SZ_ROW / 100
        P.text(150 + wl + 22, y + 16, SZ_ROW, T["reply"], BLD, GREY)
    for k, cs in CSPECS.items():
        P.fill(cs["r"])
        atoms = L[k]["atoms"]
        if frac:
            for sp, fr in frac.items():
                seg = [a for a in atoms if a["sp"] == sp]
                if not seg or fr <= 0: continue
                ext = {}
                for a in seg:
                    e = ext.setdefault(a["base"], [1e9, -1e9]); e[0] = min(e[0], a["x"] - 3); e[1] = max(e[1], a["hx1"] + 3)
                tot = sum(e[1] - e[0] for e in ext.values()); left = fr * tot
                for b in sorted(ext):
                    x0, x1 = ext[b]
                    take = min(x1 - x0, left); left -= take
                    if take > 0:
                        P.d.rectangle(((x0) * S, (b - 17) * S, (x0 + take) * S, (b + 6) * S), fill=(YEL if sp <= 3 else ORA) + (255,))
        for a in atoms:
            if a["kind"] == "b":
                P.copy(a["r"], (a["x"], a["base"] - 15))
                if a["tail"]: P.d.text(((a["x"] + a["w"]) * S, a["base"] * S), a["tail"], font=fo, fill=INK + (255,), anchor="ls")
            else:
                P.d.text((a["x"] * S, a["base"] * S), a["t"], font=fo, fill=INK + (255,), anchor="ls")
    return P.im
SZ_SBODY = fit_size(REG, "Maskinen har bara gått i 2 månader och mängden beläggning är galen.", 492)
SZ_SNAME = fit_size(BLD, "Lena Mattsson", 104)
SZ_SACT = fit_size(BLD, "Kommentera", 88)
SZ_SREL = fit_size(BLD, "Mest relevanta", 102)
def post_scroll(lang, tm):
    """the scrolled screenshot (template = sv frame 129.8 s): post header, text and the button rows"""
    T = TXT[lang]; P = Patch(tm)
    P.fill((160, 233, 300, 251)); P.text(164, 247.5, SZ_SNAME, T["name"], BLD)
    P.fill((104, 276, 622, 392))
    P.paras(108, 293.5, 505, 18.3, 19, T["p2"], SZ_SBODY, {"E": (493, 298, 513, 316)}, 387)
    P.fill((396, 590, 620, 607)); P.text(615, 603, SZ_SBODY * 0.95, T["comments"], REG, GREY, "rs")
    for (x0, x1, key) in [(164, 276, "like"), (282, 405, "comment"), (433, 525, "send"), (555, 620, "share")]:
        P.fill((x0, 627, x1, 645)); P.text(x0 + 2, 641, SZ_SACT, T[key], BLD, GREY, maxw=x1 - x0 - 6)
    P.fill((108, 666, 240, 684)); P.text(112, 680, SZ_SREL, T["rel"], BLD)
    w = ImageFont.truetype(BLD, 100).getlength(T["rel"]) * SZ_SREL / 100
    P.copy((219, 670, 230, 681), (112 + w + 3, 670))
    return P.im
