#!/usr/bin/env python3
"""Move the batch 6 finals into the repo, write manus files and READMEs. usage: deliver6.py"""
import os, json, subprocess, shutil
N6 = "/tmp/claude-0/s/088234394265/scratchpad/nodk6"; R = "/home/user/Admin/leverans"
os.chdir(N6)
SRC = [l.rstrip("\n").split("\t") for l in open("sources.tsv") if l.strip()]
VO = json.load(open("voices.json"))
GATE = {}
for l in open("status/gates.txt"):
    lang, rest = l.split(" ", 1); key, g = rest.split(": ", 1); GATE[(lang, key)] = g.strip()
DESC = {"mr7tvatt": "Maskinrent 7, tvättomaten (video27)", "mr8knep": "Maskinrent 8, tvättknep (video35)",
        "v50": "video50 (Uproot 1:1)", "v52": "video52, teknikern Danny", "v51": "video51 (biofilmen)", "v58": "video58 (mannen som lagade maskiner)",
        "v57": "video57, Danny slutade", "v60": "video60", "v63": "video63, tre knep", "v61": "video61, tre medel", "v64": "video64",
        "v62": "video62, teknikern skrapar (text i bild)", "v59": "video59 (Uproot 1:1)", "v67": "video67", "v65": "video65 (Maskinrent video65)"}
VNAME = {"no": {"men": '"Norsk äldre man 55-60 år" (iWsqLB1KXhKYZqry79ma)', "women": '"medelålders kvinna - NO" (wmWNq8zv8Au6slnVf0MZ)'},
         "da": {"men": '"dansk man 40-50 år" (Fc1E2eP0cRA7NC70Jdgt)', "women": 'dansk kvinna 30-40 år (V0yHo4Uc035mmE6kOCLc)'}}
def dur(p):
    return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
for lang, dirn, brand in (("no", "norge_batch6", "Nordvask NO"), ("da", "danmark_batch6", "Nordvask DK")):
    D = f"{R}/{dirn}"; os.makedirs(f"{D}/manus", exist_ok=True); rows = []
    for c, key, meta, branch, path, manus in SRC:
        n = int(c[1:]); name = f"{brand} batch 6 - C{n}"
        for ext in (".mp4", ".srt"):
            s = f"out/{lang}/{name}{ext}"
            if os.path.exists(s): shutil.move(s, f"{D}/{name}{ext}")
        L = dur(f"{D}/{name}.mp4") if os.path.exists(f"{D}/{name}.mp4") else 0
        sv = [l.rstrip("\n").split("\t")[3] for l in open(f"work/{lang}/{key}/ref.txt", encoding="utf-8") if l.strip()]
        tr = [l.strip() for l in open(f"scripts/{lang}/{key}.txt", encoding="utf-8") if l.strip()]
        g = VO["ad"][key]; lng = "norsk" if lang == "no" else "dansk"
        out = [f"{name}: {meta} – {DESC[key]}, {lng} version", f"Svensk källa: {path}.mp4 @ {branch.replace('origin/', '')}",
               f"Röst: {VNAME[lang][g]}, ElevenLabs eleven_v4, språkkod {lang}, en tagning per stycke.",
               f"Flödesspärr (check_vo_flow.py): {GATE.get((lang, key), '?')}",
               "Varje mening: översättningen, och under den den svenska meningen den ersätter.", ""]
        for i, (a, b) in enumerate(zip(tr, sv), 1): out += [f"{i:2d}. {a}", f"    (sv: {b})"]
        open(f"{D}/manus/C{n:02d}_{key}.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
        rows.append(f"| `{name}.mp4` | {meta} | {DESC[key]} | `{path}.mp4` @ `{branch.replace('origin/', '')}` | {int(L // 60)}:{L % 60:04.1f} | "
                    f"{'man' if g == 'men' else 'kvinna'} | {GATE.get((lang, key), '?').split(' |')[0]}, max avvikelse {GATE.get((lang, key), '').split('max dev ')[-1]} |")
    open(f"{D}/_rows.md", "w", encoding="utf-8").write("\n".join(rows) + "\n")
    print(lang, "ok", len(rows))
# READMEs
head = open("readme6_head.md", encoding="utf-8").read(); tail = open("readme6_tail.md", encoding="utf-8").read()
for lang, dirn, brand in (("no", "norge_batch6", "Nordvask NO"), ("da", "danmark_batch6", "Nordvask DK")):
    D = f"{R}/{dirn}"
    if lang == "no":
        h = head.replace("{BRAND}", brand).replace("{LANGW}", "norsk").replace("{LANGW2}", "norska").replace("{CODE}", "no").replace(
            "{VOICES}", 'man "Norsk äldre man 55-60 år" `iWsqLB1KXhKYZqry79ma`, kvinna "medelålders kvinna - NO" `wmWNq8zv8Au6slnVf0MZ`.')
        t = tail.replace("{CARDS}", "Nordvask-kort och skyltar på norska (KJØP 2 FÅ 2 PÅ KJØPET, FRI FRAKT, 30 DAGERS PENGENE TILBAKE, KJØP NÅ). "
                         "Ingen domän på de norska slutkorten (ingen norsk domän är känd).")
    else:
        h = head.replace("{BRAND}", brand).replace("{LANGW}", "dansk").replace("{LANGW2}", "danska").replace("{CODE}", "da").replace(
            "{VOICES}", 'man "dansk man 40-50 år" `Fc1E2eP0cRA7NC70Jdgt`, kvinna "dansk kvinna 30-40 år" `V0yHo4Uc035mmE6kOCLc`.')
        t = tail.replace("{CARDS}", "Nordvask-kort och skyltar på danska (KØB 2 FÅ 2 GRATIS, FRI FRAGT, 30 DAGES PENGENE TILBAGE, KØB NU, "
                         "shopnordvask.dk). FRI FRAKT-texten i video51 är ändrad till FRI FRAGT.")
    rows = open(f"{D}/_rows.md", encoding="utf-8").read(); os.remove(f"{D}/_rows.md")
    open(f"{D}/README.md", "w", encoding="utf-8").write(h + rows + t)
print("readmes ok")
