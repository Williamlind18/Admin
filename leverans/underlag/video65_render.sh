#!/bin/bash
# video65 (B15) build steps, run in the work folder (src.mp4, sent/, ref.txt, ocr/segs.json, fonts/, ../lama/big-lama.pt)
set -e
SK=/home/user/Admin/.claude/skills/ad-video-localizer/scripts
# 1) captions out: LaMa pass 1 (masks.json), pass 2 per caption (video65_masks_per_caption.py -> fix.json),
#    pass 3 gaps on white backgrounds (video65_masks_gaps.py -> fix4.json)
LAMA_THREADS=4 python3 $SK/lama_inpaint.py src.mp4 masks.json lama_full.mp4 --model ../lama/big-lama.pt --start 0 --end 8643
LAMA_THREADS=4 python3 $SK/lama_inpaint.py lama_full.mp4 fix.json lama_fix.mp4 --model ../lama/big-lama.pt --start 0 --end 8643
LAMA_THREADS=4 python3 $SK/lama_inpaint.py lama_fix.mp4 fix4.json lama_fix2.mp4 --model ../lama/big-lama.pt --start 0 --end 8643
# 2) voice on the original's sentence starts, pauses <= 0.42 s, key lines pinned
python3 $SK/plan_on_reference.py sent ref.txt --video-duration 360.4 --tmin 0.95 --tmax 1.08 --gmin 0.2 --gmax 0.42 --g0 0.28 \
  --tail 0.1 --pin 47:193.0:193.3 --pin 61:271.0:271.8 --pin 62:278.0:278.8 --pin 63:285.0:285.8 --pin 73:325.0:325.8
python3 $SK/build_voiceover.py sent --out vo.wav
python3 $SK/make_captions.py words_global.json --video src.mp4 --out-dir . --lang sv --y 0.645
ffmpeg -v error -y -i vo.wav -af apad=whole_dur=363.70 vo_pad.wav
python3 video65_fix_caps.py                     # captions_final.ass (no captions under messages, pills, price)
# 3) Swedish graphics + closing still, then captions, voice and music (ElevenLabs bed looped to 363.73 s)
python3 video65_build_endcard.py ov/endcard.png
python3 video65_render.py lama_fix2.mp4 base65.mp4
python3 $SK/render.py --video base65.mp4 --audio vo_pad.wav --ass captions_final.ass --fonts fonts --out final.mp4 \
  --preview preview.mp4 --bed music/bed.wav --bed-db -19 --crf 23
