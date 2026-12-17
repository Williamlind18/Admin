#!/usr/bin/env python3
"""Pin words to their picture inside the blocks that place_takes.py made.

place_takes.py slows each paragraph block's footage by ONE factor. Inside a long block a key word
can then drift away from what it names ("Läs etiketterna" before the labels peel, "pansar" over
the washing machine). Give anchors - a word of a take and the original time it belongs to - and
each block is split there: the footage between two anchors is slowed (or sped) so the original
moment lands on the word's start in the voice track. Block starts and ends do not move, so the
voice, captions and total length stay as they are. Put the anchor a little before a cut
(~0.1 s) when the word should come just after the cut. Factors outside 0.85-2.2 are flagged:
drop or move that anchor.

ANCHORS.json: [[take (1-based), word index in the take (0-based, tags excluded), orig time, "note"], ...]
Add "end" as a fifth item to pin the word's END instead of its start (e.g. the last word before a
laugh that place_takes.py --post-gap made room for).
Run after place_takes.py, before retime_compose.py (and before any mix that maps original times
through timemap.json). Safe to run again: the block map is kept in WORK/timemap_blocks.json.

Usage: anchor_blocks.py WORK ANCHORS.json
"""
import json
import shutil
import sys


def main():
    W, anchors = sys.argv[1], json.load(open(sys.argv[2]))
    paras = json.load(open(f"{W}/paras.json"))
    if len(json.load(open(f"{W}/timemap.json"))["segments"]) == len(paras):    # fresh from place_takes.py
        shutil.copy(f"{W}/timemap.json", f"{W}/timemap_blocks.json")
    tm = json.load(open(f"{W}/timemap_blocks.json"))
    words = json.load(open(f"{W}/words_global.json"))
    segs = []
    for k, s in enumerate(tm["segments"]):
        ids = set(paras[k]["ids"])
        tw = [w for w in words if w["sent"] in ids]
        pts = [(s["o0"], s["n0"])]
        for a in sorted((a for a in anchors if a[0] == k + 1), key=lambda a: a[2]):
            w = tw[a[1]]
            if not s["o0"] < a[2] < s["o1"]:
                raise SystemExit(f"P{k + 1:02d}: anchor {a[2]} is outside the block {s['o0']}-{s['o1']}")
            key = "end" if len(a) > 4 and a[4] == "end" else "start"
            pts.append((a[2], w[key]))
            print(f"P{k + 1:02d} '{w['w']}' ({key}) -> orig {a[2]:.2f} (voice {w[key]:.2f})")
        pts.append((s["o1"], s["n0"] + (s["o1"] - s["o0"]) * s["factor"]))
        for (oa, na), (ob, nb) in zip(pts, pts[1:]):
            f = (nb - na) / (ob - oa)
            flag = "" if 0.85 <= f <= 2.2 else "   <-- check"
            if len(pts) > 2:
                print(f"    {oa:7.2f}-{ob:7.2f}  x{f:.3f}{flag}")
            segs.append({"o0": round(oa, 3), "o1": round(ob, 3), "n0": round(na, 3), "factor": round(f, 4)})
    tm["segments"] = segs
    json.dump(tm, open(f"{W}/timemap.json", "w"), indent=1)


if __name__ == "__main__":
    main()
