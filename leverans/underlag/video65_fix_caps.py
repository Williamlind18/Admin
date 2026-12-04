"""captions.ass -> captions_final.ass: like the original, no burned captions while the chat bubbles (which carry the
words) or the offer pills and price are on screen; the 30-day caption starts when the badge shot begins."""
import re
DROP = {386, 387, 388, 389, 416, 417, 418, 419, 420, 421}   # 1-based Dialogue numbers
RETIME = {422: ("0:05:56.60", "0:05:57.10"), 423: ("0:05:57.10", None)}
out, n = [], 0
for line in open("captions.ass", encoding="utf-8"):
    if line.startswith("Dialogue"):
        n += 1
        if n in DROP:
            continue
        if n in RETIME:
            p = line.split(",", 3)
            st, en = RETIME[n]
            p[1] = st
            if en:
                p[2] = en
            line = ",".join(p)
    out.append(line)
open("captions_final.ass", "w", encoding="utf-8").writelines(out)
print(n, "events in,", sum(l.startswith("Dialogue") for l in out), "out")
