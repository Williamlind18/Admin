"""Retime the clean (text-free) footage by WORK/timemap.json from retime_plan.py (each block slowed by its factor,
blocks start at scene cuts) and append our end still until the end. Keeps every frame (fps 23.976 by duplication).
Usage: retime_compose.py WORK CLEAN.mp4 ENDCARD.png OUT.mp4   (then render.py with the voice and captions)"""
import json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, src, card, out = sys.argv[1:5]
T = json.load(open(W + '/timemap.json'))
segs = T['segments']; ec, dur = T['endcard_start'], T['video_duration']
fc, labels = [], []
for k, s in enumerate(segs):
    fc.append(f"[0:v]trim=start={s['o0']}:end={s['o1']},setpts=(PTS-STARTPTS)*{s['factor']}[v{k}]")
    labels.append(f'[v{k}]')
fc.append(''.join(labels) + f"concat=n={len(segs)}:v=1:a=0,fps=24000/1001,trim=duration={ec},setpts=PTS-STARTPTS,format=yuv420p[main]")
fc.append(f"[1:v]scale=720:1280,fps=24000/1001,trim=duration={dur - ec + 0.05},setpts=PTS-STARTPTS,format=yuv420p[card]")
fc.append("[main][card]concat=n=2:v=1:a=0[outv]")
cmd = [FF, '-v', 'error', '-y', '-i', src, '-loop', '1', '-framerate', '24000/1001', '-i', card,
       '-filter_complex', ';'.join(fc), '-map', '[outv]', '-t', str(dur), '-c:v', 'libx264', '-crf', '14', '-preset', 'medium',
       '-pix_fmt', 'yuv420p', '-an', out]
subprocess.run(cmd, check=True)
print('wrote', out)
