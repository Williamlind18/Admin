"""A5 C4 (video30, 720x1280) overlays in one language: paper graphic words, badge, offer cards, pills and end card.
Geometry and times measured on the Swedish delivery. usage: a5c4_ov.py LANG   (enzyme labels: statlabel.py, see below)"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

L = sys.argv[1]
S = "/tmp/claude-0/s/088234394265/scratchpad"; W0 = f"{S}/launch"; RL = f"{W0}/rl"; OV = f"{RL}/ov/A5C4"
FX = f"{S}/fonts/Montserrat-ExtraBold.ttf"; FB = f"{S}/fonts/Montserrat-Bold.ttf"
PROD = f"{W0}/brand/img/d5b792b8c990f3ce.png"
W, H = 720, 1280
TEAL, NAVY, WHITE, RED, INK = (18, 145, 162, 255), (15, 36, 56, 255), (255, 255, 255, 255), (214, 30, 40, 255), (34, 34, 34, 255)
T = {
 "de": dict(hair="TIERHAARE", prot="PROTEIN", fat="FETT", calc1="ENTKALKT", calc2="DIE MASCHINE",
            head="SALE – ENDET BALD", big1="4 PACKUNGEN –55 %", small1="Gratisversand  ·  1,87 € pro Tablette",
            big2="1,87 € / TABLETTE", small2="4 Packungen für 89,95 €", pill1="4 PACKUNGEN –55 %  ·  GRATISVERSAND",
            pill2="30 TAGE GELD-ZURÜCK-GARANTIE", rating="4,8 von 5  ·  +15.000 Kunden",
            endline="4 PACKUNGEN –55 %  ·  GRATISVERSAND", tryit="30 Tage testen – sonst Geld zurück", cta="ANGEBOT SICHERN"),
 "nl": dict(hair="DIERENHAAR", prot="EIWIT", fat="VET", calc1="ONTKALKT", calc2="DE MACHINE",
            head="UITVERKOOP – BIJNA VOORBIJ", big1="4 VERPAKKINGEN –55 %", small1="Gratis verzending  ·  € 1,87 per tablet",
            big2="€ 1,87 / TABLET", small2="4 verpakkingen voor € 89,95", pill1="4 VERPAKKINGEN –55 %  ·  GRATIS VERZENDING",
            pill2="30 DAGEN GELD-TERUG-GARANTIE", rating="4,8 van 5  ·  +15.000 klanten",
            endline="4 VERPAKKINGEN –55 %  ·  GRATIS VERZENDING", tryit="30 dagen proberen – anders geld terug", cta="PAK DE AANBIEDING"),
 "es": dict(hair="PELO", prot="PROTEÍNA", fat="GRASA", calc1="DESCALCIFICA", calc2="LA LAVADORA",
            head="REBAJAS – ÚLTIMOS DÍAS", big1="4 PAQUETES –55 %", small1="Envío gratis  ·  1,87 € por pastilla",
            big2="1,87 € / PASTILLA", small2="4 paquetes por 89,95 €", pill1="4 PAQUETES –55 %  ·  ENVÍO GRATIS",
            pill2="30 DÍAS DE GARANTÍA DE DEVOLUCIÓN", rating="4,8 de 5  ·  +15.000 clientes",
            endline="4 PAQUETES –55 %  ·  ENVÍO GRATIS", tryit="Pruébalo 30 días – o te devolvemos el dinero", cta="CONSIGUE LA OFERTA"),
}[L]
os.makedirs(OV, exist_ok=True)
items = []


def f(size, path=FX):
    return ImageFont.truetype(path, int(round(size)))


def fit(text, size, width, path=FX):
    while f(size, path).getlength(text) > width and size > 8:
        size -= 0.5
    return size


def canvas():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def save(img, name, t0, t1):
    fn = f"ov/A5C4/{L}_{name}.png"; img.save(f"{RL}/{fn}")
    items.append(dict(kind="png", name=f"{L}_{name}", file=fn, t0=t0, t1=t1))


def frame(path, t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(H, W, 3)


def italic_word(text, size, fill):
    ft = f(size); l, t, r, b = ft.getbbox(text); pad = 20
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=ft, fill=fill)
    sh = 0.18
    return im.transform((im.size[0] + int(im.size[1] * sh), im.size[1]), Image.AFFINE, (1, sh, -im.size[1] * sh, 0, 1, 0), resample=Image.BICUBIC)


def equals_word(img, x_eq, cy, word, size, maxw):
    d = ImageDraw.Draw(img)
    d.text((x_eq, cy + 4), "=", font=f(size * 0.42), fill=(60, 60, 60, 255), anchor="lm")
    s = fit(word, size, maxw)
    w = italic_word(word, s, RED); img.alpha_composite(w, (int(x_eq + size * 0.22), int(cy - w.size[1] / 2)))


# 1) paper graphic (76.9-78.133): hair word, "= protein" (77.033-), "= fat" (77.9-)
base = frame(f"{W0}/vm2/A5C4_vm.mp4", 78.05)
img = canvas()
patch = Image.fromarray(base[507:583, 327:543]).convert("RGBA")
fm = Image.new("L", patch.size, 0); ImageDraw.Draw(fm).rectangle((8, 8, patch.size[0] - 9, patch.size[1] - 9), fill=255)
patch.putalpha(fm.filter(ImageFilter.GaussianBlur(5)))
img.alpha_composite(patch, (112, 507))
d = ImageDraw.Draw(img)
d.text((221, 547), T["hair"], font=f(fit(T["hair"], 30, 196)), fill=INK, anchor="mm")
save(img, "hair", 76.9, 78.133)
if L == "de":   # the Swedish already reads "= PROTEIN" / "= FETT": copy those regions from the Swedish delivery
    items.append(dict(kind="src", name="de_prot", box=[360, 370, 660, 460], t0=77.033, t1=78.133))
    items.append(dict(kind="src", name="de_fat", box=[370, 690, 610, 780], t0=77.9, t1=78.133))
else:
    img = canvas(); equals_word(img, 372, 414, T["prot"], 66, 268); save(img, "prot", 77.033, 78.133)
    img = canvas(); equals_word(img, 384, 736, T["fat"], 66, 220); save(img, "fat", 77.9, 78.133)

# 2) badge (186.133-188.333): white disc inside the thin ring, new words in teal
img = canvas(); d = ImageDraw.Draw(img)
d.ellipse((360 - 166, 640 - 166, 360 + 166, 640 + 166), fill=WHITE)
s1 = fit(T["calc1"], 47, 290); s2 = fit(T["calc2"], 30, 280)
d.text((360, 622), T["calc1"], font=f(s1), fill=(11, 147, 167, 255), anchor="mm")
d.text((360, 668), T["calc2"], font=f(s2), fill=(11, 147, 167, 255), anchor="mm")
save(img, "badge", 186.133, 188.333)


# 3) offer cards and end card
def gradient():
    top, bot = np.array([231, 244, 246]), np.array([193, 231, 238])
    y = np.linspace(0, 1, H)[:, None, None]
    g = (top * (1 - y) + bot * y).astype(np.uint8).repeat(W, 1)
    return Image.fromarray(g).convert("RGBA")


def product(img, x0, y0, size, border=0, r=30):
    p = Image.open(PROD).convert("RGBA").resize((size, size), Image.LANCZOS)
    sh = canvas(); ImageDraw.Draw(sh).rounded_rectangle((x0 - border, y0 - border + 6, x0 + size + border, y0 + size + border + 6), r + border, fill=(0, 0, 0, 60))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    if border:
        ImageDraw.Draw(img).rounded_rectangle((x0 - border, y0 - border, x0 + size + border, y0 + size + border), r + border, fill=WHITE)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), r, fill=255)
    img.paste(p, (x0, y0), m)


def card(big, small):
    img = gradient(); d = ImageDraw.Draw(img)
    d.text((360, 231), T["head"], font=f(fit(T["head"], 46, 600)), fill=TEAL, anchor="mm")
    product(img, 107, 274, 508)
    d = ImageDraw.Draw(img)
    d.text((360, 852), big, font=f(fit(big, 82, 640)), fill=NAVY, anchor="mm")
    d.text((360, 1071), small, font=f(fit(small, 32, 620, FB), FB), fill=NAVY, anchor="mm")
    return img


save(card(T["big1"], T["small1"]), "card1", 229.733, 232.7)
save(card(T["big2"], T["small2"]), "card2", 234.4, 236.767)


def pill(text):
    img = canvas(); d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 806, 681, 893), 22, fill=WHITE)
    d.text((360.5, 850), text, font=f(fit(text, 30, 590)), fill=(0, 0, 0, 255), anchor="mm")
    return img


save(pill(T["pill1"]), "pill1", 232.867, 234.4)
save(pill(T["pill2"]), "pill2", 236.9, 240.9)


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


img = gradient(); d = ImageDraw.Draw(img)
for i in range(5):
    star(d, 276 + i * 42, 231, 18, (241, 179, 12, 255))
d.text((360, 273), T["rating"], font=f(fit(T["rating"], 26, 620)), fill=NAVY, anchor="mm")
fw = f(46); word = "SCANDIWASH"; sp = 14; tot = sum(fw.getlength(c) for c in word) + sp * (len(word) - 1); x = 360 - tot / 2
for c in word:
    d.text((x, 322), c, font=fw, fill=NAVY, anchor="lm"); x += fw.getlength(c) + sp
product(img, 165, 356, 390, border=7, r=26)
d = ImageDraw.Draw(img)
d.text((360, 801), T["head"], font=f(fit(T["head"], 66, 650)), fill=TEAL, anchor="mm")
d.text((360, 862), T["endline"], font=f(fit(T["endline"], 34, 640)), fill=NAVY, anchor="mm")
d.text((360, 906), T["tryit"], font=f(fit(T["tryit"], 26, 620, FB), FB), fill=NAVY, anchor="mm")
d.rounded_rectangle((112, 1000, 612, 1072), 36, fill=(10, 146, 167, 255))
d.text((362, 1036), T["cta"], font=f(fit(T["cta"], 34, 440)), fill=WHITE, anchor="mm")
save(img, "end", 242.867, 247.6)

sp_ = f"{OV}/spec.json"; spec = json.load(open(sp_)) if os.path.exists(sp_) else dict(items=[])
names = {i["name"] for i in items}
spec["items"] = [i for i in spec["items"] if i.get("name") not in names] + items
json.dump(spec, open(sp_, "w"), indent=1); print(L, len(items), "items")
