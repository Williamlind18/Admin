"""December-rea / Julrea BOF, grafiska annonser 01-05. Varje annons renderas i två versioner: December-rea (DR_) och Julrea (JR_).
Erbjudande (sajten 2026-12-02): upp till 50 % rabatt, köp 2 – spara 379 kr (2-pack 619 kr, ord. 998 kr), fri frakt,
30 dagars pengarna-tillbaka, avslutas ikväll 23:59. Inga datum, inget 999 kr, ingen Black Friday."""
import pathlib, random
HERE = pathlib.Path(__file__).resolve().parent
IMG = HERE.parent / "img"
BOX = (IMG / "kartong_frilagd.png").as_uri()
TAB = (IMG / "tablet.png").as_uri()
RED, DRED, GREEN, DGREEN, GOLD, CREAM = "#D21F2B", "#8E0E1A", "#1F5A43", "#0C2D22", "#F2C14E", "#FBF5E8"
CAMPS = [("DR", "dec", "DECEMBER-REA", "December-rea", "DECEMBER-REAN", "december-rean"),
         ("JR", "jul", "JULREA", "Julrea", "JULREAN", "julrean")]
ADS = []


def snow(seed, n=140, w=1080, h=1350, big=False):
    random.seed(seed)
    s = []
    for _ in range(n):
        r = random.choice([1, 1, 1.5, 2, 2.5, 3] + ([4, 5] if big else []))
        s.append(f"{random.randint(0, w)}px {random.randint(0, h)}px 0 {r}px rgba(255,255,255,{random.uniform(.25, .75):.2f})")
    return f'<div style="position:absolute;left:0;top:0;width:1px;height:1px;border-radius:50%;box-shadow:{",".join(s)}"></div>'


def zigzag(w, h, tooth=18, depth=11):
    n = int(w / tooth); pts = []
    for i in range(n + 1): pts.append(f"{i * w / n:.1f}px {0 if i % 2 == 0 else depth}px")
    for i in range(n, -1, -1): pts.append(f"{i * w / n:.1f}px {h - (0 if i % 2 == 0 else depth)}px")
    return "polygon(" + ",".join(pts) + ")"


