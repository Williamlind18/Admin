"""deliver.py LANG KEY [...]: move out/LANG/scandiwash_* into the repo and write the script file (translation + Swedish line)."""
import os, shutil, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = "/home/user/Admin/leverans"
NAME = {"de": "Deutsch", "nl": "Nederlands", "es": "Español"}
lang = sys.argv[1]
for key in sys.argv[2:]:
    k2 = f"{key[:2]}-{key[2:]}"; n = f"scandiwash_{lang}_{k2}"
    d = f"{R}/lansering_{lang}"; os.makedirs(f"{d}/manus", exist_ok=True)
    for ext in ("mp4", "srt"):
        src = f"{W}/out/{lang}/{n}.{ext}"
        if os.path.exists(src): shutil.move(src, f"{d}/{n}.{ext}")
    L = [l.strip() for l in open(f"{W}/scripts/{lang}/{key}.txt", encoding="utf-8") if l.strip()]
    ref = [l.rstrip("\n").split("\t") for l in open(f"{W}/ref/{key}.txt", encoding="utf-8") if l.strip()]
    out = [f"# ScandiWash MachineClean – {k2} – {NAME[lang]}",
           f"# Varje mening på {NAME[lang].lower()} med den svenska meningen under (samma ordning som den svenska .srt-filen).", ""]
    for i, (t, r) in enumerate(zip(L, ref), 1):
        out += [f"{i}. {t}", f"   (sv {float(r[1]):.1f} s) {r[3]}", ""]
    open(f"{d}/manus/manus_{k2}_{lang}.txt", "w", encoding="utf-8").write("\n".join(out))
    print(n, os.path.exists(f"{d}/{n}.mp4"))
