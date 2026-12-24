r"""Reference basemaps for the 3D model: web map tiles warped onto an EPSG:2913 grid around the terrain.

    python scripts/fetch_basemaps.py [--cache DIR] [--dem PATH] [--south FT]

The published viewer uses: --dem qgis/terrain/combined_dem.tif --south 950 (2026-11-11: reaches the
Westover Terraces south end of the 1906 hills, build_m1697_surface.py).

The extent is the plan 6 trial DEM (qgis/terrain/p6_trial_dem.tif + .tfw), or --dem (e.g.
combined_dem.tif), plus MARGIN ft on
every side, at RES ft per pixel. For each source the Web Mercator tiles at ZOOM are fetched
(cached in --cache, default qgis/terrain/tile_cache) and resampled onto that grid. Writes, in
qgis/terrain/:
- basemap_<name>.jpg + .jgw + .prj (EPSG:2913), loadable in QGIS;
- basemap_extent.json: the extent and the image list, read by build_block_model.py.

Sources: OpenStreetMap standard tiles (© OpenStreetMap contributors; fetched once, with an
identifying User-Agent, per the OSM tile policy), the Portland Maps summer 2025 aerial photos
(City of Portland), and the project's own georeferenced June 1905 Sanborn sheets (SANBORN,
already EPSG:2913; paper colour where no sheet covers). The Portland Maps 1925 scans were tried
and left out: the frame over Guild's Lake is missing (transparent tiles at every zoom).

Needs numpy, opencv and pyproj (not standard library).
"""
import argparse
import json
import math
import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np
from pyproj import CRS, Transformer

OUT = Path(__file__).resolve().parent.parent  # project root (this script lives in scripts/)
DEM = OUT / "qgis" / "terrain" / "p6_trial_dem.tif"
TERRAIN = OUT / "qgis" / "terrain"
MARGIN = 2000         # ft around the terrain
RES = 3.0             # ft per output pixel
ZOOM = 17             # tile zoom (~0.84 m per pixel here)
UA = "historic-map-basemap-fetch/1.0 (one-off fetch)"
SOURCES = {
    "osm": ("https://tile.openstreetmap.org/{z}/{x}/{y}.png", "© OpenStreetMap contributors"),
    "aerial_2025": ("https://www.portlandmaps.com/arcgis/rest/services/Public/Aerial_Photos_Summer_2025/MapServer/tile/{z}/{y}/{x}",
                    "Aerial photos summer 2025, City of Portland (Portland Maps)"),
}
SANBORN = ["sanborn07439_005_sheet1_modified.tif", "sanborn07439_005_sheet2_peninsula_clipped_modified.tif",
           "sanborn07439_005_sheet2_peninsula_modified.tif"]  # in qgis/georeference, first one wins where they overlap
PAPER = (222, 232, 238)  # BGR, where no Sanborn sheet covers
R = 6378137.0