for P, D, CAMP, Camp, CAMPN, campn in CAMPS:
    out = lambda name: f"../ut/{D}/{P}_{name}_4x5.png"

    # ---------------------------------------------- 01 Från 21 kr/tablett (iteration av vinnaren C3-ny / BF_03)
    floaters = ""
    for x, y, w, rot, blur, op in [(-90, -60, 300, 25, 9, .5), (830, 150, 230, -35, 7, .45), (870, 1150, 300, 40, 10, .45), (-60, 1060, 200, -20, 6, .4)]:
        floaters += f'<img src="{TAB}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg);filter:blur({blur}px);opacity:{op}">'
    ADS.append({"out": out("01_21kr_tablett"), "w": 1080, "h": 1350, "css": f"""
body{{background:radial-gradient(ellipse at 50% 50%,#1E5A45 0%,#0E3427 55%,#06170F 100%);overflow:hidden}}
.pill{{position:absolute;left:50%;top:70px;transform:translateX(-50%) rotate(-2deg);background:{RED};color:#fff;font:900 62px/1 'Inter Tight';letter-spacing:1px;
  padding:18px 40px 16px;border-radius:22px;white-space:nowrap;box-shadow:0 12px 30px rgba(0,0,0,.45)}}
.f{{position:absolute;left:0;right:0;top:196px;text-align:center;font:400 72px/1 'Anton';color:{CREAM}}}
.k{{position:absolute;left:30px;right:30px;top:268px;text-align:center;font:400 178px/1 'Anton';color:{CREAM}}}
.k span{{color:{GOLD}}}
.s{{position:absolute;left:0;right:0;top:470px;text-align:center;font:700 38px/1 'Inter';color:#E4F1EA}}
.hero{{position:absolute;left:30px;top:540px;width:400px;filter:drop-shadow(0 0 40px rgba(242,193,78,.35))}}
.b1{{position:absolute;left:430px;top:560px;width:610px;transform:rotate(-7deg);filter:drop-shadow(0 30px 40px rgba(0,0,0,.75))}}
.b2{{position:absolute;left:-30px;top:880px;width:400px;transform:rotate(11deg);filter:drop-shadow(0 30px 40px rgba(0,0,0,.75))}}
.ff{{position:absolute;left:300px;top:900px;width:240px;height:240px;border-radius:50%;background:{RED};color:#fff;text-align:center;
  font:900 62px/.95 'Inter Tight';padding-top:48px;transform:rotate(-8deg);box-shadow:0 14px 34px rgba(0,0,0,.5);z-index:5;border:5px solid {GOLD}}}
.ff small{{display:block;font-size:42px}}
.dl{{position:absolute;left:0;right:0;bottom:0;height:120px;background:{DRED};text-align:center;font:800 44px/120px 'Inter Tight';color:#fff;z-index:6}}
.dl b{{color:{GOLD}}}
""", "body": f"""{snow(11)}{floaters}
<div class="pill">{CAMP}</div>
<div class="f">FRÅN</div>
<div class="k fit"><span>21 KR</span>/TABLETT</div>
<div class="s">Upp till 50 % rabatt – sista chansen</div>
<img class="hero" src="{TAB}">
<img class="b1" src="{BOX}"><img class="b2" src="{BOX}">
<div class="ff"><small>+</small>FRI<br>FRAKT</div>
<div class="dl">{Camp} avslutas <b>ikväll 23:59</b></div>"""})

    # ---------------------------------------------- 02 Kvittot (iteration av vinnaren C6 / B5)
    RW, RH = 600, 960
    rows = [("Maskinrent 2-pack", ""), ("24 tabletter", "998,00"), (Camp, "−379,00"), ("Frakt", "0,00")]
    rh = "".join(f'<div class="r"><span>{a}</span><span>{b}</span></div>' for a, b in rows)
    thanks = "God jul! Tack för ditt köp" if P == "JR" else "Tack för ditt köp!"
    ADS.append({"out": out("02_kvittot"), "w": 1080, "h": 1350, "css": f"""
body{{background:radial-gradient(ellipse at 50% 38%,#B51825 0%,#7E0C17 65%,#4A050C 100%);overflow:hidden}}
.head{{position:absolute;left:50px;right:50px;top:50px;text-align:center;color:#fff;font:900 120px/1 'Inter Tight';letter-spacing:-3px}}
.sub{{position:absolute;left:0;right:0;top:192px;text-align:center;font:800 42px/1 'Inter Tight';color:{GOLD}}}
.wrap{{position:absolute;left:330px;top:290px;transform:rotate(1.6deg);filter:drop-shadow(0 26px 34px rgba(0,0,0,.6))}}
.rc{{width:{RW}px;height:{RH}px;background:#FBFAF5;clip-path:{zigzag(RW, RH)};padding:56px 50px;font-family:'Space Mono';color:#1c1c1c;font-size:25px;line-height:1.55}}
.c{{text-align:center}} .shop{{font-weight:700;font-size:34px;letter-spacing:.18em}}
.tag{{display:inline-block;background:{DGREEN};color:#fff;font-weight:700;padding:2px 14px;margin-top:6px}}
.dash{{border-top:3px dashed #555;margin:16px 0}} .r{{display:flex;justify-content:space-between}}
.tot{{font-weight:700;font-size:32px}} .save{{position:relative;font-weight:700;font-size:34px;text-align:center;margin:26px 0 12px}}
.bar{{height:70px;margin:22px 36px 6px;background:repeating-linear-gradient(90deg,#222 0 3px,transparent 3px 6px,#222 6px 7px,transparent 7px 12px,#222 12px 16px,transparent 16px 19px)}}
.ring{{position:absolute;left:-14px;top:-40px;width:528px;height:126px}}
.box{{position:absolute;left:34px;bottom:46px;width:360px;transform:rotate(-7deg);filter:drop-shadow(0 24px 30px rgba(0,0,0,.7))}}
""", "body": f"""{snow(22, 120)}
<div class="head fit">{CAMP}</div><div class="sub">Upp till 50 % rabatt · avslutas ikväll 23:59</div>
<div class="wrap"><div class="rc">
 <div class="c shop">NORRTVÄTT</div><div class="c"><span class="tag">{CAMP}</span></div><div class="dash"></div>
 {rh}<div class="dash"></div>
 <div class="r tot"><span>ATT BETALA</span><span>619,00</span></div><div class="dash"></div>
 <div class="save">DU SPARAR 379 KR<svg class="ring" viewBox="0 0 528 126"><path d="M40 64 C 36 14, 490 4, 512 54 C 530 104, 100 124, 34 98 C 8 86, 26 36, 140 24" fill="none" stroke="{RED}" stroke-width="7" stroke-linecap="round" opacity=".92"/></svg></div><div class="dash"></div>
 <div class="c">{Camp} avslutas</div><div class="c">ikväll 23:59</div><div class="c">30 dagars pengarna-tillbaka</div>
 <div class="bar"></div><div class="c">{thanks}</div>
</div></div>
<img class="box" src="{BOX}">"""})

    # ---------------------------------------------- 03 Hejdå (iteration av vinnaren C8 "Vi säger hejdå")
    ADS.append({"out": out("03_hejda"), "w": 1080, "h": 1350, "css": f"""
body{{background:radial-gradient(ellipse at 50% 48%,#E3262F 0%,#C1121C 60%,#8E0A12 100%);overflow:hidden}}
.top{{position:absolute;left:0;right:0;top:64px;text-align:center;font:800 44px/1 'Inter Tight';color:#fff}}
.top b{{color:{GOLD}}}
.w{{position:absolute;left:40px;right:40px;text-align:center;color:#fff;font:900 230px/1 'Inter Tight';letter-spacing:-7px;text-shadow:0 10px 30px rgba(0,0,0,.25)}}
.w1{{top:128px}} .w2{{top:930px;font-size:200px}}
.box{{position:absolute;left:290px;top:370px;width:500px;filter:drop-shadow(0 30px 40px rgba(60,0,0,.75));z-index:2}}
.st{{position:absolute;left:700px;top:350px;width:260px;height:260px;border-radius:50%;background:{DGREEN};color:#fff;text-align:center;z-index:3;
  transform:rotate(12deg);box-shadow:0 12px 30px rgba(0,0,0,.45);font:800 34px/1 'Inter Tight';padding-top:50px;border:6px solid {GOLD}}}
.st b{{display:block;font:900 92px/1 'Inter Tight';letter-spacing:-3px;margin:4px 0 2px;color:{GOLD}}}
.dl{{position:absolute;left:0;right:0;top:1190px;text-align:center;font:800 46px/1.2 'Inter Tight';color:#fff}}
""", "body": f"""{snow(33, 110, big=True)}
<div class="top">Ikväll <b>23:59</b> säger vi</div>
<div class="w w1 fit">HEJDÅ</div><img class="box" src="{BOX}">
<div class="st">UPP TILL<b>50 %</b>RABATT</div>
<div class="w w2 fit">{CAMPN}</div>
<div class="dl">Köp 2 – spara 379 kr · fri frakt</div>"""})

    # ---------------------------------------------- 04 Önskelistan (post-it/lappformatet i julversion)
    wrap = (f"repeating-linear-gradient(45deg,{RED} 0 38px,#E8434B 38px 46px,{RED} 46px 84px,#fff 84px 90px)")
    ADS.append({"out": out("04_onskelista"), "w": 1080, "h": 1350, "css": f"""
body{{background:{wrap};overflow:hidden}}
.shade{{position:absolute;inset:0;background:radial-gradient(ellipse at 45% 45%,rgba(0,0,0,0) 30%,rgba(60,0,0,.45) 100%)}}
.head{{position:absolute;left:40px;right:40px;top:48px;text-align:center;z-index:3}}
.head span{{display:inline-block;white-space:nowrap;background:{DGREEN};color:#fff;font:900 {50 if P == 'DR' else 64}px/1 'Inter Tight';padding:22px 36px 20px;border-radius:18px;box-shadow:0 14px 30px rgba(0,0,0,.4)}}
.head span b{{color:{GOLD}}}
.paper{{position:absolute;left:110px;top:230px;width:720px;height:900px;background:#FFFDF6;transform:rotate(-3deg);box-shadow:0 30px 50px rgba(0,0,0,.45);
  background-image:repeating-linear-gradient(#FFFDF6 0 66px,#C9D8EA 66px 68px);padding:40px 56px 0 90px;font-family:'Kalam';color:#1d2a5a}}
.paper:before{{content:"";position:absolute;left:66px;top:0;bottom:0;width:3px;background:#E9A3A3}}
.t{{font:700 86px/1 'Caveat';color:{DRED};margin:0 0 30px -10px}}
.i{{font-size:44px;line-height:68px;margin:0;position:relative}}
.i s{{color:#7d8597;text-decoration-thickness:4px;text-decoration-color:{RED}}}
.ck{{position:absolute;left:-58px;top:6px;width:46px;height:46px}}
.circ{{position:absolute;left:-26px;top:-12px;width:600px;height:96px}}
.big{{font-weight:700}}
.box{{position:absolute;left:650px;top:815px;width:400px;transform:rotate(8deg);filter:drop-shadow(0 26px 30px rgba(0,0,0,.6));z-index:4}}
.dl{{position:absolute;left:0;right:0;bottom:0;height:110px;background:{DGREEN};text-align:center;font:800 42px/110px 'Inter Tight';color:#fff;z-index:5}}
.dl b{{color:{GOLD}}}
""", "body": f"""<div class="shade"></div>
<div class="head"><span>{Camp}: <b>köp 2 – spara 379 kr</b></span></div>
<div class="paper">
 <div class="t">Önskelista</div>
 <div class="i big"><svg class="ck" viewBox="0 0 46 46"><path d="M6 24 L18 36 L40 8" fill="none" stroke="{GREEN}" stroke-width="6" stroke-linecap="round"/></svg>Maskinrent 2-pack</div>
 <div class="i">&nbsp;&nbsp;<s>998 kr</s> &nbsp;<span class="big" style="color:{DRED}">619 kr</span></div>
 <div class="i"><svg class="ck" viewBox="0 0 46 46"><path d="M6 24 L18 36 L40 8" fill="none" stroke="{GREEN}" stroke-width="6" stroke-linecap="round"/></svg>Fri frakt</div>
 <div class="i"><svg class="ck" viewBox="0 0 46 46"><path d="M6 24 L18 36 L40 8" fill="none" stroke="{GREEN}" stroke-width="6" stroke-linecap="round"/></svg>30 dagars pengarna-tillbaka</div>
 <div class="i"><svg class="ck" viewBox="0 0 46 46"><path d="M6 24 L18 36 L40 8" fill="none" stroke="{GREEN}" stroke-width="6" stroke-linecap="round"/></svg>Fräsch tvätt hela vintern</div>
 <div class="i" style="margin-top:34px">Beställ före <span class="big">23:59 ikväll!</span>
  <svg class="circ" viewBox="0 0 600 96"><path d="M30 50 C 28 8, 560 0, 584 44 C 600 84, 90 100, 26 76 C 4 64, 20 22, 130 14" fill="none" stroke="{RED}" stroke-width="5" stroke-linecap="round"/></svg></div>
</div>
<img class="box" src="{BOX}">
<div class="dl">Upp till 50 % rabatt · <b>avslutas ikväll 23:59</b></div>"""})

    # ---------------------------------------------- 05 En vanlig dag vs rean (iteration av BF_10)
    ADS.append({"out": out("05_vanlig_dag"), "w": 1080, "h": 1350, "css": f"""
body{{background:{DGREEN};overflow:hidden}}
.a{{position:absolute;left:0;top:0;width:1080px;height:560px;background:#F2F1EC}}
.b{{position:absolute;left:0;top:560px;width:1080px;height:790px;background:radial-gradient(ellipse at 40% 40%,#B51825 0%,#86101B 70%,#5E0911 100%);overflow:hidden}}
.lab{{position:absolute;left:70px;font:800 46px/1 'Inter';letter-spacing:.3px}}
.la{{top:90px;color:#8a8a8a}} .lb{{top:640px;color:{GOLD}}}
.p{{position:absolute;left:62px;font:900 230px/1 'Inter Tight';letter-spacing:-9px}}
.pa{{top:170px;color:#b5b5b5}} .pb{{top:720px;color:#fff}}
.p small{{font-size:96px;letter-spacing:-2px;margin-left:10px}}
.pa .x{{position:absolute;left:-10px;right:-10px;top:52%;height:16px;background:{RED};transform:rotate(-6deg);border-radius:8px}}
.na{{position:absolute;left:70px;top:430px;font:600 36px/1.2 'Inter';color:#8a8a8a}}
.nb{{position:absolute;left:70px;top:975px;font:800 52px/1.15 'Inter Tight';color:#fff}}
.nb b{{color:{GOLD}}}
.dl{{position:absolute;left:70px;top:1130px;display:inline-block;background:{DGREEN};color:#fff;font:800 42px/1 'Inter Tight';padding:22px 30px;border-radius:14px;border:3px solid {GOLD}}}
.bx1{{position:absolute;left:620px;top:360px;width:370px;transform:rotate(6deg);filter:drop-shadow(0 26px 30px rgba(0,0,0,.5))}}
.bx2{{position:absolute;left:740px;top:560px;width:330px;transform:rotate(-5deg);filter:drop-shadow(0 26px 30px rgba(0,0,0,.55))}}
""", "body": f"""<div class="a"></div><div class="b">{snow(55, 90, 1080, 790)}</div>
<div class="lab la">En vanlig dag</div>
<div class="p pa">998<small>kr</small><span class="x"></span></div>
<div class="na">2-pack Maskinrent</div>
<div class="lab lb">{CAMP}</div>
<div class="p pb">619<small>kr</small></div>
<div class="nb">Köp 2 – <b>spara 379 kr</b><br>+ fri frakt</div>
<div class="dl">Avslutas ikväll 23:59</div>
<img class="bx1" src="{BOX}"><img class="bx2" src="{BOX}">"""})
