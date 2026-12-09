import subprocess, sys, numpy as np, cv2
src, out, step = sys.argv[1], sys.argv[2], float(sys.argv[3])
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0; t1 = float(sys.argv[5]) if len(sys.argv) > 5 else 1e9
d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
ts = np.arange(t0, min(d, t1), step)
tiles = []
for t in ts:
    b = subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{t:.2f}","-i",src,"-frames:v","1","-vf","scale=180:-2","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
    if not b: continue
    im = cv2.imdecode(np.frombuffer(b,np.uint8),1)
    cv2.putText(im, f"{t:.1f}", (4,18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0,0,255), 2)
    tiles.append(im)
h = max(t.shape[0] for t in tiles); tiles = [cv2.copyMakeBorder(t,0,h-t.shape[0],0,2,cv2.BORDER_CONSTANT) for t in tiles]
cols = 10; rows = [np.hstack(tiles[i:i+cols] + [np.zeros_like(tiles[0])]*(cols-len(tiles[i:i+cols]))) for i in range(0,len(tiles),cols)]
cv2.imwrite(out, np.vstack(rows))
