"""What the page lights and names under the pointer: single buildings, statues and other named pieces, not whole models.

data/pieces.csv is the list, one piece a row (edit it by hand; build_viewer.py reads it):
- name: blank = the block's or the statue catalog's own name; "-" = never lights (lawns, lamps, trees)
- block: the Sanborn feature (fNNN) whose size, height and building page the panel shows
- shape, EPSG:2913 feet: fNNN[+fNNN] (Sanborn outline) | statue NO RADIUS (qgis/statues.gpkg) | circle E N RADIUS | box E0 N0 E1 N1 |
  poly E N E N ... | line HALFWIDTH E N E N ... | rest (all else in the model) | TRAIL or SMALL (every outline in that list)
- materials: only these, or with a leading ! all but these; low_ft / high_ft: heights in feet, city datum
A triangle goes to the smallest shape its middle is in, else to the nearest Sanborn outline within 10 ft, else to "rest", else to nothing.
A model with no row lights as a whole. A named row for an outline replaces the one from a TRAIL or SMALL list.
"""
import csv
from pathlib import Path

import numpy as np
from pyogrio.raw import read
from shapely import from_wkb
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
TRAIL = [f"f{n}" for n in (157, 158, 160, 162, 163, 170, 171, 174, 175, 176, 183, 184, 185, 187, 188, 193, 194, 203, 205, 208, 219, 221,
                           222, 225, 228, 240, 242, 248, 266, 270, 277, 373, 374, 376, 377)]   # not f189 (Booth): its own model
SMALL = [f"f{n}" for n in (27, 30, 37, 83, 97, 99, 113, 115, 124, 125, 126, 139, 141, 237, 326, 327, 330, 337, 338)]
LISTS = {"TRAIL": TRAIL, "SMALL": SMALL}


def table(path, layer):
    meta, _, geom, cols = read(path, layer=layer)
    return [dict(zip(meta["fields"], v), geom=from_wkb(g)) for g, *v in zip(geom, *cols)]


def load(to_model, height=lambda ft: round(ft * .3048, 3)):
    """{model folder: [piece]}; to_model(e, n) -> x, z and height(ft, city datum) -> y in the page's own frame (the viewer's metres; the public archive's feet)."""
    outline = {r["id"]: r["geom"].buffer(0) for r in table(ROOT / "layers/base.gpkg", "structures")}
    statues = {str(r["no"]): r for r in table(ROOT / "qgis/statues.gpkg", "statues_1905")}
    rows = []
    for r in csv.DictReader(open(ROOT / "data/pieces.csv", encoding="utf-8-sig")):
        rows += [dict(r, block=f, shape=f, listed=1) for f in LISTS[r["shape"]]] if r["shape"] in LISTS else [r]
    named = {(r["model"], r["block"]) for r in rows if r["block"] and not r.get("listed")}
    out = {}
    for r in rows:
        if r.get("listed") and (r["model"], r["block"]) in named:
            continue
        kind, *v = r["shape"].split(); p = {}; geom = None
        if kind == "statue":
            s = statues[v[0]]; c = s["geom"].centroid; geom = Point(c.x, c.y).buffer(float(v[1]), 8)
            p = {"n": s["name"], "statue": int(v[0]), "note": ". ".join(t for t in (s["artist"], s["place"]) if t)}
        elif kind != "rest":
            f = [float(t) for t in v] if kind in ("circle", "box", "poly", "line") else []
            pts = lambda a: list(zip(a[::2], a[1::2]))      # noqa: E731
            geom = (Point(f[0], f[1]).buffer(f[2], 8) if kind == "circle" else box(*f) if kind == "box" else Polygon(pts(f)) if kind == "poly"
                    else LineString(pts(f[1:])).buffer(f[0], join_style="mitre", cap_style="flat") if kind == "line" else unary_union([outline[i] for i in kind.split("+")]))
            if kind.startswith("f"):
                p["near"] = 1
        if r["name"]: p["n"] = r["name"]
        if r["block"]: p["b"] = r["block"]
        if r["note"]: p["note"] = r["note"]
        if r["materials"]: p["not" if r["materials"][0] == "!" else "mat"] = r["materials"].lstrip("!").split()
        for k in ("low_ft", "high_ft"):
            if r[k]: p[k[:-3]] = height(float(r[k]))
        if geom is not None:
            assert geom.is_valid and not geom.is_empty, (r["model"], r["shape"])
            p["area"] = round(geom.area * .3048 ** 2, 1)
            p["rings"] = [[[round(t, 1) for t in to_model(x, y)] for x, y in np.array(q.simplify(.5).exterior.coords)[:-1, :2]] for q in getattr(geom, "geoms", [geom])]
        out.setdefault(r["model"], []).append(p)
    for q in out.values():
        q.sort(key=lambda p: p.get("area", 1e12))      # smallest first
    return out
