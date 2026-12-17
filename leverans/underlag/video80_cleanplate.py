#!/usr/bin/env python3
"""Clean plate of the counter under the box for the reference frame 1640: LaMa removes the Uproot box's
reflection (and the box itself, so nothing of it can bleed into the fill). Writes plate1640.png + platemask.png."""
import cv2, numpy as np, torch
cap = cv2.VideoCapture("lama80.mp4"); cap.set(cv2.CAP_PROP_POS_FRAMES, 1640 - 1560); ok, im = cap.read()
rgb = im[..., ::-1].copy()
H, W = rgb.shape[:2]
m = np.zeros((H, W), np.uint8)
# old reflection on the counter (right of the tablet and its reflection), down to the counter's front edge
REFL = np.int32([[140, 947], [592, 922], [592, 1234], [140, 1234]])        # box reflection, not the character's
TABLET = np.int32([[88, 900], [252, 900], [254, 1016], [88, 1016]])          # the tablet and its own reflection stay
cv2.fillPoly(m, [REFL], 255); cv2.fillPoly(m, [TABLET], 0)
cv2.imwrite("platemask.png", m)
torch.set_num_threads(4)
model = torch.jit.load("../lama/big-lama.pt", map_location="cpu").eval()
y0, y1, x0, x1 = 856, 1280, 96, 720
crop = rgb[y0:y1, x0:x1]
mc = (m[y0:y1, x0:x1] > 0).astype(np.float32)
with torch.no_grad():
    out = model(torch.from_numpy(crop).permute(2, 0, 1)[None].float() / 255, torch.from_numpy(mc)[None, None])
out = out[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255
res = rgb.copy().astype(np.float32)
res[y0:y1, x0:x1] = out[:y1 - y0, :x1 - x0] * mc[..., None] + crop * (1 - mc[..., None])
cv2.imwrite("plate1640.png", res[..., ::-1].astype(np.uint8))
# how strong was the old reflection? difference between the frame and the plate in the masked area
d = np.abs(rgb.astype(np.float32) - res)[m > 0]
print("mean abs diff", d.mean(0).round(1), "p90", np.percentile(d, 90, 0).round(1))
