# Global motion between consecutive frames (pans) of the whiteboard animation: motion.json {n: [dx, dy, resp]}
import subprocess, json, numpy as np, cv2
A, B, W, H = 213, 1773, 720, 1280
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'dl/src_orig.mp4', '-vf', f"select='between(n\\,{A}\\,{B})',scale=360:640", '-fps_mode', 'passthrough',
                      '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
win = cv2.createHanningWindow((360, 640), cv2.CV_32F)
prev = None; n = A; out = {}
while True:
    b = p.stdout.read(360 * 640)
    if len(b) < 360 * 640: break
    g = 255 - np.frombuffer(b, np.uint8).reshape(640, 360).astype(np.float32)
    g[392:] = 0
    if prev is not None:
        (dx, dy), r = cv2.phaseCorrelate(prev, g, win)
        out[n] = [dx * 2, dy * 2, r]
    prev = g; n += 1
json.dump(out, open('motion.json', 'w'))
big = {k: v for k, v in out.items() if abs(v[0]) + abs(v[1]) > 5}
print(len(out), 'frames;', len(big), 'with motion > 5 px; sample', list(big.items())[:5])
