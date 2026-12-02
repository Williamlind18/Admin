"""December-rea / Julrea BOF, fotoannonser 06-10 (AI-miljö med riktig kartongfront inklistrad, all text satt i HTML).
Varje annons renderas som December-rea (DR_) och Julrea (JR_)."""
import pathlib
HERE = pathlib.Path(__file__).resolve().parent
AI = HERE.parent / "ai"
IMG = HERE.parent / "img"
BOX = (IMG / "kartong_frilagd.png").as_uri()
RED, DRED, GREEN, DGREEN, GOLD, CREAM = "#D21F2B", "#8E0E1A", "#1F5A43", "#0C2D22", "#F2C14E", "#FBF5E8"
CAMPS = [("DR", "dec", "DECEMBER-REA", "December-rea", "December-rean"), ("JR", "jul", "JULREA", "Julrea", "Julrean")]
ADS = []
bg = lambda f, pos="center": f"body{{background:#111 url('{(AI / f).as_uri()}') {pos}/cover no-repeat;overflow:hidden}}"
BAR = (".bar{{position:absolute;left:0;right:0;bottom:0;height:112px;background:{c};text-align:center;"
       "font:800 44px/112px 'Inter Tight';color:#fff}} .bar b{{color:{g}}}")

for P, D, CAMP, Camp, Campn in CAMPS:
    out = lambda name: f"../ut/{D}/{P}_{name}_4x5.png"
    pill = f"display:inline-block;background:{RED};color:#fff;font:900 50px/1 'Inter Tight';padding:16px 30px 14px;border-radius:16px;box-shadow:0 10px 26px rgba(0,0,0,.35)"

    # ---------------------------------------------- 06 Julklappen (två kartonger, presentlapp "Till: dig – 2 för 619 kr")
    ADS.append({"out": out("06_julklappen"), "w": 1080, "h": 1350, "css": bg("a0_tag.png") + f"""
.sh{{position:absolute;left:0;right:0;top:0;height:640px;background:linear-gradient(180deg,rgba(18,8,4,.82) 0%,rgba(18,8,4,.62) 45%,rgba(18,8,4,0) 100%)}}
.t{{position:absolute;left:40px;right:40px;top:56px;text-align:center}} .t span{{{pill}}}
.h{{position:absolute;left:40px;right:40px;top:150px;text-align:center;color:#fff;font:900 104px/1 'Inter Tight';letter-spacing:-3px;text-shadow:0 6px 24px rgba(0,0,0,.4)}}
.h b{{color:{GOLD}}}
.s{{position:absolute;left:0;right:0;top:278px;text-align:center;color:#fff;font:700 42px/1 'Inter';text-shadow:0 3px 14px rgba(0,0,0,.5)}}
""" + BAR.format(c=DGREEN, g=GOLD), "body": f"""<div class="sh"></div>
<div class="t"><span>{CAMP}</span></div>
<div class="h fit">Köp 2 – <b>spara 379 kr</b></div>
<div class="s">Upp till 50 % rabatt · fri frakt</div>
<div class="bar">{Camp} avslutas <b>ikväll 23:59</b></div>"""})

    # ---------------------------------------------- 07 Köket (adventsljusstake, pepparkakor, glögg)
    ADS.append({"out": out("07_koket"), "w": 1080, "h": 1350, "css": bg("a2_f.png") + f"""
.sh{{position:absolute;left:0;right:0;top:0;height:700px;background:linear-gradient(180deg,rgba(6,10,16,.80) 0%,rgba(6,10,16,.55) 50%,rgba(6,10,16,0) 100%)}}
.c{{position:absolute;left:0;right:0;top:62px;text-align:center;color:{GOLD};font:800 46px/1 'Inter Tight';letter-spacing:6px}}
.h{{position:absolute;left:30px;right:30px;top:128px;text-align:center;color:#fff;font:400 190px/1 'Anton';text-shadow:0 8px 30px rgba(0,0,0,.45)}}
.s{{position:absolute;left:0;right:0;top:330px;text-align:center;color:#fff;font:700 44px/1 'Inter';text-shadow:0 3px 14px rgba(0,0,0,.6)}}
.st{{position:absolute;left:610px;top:640px;width:250px;height:250px;border-radius:50%;background:{RED};color:#fff;text-align:center;
  font:800 34px/1.05 'Inter Tight';padding-top:58px;transform:rotate(10deg);box-shadow:0 14px 30px rgba(0,0,0,.45);border:5px solid {GOLD}}}
.st b{{display:block;font:900 74px/1 'Inter Tight';letter-spacing:-2px;margin:4px 0}}
""" + BAR.format(c=DRED, g=GOLD), "body": f"""<div class="sh"></div>
<div class="c">{CAMP}</div>
<div class="h fit">UPP TILL 50 %</div>
<div class="s">rabatt på Maskinrent · fri frakt</div>
<div class="st">2 FÖR<b>619 kr</b>ord. 998 kr</div>
<div class="bar">Avslutas <b>ikväll 23:59</b></div>"""})

    # ---------------------------------------------- 08 Lapparna på tvättmaskinen (post-it-formatet)
    note = ("position:absolute;width:{w}px;height:{w}px;background:{c};transform:rotate({r}deg);box-shadow:0 14px 22px rgba(0,0,0,.35),inset 0 -18px 30px rgba(0,0,0,.06);"
            "font-family:'Permanent Marker';color:#1d1d1d;text-align:center;display:flex;flex-direction:column;justify-content:center;padding:18px")
    ADS.append({"out": out("08_lapparna"), "w": 1080, "h": 1350, "css": bg("a3_f.png") + f"""
.t{{position:absolute;left:40px;right:40px;top:42px;text-align:center}} .t span{{{pill.replace(RED, DGREEN)};font-size:44px}}
.n1{{{note.format(w=330, c='#FFE45C', r=-6)};left:28px;top:300px;font-size:52px;line-height:1.05}}
.n2{{{note.format(w=330, c='#FF9EC4', r=4)};left:250px;top:860px;font-size:50px;line-height:1.05}}
.n3{{{note.format(w=300, c='#9FE6C9', r=-3)};left:745px;top:820px;font-size:40px;line-height:1.1}}
.big{{font-size:84px;line-height:1;color:{DRED}}}
""", "body": f"""<div class="t"><span>{Camp} · snabb påminnelse</span></div>
<div class="n1">KÖP 2<br>&amp; SPARA<br><span class="big">379 KR</span></div>
<div class="n2">JUST NU<br>UPP TILL<br><span class="big">50 %</span></div>
<div class="n3">Avslutas<br>ikväll<br>23:59!<br><span style="font-size:32px">+ fri frakt ♡</span></div>"""})

    # ---------------------------------------------- 09 Under granen
    ADS.append({"out": out("09_under_granen"), "w": 1080, "h": 1350, "css": bg("a4_f.png") + f"""
.sh{{position:absolute;left:0;right:0;top:0;height:720px;background:linear-gradient(180deg,rgba(10,14,8,.80) 0%,rgba(10,14,8,.55) 50%,rgba(10,14,8,0) 100%)}}
.t{{position:absolute;left:40px;right:40px;top:56px;text-align:center}} .t span{{{pill}}}
.h{{position:absolute;left:30px;right:30px;top:150px;text-align:center;color:#fff;font:900 128px/1 'Inter Tight';letter-spacing:-4px;text-shadow:0 8px 30px rgba(0,0,0,.45)}}
.s{{position:absolute;left:0;right:0;top:300px;text-align:center;color:{GOLD};font:800 50px/1 'Inter Tight';text-shadow:0 3px 14px rgba(0,0,0,.6)}}
.st{{position:absolute;left:740px;top:720px;width:260px;height:260px;border-radius:50%;background:{GOLD};color:{DRED};text-align:center;
  font:800 34px/1.05 'Inter Tight';padding-top:62px;transform:rotate(10deg);box-shadow:0 14px 30px rgba(0,0,0,.5)}}
.st b{{display:block;font:900 76px/1 'Inter Tight';letter-spacing:-2px;margin:4px 0}}
""" + BAR.format(c=DRED, g=GOLD), "body": f"""<div class="sh"></div>
<div class="t"><span>{CAMP}</span></div>
<div class="h fit">Upp till 50 %</div>
<div class="s">Köp 2 – spara 379 kr</div>
<div class="st">2 FÖR<b>619 kr</b>ord. 998 kr</div>
<div class="bar">{Camp} avslutas <b>ikväll 23:59</b></div>"""})

    # ---------------------------------------------- 10 Notisen (iteration av SE_22, låsskärm i handen)
    ADS.append({"out": out("10_notisen"), "w": 1080, "h": 1350, "css": f"body{{background:#111 url('{(AI / f'a5_{P}.png').as_uri()}') -320px -235px/1680px 2085px no-repeat;overflow:hidden}}" + f"""
.sh{{position:absolute;left:0;right:0;top:0;height:380px;background:linear-gradient(180deg,rgba(10,6,4,.78) 0%,rgba(10,6,4,.45) 60%,rgba(10,6,4,0) 100%)}}
.h{{position:absolute;left:40px;right:40px;top:58px;text-align:center;color:#fff;font:900 88px/1 'Inter Tight';letter-spacing:-2px;text-shadow:0 6px 24px rgba(0,0,0,.4)}}
.h b{{color:{GOLD}}}
.s{{position:absolute;left:0;right:0;top:170px;text-align:center;color:#fff;font:700 40px/1 'Inter';text-shadow:0 3px 14px rgba(0,0,0,.6)}}
.box{{position:absolute;left:822px;top:1045px;width:240px;transform:rotate(7deg);filter:drop-shadow(0 22px 26px rgba(0,0,0,.7))}}
""", "body": f"""<div class="sh"></div>
<div class="h fit">{Campn} – <b>sista kvällen</b></div>
<div class="s">Upp till 50 % rabatt · fri frakt</div>
<img class="box" src="{BOX}">"""})
