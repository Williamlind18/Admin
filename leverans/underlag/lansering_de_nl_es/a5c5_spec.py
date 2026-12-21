"""Write rl/ov/A5C5/spec.json for LANG(s) from the Swedish overlay spans; the card switches follow the voice.
usage: spec.py LANG ...   (needs work/LANG/A5C5/sent/plan.json)"""
import json, os, sys, shutil
W = "/tmp/claude-0/s/088234394265/scratchpad/launch"
sp = f"{W}/rl/ov/A5C5/spec.json"; os.makedirs(os.path.dirname(sp), exist_ok=True)
spec = json.load(open(sp)) if os.path.exists(sp) else {"items": []}
FIX = [("nasa_low", 192.40, 194.50), ("nasa_a", 192.40, 192.90), ("nasa_b", 192.90, 193.45), ("nasa_c", 193.45, 193.95), ("nasa_d", 193.95, 194.50),
       ("amy", 237.67, 239.47), ("pro", 248.20, 250.93), ("lip", 265.20, 268.40),
       ("sms1", 345.03, 345.77), ("sms2", 345.77, 348.03), ("card_prod", 362.83, 367.80)]
for L in sys.argv[1:]:
    P = json.load(open(f"{W}/work/{L}/A5C5/sent/plan.json"))["items"]
    yrs, bar, end = P[82]["start"] - 0.12, P[83]["start"] - 0.12, min(395.70, P[84]["start"] - 0.05)
    items = FIX + [("card_offer", 383.23, yrs), ("card_years", yrs, bar), ("bar_30", bar, end), ("endcard33", end, 400.0)]
    d = f"{W}/rl/ov/A5C5/{L}"; os.makedirs(d, exist_ok=True)
    spec["items"] = [i for i in spec["items"] if not i["name"].startswith(L + "_")]
    for n, a, b in items:
        shutil.copy(f"{W}/a5c5/ov/{L}/{n}.png", f"{d}/{n}.png")
        spec["items"].append({"kind": "png", "name": f"{L}_{n}", "file": f"ov/A5C5/{L}/{n}.png", "t0": round(a, 3), "t1": round(b, 3)})
    print(L, "offer", 383.23, "years", round(yrs, 2), "bar", round(bar, 2), "end", round(end, 2))
json.dump(spec, open(sp, "w"), indent=1)
