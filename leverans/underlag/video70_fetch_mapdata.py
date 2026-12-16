#!/usr/bin/env python3
"""Fetch the map data for video70_map.py into OUTDIR (all public domain, no keys):
- NASA Blue Marble Next Generation and Blue Marble Shaded Relief + Bathymetry from NASA GIBS WMS (EPSG:3857),
  lon 6-29, lat 54.3-70.3 at 700 m per pixel, in 2000 px tiles -> bmng_merc.png, bathy_merc.png, bmng_merc.json
- water_mask.png: sea pixels of the bathymetry layer (blue clearly above green and red)
- Natural Earth 10m admin-1 (counties) -> ne1/
Usage: video70_fetch_mapdata.py OUTDIR"""
import json, math, os, subprocess, sys
import cv2, numpy as np

D = sys.argv[1]
os.makedirs(D, exist_ok=True)
R = 6378137.0
mx = lambda lon: R * math.radians(lon)
my = lambda lat: R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
X0, X1, Y0, Y1, PX, T = mx(6.0), mx(29.0), my(54.3), my(70.3), 700.0, 2000
Wd, Ht = int(round((X1 - X0) / PX)), int(round((Y1 - Y0) / PX))


def mosaic(layer, out):
    big = np.zeros((Ht, Wd, 3), np.uint8)
    for ty in range(0, Ht, T):
        for tx in range(0, Wd, T):
            w, h = min(T, Wd - tx), min(T, Ht - ty)
            bx0 = X0 + tx * PX; by1 = Y1 - ty * PX
            url = ("https://gibs.earthdata.nasa.gov/wms/epsg3857/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0"
                   f"&LAYERS={layer}&STYLES=&CRS=EPSG:3857&BBOX={bx0:.1f},{by1 - h * PX:.1f},{bx0 + w * PX:.1f},{by1:.1f}"
                   f"&WIDTH={w}&HEIGHT={h}&FORMAT=image/png")
            tile = os.path.join(D, "tile.png")
            subprocess.run(["curl", "-sS", "-o", tile, url], check=True)
            im = cv2.imread(tile)
            assert im is not None and im.shape[:2] == (h, w), (layer, tx, ty)
            big[ty:ty + h, tx:tx + w] = im
    cv2.imwrite(os.path.join(D, out), big)
    return big


mosaic("BlueMarble_NextGeneration", "bmng_merc.png")
b = mosaic("BlueMarble_ShadedRelief_Bathymetry", "bathy_merc.png").astype(int)
water = ((b[..., 0] > b[..., 1] + 20) & (b[..., 0] > b[..., 2] + 35)).astype(np.uint8) * 255   # BGR: blue first
cv2.imwrite(os.path.join(D, "water_mask.png"), water)
json.dump({"X0": X0, "X1": X1, "Y0": Y0, "Y1": Y1, "PX": PX, "W": Wd, "H": Ht}, open(os.path.join(D, "bmng_merc.json"), "w"))
z = os.path.join(D, "ne_admin1.zip")
subprocess.run(["curl", "-sS", "-L", "-o", z, "https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_1_states_provinces.zip"], check=True)
subprocess.run(["unzip", "-o", "-q", z, "-d", os.path.join(D, "ne1")], check=True)
print("ok", Wd, Ht)
