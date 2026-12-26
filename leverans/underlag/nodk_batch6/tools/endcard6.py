#!/usr/bin/env python3
"""Light NORDVASK closing cards for NO/DK batch 6, laid out like each Swedish card (wordmark, Nordvask box, offer).
Blocks are stacked top to bottom and centred vertically (or from 'top').  usage: endcard6.py  (writes ec/out/<key>_<lang>.png)"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = "/tmp/claude-0/s/088234394265/scratchpad"; D = f"{S}/nodk6/ec"
FX, FB, FS = f"{S}/fonts/Montserrat-ExtraBold.ttf", f"{S}/fonts/Montserrat-Bold.ttf", f"{S}/fonts_dl/Montserrat[wght].ttf"
WORD = Image.open(f"{D}/word_no.png").convert("RGBA"); BOX = Image.open(f"{D}/box_no.png").convert("RGBA")
INK, TEAL, BTN, GOLD, GREEN = (22, 22, 22), (22, 160, 190), (126, 210, 220), (245, 171, 0), (0, 166, 90)

def font(path, px, wght=None):
    f = ImageFont.truetype(path, max(6, int(round(px))))
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

class Card:
    def __init__(s, W, H, bg="light"):
        s.W, s.H, s.k = W, H, W / 720.0
        if bg == "light": s.img = Image.new("RGBA", (W, H), (246, 246, 244, 255))
        elif bg == "white": s.img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
        else:
            top, bot = {"mist": ((236, 242, 247), (214, 226, 236)), "blue": ((56, 120, 236), (30, 84, 214))}[bg]
            y = np.linspace(0, 1, H)[:, None, None]; a = (np.array(top) * (1 - y) + np.array(bot) * y).astype(np.uint8).repeat(W, 1)
            s.img = Image.fromarray(np.dstack([a, np.full((H, W), 255, np.uint8)]))
        s.blocks = []
    # each block: (height, draw(y))
    def add(s, h, fn, gap): s.blocks.append((h, fn, gap))
    def word(s, w=0.57, gap=30, plate=False):
        ww = int(s.W * w); wh = int(WORD.height * ww / WORD.width); im = WORD.resize((ww, wh), Image.LANCZOS)
        def fn(y):
            if plate:
                p = int(18 * s.k); d = ImageDraw.Draw(s.img)
                d.rounded_rectangle([(s.W - ww) / 2 - 2 * p, y - p, (s.W + ww) / 2 + 2 * p, y + wh + p], radius=(wh + 2 * p) / 2, fill=(255, 255, 255, 255))
            s.img.alpha_composite(im, ((s.W - ww) // 2, y))
        s.add(wh, fn, gap * s.k)
    def box(s, w=0.70, n=1, gap=26):
        bw = int(s.W * w); bh = int(BOX.height * bw / BOX.width); b = BOX.resize((bw, bh), Image.LANCZOS)
        if n == 1:
            s.add(bh, lambda y: s.img.alpha_composite(b, ((s.W - bw) // 2, y)), gap * s.k); return
        if n == 2:
            b2 = BOX.resize((int(bw * 0.88), int(bh * 0.88)), Image.LANCZOS); off = int(bw * 0.40)
            tot = bw + off
            def fn(y):
                x0 = (s.W - tot) // 2
                s.img.alpha_composite(b2, (x0 + off + bw - b2.width, y + int(bh * 0.04)))
                s.img.alpha_composite(b, (x0, y + int(bh * 0.06)))
            s.add(int(bh * 1.06), fn, gap * s.k); return
        # n == 4: fanned stack, back to front
        sc = 0.80; bb = BOX.resize((int(bw * sc), int(bh * sc)), Image.LANCZOS); dx, dy = int(bw * 0.06), int(bh * 0.075)
        tot_w, tot_h = bb.width + 3 * dx, bb.height + 3 * dy
        def fn(y):
            x0 = (s.W - tot_w) // 2
            for i in range(4): s.img.alpha_composite(bb, (x0 + i * dx, y + i * dy))
        s.add(tot_h, fn, gap * s.k)
    def text(s, t, px, path=FX, color=INK, gap=14, wght=None, track=0.0):
        f = font(path, px * s.k, wght); l, tp, r, b = f.getbbox("HÅg"); h = f.getbbox("H")[3] - f.getbbox("H")[1]
        tw = sum(f.getlength(c) for c in t) + track * s.k * (len(t) - 1)
        def fn(y):
            d = ImageDraw.Draw(s.img); x = (s.W - tw) / 2; yy = y - f.getbbox("H")[1]
            if track:
                for c in t: d.text((x, yy), c, font=f, fill=color); x += f.getlength(c) + track * s.k
            else: d.text((x, yy), t, font=f, fill=color)
        s.add(h, fn, gap * s.k)
    def pill(s, t, px, fill=INK, color=(255, 255, 255), gap=18, padx=0.9, pady=0.62, path=FX, rad=0.30, outline=None):
        f = font(path, px * s.k); tw = f.getlength(t); ch = f.getbbox("H")[3] - f.getbbox("H")[1]
        ph, pw = ch + 2 * pady * px * s.k, tw + 2 * padx * px * s.k
        def fn(y):
            d = ImageDraw.Draw(s.img); x0 = (s.W - pw) / 2
            d.rounded_rectangle([x0, y, x0 + pw, y + ph], radius=ph * rad, fill=fill, outline=outline, width=int(3 * s.k) if outline else 0)
            d.text(((s.W - tw) / 2, y + (ph - ch) / 2 - f.getbbox("H")[1]), t, font=f, fill=color)
        s.add(ph, fn, gap * s.k)
    def rating(s, t, px, color=INK, gap=12, stars=1, path=FB):
        f = font(path, px * s.k); ch = f.getbbox("H")[3] - f.getbbox("H")[1]; r = px * s.k * 0.55; sg = px * s.k * 0.12
        sw = stars * 2 * r + (stars - 1) * sg; g = px * s.k * 0.45; tw = sw + g + f.getlength(t)
        def fn(y):
            d = ImageDraw.Draw(s.img); x = (s.W - tw) / 2; cy = y + ch / 2
            for i in range(stars):
                cx = x + r + i * (2 * r + sg); pts = []
                for j in range(10):
                    a = -math.pi / 2 + j * math.pi / 5; rr = r if j % 2 == 0 else r * 0.45
                    pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
                d.polygon(pts, fill=GOLD)
            d.text((x + sw + g, y - f.getbbox("H")[1]), t, font=f, fill=color)
        s.add(ch, fn, gap * s.k)
    def trust(s, parts, px, color=INK, gap=12, path=FB, sep="|"):
        f = font(path, px * s.k); ch = f.getbbox("H")[3] - f.getbbox("H")[1]; r = px * s.k * 0.5; g = px * s.k * 0.35; sp = px * s.k * 1.3
        ws = [2 * r + g + f.getlength(p) for p in parts]; tw = sum(ws) + sp * (len(parts) - 1)
        def fn(y):
            d = ImageDraw.Draw(s.img); x = (s.W - tw) / 2; cy = y + ch / 2
            for i, p in enumerate(parts):
                d.ellipse([x, cy - r, x + 2 * r, cy + r], fill=GREEN)
                d.line([(x + r * 0.55, cy + r * 0.02), (x + r * 0.9, cy + r * 0.38), (x + r * 1.5, cy - r * 0.35)], fill="white", width=max(2, round(r * 0.28)))
                d.text((x + 2 * r + g, y - f.getbbox("H")[1]), p, font=f, fill=color); x += ws[i]
                if i < len(parts) - 1:
                    xm = x + sp / 2; d.line([(xm, cy - ch * 0.9), (xm, cy + ch * 0.9)], fill=(90, 90, 90), width=max(2, round(px * s.k * 0.08))); x += sp
        s.add(ch, fn, gap * s.k)
    def gap(s, h): s.add(0, lambda y: None, h * s.k)
    def render(s, top=None, out=None):
        tot = sum(h for h, _, _ in s.blocks) + sum(g for _, _, g in s.blocks[:-1])
        y = (s.H - tot) / 2 if top is None else top * s.H
        for h, fn, g in s.blocks: fn(int(round(y))); y += h + g
        s.img.convert("RGB").save(out); return out

T = {"no": dict(kjop="KJØP", fa2="FÅ 2", frakt="FRI FRAKT", gratis="GRATIS", pakker="pakker", rating="4,8/5  ·  15 000+ fornøyde kunder",
                garanti="30 dagers pengene-tilbake-garanti", tilbake="30 dagers pengene tilbake", btn="KJØP NÅ", dom=None, fra="Maskinren fra Nordvask",
                pakj="PÅ KJØPET", stk="KJØP 2 STK", rab="Få 40 % rabatt", to="KJØP TO – 40 % RABATT"),
     "da": dict(kjop="KØB", fa2="FÅ 2", frakt="FRI FRAGT", gratis="GRATIS", pakker="pakker", rating="4,8/5  ·  15.000+ tilfredse kunder",
                garanti="30 dages pengene-tilbage-garanti", tilbake="30 dages pengene tilbage", btn="KØB NU", dom="shopnordvask.dk", fra="Maskinren fra Nordvask",
                pakj="GRATIS", stk="KØB 2 STK", rab="Få 40 % rabat", to="KØB TO – 40 % RABAT")}

def card(key, L):
    t = T[L]; up = lambda x: x.upper()
    k2f2 = f"{t['kjop']} 2 FÅ 2 GRATIS"
    if key in ("v50", "v59"):        # 720x1280: two boxes on top, wordmark under them, pill caption room under the trust rows
        c = Card(720, 1280, "light"); c.box(0.62, 2, 44); c.word(0.40, 22); c.pill(f"{t['kjop']} 2  ·  FÅ 2 {t['pakj']}", 21, gap=22)
        c.rating(t["rating"], 17, gap=16); c.trust([t["frakt"].capitalize(), t["tilbake"]], 15, gap=150 if t["dom"] else 0)
        if t["dom"]: c.text(t["dom"], 34, FB, gap=0)
        return c.render(top=0.035 if key == "v50" else 0.045, out=f"{D}/out/{key}_{L}.png")
    if key in ("v51",):             # 1080x1920
        c = Card(1080, 1920, "white"); c.word(0.48, 40); c.box(0.62, 1, 34); c.pill(f"{t['kjop']} 2 – FÅ 2 {t['pakj']}", 26, gap=22)
        c.text(f"4 {t['pakker']} for 999 kr", 38, FX, gap=22); c.text(f"{t['frakt'].capitalize()}  |  {t['tilbake']}", 17, FB, gap=20)
        c.rating(t["rating"], 17, gap=34); c.pill(up(t["dom"] and f"KØB PÅ {t['dom']}" or t["btn"]), 21, fill=BTN, color=(255, 255, 255), rad=0.5, gap=0)
        return c.render(out=f"{D}/out/{key}_{L}.png")
    if key == "v52":                # blue card
        c = Card(720, 1280, "blue"); c.word(0.48, 40, plate=True)
        c.pill(f"{t['kjop']} 2 FÅ 2  +  {t['frakt']}", 30, fill=(255, 255, 255), color=(30, 84, 214), gap=36, rad=0.5)
        c.box(0.62, 1, 30); c.pill(f"4 {up(t['pakker'])}  ·  999 KR", 28, gap=26, rad=0.5)
        c.rating(t["rating"], 18, color=(255, 255, 255), stars=5, gap=18); c.text(t["garanti"], 17, FB, color=(255, 255, 255), gap=34)
        if t["dom"]: c.text(t["dom"], 34, FB, color=(255, 255, 255), gap=0)
        return c.render(out=f"{D}/out/{key}_{L}.png")
    if key in ("v57", "v63"):       # 720x1280 white: box, 'Maskinren fra Nordvask', teal KJØP 2 FÅ 2, pill 4 pakker for 999 kr
        c = Card(720, 1280, "white"); c.word(0.50, 34); c.box(0.56, 1, 24); c.text(t["fra"], 25, FB, gap=20)
        c.text(f"{t['kjop']} 2 FÅ 2", 52, FX, color=TEAL, gap=18); c.text(f"+ {t['frakt']}", 17, FB, gap=22)
        c.pill(f"4 {t['pakker']} for 999 kr", 30, gap=24, rad=0.5); c.rating(t["rating"], 16, stars=5, gap=12)
        c.text(t["garanti"], 16, FB, gap=16 if t["dom"] else 0)
        if t["dom"]: c.text(t["dom"], 19, FB, color=TEAL, gap=0)
        return c.render(top=0.07 if key == "v57" else None, out=f"{D}/out/{key}_{L}.png")
    if key == "v58":                # 720x900, four boxes
        c = Card(720, 900, "white"); c.word(0.48, 24); c.box(0.62, 4, 22); c.pill(k2f2, 24, fill=(36, 50, 58), gap=16, rad=0.25)
        c.text(f"+ {t['frakt']}", 17, FB, gap=24); c.pill(t["btn"], 17, fill=BTN, color=(255, 255, 255), rad=0.25, gap=22)
        c.rating(t["rating"], 14, gap=12 if t["dom"] else 0)
        if t["dom"]: c.text(t["dom"], 18, FB, gap=0)
        return c.render(top=0.02, out=f"{D}/out/{key}_{L}.png")
    if key in ("v60", "v65"):       # 720x1280 white: box, pill KJØP 2 FÅ 2 GRATIS, (+ FRI FRAKT), button, rating
        c = Card(720, 1280, "white"); c.word(0.56, 40); c.box(0.62, 1, 30); c.pill(k2f2, 27, fill=(36, 50, 58), gap=24 if key == "v65" else 18, rad=0.25)
        if key == "v60": c.text(f"+ {t['frakt']}", 19, FB, gap=26)
        c.pill(t["btn"], 19, fill=BTN, color=(36, 50, 58), rad=0.25, gap=26); c.rating(t["rating"], 15, gap=14 if t["dom"] else 0)
        if t["dom"]: c.text(t["dom"], 19, FB, gap=0)
        return c.render(out=f"{D}/out/{key}_{L}.png")
    if key in ("v61", "v62"):       # mist gradient
        c = Card(720, 1280, "mist"); c.word(0.56, 34)
        if key == "v61":
            c.box(0.58, 1, 30); c.pill(t["btn"], 30, gap=24, rad=0.25); c.text(f"{t['kjop']} 2 FÅ 2  ·  {t['frakt']}", 22, FB, color=(60, 70, 80), gap=12)
            c.rating(t["rating"], 16, stars=5, gap=18); dom_px = 30
        else:
            c.box(0.70, 1, 30); c.pill(t["to"], 26, gap=18, rad=0.25); c.text(f"{t['frakt']}  ·  {up(t['tilbake'])}", 15, FB, gap=16)
            c.rating(up(t["rating"]), 14, stars=5, gap=26); c.pill(t["btn"], 20, gap=22, rad=0.5); dom_px = 17
        if t["dom"]: c.text(t["dom"], dom_px, FB, gap=0)
        else: c.blocks[-1] = (c.blocks[-1][0], c.blocks[-1][1], 0)
        return c.render(out=f"{D}/out/{key}_{L}.png")
    if key in ("v64", "v67"):       # 40 % offer: box, pill KJØP 2 STK, big Få 40 % rabatt, rows, teal button
        W, H = (1080, 1920) if key == "v64" else (1080, 1350)
        c = Card(W, H, "white"); c.word(0.52, 30); c.box(0.56 if key == "v64" else 0.44, 1, 26); c.pill(t["stk"], 22, gap=20, rad=0.35)
        c.text(t["rab"], 40, FX, gap=18); c.text(f"{t['frakt'].capitalize()}  |  {t['tilbake']}", 15, FB, gap=14); c.rating(t["rating"], 15, gap=26)
        c.pill(up(f"KØB PÅ {t['dom']}" if t["dom"] else t["btn"]), 18, fill=BTN, color=(255, 255, 255), rad=0.5, gap=0)
        return c.render(top=0.03 if key == "v67" else None, out=f"{D}/out/{key}_{L}.png")
    raise SystemExit(key)

if __name__ == "__main__":
    keys = sys.argv[1:] or ["v50", "v51", "v52", "v57", "v58", "v59", "v60", "v61", "v62", "v63", "v64", "v65", "v67"]
    for k in keys:
        for L in ("no", "da"): print(card(k, L))
