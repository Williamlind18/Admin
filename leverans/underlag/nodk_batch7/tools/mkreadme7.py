"""READMEs for leverans/norge_batch7 and leverans/danmark_batch7.  usage: mkreadme7.py"""
import os, subprocess
W7 = "/tmp/claude-0/s/088234394265/scratchpad/nodk7"; os.chdir(W7)
ORDER = ["CP", "C1H1", "C1H2", "C1H3", "C2H1", "C2H2", "C2H3", "C3H1", "C3H2", "C3H3", "C4H1", "C4H2", "C4H3", "C5H1", "C5H2"]
FILM = {"CP": "video65, morfar Cooper (Uproot 1:1)", "C1": "nb10 C1, teknikern Danny (iteration av b8.1 C2, video52)",
        "C2": "nb10 C2, teknikern (iteration av b4 C2, video22)", "C3": "nb10 C3, gummilisten (iteration av b6 C4 H1)",
        "C4": "nb10 C4, det här kom ut (iteration av b5 C6, video39)", "C5": "nb10 C5, tre enzymer (iteration av b5 C5, Maskinrent 9)"}
SVF = {"CP": "`leverans/norrtvatt_video65_morfar_cooper_sv.mp4` @ `claude/focused-hamilton-930j6d`",
       "C1": "`leverans/batch10/C1_I1-b8.1C2_danny/nb10_C1_H{h}_I1-b8.1C2_sv.mp4`",
       "C2": "`leverans/batch10/C2_I4-b4C2_teknikern/nb10_C2_H{h}_I4-b4C2_sv.mp4`",
       "C3": "`leverans/batch10/C3_I1-b6C4H1_gummilisten/nb10_C3_H{h}_I1-b6C4H1_sv.mp4`",
       "C4": "`leverans/batch10/C4_I1-b5C6_det-har-kom-ut/nb10_C4_H{h}_I1-b5C6_sv.mp4`",
       "C5": "`leverans/batch10/C5_I2-b5C5_enzymer/nb10_C5_H{h}_I2-b5C5_sv.mp4`"}
SEX = {"CP": "man", "C1": "man", "C2": "man", "C3": "man", "C4": "kvinna", "C5": "kvinna"}
gates = {tuple(l.split(":")[0].split()): l.split(": ", 1)[1].strip() for l in open("gates.txt") if ":" in l}
T = {"no": dict(name="Nordvask NO batch 7", lang="norska", code="no", short="NO",
                voices='man "Norsk äldre man 55-60 år" `iWsqLB1KXhKYZqry79ma`, kvinna "medelålders kvinna - NO" `wmWNq8zv8Au6slnVf0MZ`',
                par="NO batch 6 C4 (C1), NO batch 2 C1, C2, C7 och C6 (C2–C5)",
                cards="OKSYGENBASERT / BLEKEMIDDEL, chattbubblorna \"Han skal ingen steder.\" / \"Takk, morfar\", erbjudandeskyltarna KJØP 2 FÅ 2 GRATIS / + GRATIS FRAKT, 250 KR och garantimärket 30 DAGERS PENGENE TILBAKE GARANTI",
                end="Nordvask-slutbild i samma stil som den svenska (NORDVASK-ordmärket, Nordvask-kartongen, KJØP 2 FÅ 2, + GRATIS FRAKT, KJØP NÅ, 4,8/5 · 15 000+ fornøyde kunder; ingen domän, som på de andra norska slutkorten)",
                c1="I C2–C4 (b10 C1) visar den norska moderannonsen en undertext uppe på affresh-loggan (149,7–151,0 s i moderannonsen). Den är borttagen med samma bildrutor ur den danska moderannonsen (som saknar den), och den nya texten står på samma ställe.",
                offer="femti prosent rabatt", c5="ni hundre og nittini kroner for fire års ren vask"),
     "da": dict(name="Nordvask DK batch 7", lang="danska", code="da", short="DK",
                voices='man "dansk man 40-50 år" `Fc1E2eP0cRA7NC70Jdgt`, kvinna "dansk kvinna 40-50 år" `B1bvPObPV34zuzdnfbgb`',
                par="DK batch 6 C4 (C1), DK batch 2 C1, C2, C7 och C6 (C2–C5)",
                cards="ILTBASERET / BLEGEMIDDEL, chattbubblorna \"Han skal ingen steder.\" / \"Tak, morfar\", erbjudandeskyltarna KØB 2 FÅ 2 GRATIS / + FRI FRAGT, 250 KR och garantimärket 30 DAGES PENGENE TILBAGE GARANTI",
                end="Nordvask-slutbild i samma stil som den svenska (NORDVASK-ordmärket, Nordvask-kartongen, KØB 2 FÅ 2, + FRI FRAGT, KØB NU, 4,8/5 · 15.000+ tilfredse kunder, shopnordvask.dk)",
                c1="",
                offer="halvtreds procent rabat", c5="ni hundrede og nioghalvfems kroner for fire års rent vasketøj")}


