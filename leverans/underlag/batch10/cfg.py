PAR = {
 'video52': dict(file='/tmp/claude-0/s/088234394265/scratchpad/iter/par/p_video52.mp4', fps=30.0, W=720, H=1280, Ta=6.90, Tv=6.90, onset=7.04, pause=0.50,
                 bed='music/bed_video52.mp3', gm=0.34, cap_y=0.656, rm=None, voice='C1'),
 'video22': dict(file='/tmp/claude-0/s/088234394265/scratchpad/iter/par/p_video22.mp4', fps=30000/1001, W=1080, H=1920, Ta=9.55, Tv=9.309, onset=9.70, pause=0.44,
                 bed='music/bed_b4C2.mp3', gm=0.175, cap_y=0.70, rm=(9.309, 9.70), voice='C2'),
 'b6c4':    dict(file='/tmp/claude-0/s/088234394265/scratchpad/iter/par/p_b6c4.mp4', fps=30.0, W=720, H=1280, Ta=6.40, Tv=6.333, onset=6.54, pause=0.42,
                 bed='music/bed_b6_full.wav', gm=1.43, cap_y=0.75, rm=(6.333, 6.54), voice='C3'),
 'video39': dict(file='/tmp/claude-0/s/088234394265/scratchpad/iter/par/p_video39.mp4', fps=30.0, W=1080, H=1920, Ta=2.55, Tv=1.767, onset=2.70, pause=0.50,
                 bed='music/bed_video39.mp3', gm=0.22, cap_y=0.71, rm=(1.767, 2.70), voice='C4'),
 'mr9':     dict(file='/tmp/claude-0/s/088234394265/scratchpad/iter/par/p_mr9.mp4', fps=30.0, W=720, H=1280, Ta=5.02, Tv=4.2, onset=5.15, pause=0.37,
                 bed='music/bed_b5C5.mp3', gm=0.165, cap_y=0.75, rm=(4.2, 5.15), voice='C5'),
}
# hook voice: (take file, first word index, last word index) resolved from the Scribe words
ADS = {
 'C1H1': dict(par='video52', take='C1_t2', s=0.00, e=6.32, head='SAMMA INNEHÅLL I ALLA TRE'),
 'C1H2': dict(par='video52', take='C1_t2', s=6.80, e=11.60, head='UNDER GUMMILISTEN'),
 'C1H3': dict(par='video52', take='C1_t2', s=12.16, e=18.56, head='KÖP INTE NY MASKIN ÄN'),
 'C2H1': dict(par='video22', take='C2_t1', s=0.204, e=8.16, head='SAMMA BLEKMEDEL'),
 'C2H2': dict(par='video22', take='C2_t1', s=8.22, e=16.00, head='ETT HALVÅRS BELÄGGNING'),
 'C2H3': dict(par='video22', take='C2_t1', s=16.14, e=26.32, head='LUKTAR HANDDUKEN HUND?'),
 'C3H1': dict(par='b6c4', take='C3_t2', s=0.00, e=9.48, head='BARA BLEKMEDEL'),
 'C3H2': dict(par='b6c4', take='C3_t2', s=9.68, e=16.88, head='DRA UNDAN GUMMILISTEN'),
 'C3H3': dict(par='b6c4', take='C3_t2', s=16.96, e=22.08, head='9 AV 10 HEM MED HUND'),
 'C4H1': dict(par='video39', take='C4_t1', s=0.204, e=3.52, head='”DEN SER BARA REN UT”'),
 'C4H2': dict(par='video39', take='C4_t2', s=3.733, e=8.64, head='MASKINRENGÖRARE VARJE MÅNAD'),
 'C4H3': dict(par='video39', take='C4_t2', s=8.827, e=13.12, head='TVÅ HUNDAR. ”REN” MASKIN.'),
 'C5H1': dict(par='mr9', take='C5_t2', s=0.00, e=5.041, head='3 ORD ATT LETA EFTER'),
 'C5H2': dict(par='mr9', take='C5_t2', s=9.24, e=13.72, head='FÄLLER HUNDEN?'),
 'C5H3': dict(par='mr9', take='C5_t2', s=17.387, e=24.16, head='DJURHÅR ÄR PROTEIN'),
}
LEAD = 0.10
def timing(ad):
    a = ADS[ad]; p = PAR[a['par']]
    V = a['e'] - a['s']
    O = LEAD + V + p['pause']            # output time of the parent's next-line onset
    Ao = p['Ta'] - p['onset'] + O        # output time where parent audio starts (at parent Ta)
    Vo = p['Tv'] - p['onset'] + O        # output time where parent video starts (at parent Tv)
    return dict(V=V, O=O, Ao=Ao, Vo=Vo, shift=O - p['onset'])  # parent time + shift = output time