def tile(url, cache):
    cache.parent.mkdir(parents=True, exist_ok=True)
    if not cache.exists():
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                cache.write_bytes(r.read())
        except Exception as e:  # missing tiles (outside coverage) come back as errors
            print("  no tile:", url.split("/MapServer")[-1] if "MapServer" in url else url, e)
            cache.write_bytes(b"")
        time.sleep(0.05)
    data = cache.read_bytes()
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR) if data else None
    return img if img is not None else np.full((256, 256, 3), 200, np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, default=TERRAIN / "tile_cache")
    ap.add_argument("--dem", type=Path, default=DEM, help="terrain grid (.tif + .tfw) the extent is built around")
    ap.add_argument("--south", type=float, default=0.0, help="extra ft on the south edge (the 1906 hills: 950)")
    a = ap.parse_args()
    tfw = [float(v) for v in a.dem.with_suffix(".tfw").read_text().split()]
    H, W = cv2.imread(str(a.dem), cv2.IMREAD_UNCHANGED).shape
    cell = tfw[0]
    x0, y1 = tfw[4] - cell / 2 - MARGIN, tfw[5] + cell / 2 + MARGIN
    x1, y0 = tfw[4] - cell / 2 + W * cell + MARGIN, tfw[5] + cell / 2 - H * cell - MARGIN - a.south
    w, h = int(round((x1 - x0) / RES)), int(round((y1 - y0) / RES))
    x1, y0 = x0 + w * RES, y1 - h * RES

    # every output pixel centre -> Web Mercator -> global tile pixel at ZOOM
    to_merc = Transformer.from_crs(2913, 3857, always_xy=True)
    gx, gy = np.meshgrid(x0 + (np.arange(w) + 0.5) * RES, y1 - (np.arange(h) + 0.5) * RES)
    mx, my = to_merc.transform(gx, gy)
    n = 256 * 2 ** ZOOM
    px = (mx + math.pi * R) / (2 * math.pi * R) * n
    py = (math.pi * R - my) / (2 * math.pi * R) * n
    tx0, ty0 = int(px.min() // 256), int(py.min() // 256)
    tx1, ty1 = int(px.max() // 256), int(py.max() // 256)
    print(f"extent {w} x {h} px at {RES} ft; tiles x {tx0}-{tx1}, y {ty0}-{ty1} ({(tx1 - tx0 + 1) * (ty1 - ty0 + 1)} per source)")

    prj = CRS.from_epsg(2913).to_wkt("WKT1_ESRI")
    images = {}

    def save(name, img, credit):
        path = TERRAIN / f"basemap_{name}.jpg"
        cv2.imwrite(str(path), img, [cv2.IMWRITE_JPEG_QUALITY, 88])
        path.with_suffix(".jgw").write_text(f"{RES}\n0\n0\n{-RES}\n{x0 + RES / 2}\n{y1 - RES / 2}\n")
        path.with_suffix(".prj").write_text(prj)
        images[name] = {"file": path.name, "credit": credit}
        print(f"{path.name}: {w} x {h}")

    for name, (url, credit) in SOURCES.items():
        mosaic = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256, 3), np.uint8)
        for ty in range(ty0, ty1 + 1):
            for tx in range(tx0, tx1 + 1):
                t = tile(url.format(z=ZOOM, x=tx, y=ty), a.cache / name / f"{ZOOM}_{tx}_{ty}")
                mosaic[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = cv2.resize(t, (256, 256))
        img = cv2.remap(mosaic, (px - tx0 * 256 - 0.5).astype(np.float32), (py - ty0 * 256 - 0.5).astype(np.float32),
                        cv2.INTER_AREA if RES / 3.28 > 0.84 else cv2.INTER_LINEAR)
        save(name, img, credit)
    # the 1905 Sanborn sheets (north-up GeoTIFFs in EPSG:2913)
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    img = np.zeros((h, w, 3), np.uint8); have = np.zeros((h, w), bool)
    for f in SANBORN:
        im = Image.open(OUT / "qgis" / "georeference" / f)
        s, o = im.tag_v2.get(33550)[0], im.tag_v2.get(33922)
        src = cv2.cvtColor(np.asarray(im.convert("RGB")), cv2.COLOR_RGB2BGR)
        v = cv2.remap(src, ((gx - o[3]) / s).astype(np.float32), ((o[4] - gy) / s).astype(np.float32),
                      cv2.INTER_AREA if RES > s else cv2.INTER_LINEAR, borderValue=(0, 0, 0))
        got = (v.max(2) > 8) & ~have  # warped margins are black
        img[got] = v[got]; have |= got
    img[~have] = PAPER
    save("sanborn_1905", img, "Sanborn Map Co., Portland, June 1905 (Library of Congress), georeferenced for this project")
    (TERRAIN / "basemap_extent.json").write_text(json.dumps(
        {"crs": "EPSG:2913", "x0": x0, "y0": y0, "x1": x1, "y1": y1, "res_ft": RES, "images": images}, indent=1))


if __name__ == "__main__":
    main()
