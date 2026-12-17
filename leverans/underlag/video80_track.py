#!/usr/bin/env python3
"""Track the Uproot box front in the end shot (frames 1606-1686) and write one homography per frame
(reference frame 1640 -> frame f) to track80.json. Features: SIFT inside the box front, hand margin left out."""
import cv2, json, numpy as np
V, OFF, F0, F1, REF = "lama80.mp4", 1560, 1606, 1686, 1640
cap = cv2.VideoCapture(V)
frames = {}
for i in range(F1 - OFF + 1):
    ok, im = cap.read()
    if OFF + i >= F0: frames[OFF + i] = im
FRONT = np.float32([[171, 528], [581, 525], [581, 918], [171, 912]])
mask = np.zeros((1280, 720), np.uint8)
cv2.fillPoly(mask, [np.int32([[178, 535], [560, 532], [560, 905], [178, 900]])], 255)   # inside the front, no hand
sift = cv2.SIFT_create(4000)
g = lambda im: cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
kr, dr = sift.detectAndCompute(g(frames[REF]), mask)
bf = cv2.BFMatcher()
H = {}
for f in range(F0, F1 + 1):
    big = cv2.dilate(mask, np.ones((61, 61), np.uint8))       # search a little wider in the moving frame
    kf, df = sift.detectAndCompute(g(frames[f]), big)
    m = [a for a, b in bf.knnMatch(dr, df, k=2) if a.distance < 0.75 * b.distance]
    src = np.float32([kr[a.queryIdx].pt for a in m]); dst = np.float32([kf[a.trainIdx].pt for a in m])
    h, inl = cv2.findHomography(src, dst, cv2.RANSAC, 2.0)
    H[f] = h.tolist()
    q = cv2.perspectiveTransform(FRONT[None], h)[0]
    print(f, len(m), int(inl.sum()), " ".join(f"{x:.0f},{y:.0f}" for x, y in q))
json.dump({"ref": REF, "front_ref": FRONT.tolist(), "H": H}, open("track80.json", "w"))
