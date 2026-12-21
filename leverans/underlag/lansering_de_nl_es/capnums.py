#!/usr/bin/env python3
"""Show percentages, money and larger counts as digits in words_global.json. usage: numbers.py LANG words_global.json"""
import json, re, sys
RULES = {
 "de": [(["neunundneunzig","prozent"],"99 %"),(["fünfzig","prozent"],"50 %"),(["vierzig","prozent"],"40 %"),(["zwanzig","prozent"],"20 %"),
        (["achtzig","prozent"],"80 %"),(["fünfzehntausend"],"15.000"),(["fünfzehn","tausend"],"15.000"),(["tausend"],"1.000"),
        (["dreißig"],"30"),(["neunzehn"],"19"),(["zweihundert"],"200"),(["sechzig"],"60")],
 "nl": [(["negenennegentig","procent"],"99 %"),(["vijftig","procent"],"50 %"),(["veertig","procent"],"40 %"),(["twintig","procent"],"20 %"),
        (["tachtig","procent"],"80 %"),(["vijftienduizend"],"15.000"),(["vijftien","duizend"],"15.000"),(["duizend"],"1.000"),
        (["dertig"],"30"),(["negentien"],"19"),(["tweehonderd"],"200"),(["zestig"],"60")],
 "es": [(["noventa","y","nueve","por","ciento"],"99 %"),(["cincuenta","por","ciento"],"50 %"),(["cuarenta","por","ciento"],"40 %"),
        (["veinte","por","ciento"],"20 %"),(["ochenta","por","ciento"],"80 %"),(["quince","mil"],"15.000"),(["mil"],"1.000"),
        (["treinta"],"30"),(["diecinueve"],"19"),(["doscientos"],"200"),(["sesenta"],"60")],
}
UNITS = {"de": {"tage","tagen","jahre","jahren","kunden","sekunden"}, "nl": {"dagen","jaar","klanten","seconden"},
         "es": {"días","años","clientes","segundos"}}
def norm(w): return re.sub(r"[^\w-]", "", w).lower()
lang, path = sys.argv[1], sys.argv[2]
Wd = json.load(open(path, encoding="utf-8")); out, i = [], 0
while i < len(Wd):
    hit = None
    for seq, rep in RULES[lang]:
        n = len(seq)
        if i + n <= len(Wd) and [norm(w["w"]) for w in Wd[i:i+n]] == seq and len({w["sent"] for w in Wd[i:i+n]}) == 1:
            hit = (n, rep); break
    if hit:
        n, rep = hit; tail = re.sub(r"^.*?([.,:;!?]*)$", r"\1", Wd[i+n-1]["w"])
        out.append({"w": rep + tail, "start": Wd[i]["start"], "end": Wd[i+n-1]["end"], "sent": Wd[i]["sent"], "num": True}); i += n
    else: out.append(dict(Wd[i])); i += 1
res = []
for w in out:
    if res and res[-1].get("num") and not re.search(r"[.,:;!?]$", res[-1]["w"]) and norm(w["w"]) in UNITS[lang] and w["sent"] == res[-1]["sent"]:
        res[-1]["w"] += " " + w["w"]; res[-1]["end"] = w["end"]; res[-1].pop("num")
    else: res.append(w)
for w in res: w.pop("num", None)
json.dump(res, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(path, len(Wd), "->", len(res), [w["w"] for w in res if re.search(r"\d", w["w"])])
