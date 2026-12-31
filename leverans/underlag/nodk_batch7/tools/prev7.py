"""Preview pieces for the chat: per ad the new opening and the splice into the parent (Cooper: start, chat, offer and
closing still), 480x854, with a small label. prev7.py LANG KEY -> prev/LANG_KEY.mp4 ; prev7.py LANG --reel -> prev/reel_LANG.mp4"""
import os, subprocess, sys
W7 = "/tmp/claude-0/s/088234394265/scratchpad/nodk7"; os.chdir(W7); sys.path.insert(0, W7)
from cfg10 import ADS, PAR, timing
ORDER = ["CP", "C1H1", "C1H2", "C1H3", "C2H1", "C2H2", "C2H3", "C3H1", "C3H2", "C3H3", "C4H1", "C4H2", "C4H3", "C5H1", "C5H2"]
FONT = "/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-Bold.ttf"
os.makedirs("prev", exist_ok=True)
L = sys.argv[1]
NAME = {"no": "NO", "da": "DK"}[L]
if "--reel" in sys.argv:
    parts = [f"prev/{L}_{k}.mp4" for k in ORDER if os.path.exists(f"prev/{L}_{k}.mp4")]
    open("prev/list.txt", "w").write("".join(f"file '{W7}/{p}'\n" for p in parts))
    out = f"prev/reel_{L}.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "prev/list.txt", "-c", "copy",
                    "-movflags", "+faststart", out], check=True)
    print(out, round(os.path.getsize(out) / 2**20, 1), "MB", len(parts), "parts"); sys.exit()
K = sys.argv[2]; src = sys.argv[3] if len(sys.argv) > 3 else f"out/{L}/{K}.mp4"
n = ORDER.index(K) + 1
if K == "CP":
    segs = [(0, 7), (325.8, 330.0), (351.0, 363.6)]
else:
    fps = PAR[ADS[K]["par"]]["fps"]
    nV = int(round(timing(K)["Vo"] * PAR[ADS[K]["par"]]["fps"]))   # as b10_build (open_jobs.txt holds nV + 4 cleaned frames)
    segs = [(0, nV / fps + 3.0)]
lab = f"{NAME} C{n}  ({'b9.1 C5' if K == 'CP' else 'b10 ' + K[:2] + ' ' + K[2:]})"
fc, ins = [], []
for i, (a, b) in enumerate(segs):
    ins += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", src]
    fc.append(f"[{i}:v]scale=480:854:force_original_aspect_ratio=decrease,pad=480:854:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,"
              f"drawtext=fontfile={FONT}:text='{lab}':x=10:y=10:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=6[v{i}];"
              f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]")
out = f"prev/{L}_{K}.mp4"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-profile:v", "main", "-b:v", "900k", "-maxrate", "1200k", "-bufsize", "1800k", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-ar", "44100", out], check=True)
print(out, round(os.path.getsize(out) / 2**20, 2), "MB")
