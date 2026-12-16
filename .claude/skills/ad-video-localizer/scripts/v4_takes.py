#!/usr/bin/env python3
"""Cut eleven_v4 paragraph takes into sentence clips with v4's own word timings, and write fused.json.

eleven_v4 returns per-word start/end times for every take (`media[].words` in
creative_get_flow_run_status). They are the real timings of the take, so the cuts land exactly
between sentences and the captions follow the voice without the word-by-word reference take
(iso.mp3, ~1.2 credits per character) or the three-method alignment. Video 73 (5 minutes, 80
sentences in 12 takes) saved ~5 800 credits this way.

Save the status result(s) as JSON files (a large result is saved to a file by the harness anyway),
then:
  v4_takes.py SENT_DIR STATUS.json [STATUS2.json ...] [--ids 1-80]
Each take is matched to its sentences by text (the take's prompt = the NN.txt lines in a row),
downloaded to SENT_DIR/takes/, cut at the middle of the silence between the last word of one
sentence and the first word of the next, and written as NN.mp3. fused.json gets the words
(relative to each clip), the speech bounds, the long internal pauses (> 0.30 s, which
build_voiceover.py shortens to 0.22 s) and the effective duration, in the format align_words.py
writes, so plan_timeline.py, build_voiceover.py and the caption scripts work unchanged.
Don't run tighten_pauses.py or align_words.py afterwards: they would shift the clips.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ffmpeg_exe  # noqa: E402

KEEP, MAXP = 0.22, 0.30


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def media_items(paths):
    out = []
    for p in paths:
        d = json.load(open(p, encoding="utf-8"))
        for m in d.get("media", []):
            if m.get("kind") == "audio" and m.get("words"):
                out.append(m)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sent_dir")
    ap.add_argument("status", nargs="+")
    a = ap.parse_args()
    D = a.sent_dir
    texts = {int(os.path.basename(p)[:2]): norm(open(p, encoding="utf-8").read())
             for p in glob.glob(os.path.join(D, "[0-9][0-9].txt"))}
    ids = sorted(texts)
    os.makedirs(os.path.join(D, "takes"), exist_ok=True)
    fp = os.path.join(D, "fused.json")
    fused = json.load(open(fp, encoding="utf-8")) if os.path.exists(fp) else {"lang": "sv", "sentences": []}
    have = {s["id"]: s for s in fused["sentences"]}
    for m in media_items(a.status):
        prompt = norm(m.get("prompt", ""))
        # the sentences this take reads: a run of NN.txt lines that together are the prompt
        run = None
        for k, i in enumerate(ids):
            if prompt.startswith(texts[i]):
                acc, j = [], k
                while j < len(ids) and len(" ".join(acc)) < len(prompt):
                    acc.append(texts[ids[j]])
                    j += 1
                if " ".join(acc) == prompt:
                    run = ids[k:j]
                    break
        if not run:
            print(f"skip: no sentence run matches the take {prompt[:60]!r}")
            continue
        words = [w for w in m["words"] if w.get("type", "word") == "word"]
        counts = [len(texts[i].split()) for i in run]
        if sum(counts) != len(words):
            raise SystemExit(f"take {run[0]}-{run[-1]}: {len(words)} words from v4 but {sum(counts)} in the text")
        take = os.path.join(D, "takes", f"{m['generation_id']}.mp3")
        if not os.path.exists(take):
            subprocess.run(["curl", "-sS", "-o", take, m["url"]], check=True)
        groups, k = [], 0
        for c in counts:
            groups.append(words[k:k + c])
            k += c
        cuts = [0.0]
        for g0, g1 in zip(groups[:-1], groups[1:]):
            cuts.append((g0[-1]["end"] + g1[0]["start"]) / 2)
        cuts.append(None)
        for n, (i, g) in enumerate(zip(run, groups)):
            c0, c1 = cuts[n], cuts[n + 1]
            out = os.path.join(D, f"{i:02d}.mp3")
            cmd = [ffmpeg_exe(), "-loglevel", "error", "-y", "-i", take, "-ss", f"{c0:.3f}"]
            if c1 is not None:
                cmd += ["-to", f"{c1:.3f}"]
            subprocess.run(cmd + ["-c:a", "libmp3lame", "-b:a", "192k", out], check=True)
            ws = [{"w": w["text"], "start": round(w["start"] - c0, 3), "end": round(w["end"] - c0, 3)} for w in g]
            pauses = [(ws[x]["end"], ws[x + 1]["start"]) for x in range(len(ws) - 1)
                      if ws[x + 1]["start"] - ws[x]["end"] > MAXP]
            b0, b1 = ws[0]["start"], ws[-1]["end"]
            dur = b1 - b0
            eff = dur - sum(max(0.0, (e - s) - KEEP) for s, e in pauses)
            have[i] = {"id": i, "text": texts[i], "bounds": [round(b0, 3), round(b1, 3)], "pauses": pauses,
                       "dur": round(dur, 3), "dur_eff": round(eff, 3), "methods": "v4", "spread": 0.0, "words": ws}
        print(f"take {run[0]:02d}-{run[-1]:02d}: {len(run)} sentences, cuts at "
              + ", ".join(f"{c:.2f}" for c in cuts[1:-1]))
    fused["sentences"] = [have[i] for i in sorted(have)]
    json.dump(fused, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    missing = [i for i in ids if i not in have]
    print(f"{len(have)} sentences in fused.json" + (f"; missing {missing}" if missing else ""))
    print(f"total effective speech: {sum(s['dur_eff'] for s in have.values()):.1f}s")


if __name__ == "__main__":
    main()
