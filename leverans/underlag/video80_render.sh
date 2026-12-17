#!/bin/bash
# video80 (B17) build steps, run in the work folder (src.mp4 = release video80, ../lama/big-lama.pt)
set -e
SK=/home/user/Admin/.claude/skills/ad-video-localizer/scripts
# 0) Demucs without torchaudio (no build matches this torch): install demucs --no-deps + dora-search julius openunmix
#    einops lameenc omegaconf retrying submitit treetable tqdm pyyaml, and an import stub stub/torchaudio/__init__.py
#    (demucs/openunmix only import it; video80_separate.py passes tensors in memory)
PYTHONPATH=$PWD/stub python3 video80_separate.py src.mp4 sep          # sep/vocals.wav, sep/rest.wav, sep/mix.wav
# 1) Swedish line: eleven_v4, voice VmYmVM6k8weiAb4x4Ub7, "[annoyed] Jäkla stinkande tvättmaskin!" -> takes/C.mp3
python3 video80_audio.py src.mp4 sep/rest.wav takes/C.mp3 audio80.wav --start 0.08 --tempo 1.08
# 2) English text out with LaMa: the end text (1606-1686) and the serif question (1566-1605)
LAMA_THREADS=4 python3 $SK/lama_inpaint.py src.mp4 masks_text.json lama80.mp4 --model ../lama/big-lama.pt --start 1560   # [12,170,708,458]
LAMA_THREADS=4 python3 $SK/lama_inpaint.py src.mp4 masks_q.json lamaq80.mp4 --model ../lama/big-lama.pt --start 1539 --end 1606  # [108,132,612,238]
# 3) our box: track, clean counter plate (old reflection out), composite + new reflection
python3 video80_track.py                    # track80.json (homographies, reference frame 1640)
python3 video80_cleanplate.py               # plate1640.png, platemask.png
python3 video80_box.py lama80.mp4 box80_seg.mp4          # shop/img4.png = Shopify product image (podium)
# 4) Swedish text
python3 video80_text.py box80_seg.mp4 text80_seg.mp4     # fonts/OpenSans.ttf (google/fonts, OFL)
python3 video80_q.py lamaq80.mp4 qseg80.mp4              # fonts/PlayfairDisplay.ttf (google/fonts, OFL)
# 5) assemble: frames 0-1538 untouched + question shot + end shot, new audio; text-free copy without audio
F="[0:v]trim=end_frame=1539,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[2:v]setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1[v]"
ffmpeg -y -i src.mp4 -i qseg80.mp4 -i text80_seg.mp4 -i audio80.wav -filter_complex "$F" -map "[v]" -map 3:a -r 24 \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest final80.mp4
ffmpeg -y -i src.mp4 -i lamaq80.mp4 -i box80_seg.mp4 -filter_complex "$F" -map "[v]" -an -r 24 \
  -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart leverans/underlag/textfri/textfri_video80.mp4
