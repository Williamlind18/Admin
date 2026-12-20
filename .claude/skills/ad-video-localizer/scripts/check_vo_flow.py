#!/usr/bin/env python3
"""Flow and timing gate for a voice track planned on a reference version (NO/DK/new markets from the Swedish ad).

The user's rule (2026-12-20): the voice must flow from start to finish with no stutter, and every line must be timed
to what is shown, using the Swedish video as the template. Run this after plan_on_reference.py (or plan_timeline.py)
and BEFORE build_voiceover.py / rendering. A non-zero exit means: do not render, fix the script or the take.

Checks, per sentence i (1:1 with the reference sentence i):
  overlap   sentence i+1 starts before sentence i ends (build_voiceover sums them: two voices at once)  -> FAIL
  dev       |start_i - reference start_i| > --max-dev (default 0.5 s): the line is not on its picture   -> FAIL
  gap       pause after sentence i > max(--gap-max, reference pause + --gap-slack): the voice stops and
            starts again ("hackar")                                                                  -> FAIL
  tempo     > --tmax (default 1.08)                                                                  -> FAIL
  jump      tempo differs from the previous sentence by more than --jump (default 0.03): audible speed change -> FAIL
  end       the voice ends after the video                                                           -> FAIL

usage: check_vo_flow.py SENT_DIR REF_TXT [--video-duration D] [--max-dev 0.5] [--gap-max 0.5] [--gap-slack 0.25]
REF_TXT: idx<TAB>start<TAB>end<TAB>text per reference sentence (same format as plan_on_reference.py).
"""
import argparse
import json
import os
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sent_dir")
    ap.add_argument("ref_txt")
    ap.add_argument("--video-duration", type=float, default=None)
    ap.add_argument("--max-dev", type=float, default=0.5)
    ap.add_argument("--mean-dev", type=float, default=0.25)
    ap.add_argument("--gap-max", type=float, default=0.5)
    ap.add_argument("--gap-slack", type=float, default=0.25)
    ap.add_argument("--tmax", type=float, default=1.08)
    ap.add_argument("--jump", type=float, default=0.03)
    ap.add_argument("--label", default="")
    a = ap.parse_args()

    plan = json.load(open(os.path.join(a.sent_dir, "plan.json")))
    items = plan["items"] if isinstance(plan, dict) else plan
    items = sorted(items, key=lambda it: it["start"])
    ref = []
    for line in open(a.ref_txt, encoding="utf-8"):
        if line.strip():
            p = line.rstrip("\n").split("\t")
            ref.append((float(p[1]), float(p[2]), p[3] if len(p) > 3 else ""))
    dur = a.video_duration or (plan.get("video_duration") if isinstance(plan, dict) else None)

    errs, devs = [], []
    same_count = len(ref) == len(items)
    for i, it in enumerate(items):
        if it["tempo"] > a.tmax + 1e-6:
            errs.append(f"s{i:02d} tempo {it['tempo']:.3f} > {a.tmax}")
        if i and abs(it["tempo"] - items[i - 1]["tempo"]) > a.jump:
            errs.append(f"s{i:02d} tempo jump {items[i - 1]['tempo']:.3f} -> {it['tempo']:.3f}")
        if same_count:
            dv = it["start"] - ref[i][0]
            devs.append(abs(dv))
            if abs(dv) > a.max_dev:
                errs.append(f"s{i:02d} {dv:+.2f} s from the reference start ({ref[i][2][:50]})")
        if i + 1 < len(items):
            gap = items[i + 1]["start"] - it["end"]
            if gap < -0.01:
                errs.append(f"s{i:02d}/s{i + 1:02d} OVERLAP {-gap:.2f} s (two sentences at once)")
            else:
                rgap = ref[i + 1][0] - ref[i][1] if same_count and i + 1 < len(ref) else 0.0
                allowed = max(a.gap_max, rgap + a.gap_slack)
                if gap > allowed:
                    errs.append(f"s{i:02d} pause {gap:.2f} s (reference {rgap:.2f} s, allowed {allowed:.2f})")
    if dur and items[-1]["end"] > dur + 0.01:
        errs.append(f"voice ends {items[-1]['end']:.2f} after the video {dur:.2f}")
    if not same_count:
        errs.append(f"{len(items)} planned sentences vs {len(ref)} reference sentences: not 1:1")
    if devs and sum(devs) / len(devs) > a.mean_dev:
        errs.append(f"mean deviation {sum(devs) / len(devs):.2f} s > {a.mean_dev}")

    tag = a.label or a.sent_dir
    md = max(devs) if devs else 0.0
    errs.sort(key=lambda e: 0 if "OVERLAP" in e else 1 if "reference start" in e else 2)
    n_ov = sum("OVERLAP" in e for e in errs)
    n_dev = sum("reference start" in e for e in errs)
    n_gap = sum(" pause " in e for e in errs)
    n_jump = sum("tempo jump" in e for e in errs)
    print(f"{tag}: {'OK' if not errs else 'FAIL'} | overlap {n_ov} | off picture {n_dev} | long pauses {n_gap} | "
          f"tempo jumps {n_jump} | max dev {md:.2f} s")
    for e in errs[:40]:
        print("  " + e)
    if len(errs) > 40:
        print(f"  ... {len(errs) - 40} more")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
