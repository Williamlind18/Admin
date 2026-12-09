import subprocess, numpy as np, cv2, json, sys
k, lang, out = sys.argv[1], sys.argv[2], sys.argv[3]
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=r_frame_rate","-of","json",f"sv/{k}.mp4"],capture_output=True,text=True).stdout)["streams"][0]
a, b = o["r_frame_rate"].split("/"); fps = float(a)/float(b)
def frame(t):
    b=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{t:.3f}","-i",f"sv/{k}.mp4","-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(b,np.uint8),1)
tiles=[]
for it in json.load(open(f"ovl/{lang}/ov/{k}/spec.json"))["items"]:
    for q in (0.15, 0.85):
        i=int(it["n"]*q); t=it["t0"]+i/fps
        bg=frame(t); ov=cv2.imread(f"ovl/{lang}/"+it["pattern"].replace("%04d",f"{i:04d}"),cv2.IMREAD_UNCHANGED)
        al=ov[...,3:4]/255.0; comp=(bg*(1-al)+ov[...,:3]*al).astype(np.uint8)
        tiles.append(cv2.resize(comp,(200,int(200*bg.shape[0]/bg.shape[1]))))
rows=[np.hstack(tiles[i:i+8]+[np.zeros_like(tiles[0])]*(8-len(tiles[i:i+8]))) for i in range(0,len(tiles),8)]
cv2.imwrite(out, np.vstack(rows))
