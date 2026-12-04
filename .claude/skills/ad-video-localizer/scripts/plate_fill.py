#!/usr/bin/env python3
"""Cover burned-in graphics in a (near) static shot with a clean frame of the same shot.

When an offer banner, pill or sticker sits over a shot where the camera barely moves, LaMa repaints the
area frame by frame: it flickers, and when the rectangle leaves any edge of the graphic it rebuilds the
graphic from what is left (video 64: "BUY 2 GET 2 FREE" and the "FREE SHIPPING" pill came back as
garbled copies). Here a clean frame of the same shot (one before the graphic appears, --plate T) is
aligned to every frame (ECC, affine, on the picture outside the rectangles), brightness-matched on a
ring around each rectangle and blended in with a feathered edge. The result is real footage, so
nothing is invented and nothing flickers.

Usage: plate_fill.py SRC.mp4 OUT.mp4 --plate 77.70 --spec T0-T1:X0,Y0,X1,Y1 [--spec ...]
       [--feather 10] [--ring 14] [--no-align] [--crf 14] [--test DIR --at 78.0,82.0]
  --plate    time (s) of a clean frame from the same shot (exact frame: round(T*fps))
  --spec     time window and rectangle (source pixels) to replace with the plate
  --test     write before/after PNGs of the frames at --at to DIR and stop
Check first that the shot is static: ECC on the area outside the graphic should give an affine matrix
close to identity between the plate and late frames. A moving camera needs LaMa or a box instead.
"""
import argparse
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ffmpeg_exe, probe  # noqa: E402


def read_frame(src, n, W, H):
    out = subprocess.run([ffmpeg_exe(), "-nostdin", "-v", "error", "-i", src, "-vf", f"select=eq(n\\,{n})",
                          "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return np.frombuffer(out.stdout[:W * H * 3], np.uint8).reshape(H, W, 3)


def main():
    import cv2
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--plate", type=float, required=True)
    ap.add_argument("--spec", action="append", default=[])
    ap.add_argument("--feather", type=int, default=10)
    ap.add_argument("--ring", type=int, default=14)
    ap.add_argument("--no-align", action="store_true")
    ap.add_argument("--crf", type=int, default=14)
    ap.add_argument("--test")
    ap.add_argument("--at", default="")
    a = ap.parse_args()
    info = probe(a.src)
    W, H, fps = info["width"], info["height"], info["fps"]
    rate = "24000/1001" if abs(fps - 23.976) < 0.01 else ("30000/1001" if abs(fps - 29.97) < 0.01 else str(fps))
    specs = []
    for s in a.spec:
        t, box = s.split(":")
        t0, t1 = (float(v) for v in t.split("-"))
        x0, y0, x1, y1 = (int(v) for v in box.split(","))
        specs.append((t0, t1, x0, y0, x1, y1))
    plate = read_frame(a.src, int(round(a.plate * fps)), W, H).astype(np.float32)
    plate_g = cv2.cvtColor(plate.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)

    def alpha_for(active):
        al = np.zeros((H, W), np.float32)
        for x0, y0, x1, y1 in active:
            m = np.zeros((H, W), np.uint8)
            m[y0:y1, x0:x1] = 1
            # feather inwards so the edge of the rectangle blends into the live frame
            d = cv2.distanceTransform(m, cv2.DIST_L2, 3)
            al = np.maximum(al, np.clip(d / max(1, a.feather), 0, 1))
        return al

    tests = sorted(int(round(float(v) * fps)) for v in a.at.split(",") if v) if a.test else []
    dec = subprocess.Popen([ffmpeg_exe(), "-nostdin", "-v", "error", "-i", a.src, "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-"], stdout=subprocess.PIPE)
    enc = None
    if not a.test:
        enc = subprocess.Popen([ffmpeg_exe(), "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                "-s", f"{W}x{H}", "-r", rate, "-i", "-", "-c:v", "libx264", "-preset", "medium",
                                "-crf", str(a.crf), "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
    n, done = 0, 0
    warp = np.eye(2, 3, dtype=np.float32)
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        if tests and n not in tests:
            n += 1
            if n > tests[-1]:
                break
            continue
        t = n / fps
        img = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        active = [s[2:] for s in specs if s[0] <= t < s[1]]
        if active:
            f = img.astype(np.float32)
            outside = np.ones((H, W), np.uint8)
            for x0, y0, x1, y1 in active:
                outside[max(0, y0 - 40):y1 + 40, max(0, x0 - 40):x1 + 40] = 0
            pl = plate
            if not a.no_align:
                g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32)
                try:
                    _, warp = cv2.findTransformECC(g, plate_g, warp, cv2.MOTION_AFFINE,
                                                   (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5),
                                                   outside, 5)
                except cv2.error:
                    pass
                pl = cv2.warpAffine(plate, warp, (W, H), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP,
                                    borderMode=cv2.BORDER_REPLICATE)
            patch = pl.copy()
            for x0, y0, x1, y1 in active:
                r = a.ring
                ring = np.zeros((H, W), bool)
                ring[max(0, y0 - r):y1 + r, max(0, x0 - r):x1 + r] = True
                ring[y0:y1, x0:x1] = False
                diff = f[ring] - pl[ring]
                ok = np.abs(diff).mean(1) < 25  # leave out ring pixels covered by graphics or captions
                off = np.median(diff[ok], axis=0) if ok.sum() > 50 else np.zeros(3, np.float32)
                patch[y0:y1, x0:x1] += off
            al = alpha_for(active)[..., None]
            img = (patch * al + f * (1 - al)).clip(0, 255).astype(np.uint8)
            done += 1
            if tests:
                cv2.imwrite(os.path.join(a.test, f"plate_{t:.2f}.png"),
                            cv2.cvtColor(np.hstack([np.frombuffer(buf, np.uint8).reshape(H, W, 3), img]), cv2.COLOR_RGB2BGR))
        if tests:
            n += 1
            if n > tests[-1]:
                break
            continue
        enc.stdin.write(np.ascontiguousarray(img).tobytes())
        n += 1
    dec.stdout.close()
    dec.terminate()
    if enc:
        enc.stdin.close()
        enc.wait()
    print(f"{n} frames, {done} filled from the plate")


if __name__ == "__main__":
    main()
