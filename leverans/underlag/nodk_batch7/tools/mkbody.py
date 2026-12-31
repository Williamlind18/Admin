#!/usr/bin/python3
"""Body scripts for batch 7: the parent's NO/DA sentences (after the replaced opening) with length fixes (1-based body index)."""
import sys, json
sys.path.insert(0, '/tmp/claude-0/s/088234394265/scratchpad/nodk7/tools'); import manus
W = '/tmp/claude-0/s/088234394265/scratchpad/nodk7'
BODY0 = {'C1': 1, 'C2': 2, 'C3': 2, 'C4': 1, 'C5': 1}
FIX = {
 ('C1', 'no'): {60: "Protease bryter ned keratinet i dyrehårene, så de skylles ut i stedet for å bli igjen.",
                64: "Blekemiddel kunne gått i et år uten å få det ut.",
                65: "En enzymvask fikset det på én kjøring.",
                68: "Den luktet faktisk friskt."},
 ('C2', 'no'): {23: "Hun viste meg skapet over maskinen, og det var helt fullt.",
                25: "Og her er poenget.",
                26: "Les etikettene neste gang du er i butikken.",
                27: "De fleste bygger på det samme stoffet, oksygenblekemiddel.",
                58: "Nå får du fire pakker for prisen av to og gratis frakt.",
                59: "Virker den ikke, får du pengene tilbake på tretti dager, ingen spørsmål.",
                60: "Klikk på lenken og sikre tilbudet mens det gjelder."},
 ('C2', 'da'): {16: "Kan du se det brunlige lag, der dækker det hele?",
                18: "Fagfolk kalder det en biofilm.",
                20: "Hvert eneste program sender vand lige igennem belægningen.",
                23: "Hun viste mig skabet over maskinen, og det var helt fyldt op.",
                25: "Og her er pointen.",
                26: "Læs etiketterne, næste gang du er i butikken.",
                27: "De fleste bygger på det helt samme stof, nemlig iltblegemiddel.",
                28: "De hjælper mod overfladiske rester, mod kalk og mod sæberester.",
                31: "Det var ikke hendes skyld, for intet i det skab var lavet til det her.",
                55: "Tabletten hedder Maskinren, og den kommer fra Nordvask.",
                56: "Tre enzymer, der er lavet til hjem med kæledyr."},
 ('C3', 'no'): {30: "Så hver måned skrubbet hun overflaten og lot kilden være.",
                34: "Og denne tabletten har alle tre som teller.",
                39: "Etter programmet var det vannet jeg viste i starten.",
                41: "Null lukt.",
                43: "Hun vasket hundens teppe, begravde ansiktet i det og sa at det endelig var rent.",
                44: "Jeg ba henne kjøre én tablett i måneden, og det er den rutinen jeg gir alle hjem med kjæledyr.",
                46: "Én pakke holder i et helt år.",
                47: "Nå er det femti prosent rabatt, og merker du ingen forskjell på tretti dager, får du pengene tilbake.",
                48: "Så slutt å småkoke klærne dine."},
 ('C3', 'da'): {2: "Det er ikke snavs, og det er heller ikke sæbe.",
                3: "Det er dyrehår, fedt og skæl, der er blevet pakket ind bag tromlen i månedsvis.",
                6: "I flere måneder var alt kommet ud af maskinen indelukket: håndklæder, t-shirts, ja, selv undertøjet.",
                10: "Hun prøvede ekstra skylning, eddike og klorin.",
                11: "Hun kørte endda maskinrens hver eneste måned.",
                12: "Lugten forsvandt en dag eller to, og så kom den tilbage igen.",
                17: "Så jeg trak gummilisten til side og viste hende, hvad der gemte sig under.",
                18: "Et tykt lag af slimet, gråbrun belægning.",
                19: "Vaskemiddel, skyllemiddel og store klumper af vådt hundehår.",
                21: "Og det var kun omkring en tredjedel.",
                43: "Hun vaskede hundens tæppe, borede ansigtet ned i det og sagde, at det endelig var rent.",
                45: "Den hedder Maskinren, den kommer fra Nordvask, og den er lavet til hjem med kæledyr.",
                46: "Én pakke holder i et helt år."},
 ('C4', 'no'): {3: "Slik ser trommelen ut med riktige enzymer.",
                4: "I starten av et varmt program løser alfa-amylase opp hinnen av vaskemiddel.",
                23: "Vanlige enzymer gir opp for tidlig.",
                24: "Og mange maskinrens er bare blekemiddel.",
                27: "Den eneste med alle tre enzymene, laget for hjem med kjæledyr.",
                28: "Nå får du fire pakker for prisen av to og gratis frakt."},
 ('C4', 'da'): {3: "Sådan ser tromlen ud med de rigtige enzymer.",
                4: "I starten af et varmt program opløser alfa-amylase hinden af vaskemiddel.",
                27: "Den eneste med alle tre enzymer, udviklet til hjem med kæledyr.",
                30: "Har du aldrig prøvet enzymer, så se, hvad der kommer ud."},
 ('C5', 'no'): {8: "De bryter ned hele belegget som gir lukten.",
                10: "Akkurat nå: kjøp to, få to på kjøpet, og i tillegg gratis frakt.",
                12: "Klikk på lenken og bestill din nå."},
 ('C5', 'da'): {9: "Flere kæledyr eller en hund, der fælder meget? Så er den lavet til dig.",
                10: "Lige nu: køb to, få to helt gratis, og fri fragt oveni.",
                12: "Klik på linket, og bestil din nu."},
}
for c in BODY0:
    for lang in ('no', 'da'):
        m = manus.read(f'{W}/par/{lang}_{c}.manus')
        body = [t for t, s in m][BODY0[c]:]
        for k, v in FIX.get((c, lang), {}).items(): body[k - 1] = v
        open(f'{W}/scripts/{lang}/{c}_body.txt', 'w', encoding='utf-8').write('\n'.join(body) + '\n')
        print(c, lang, len(body), 'sentences', len(FIX.get((c, lang), {})), 'changed')
