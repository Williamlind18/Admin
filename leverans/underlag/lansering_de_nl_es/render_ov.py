#!/usr/bin/env python3
"""Render one ad in one language: clean base + overlays (rl/ov/KEY/spec.json items for LANG) + captions + mix.
usage: render_ov.py LANG KEY BASE.mp4 [--qa t1,t2,...] [--extra spec2.json]"""
import json, os, subprocess, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RL = f"{W}/rl"; FONTS = "/tmp/claude-0/s/088234394265/scratchpad/fonts"
lang, key, base = sys.argv[1], sys.argv[2], sys.argv[3]
qa = [float(x) for x in sys.argv[sys.argv.index("--qa") + 1].split(",")] if "--qa" in sys.argv else []
def probe(p):
    o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                                   "-of", "json", p], capture_output=True, text=True).stdout)
    s = o["streams"][0]; return s["width"], s["height"], s["r_frame_rate"], float(o["format"]["duration"])
Wd, H, fps, _ = probe(base)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{W}/sv/{key}.mp4"], capture_output=True, text=True).stdout)
sp = f"{RL}/ov/{key}/spec.json"
items = [it for it in (json.load(open(sp))["items"] if os.path.exists(sp) else [])
         if (it.get("name") or os.path.basename(os.path.dirname(it.get("pattern", it.get("file", "x/x"))))).startswith(lang + "_")]
WD = f"{W}/work/{lang}/{key}"
inputs = ["-i", base, "-i", f"{WD}/mix.wav"]; nin = 2; chain = []; last = "0:v"; src = None; srck = 0
nsrc = sum(1 for x in items if x["kind"] == "src")
for i, it in enumerate(items):
    t0, t1 = it["t0"], min(it["t1"], dur + 1); en = f"enable='between(t,{t0},{t1})'"
    if it["kind"] == "png":
        inputs += ["-loop", "1", "-framerate", fps, "-i", it["file"] if it["file"].startswith("/") else f"{RL}/{it['file']}"]
        if it.get("fade"):
            chain.append(f"[{nin}:v]format=rgba,fade=in:st={t0}:d={it['fade']}:alpha=1[p{i}]")
            chain.append(f"[{last}][p{i}]overlay={it.get('x',0)}:{it.get('y',0)}:{en}:shortest=1[o{i}]")
        else:
            chain.append(f"[{last}][{nin}:v]overlay={it.get('x',0)}:{it.get('y',0)}:{en}:shortest=1[o{i}]")
        nin += 1
    elif it["kind"] == "seq":
        inputs += ["-framerate", fps, "-i", f"{RL}/{it['pattern']}"]
        chain.append(f"[{nin}:v]setpts=PTS-STARTPTS+{t0}/TB[s{i}]")
        chain.append(f"[{last}][s{i}]overlay=0:0:{en}:eof_action=pass[o{i}]"); nin += 1
    elif it["kind"] == "src":
        if src is None:
            inputs += ["-i", f"{RL}/vid/{key}.mp4"]; src = nin; nin += 1
            chain.append(f"[{src}:v]split={nsrc}" + "".join(f"[sv{j}]" for j in range(nsrc)))
        x0, y0, x1, y1 = it["box"]
        chain.append(f"[sv{srck}]crop={x1-x0}:{y1-y0}:{x0}:{y0}[c{i}]"); chain.append(f"[{last}][c{i}]overlay={x0}:{y0}:{en}[o{i}]"); srck += 1
    last = f"o{i}"
ass = f"{WD}/captions.ass"
vmax = int(min(12000, (90 * 8 * 1024 * 1024 / dur) / 1000 - 200))   # keep the file under ~92 MB for GitHub
chain.append(f"[{last}]ass='{ass}':fontsdir='{FONTS}'[v]")
os.makedirs(f"{W}/out/{lang}", exist_ok=True); os.makedirs(f"{W}/prev", exist_ok=True)
name = f"scandiwash_{lang}_{key[:2]}-{key[2:]}"; out = f"{W}/out/{lang}/{name}.mp4"
cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(chain), "-map", "[v]", "-map", "1:a",
       "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "18", "-maxrate", f"{vmax}k", "-bufsize", f"{2 * vmax}k", "-preset", os.environ.get("X264_PRESET", "faster"), "-pix_fmt", "yuv420p", "-r", fps,
       "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", out, "-vf", "scale=480:-2", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "26", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", f"{W}/prev/{name}_preview.mp4"], check=True)
subprocess.run(["cp", f"{WD}/subtitles.srt", f"{W}/out/{lang}/{name}.srt"])
for t in qa:
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(t), "-i", out, "-frames:v", "1", "-vf", "scale=360:-2", f"{W}/qa/{name}_{t}.png"])
print(name, len(items), "overlays", round(os.path.getsize(out) / 2**20, 1), "MB")