REL = '/tmp/claude-0/s/088234394265/scratchpad/iter/rel/'
# shots per ad: (source, in, out) in source seconds; durations are fitted to Vo by a common speed factor
SHOTS = {
 'C1H1': [('video65', 190.07, 192.94), ('video60', 125.93, 127.35), ('video65', 252.64, 254.24)],
 'C1H2': [('video65', 117.21, 119.19), ('video65', 121.80, 124.53)],
 'C1H3': [('video59', 96.77, 100.01), ('video59', 89.31, 92.63)],
 'C2H1': [('video57', 105.48, 106.95), ('video55', 110.22, 112.42), ('video55', 113.95, 115.78), ('video59', 114.66, 115.86), ('video11', 119.52, 120.62)],
 'C2H2': [('video61', 6.39, 11.00), ('video55', 99.05, 101.45), ('video60', 52.61, 54.55)],
 'C2H3': [('video55', 23.42, 26.12), ('video60', 20.97, 22.59), ('video57', 22.85, 23.75), ('video60', 7.57, 9.15), ('video64', 4.97, 5.66), ('video64', 5.76, 6.50), ('video64', 6.60, 7.92)],
 'C3H1': [('video65', 248.13, 250.83), ('video60', 121.85, 122.55), ('video57', 126.92, 128.42), ('video57', 131.55, 133.18), ('video57', 133.28, 135.45)],
 'C3H2': [('video60', 37.53, 38.43), ('video60', 4.73, 6.59), ('video62', 0.55, 5.04)],
 'C3H3': [('video57', 57.82, 59.32), ('video55', 77.85, 79.45), ('video60', 42.65, 44.15), ('video57', 51.35, 52.65)],
 'C4H1': [('video64', 1.18, 2.87), ('video64', 2.97, 3.91)],
 'C4H2': [('video60', 128.21, 130.03), ('video55', 56.06, 56.64), ('video57', 88.35, 90.02)],
 'C4H3': [('video67', 0.0, 0.85), ('video60', 141.79, 142.33), ('video65', 77.04, 79.45)],
 'C5H1': [('video11', 163.72, 168.62)],
 'C5H2': [('video59', 196.20, 198.02), ('video57', 408.48, 409.45), ('video55', 240.0, 241.85)],
 'C5H3': [('video65', 205.59, 206.78), ('video60', 143.65, 147.07), ('video65', 239.41, 244.36)],
}
def fit(ad):
    """returns list of (src, in, out, speed) whose output durations sum to Vo (trim the last shot if too long)"""
    Vo = timing(ad)['Vo']; sh = SHOTS[ad]; tot = sum(b - a for _, a, b in sh)
    if tot >= Vo:
        out = []; acc = 0
        for s, a, b in sh:
            d = min(b - a, Vo - acc)
            if d <= 0.05: break
            out.append((s, a, a + d, 1.0)); acc += d
        return out
    sp = tot / Vo
    return [(s, a, b, sp) for s, a, b in sh]

# burned-in text to remove per source: ('pill', y_centre) = white caption pills found per frame in a band;
# ('rect', x0, y0, x1, y1) = fixed rectangle for the whole shot (fractions of the frame)
TEXT = {
 'video65': [('pill', 0.64)], 'video59': [('pill', 0.62)], 'video57': [('pill', 0.66)], 'video55': [('pill', 0.66)],
 'video60': [('pill', 0.73), ('pill', 0.80), ('pill', 0.22)], 'video61': [('rect', 0.02, 0.57, 0.99, 0.81)],
 'video62': [('rect', 0.03, 0.20, 0.97, 0.30)], 'video64': [('rect', 0.02, 0.16, 0.98, 0.27), ('outline', 0.63)],
 'video67': [('rect', 0.05, 0.44, 0.95, 0.56)], 'video56': [('static', 0.71)], 'video11': [],
}
EXTRA = {('video65',117.21):[('rect',0.0,0.0,1.0,0.06)],
         ('video65',248.13):[('rect',0.19,0.60,0.84,0.674,28,64)]}  # pill next to white bottles, not found by brightness  # CapCut watermark (it moves along the top edge)
# shots shown as a crop of the source (x0,y0,x1,y1 as fractions): video61's big English text box sits under the gunk
CROP = {('video61',6.39):(196/720,0.0,604/720,725/1280)}

# hand-picked caption chunks (1-3 words) for each opening
CHUNKS = {
 'C1H1': 'De tre stora|märkenas|maskinrengörare|bygger på|samma billiga ämne|och det rår|inte på hundlukt',
 'C1H2': 'Det här satt|under gummilisten|i en tvättmaskin|som fick|maskinrengöring|varje månad',
 'C1H3': 'Innan du köper|en ny tvättmaskin|för att tvätten|luktar hund|felet sitter|nästan aldrig|i maskinen',
 'C2H1': 'Hon köpte en|ny maskinrengörare|varje månad|Alla var samma|syreblekmedel|och det rår|inte på hundhår',
 'C2H2': 'Det här är|ett halvårs|beläggning|i en tvättmaskin|som fick|maskinrengöring|varje månad|Jag fick bort|det på trettio|sekunder',
 'C2H3': 'Luktar handdukarna|blöt hund|dagen efter tvätten|fast du kör|maskinrengöring|varje månad?|Ägaren till|den här maskinen|hade exakt|samma problem',
 'C3H1': 'Nästan varje|maskinrengöring|i butiken|är syreblekmedel|Det tar tvål|och kalk|men inte hundhår|och därför sitter|det här kvar|i din maskin',
 'C3H2': 'Dra undan|gummilisten|på din tvättmaskin|i kväll|Ser det ut|så här under|sitter lukten|i maskinen|och inte|i kläderna',
 'C3H3': 'Nio av tio|tvättmaskiner|jag öppnar|i hem|med hund|ser ut|så här|under gummilisten',
 'C4H1': 'Reparatören|sa att|vår tvättmaskin|bara såg|ren ut',
 'C4H2': 'Vi körde|maskinrengörare|från butiken|varje månad|och maskinen|såg ren ut',
 'C4H3': 'Vi har|två hundar|och vår|tvättmaskin|såg helt|ren ut',
 'C5H1': 'Fråga en kemist|vad som bryter|ner djurhår|och hundfett|så får du|tre ord',
 'C5H2': 'Fäller din hund?|Då behöver|din maskinrengörare|de här tre',
 'C5H3': 'Djurhår är protein|och därför|biter inte|vanliga maskinrengörare|Det som biter|heter',
}
