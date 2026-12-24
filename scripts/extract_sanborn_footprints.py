r"""Extract candidate building footprints from the georeferenced 1905 Sanborn sheets.

    python scripts/extract_sanborn_footprints.py [--review]

Buildings on the Sanborn are hand-tinted yellow (frame), a few blue (stone). Each tinted region that is
cut off from its neighbours by the black wall lines becomes one candidate polygon:
holes left by lettering are filled, the outline is grown by half a wall line so it
reaches the wall centre, simplified, and carried into EPSG:2913 with the same
Helmert transforms used to georeference each panel in QGIS
(qgis/georeference/*.points). Output: qgis/expo-model.gpkg, layer
sanborn_footprints_raw (overwritten each run), for cleanup in QGIS. --review also
writes half-size panels with every outline and its cand_id to qgis/review/.

Needs numpy, opencv and pyogrio (GDAL); they are not part of the standard library.
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from pyogrio.raw import write
from shapely.geometry import Polygon
from shapely import to_wkb

OUT = Path(__file__).resolve().parent.parent  # project root (this script lives in scripts/)
GEO = OUT / "qgis" / "georeference"
GPKG = OUT / "qgis" / "expo-model.gpkg"
REVIEW = OUT / "qgis" / "review"

YELLOW_LO, YELLOW_HI = (15, 35, 120), (35, 255, 255)  # OpenCV HSV (H 0-179)
# "Blue" (stone) is a pale grey-blue: darker than the paper, unsaturated, not yellow. Only searched
# inside BLUE_BOXES, since the lake is tinted the same way.
BLUE_BOXES = {"sheet1": [(5400, 6230, 6350, 6820)]}   # Museum of Art (ground plan 16, Fine Arts) and the water tower tanks
MIN_AREA_PX = 300          # ~35 sq ft at 0.34 ft/px; drops specks and lettering
GROW_PX = 2                # half a wall line
SIMPLIFY_PX = 1.5


def helmert_from_points(points_file):
    """Similarity transform (source px -> EPSG:2913) from a QGIS .points file, least squares."""
    rows = [l for l in points_file.read_text(encoding="utf-8").splitlines()[2:] if l.strip()]
    src, dst = [], []
    for l in rows:
        mx, my, sx, sy, en = l.split(",")[:5]
        if en.strip() == "1":
            src.append(complex(float(sx), float(sy)))   # sourceY is -row
            dst.append(complex(float(mx), float(my)))
    n = len(src)
    ms, md = sum(src) / n, sum(dst) / n
    k = sum((d - md) * (s - ms).conjugate() for s, d in zip(src, dst)) / sum(abs(s - ms) ** 2 for s in src)
    return lambda col, row: (lambda z: (z.real, z.imag))(md + k * (complex(col, -row) - ms)), abs(k)


PANELS = [
    # name, raster, points file, pixel boxes to ignore (x0, y0, x1, y1): legend key, title, report text
    ("sheet1", OUT / "sources/loc/sanborn-1905/sanborn07439_005_sheet1.tif",
     GEO / "sanborn07439_005_sheet1.tif.points", [(0, 1900, 520, 3150), (5000, 0, 6450, 650), (5350, 650, 6450, 4800)]),
    ("sheet2", GEO / "sanborn07439_005_sheet2_peninsula_clipped.tif",
     GEO / "sanborn07439_005_sheet2_peninsula_clipped.tif.points", [(4700, 0, 6450, 700)]),
    ("sheet2-inset", GEO / "sanborn07439_005_sheet2_peninsula.tif",
     GEO / "sanborn07439_005_sheet2_peninsula.tif.points", []),
]


def extract(name, raster, points, ignore):
    im = cv2.imread(str(raster), cv2.IMREAD_COLOR)
    to_map, ft_per_px = helmert_from_points(points)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, YELLOW_LO, YELLOW_HI)
    for x0, y0, x1, y1 in BLUE_BOXES.get(name, []):
        h, s, v = (hsv[y0:y1, x0:x1, i].astype(int) for i in range(3))
        mask[y0:y1, x0:x1] |= (((v > 140) & (v < 212) & (s < 40) & ((h > 60) | (s < 8))) * 255).astype(np.uint8)
    for x0, y0, x1, y1 in ignore:
        mask[y0:y1, x0:x1] = 0
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))  # paper speckle
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    feats = []
    grow = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * GROW_PX + 1,) * 2)
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if area < MIN_AREA_PX:
            continue
        sub = (lab[y:y + h, x:x + w] == i).astype(np.uint8) * 255
        sub = cv2.copyMakeBorder(sub, 4, 4, 4, 4, cv2.BORDER_CONSTANT, 0)
        cs, _ = cv2.findContours(sub, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        filled = np.zeros_like(sub)
        cv2.drawContours(filled, cs, -1, 255, cv2.FILLED)            # fill lettering holes
        filled = cv2.dilate(filled, grow)
        cs, _ = cv2.findContours(filled, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)
        c = cv2.approxPolyDP(c, SIMPLIFY_PX, True).reshape(-1, 2)
        if len(c) < 3:
            continue
        ring = [to_map(px + x - 4, py + y - 4) for px, py in c]
        poly = Polygon(ring).buffer(0)
        if poly.is_empty:
            continue
        if poly.geom_type == "MultiPolygon":
            poly = max(poly.geoms, key=lambda g: g.area)
        cx, cy = x + w / 2, y + h / 2
        feats.append({"panel": name, "src_px_x": round(cx), "src_px_y": round(cy),
                      "area_sqft": round(poly.area), "geom": poly, "px": c + (x - 4, y - 4)})
    print(f"{name}: {len(feats)} candidates ({ft_per_px:.4f} ft/px)")
    return feats


def review_image(name, raster, feats):
    """Half-size copy of the panel with each kept outline and its cand_id, for naming and cleanup."""
    im = cv2.imread(str(raster), cv2.IMREAD_COLOR)
    for f in feats:
        cv2.polylines(im, [f["px"].astype(np.int32)], True, (0, 0, 255), 3)
    for f in feats:
        t = str(f["cand_id"])
        org = (f["src_px_x"] - 11 * len(t), f["src_px_y"] + 12)
        cv2.putText(im, t, org, 0, 1.3, (255, 255, 255), 9)
        cv2.putText(im, t, org, 0, 1.3, (160, 0, 200), 3)
    REVIEW.mkdir(exist_ok=True)
    cv2.imwrite(str(REVIEW / f"{name}_candidates.jpg"), cv2.resize(im, None, fx=0.5, fy=0.5), [cv2.IMWRITE_JPEG_QUALITY, 88])


def main():
    review = "--review" in sys.argv
    feats = []
    for p in PANELS:
        feats += extract(*p)
    kept = []  # drop pieces cut off inside a bigger building by lettering or interior lines
    for f in sorted(feats, key=lambda f: -f["geom"].area):
        if not any(k["geom"].intersection(f["geom"]).area > 0.8 * f["geom"].area for k in kept):
            kept.append(f)
    print(f"dropped {len(feats) - len(kept)} pieces lying inside larger footprints")
    feats = sorted(kept, key=lambda f: (f["panel"], f["src_px_y"] // 400, f["src_px_x"]))
    for i, f in enumerate(feats, 1):
        f["cand_id"] = i
    fields = ["cand_id", "panel", "src_px_x", "src_px_y", "area_sqft"]
    write(GPKG, geometry=np.array([to_wkb(f["geom"]) for f in feats], dtype=object),
          field_data=[np.array([f[k] for f in feats]) for k in fields], fields=fields,
          layer="sanborn_footprints_raw", driver="GPKG", geometry_type="Polygon", crs="EPSG:2913")
    print(f"{len(feats)} footprints -> {GPKG.relative_to(OUT)} (layer sanborn_footprints_raw)")
    if review:
        for name, raster, *_ in PANELS:
            review_image(name, raster, [f for f in feats if f["panel"] == name])
        print(f"review images -> {REVIEW.relative_to(OUT)}")


if __name__ == "__main__":
    main()
