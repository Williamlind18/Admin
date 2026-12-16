#!/bin/bash
# video70 (B16) build steps, run in the work folder (src.mp4, sent/, ref.txt, fonts/, ../lama/big-lama.pt)
set -e
SK=/home/user/Admin/.claude/skills/ad-video-localizer/scripts
# 1) captions out with LaMa (masks_cap.json: one box per OCR'd caption, rows 854-909), then the original's graphic
#    text (enzyme titles, 2 MILLION / THIS YEAR ALONE, bubble text, offer titles, end card) -> text-free master
#    LaMa needs ~2.3 h for 9976 frames and a background job stops at 2 h: run it in two parts and join them
LAMA_THREADS=4 python3 $SK/lama_inpaint.py src.mp4 masks_cap.json lama_a.mp4 --model ../lama/big-lama.pt --end 8940
LAMA_THREADS=4 python3 $SK/lama_inpaint.py src.mp4 masks_cap.json lama_b.mp4 --model ../lama/big-lama.pt --start 8940
ffmpeg -y -v error -i lama_a.mp4 -i lama_b.mp4 -filter_complex "[0:v]trim=end_frame=8940,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1[v]" \
  -map "[v]" -r 30 -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p lama_cap.mp4
python3 video70_degfx.py lama_cap.mp4 textfri70.mp4
# 1b) our Sweden map instead of the US map (frames 5433-5508): NASA Blue Marble NG + bathymetry (water mask) as a
#     Web Mercator mosaic from NASA GIBS WMS (public domain), Natural Earth 10m counties (public domain)
#     mapdata/: bmng_merc.png+json, bathy_merc.png, water_mask.png, ne1/ (see video70_map.py for the layers)
python3 video70_fetch_mapdata.py ../mapdata
python3 video70_map.py ../mapdata map70.mp4                      # with borders, red Uppsala county and the label
python3 video70_map.py ../mapdata map70_nolabel.mp4 --nolabel    # same without text, for the text-free master
python3 video70_splice_map.py textfri70.mp4 map70_nolabel.mp4 textfri70b.mp4
ffmpeg -y -i textfri70b.mp4 -an -c:v libx264 -crf 25 -preset slow -pix_fmt yuv420p leverans/underlag/textfri/textfri_video70.mp4   # < 100 MB
python3 video70_qa.py lama_cap.mp4 --fps 2           # OCR of the caption band, flags leftover English
# 2) voice on the original's sentence starts, pauses <= 0.42 s, key lines pinned
python3 $SK/plan_on_reference.py sent ref.txt --video-duration 326.2 --tmin 0.95 --tmax 1.08 --gmin 0.2 --gmax 0.42 --g0 0.28 \
  --tail 0.1 --pin 38:133.8:134.3 --pin 51:191.5:192.1 --pin 52:195.6:196.2 --pin 53:200.3:200.9 --pin 68:274.8:275.4 \
  --pin 69:280.8:281.4 --pin 73:299.4:300.0 --pin 75:301.6:302.2 --pin 76:309.8:310.4
python3 $SK/build_voiceover.py sent --out vo.wav
python3 $SK/make_captions.py words_global.json --video src.mp4 --out-dir . --lang sv --y 0.688
ffmpeg -v error -y -i vo.wav -af apad=whole_dur=332.6533 -t 332.6533 vo_pad.wav
# offer changed to köp 2 och få 40 % rabatt: G12 (sentences 75-79) re-voiced, same pins, sentences 1-74 unchanged
# captions_final.ass: "Dr. Beckmann", hand chunks for 75-79, and no captions under the 15 000 sign (282.4-285.7) and the bubble (300.0-301.7)
# 3) Swedish graphics + closing still, then captions, voice and music (ElevenLabs bed, 140 s, looped to 332.65 s)
python3 video70_build_endcard.py end_src9960.png endcard70.png
python3 video70_render.py textfri70b.mp4 base70.mp4 --map map70.mp4
python3 $SK/render.py --video base70.mp4 --audio vo_pad.wav --ass captions_final.ass --fonts fonts --out final.mp4 \
  --preview preview.mp4 --bed music/bed_loop.wav --bed-db -19 --crf 26
