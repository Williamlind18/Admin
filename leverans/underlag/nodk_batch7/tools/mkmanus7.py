"""Manus files for NO/DK batch 7: every sentence with the Swedish sentence it replaces, plus the ad's gate line.
usage: mkmanus7.py  -> deliver/{no,da}/manus/C<n>_<tag>.txt"""
import json, os
W7 = "/tmp/claude-0/s/088234394265/scratchpad/nodk7"; os.chdir(W7)
ORDER = ["CP", "C1H1", "C1H2", "C1H3", "C2H1", "C2H2", "C2H3", "C3H1", "C3H2", "C3H3", "C4H1", "C4H2", "C4H3", "C5H1", "C5H2"]
SVF = {"C1": "leverans/batch10/C1_I1-b8.1C2_danny/nb10_C1_H{h}_I1-b8.1C2_sv.mp4",
       "C2": "leverans/batch10/C2_I4-b4C2_teknikern/nb10_C2_H{h}_I4-b4C2_sv.mp4",
       "C3": "leverans/batch10/C3_I1-b6C4H1_gummilisten/nb10_C3_H{h}_I1-b6C4H1_sv.mp4",
       "C4": "leverans/batch10/C4_I1-b5C6_det-har-kom-ut/nb10_C4_H{h}_I1-b5C6_sv.mp4",
       "C5": "leverans/batch10/C5_I2-b5C5_enzymer/nb10_C5_H{h}_I2-b5C5_sv.mp4"}
DESC = {"C1": "teknikern Danny (iteration av b8.1 C2, video52)", "C2": "teknikern (iteration av b4 C2, video22)",
        "C3": "gummilisten (iteration av b6 C4 H1)", "C4": "det här kom ut (iteration av b5 C6, video39)",
        "C5": "tre enzymer (iteration av b5 C5, Maskinrent 9)"}
PAR = {"no": {"C1": "leverans/norge_batch6/Nordvask NO batch 6 - C4.mp4", "C2": "leverans/norge_batch2/Norrtvätt NO batch 2 - C1.mp4",
              "C3": "leverans/norge_batch2/Norrtvätt NO batch 2 - C2.mp4", "C4": "leverans/norge_batch2/Norrtvätt NO batch 2 - C7.mp4",
              "C5": "leverans/norge_batch2/Norrtvätt NO batch 2 - C6.mp4"},
       "da": {"C1": "leverans/danmark_batch6/Nordvask DK batch 6 - C4.mp4", "C2": "leverans/danmark_batch2/Nordvask DK batch 2 - C1.mp4",
              "C3": "leverans/danmark_batch2/Nordvask DK batch 2 - C2.mp4", "C4": "leverans/danmark_batch2/Nordvask DK batch 2 - C7.mp4",
              "C5": "leverans/danmark_batch2/Nordvask DK batch 2 - C6.mp4"}}
VOICE = {("no", "m"): '"Norsk äldre man 55-60 år" (iWsqLB1KXhKYZqry79ma)', ("no", "f"): '"medelålders kvinna - NO" (wmWNq8zv8Au6slnVf0MZ)',
         ("da", "m"): '"dansk man 40-50 år" (Fc1E2eP0cRA7NC70Jdgt)', ("da", "f"): '"dansk kvinna 40-50 år" (B1bvPObPV34zuzdnfbgb)'}
SEX = {"CP": "m", "C1": "m", "C2": "m", "C3": "m", "C4": "f", "C5": "f"}
hooks = json.load(open("scripts/hooks.json"))
gates = {tuple(l.split(":")[0].split()): l.split(": ", 1)[1].strip() for l in open("gates.txt") if ":" in l}
NAME = {"no": "Nordvask NO batch 7", "da": "Nordvask DK batch 7"}
LANGN = {"no": "norsk", "da": "dansk"}
for L in ("no", "da"):
    os.makedirs(f"deliver/{L}/manus", exist_ok=True)
    for n, K in enumerate(ORDER, 1):
        sv = [l.rstrip("\n").split("\t")[3] for l in open(f"ref/{K}.txt") if l.strip()]
        if K == "CP":
            tx = [l.strip() for l in open(f"scripts/{L}/CP.txt") if l.strip()]
            tag, meta = "v65cooper", "b9.1 C5 – video65, morfar Cooper"
            src = "leverans/norrtvatt_video65_morfar_cooper_sv.mp4 @ claude/focused-hamilton-930j6d"
            pic = "Bild: textfria video65 (leverans/underlag/textfri/textfri_61_video65_cooper.mp4) med skyltarna gjorda om på " + LANGN[L]
            sex = SEX["CP"]
        else:
            C, h = K[:2], int(K[3])
            hk = hooks[C][L][h - 1]
            body = [l.strip() for l in open(f"scripts/{L}/{C}_body.txt") if l.strip()]
            nh = len(sv) - len(body)
            # the hook is one or two sentences, read as one line of the plan
            tx = [hk] + body if nh == 1 else None
            if tx is None:
                raise SystemExit((K, L, len(sv), len(body)))
            tag, meta = f"b10{C}H{h}", f"b10 {C} H{h} – nb10 {C} H{h}, {DESC[C]}"
            src = SVF[C].format(h=h) + " @ claude/funny-rubin-truuco"
            pic = (f"Bild: den svenska öppningen med rubriken på {LANGN[L]} ({hooks[C]['head_' + L][h - 1]}), sedan den {LANGN[L]}a "
                   f"moderannonsen ({PAR[L][C]} @ claude/funny-rubin-truuco) från samma ställe som i den svenska.")
            sex = SEX[C]
        assert len(tx) == len(sv), (K, L, len(tx), len(sv))
        out = [f"{NAME[L]} - C{n}: {meta}, {LANGN[L]} version",
               f"Svensk källa: {src}",
               pic,
               f"Röst: {VOICE[(L, sex)]}, ElevenLabs eleven_v4, språkkod {L}, en tagning per stycke.",
               f"Flödesspärr (check_vo_flow.py): {gates[(L, K)]}",
               "Varje mening: översättningen, och under den den svenska meningen den ersätter.", ""]
        for i, (a, b) in enumerate(zip(tx, sv), 1):
            out += [f"{i:2d}. {a}", f"    (sv: {b})"]
        open(f"deliver/{L}/manus/C{n}_{tag}.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
        print(L, f"C{n}", K, len(tx), gates[(L, K)][:60])
