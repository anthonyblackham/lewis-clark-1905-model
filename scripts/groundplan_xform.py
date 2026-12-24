r"""Map (EPSG:2913 ft) -> pixel on the Official Ground Plan scan (efiles 16943, 7845 x 5489), for placing things
drawn on the plan: new building pins and the photo tagger's camera spots.

The plan is pictorial, not to scale, so this is a smoothed thin-plate spline through control points:
  - south side: the author's own georeference points (qgis/georeference/efiles16943_official-ground-plan.jpg.points,
    53 points, all south of y = 691300);
  - Government Island and the peninsula: printed building numbers (data/ground_plan_label_px.csv plus the extra pins)
    against footprint centroids in expo-model.gpkg `buildings` (north of 691300 only; the plan draws the island
    much larger than life, which these points carry).
Expect tens of feet of error on the south side and more on the peninsula. Use: from groundplan_xform import to_plan.
"""
import csv
from functools import lru_cache
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
POINTS = ROOT / "qgis" / "georeference" / "efiles16943_official-ground-plan.jpg.points"
SPLIT_Y = 691300
PLAN_SIZE = (7845, 5489)


def _rows(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        return [r for r in csv.DictReader(l for l in f if not l.startswith("#"))]


@lru_cache(None)
def control_points():
    src, dst = [], []
    for r in _rows(POINTS):
        if r.get("enable", "1") == "1":
            src.append((float(r["mapX"]), float(r["mapY"])))
            dst.append((float(r["sourceX"]), -float(r["sourceY"])))
    from pyogrio.raw import read
    from shapely import from_wkb
    meta, _, g, d = read(ROOT / "qgis" / "expo-model.gpkg", layer="buildings")
    F = dict(zip(meta["fields"], d))
    cent = {}
    for i, geom in enumerate(from_wkb(g)):
        gp = F["gp_no"][i]
        if geom is None or not gp or str(gp) == "23":
            continue
        cent.setdefault(str(gp), []).append((geom.area, geom.centroid.x, geom.centroid.y))
    labels = {r["gp_no"]: (float(r["px_x"]), float(r["px_y"])) for r in _rows(ROOT / "data" / "ground_plan_label_px.csv") if r["gp_no"]}
    for r in _rows(ROOT / "data" / "ground_plan_pins_extra.csv"):
        if not r["key"].startswith("f"):
            labels.setdefault(r["gp_no"], (float(r["px_x"]), float(r["px_y"])))
    n = 0
    for gp, px in labels.items():
        if gp in cent:
            _, x, y = max(cent[gp])
            if y > SPLIT_Y:
                src.append((x, y)); dst.append(px); n += 1
    return np.array(src), np.array(dst), n


@lru_cache(None)
def _tps():
    from scipy.interpolate import RBFInterpolator
    src, dst, _ = control_points()
    c = src.mean(0)
    f = RBFInterpolator(src - c, dst, kernel="thin_plate_spline", smoothing=2.0)
    return lambda xy: f(np.atleast_2d(np.asarray(xy, float)) - c)


def to_plan(xy):
    """[(x, y)] map ft -> [(px, py)] on the full-size plan scan."""
    return _tps()(xy)


def bearing_on_plan(x, y, bearing, step=120.0):
    """A compass bearing (deg clockwise from north) at a map point -> the same direction on the plan, as degrees
    clockwise from straight up the sheet (the plan is neither north-up nor uniformly scaled)."""
    b = np.radians(bearing)
    p0, p1 = to_plan([(x, y), (x + step * np.sin(b), y + step * np.cos(b))])
    return float(np.degrees(np.arctan2(p1[0] - p0[0], -(p1[1] - p0[1]))) % 360)


if __name__ == "__main__":
    src, dst, n = control_points()
    print(len(src), "control points,", n, "of them from building numbers north of", SPLIT_Y)
    res = np.hypot(*(to_plan(src) - dst).T)
    print(f"fit residual (plan px): median {np.median(res):.0f}, max {res.max():.0f}")
