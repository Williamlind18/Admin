"""Overlays for the four Swedish winners in one language (720x1280 ads), measured on the Swedish deliveries.
b5 C2: VORHER/NACHHER in the empty white boxes (161.567-164.467) and the ScandiWash two-pack image from 204.6 s to the end.
b5.1 C3: closing card from 227.5 s (white flash, blend, card) plus two crops of the Swedish source where Vmake erased footage.
b5 C5: one crop of the Swedish source where Vmake erased the affresh bag text.
usage: win_ov.py LANG"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

L = sys.argv[1]
S = "/tmp/claude-0/s/088234394265/scratchpad"; W0 = f"{S}/launch"; RL = f"{W0}/rl"
FX = f"{S}/fonts/Montserrat-ExtraBold.ttf"; FB = f"{S}/fonts/Montserrat-Bold.ttf"
PROD = f"{W0}/brand/img/d5b792b8c990f3ce.png"; PAIR = f"{W0}/brand/img/39f74886ec9cf120.png"
W, H = 720, 1280
TEAL, NAVY, WHITE, INK = (18, 145, 162, 255), (15, 36, 56, 255), (255, 255, 255, 255), (22, 22, 22, 255)
T = {
 "de": dict(before="VORHER", after="NACHHER", rating="4,8 von 5  ·  +15.000 Kunden", head="SALE",
            endline="4 PACKUNGEN –55 %  ·  GRATISVERSAND", tryit="30 Tage testen – sonst Geld zurück", cta="ANGEBOT SICHERN"),
 "nl": dict(before="VOOR", after="NA", rating="4,8 van 5  ·  +15.000 klanten", head="UITVERKOOP",
            endline="4 VERPAKKINGEN –55 %  ·  GRATIS VERZENDING", tryit="30 dagen proberen – anders geld terug", cta="PAK DE AANBIEDING"),
 "es": dict(before="ANTES", after="DESPUÉS", rating="4,8 de 5  ·  +15.000 clientes", head="REBAJAS",
            endline="4 PAQUETES –55 %  ·  ENVÍO GRATIS", tryit="Pruébalo 30 días – o te devolvemos el dinero", cta="CONSIGUE LA OFERTA"),
}[L]


def f(size, path=FX):
    return ImageFont.truetype(path, int(round(size)))


def fit(text, size, width, path=FX):
    while f(size, path).getlength(text) > width and size > 8:
        size -= 0.5
    return size


def canvas():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


specs = {}


def add(key, item):
    specs.setdefault(key, []).append(item)


def save(key, img, name, t0, t1):
    os.makedirs(f"{RL}/ov/{key}", exist_ok=True)
    fn = f"ov/{key}/{L}_{name}.png"; img.save(f"{RL}/{fn}")
    add(key, dict(kind="png", name=f"{L}_{name}", file=fn, t0=t0, t1=t1))


def gradient(top=(232, 244, 248), bot=(194, 231, 240)):
    top, bot = np.array(top), np.array(bot)
    y = np.linspace(0, 1, H)[:, None, None]
    return Image.fromarray((top * (1 - y) + bot * y).astype(np.uint8).repeat(W, 1)).convert("RGBA")


# --- b5 C2: before/after labels in the white boxes -------------------------------------------------------------
img = canvas(); d = ImageDraw.Draw(img)
for word, (x0, x1) in ((T["before"], (56, 298)), (T["after"], (451, 650))):
    s = fit(word, 30, (x1 - x0) - 24)
    d.text(((x0 + x1) / 2, 915), word, font=f(s), fill=INK, anchor="mm")
save("B5C2", img, "beforeafter", 161.56, 164.45)

# --- b5 C2: ScandiWash two-pack image (the Swedish ad shows two Maskinrent packs on foam) -------------------------
p = Image.open(PAIR).convert("RGB"); a = np.array(p).astype(float)
topc, botc = a[:6].reshape(-1, 3).mean(0), a[-6:].reshape(-1, 3).mean(0)
bg = gradient(tuple(int(x) for x in topc), tuple(int(x) for x in botc)).convert("RGB")
pi = p.resize((W, W), Image.LANCZOS); y0 = 196
m = Image.new("L", (W, W), 255); md = ImageDraw.Draw(m)
for i in range(60):   # feather top and bottom edges into the background
    v = int(255 * i / 60); md.line([(0, i), (W, i)], fill=v); md.line([(0, W - 1 - i), (W, W - 1 - i)], fill=v)
bg.paste(pi, (0, y0), m)
save("B5C2", bg.convert("RGBA"), "packshot", 204.59, 210.2)


# --- b5.1 C3: closing card -----------------------------------------------------------------------------------------
def product(img, x0, y0, size, border=0, r=30):
    pr = Image.open(PROD).convert("RGBA").resize((size, size), Image.LANCZOS)
    sh = canvas(); ImageDraw.Draw(sh).rounded_rectangle((x0 - border, y0 - border + 6, x0 + size + border, y0 + size + border + 6), r + border, fill=(0, 0, 0, 55))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    if border:
        ImageDraw.Draw(img).rounded_rectangle((x0 - border, y0 - border, x0 + size + border, y0 + size + border), r + border, fill=WHITE)
    mm = Image.new("L", (size, size), 0); ImageDraw.Draw(mm).rounded_rectangle((0, 0, size - 1, size - 1), r, fill=255)
    img.paste(pr, (x0, y0), mm)


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        an = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(an), cy + rr * math.sin(an)))
    d.polygon(pts, fill=fill)


card = gradient(); d = ImageDraw.Draw(card)
for i in range(5):
    star(d, 276 + i * 42, 220, 17, (241, 179, 12, 255))
d.text((360, 262), T["rating"], font=f(fit(T["rating"], 25, 600)), fill=NAVY, anchor="mm")
fw = f(42); word = "SCANDIWASH"; sp = 12; tot = sum(fw.getlength(c) for c in word) + sp * (len(word) - 1); x = 360 - tot / 2
for c in word:
    d.text((x, 306), c, font=fw, fill=NAVY, anchor="lm"); x += fw.getlength(c) + sp
product(card, 190, 335, 340, border=7, r=24)
d = ImageDraw.Draw(card)
d.text((360, 727), T["head"], font=f(fit(T["head"], 64, 640)), fill=TEAL, anchor="mm")
d.text((360, 778), T["endline"], font=f(fit(T["endline"], 33, 640)), fill=NAVY, anchor="mm")
d.text((360, 937), T["tryit"], font=f(fit(T["tryit"], 25, 600, FB), FB), fill=NAVY, anchor="mm")
d.rounded_rectangle((110, 984, 610, 1057), 37, fill=(10, 146, 167, 255))
d.text((360, 1021), T["cta"], font=f(fit(T["cta"], 33, 440)), fill=WHITE, anchor="mm")
white = Image.new("RGBA", (W, H), WHITE)
save("B51C3", white, "flash", 227.49, 227.525)
save("B51C3", Image.blend(card, white, 0.5), "blend", 227.525, 227.555)
save("B51C3", card, "end", 227.555, 231.0)

# --- crops of the Swedish source where Vmake erased footage (not text the Swedish ad added) -------------------------
add("B51C3", dict(kind="src", name=f"{L}_src_mol", box=[48, 198, 488, 452], t0=128.25, t1=129.49))
add("B5C5", dict(kind="src", name=f"{L}_src_affresh", box=[0, 192, 584, 442], t0=15.32, t1=16.62))

for key, items in specs.items():
    sp_ = f"{RL}/ov/{key}/spec.json"; os.makedirs(os.path.dirname(sp_), exist_ok=True)
    spec = json.load(open(sp_)) if os.path.exists(sp_) else dict(items=[])
    names = {i["name"] for i in items}
    spec["items"] = [i for i in spec["items"] if i.get("name") not in names] + items
    json.dump(spec, open(sp_, "w"), indent=1); print(L, key, len(items), "items")
