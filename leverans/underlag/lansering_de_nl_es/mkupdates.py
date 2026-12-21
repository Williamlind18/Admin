#!/usr/bin/env python3
"""mkupdates.py KEYS... --nodes id,id,...  -> prints the update list for creative_update_flow_nodes and saves nodes.json"""
import json, sys, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]; i = args.index("--nodes"); keys = args[:i]; pool = args[i + 1].split(",")
langs = ["de", "nl", "es"]
if "--langs" in args: langs = args[args.index("--langs") + 1].split(",")
V = json.load(open(f"{W}/voices.json")); P = json.load(open(f"{W}/paras.json"))
nodes = json.load(open(f"{W}/nodes.json")) if os.path.exists(f"{W}/nodes.json") else {}
ups = []
for k in keys:
    for g in langs:
        L = [l.strip() for l in open(f"{W}/scripts/{g}/{k}.txt", encoding="utf-8") if l.strip()]
        for gi, ids in enumerate(P[k], 1):
            lab = f"{g} {k} G{gi:02d}"
            nid = nodes.get(lab) or pool.pop(0)
            nodes[lab] = nid
            ups.append({"node_id": nid, "label": lab, "prompt": " ".join(L[x] for x in ids),
                        "model_parameters": {"voice_id": V[V["ad"][k]][g], "language_code": g, "output_format": "mp3_44100_128"}})
json.dump(nodes, open(f"{W}/nodes.json", "w"), indent=0)
json.dump(ups, open(f"{W}/last_updates.json", "w"), ensure_ascii=False)
print(json.dumps(ups, ensure_ascii=False))
print("UNUSED", ",".join(pool), file=sys.stderr)