def dur(k):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"sv/{k}.mp4"],
                                capture_output=True, text=True).stdout)


D = {k: dur(k) for k in ORDER}
for L, t in T.items():
    rows = []
    for n, K in enumerate(ORDER, 1):
        C = "CP" if K == "CP" else K[:2]
        meta = "b9.1 C5" if K == "CP" else f"b10 {C} H{K[3]}"
        film = FILM[C] + ("" if K == "CP" else f", hook {K[3]}")
        sv = SVF[C].format(h=K[3] if K != "CP" else "")
        if K != "CP": sv += " @ `claude/funny-rubin-truuco`"
        g = gates[(L, K)]; md = g.split("max dev ")[1]
        m, s = divmod(D[K], 60)
        rows.append(f"| `{t['name']} - C{n}.mp4` | {meta} | {film} | {sv} | {int(m)}:{s:04.1f} | {SEX[C]} | "
                    f"{'OK' if g.startswith('OK') else 'FAIL'}, max avvikelse {md} |")
    txt = f"""# {t['name']}

De 15 nästa svenska Norrtvätt-annonserna i Meta-ordning som saknade {t['lang'][:-1]} version, gjorda på {t['lang']} (2026-12-31):
b9.1 C5 (video65, morfar Cooper) och b10 C1 H1 – b10 C5 H2 (de nya öppningarna på våra vinnare). Samma film, innehåll,
erbjudande och struktur som de svenska; bara språk, varumärke (Maskinren fra Nordvask), valuta och skyltar är bytta.
Nästa batch är NO/DK batch 8 (b10 C5 H3 och batch 11-koncepten, som har **egna landningssidor och primärtexter**).

Röster (ElevenLabs `eleven_v4`, språkkod `{t['code']}`): {t['voices']}.

Varje annons har en `.mp4`, en `.srt` med samma namn och ett manus i `manus/` (varje mening med den svenska under, och
annonsens rad från flödesspärren).

| Fil | Svensk annons (Meta) | Film | Svensk fil | Längd | Röst | Flödesspärr (`check_vo_flow.py`) |
|---|---|---|---|---|---|---|
""" + "\n".join(rows) + f"""

## Så gjordes de

- **Rösten flyter och är tajmad mot den svenska videon** (regeln från 2026-12-20). Varje stycke skrevs till samma längd
  som det svenska, lästes i en tagning per stycke (hooken i samma röst som kroppen) och lades på de svenska meningarnas
  starttider med pauser som i den svenska (omkring 0,1 s). Alla 15 klarar `check_vo_flow.py` (överlapp 0, utanför bild
  0, långa pauser 0, temposprång 0); raden för varje annons står i tabellen och i manuset.
- **b10-annonserna (C2–C15).** Varje svensk nb10-annons är en ny öppning (nytt klipp, vit rubrikruta och hook) som går
  över i en vinnare. Den {t['lang'][:-1]} versionen har samma tidslinje: den svenska öppningen med de svenska orden borttagna
  (LaMa) och rubriken på {t['lang']} i samma vita ruta, minst lika stor som den svenska, och sedan den {t['lang'][:-1]}
  moderannonsen ({t['par']}) från exakt samma bildruta som i den svenska. Moderannonsens egna skyltar, kort och slutkort
  på {t['lang']} är kvar; dess undertexter är borttagna med LaMa och gjorda om efter den nya rösten.
  {t['c1']}
- **Erbjudandet i kroppen är moderannonsens, som i de svenska nb10-annonserna:** C8–C10 (b10 C3) säger
  "{t['offer']}" och C14–C15 (b10 C5) "{t['c5']}".
- **Cooper (C1).** De textfria originalbilderna (`textfri_61`) med skyltarna gjorda om på {t['lang']} med samma rörelse som i
  den svenska: {t['cards']}. Slutet tonar till en {t['end']}. Inga ordtexter medan chattbubblorna, skyltarna och priset
  visar orden, som i den svenska.
- **Musik.** Samma musik som de svenska, synkad mot det svenska ljudet bit för bit; där den svenska öppningen spelar en
  senare upprepning av inledningstakterna gör den {t['lang'][:-1]} det också. Samma röst/musik-förhållande och ljudnivå
  som den svenska annonsen (−14,6 till −16,4 LUFS).
- **Text.** 1–3 ord i Montserrat ExtraBold på moderannonsens höjd och storlek (C11–C13: högre upp där moderannonsen
  flyttar upp texten, 55,6–58,6 s i moderannonsen).

Verktyg och lärdomar: `leverans/underlag/nodk_batch7/`.
"""
    os.makedirs(f"deliver/{L}", exist_ok=True)
    open(f"deliver/{L}/README.md", "w", encoding="utf-8").write(txt)
    print("README", L, len(txt))
