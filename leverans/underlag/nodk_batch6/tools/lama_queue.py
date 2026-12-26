#!/usr/bin/env python3
"""Resumable LaMa caption cleaning in chunks (survives container restarts).
Each worker takes the next free chunk (CHUNK frames) of the next video in SPECS, writes
clean/<key>/cNNNNNN.mp4 (tmp + rename), and the worker that finishes the last chunk concatenates
them into clean/<key>_clean.mp4. Start with lama_launch.sh, which clears stale locks first.
usage: lama_queue.py WORKER_ID
"""
import json, os, subprocess, sys, time
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = "/tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt"
PY = sys.executable
CHUNK = 450
SPECS = [l.split() for l in open(f"{W}/tools/lama_specs.txt") if l.strip() and not l.startswith("#")]


def nframes(src):
    o = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_packets", "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    return int(o.strip())


def masks_for(k, y0, y1, mode):
    final = f"{W}/masks/{k}.final.json"
    if os.path.exists(final):
        return final
    m = f"{W}/masks/{k}.json"   # detector boxes (capmasks.py)
    lock = f"{W}/masks/{k}.lock"
    try:
        os.mkdir(lock)
    except FileExistsError:
        while not os.path.exists(final):
            time.sleep(10)
        return final
    if not (os.path.exists(m) and os.path.getsize(m) > 10):
        tmp = f"{W}/masks/{k}.tmp.json"
        subprocess.run([PY, f"{W}/tools/capmasks.py", f"{W}/sv/{k}.mp4", tmp, y0, y1, mode], check=True)
        os.rename(tmp, m)
    if mode == "outline":   # add the SRT caption band (detector misses text on light backgrounds)
        subprocess.run([PY, f"{W}/tools/srtmasks.py", k, m, final + ".tmp", y0, y1], check=True, cwd=W)
        os.rename(final + ".tmp", final)
    else:
        import shutil; shutil.copy(m, final)
    os.rmdir(lock)
    return final


def concat(k, n):
    d = f"{W}/clean/{k}"
    lst = f"{d}/list.txt"
    with open(lst, "w") as f:
        for i in range(n):
            f.write(f"file 'c{i:06d}.mp4'\n")
    tmp = f"{W}/clean/{k}_concat_tmp.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", tmp], check=True)
    os.rename(tmp, f"{W}/clean/{k}_clean.mp4")
    print("CLEANED", k, flush=True)


for k, y0, y1, mode in SPECS:
    if os.path.exists(f"{W}/clean/{k}_clean.mp4"):
        continue
    src = f"{W}/sv/{k}.mp4"
    d = f"{W}/clean/{k}"
    os.makedirs(d, exist_ok=True)
    nf_file = f"{d}/nframes"
    while True:
        try:
            N = int(open(nf_file).read()); break
        except (FileNotFoundError, ValueError):
            tmpn = f"{nf_file}.{sys.argv[1]}"
            open(tmpn, "w").write(str(nframes(src))); os.replace(tmpn, nf_file)
    n = (N + CHUNK - 1) // CHUNK
    m = masks_for(k, y0, y1, mode)
    for i in range(n):
        out = f"{d}/c{i:06d}.mp4"
        if os.path.exists(out):
            continue
        try:
            os.mkdir(f"{d}/c{i:06d}.lock")
        except FileExistsError:
            continue
        tmp = f"{d}/c{i:06d}.tmp.mp4"
        t0 = time.time()
        r = subprocess.run([PY, f"{W}/tools/lama_fast.py", src, m, tmp, "--model", MODEL, "--crf", "14",
                            "--start", str(i * CHUNK), "--end", str(min(N, (i + 1) * CHUNK))], capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(tmp):
            os.rename(tmp, out)
            print(f"{k} chunk {i + 1}/{n} {time.time() - t0:.0f}s", flush=True)
        else:
            print(f"{k} chunk {i} FAILED {r.stderr[-500:]}", flush=True)
        os.rmdir(f"{d}/c{i:06d}.lock")
    # last finisher concatenates
    if all(os.path.exists(f"{d}/c{i:06d}.mp4") for i in range(n)) and not os.path.exists(f"{W}/clean/{k}_clean.mp4"):
        try:
            os.mkdir(f"{d}/concat.lock")
            concat(k, n)
        except FileExistsError:
            pass
print("worker", sys.argv[1], "done", flush=True)
