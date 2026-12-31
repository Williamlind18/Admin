"""Frame alignment of cleaned chunks against their parent, by exact frame number (select=eq(n,..)), outside the caption band.
For each chunk: first and last frame vs parent frames A-1, A, A+1 (and B-2, B-1, B). Best offset should be 0.
usage: chkchunk.py L C [A ...]"""
import glob, json, os, re, subprocess, sys
import numpy as np
W7 = "/tmp/claude-0/s/088234394265/scratchpad/nodk7"; os.chdir(W7)
L, C = sys.argv[1], sys.argv[2]
o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json",
                               f"par/{L}_{C}.mp4"], capture_output=True, text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]


def frame(p, n):
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vf", f"select=eq(n\\,{n})", "-vsync", "0", "-frames:v", "1",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(H, W, 3)[: int(0.55 * H)].astype(np.int16)


files = sorted(glob.glob(f"clean/{L}_{C}/c*.mp4"))
files = [f for f in files if re.search(r"c\d{6}\.mp4$", f)]
if len(sys.argv) > 3: files = [f"clean/{L}_{C}/c{int(a):06d}.mp4" for a in sys.argv[3:]]
for f in files:
    A = int(re.search(r"c(\d{6})", f).group(1))
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                            "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    res = []
    for k in (0, n - 1):
        c = frame(f, k)
        d = [np.abs(c - frame(f"par/{L}_{C}.mp4", A + k + s)).mean() for s in (-1, 0, 1)]
        res.append("/".join(f"{x:.1f}" for x in d))
    print(f, n, "first", res[0], "last", res[1])
