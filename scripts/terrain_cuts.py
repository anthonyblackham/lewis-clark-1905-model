"""Sunken ground cut into a terrain grid: places where a detail model goes below the ground (the Sunken Gardens).

    from terrain_cuts import apply_cuts
    n = apply_cuts(grid, x0, y1, cell)     # grid: north-up float array (ft, NAVD88 as the fair DEMs), edited in place

Every <name>-model/out/placement.json under the project root may carry "grade_polygons_2913": ground the fair graded
level (Columbia Court round the gardens). The grid is set to grade_ft inside them and blended back to the surveyed
ground over FEATHER ft outside (the fair DEM is the pre-fair survey, 77-92 ft across the court). Then, with
"profile_polygons_2913" ({"ring", "axis": [[e, n], [e, n], ...], "profile": [[station_ft, grade_ft], ...]}), the
ground inside the ring is graded to the profile at each point's station along the axis (a stairway's slope, a
boulevard at its own level), blended back the same way. "grid_surfaces_2913" ({"ring", "origin", "x_axis", "z_axis", "step_ft", "levels"}) grades the ring to a
grid of levels, read between its points (the Grand Stairway's hillside), before the same model's profiles. "spot_surfaces_2913" ({"ring", "spots": [[e, n, ft]], "pins"}) grades the ring to one
smooth surface through the spots, meeting the ground as it stands along the pins (terraces-model). With
"cut_polygons_2913", each polygon is a cut: inside each polygon
the grid is lowered to follow the model's sunken surface, its bank falling from grade_ft at the polygon's edge by
sunken_ft over bank_run_ft, then level on the floor, and set CLEAR ft below it, so the detail model draws over it.
A mesh made from the grid joins points up to SPACING * 1.42 apart (spacing = the mesh's cell, default the grid's),
so the bank is lowered as if it began that far out, and points that far outside the polygon go down too: then no
mesh triangle can rise through the bank. The model covers that dip with its apron (apron_ft, at least that wide). Cells only go down, never up. x0 / y1 are the grid's west and
north edges (the corner of the top-left cell), cell its size in ft. Returns the number of cells lowered.
"""
import json
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parent.parent
CLEAR = 0.4          # ft the grid sits under the model's surface
WATER_BED = 15.0     # ft, city datum: the bed cut under added water (the lake stands at 18)
FEATHER = 30.0       # ft over which graded ground blends back to the survey


def load_cuts():
    cuts = []
    for p in sorted(ROOT.glob("*-model/out/placement.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("grade_hold"):                         # a model still in review: its grading waits until it goes in the viewer
            continue
        for ring in d.get("grade_polygons_2913", []):
            cuts.append({"poly": Polygon(ring), "grade": float(d["grade_ft"]), "plane": d.get("grade_plane_2913"), "level": True, "src": p.parent.parent.name})
        for gs in d.get("grid_surfaces_2913", []):      # one surface given as a grid of levels in the model's own frame
            cuts.append({"poly": Polygon(gs["ring"]), "surface": (np.array(gs["origin"]), np.array([gs["x_axis"], gs["z_axis"]]) / gs["step_ft"], np.array(gs["levels"], float)),
                         "level": True, "src": p.parent.parent.name, "feather": float(gs.get("feather_ft", FEATHER))})
        for pp in d.get("profile_polygons_2913", []):   # graded to a profile along an axis (a stairway's slope)
            cuts.append({"poly": Polygon(pp["ring"]), "axis": shapely.LineString(pp["axis"]),
                         "profile": np.array(pp["profile"], float), "level": True, "src": p.parent.parent.name,
                         "feather": float(pp.get("feather_ft", FEATHER)),
                         "lower_only": bool(pp.get("lower_only")),
                         **({"order": pp["grade_order"]} if "grade_order" in pp else {})})   # a steeper bank where the fair made one
        for ss in d.get("spot_surfaces_2913", []):      # a smooth surface through spot heights, tied to the ground at its pins
            cuts.append({"poly": Polygon(ss["ring"]), "spots": np.array(ss["spots"], float), "pins": ss.get("pins", []),
                         "level": True, "src": p.parent.parent.name, "feather": float(ss.get("feather_ft", FEATHER)),
                         **({"order": ss["grade_order"]} if "grade_order" in ss else {})})   # one surface may be graded later than its model
        for ring in d.get("cut_polygons_2913", []):
            cuts.append({"poly": Polygon(ring), "grade": float(d["grade_ft"]), "plane": d.get("grade_plane_2913"), "depth": float(d["sunken_ft"]),
                         "run": float(d.get("bank_run_ft", 0.0)), "src": p.parent.parent.name})
    # "grade_clear_2913": ground one model keeps for itself (a lawn on its plaza): other models' level polygons are cut
    # back from it, so their banks fall outside it
    clear = {}
    for p in sorted(ROOT.glob("*-model/out/placement.json")):
        for ring in json.loads(p.read_text(encoding="utf-8")).get("grade_clear_2913", []):
            clear.setdefault(p.parent.parent.name, []).append(Polygon(ring))
    for c in cuts:
        for src, polys in clear.items():
            if c["src"] != src and c.get("level") and "spots" not in c:
                for q in polys:
                    if c["poly"].intersects(q):
                        g = c["poly"].difference(q)
                        c["poly"] = max(getattr(g, "geoms", [g]), key=lambda h: h.area)
    # "grade_order": a model graded after its neighbours (default 0), so its own measured ground wins where they overlap
    order = {p.parent.parent.name: json.loads(p.read_text(encoding="utf-8")).get("grade_order", 0) for p in ROOT.glob("*-model/out/placement.json")}
    cuts.sort(key=lambda c: c.get("order", order.get(c["src"], 0)))
    # "water_polygons_2913": water let into the graded ground (the inlet by the Hungarian Rest.), after every other grading
    for ring in water_rings():
        cuts.append({"poly": Polygon(ring).buffer(-1.0), "axis": shapely.LineString(ring[:2]), "profile": np.array([[0.0, WATER_BED], [1.0, WATER_BED]]),
                     "level": True, "src": "water", "feather": 10.0})
    return cuts


def water_rings():
    """Every model's "water_polygons_2913" rings; build_viewer.py and fair_rest.py add them to the drawn lake."""
    return [r for p in sorted(ROOT.glob("*-model/out/placement.json"))
            for r in json.loads(p.read_text(encoding="utf-8")).get("water_polygons_2913", [])]


def placed(key):
    """Every placed model's entries under a placement.json key (none from a model still on hold)."""
    d = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ROOT.glob("*-model/out/placement.json"))]
    return [r for q in d if not q.get("grade_hold") for r in q.get(key, [])]


def land_rings():
    """"land_polygons_2913": ground a model builds above the lake where the 1902 survey reads under 18 ft (the peninsula's
    south end); build_viewer.py, fair_rest.py and the archive's export take it out of the drawn lake."""
    return placed("land_polygons_2913")


def _spot_surface(c, grid, x0, y1, cell, datum):
    """Thin-plate surface through the spots and the ground as it stands every 12 ft along the pins (heights less datum)."""
    from scipy.interpolate import RBFInterpolator
    P = [list(p) for p in c["spots"]]
    for pin in c["pins"]:
        ln = shapely.LineString(pin)
        for t in np.linspace(0, ln.length, max(2, int(ln.length / 12) + 1)):
            q = ln.interpolate(t); r, k = int((y1 - q.y) / cell), int((q.x - x0) / cell)
            if 0 <= r < grid.shape[0] and 0 <= k < grid.shape[1] and np.isfinite(grid[r, k]):
                P.append([q.x, q.y, float(grid[r, k]) - datum])
    P = np.array(P); o = P[:, :2].mean(axis=0)
    f = RBFInterpolator((P[:, :2] - o) / 100.0, P[:, 2], kernel="thin_plate_spline", smoothing=0.002)
    return lambda q: f((q - o) / 100.0)


def _tilt(c, pts):
    """"grade_plane_2913" [e0, n0, rise per ft east, per ft north]: grade_ft holds at (e0, n0) and the graded ground slopes from there."""
    if not c.get("plane"):
        return 0.0
    e0, n0, a, b = c["plane"]
    return a * (shapely.get_x(pts) - e0) + b * (shapely.get_y(pts) - n0)


def apply_cuts(grid, x0, y1, cell, cuts=None, spacing=None, datum=0.0):
    """datum: ft added to the placements' grades (city datum) for a grid on another datum (NAVD88: +2.10)."""
    cuts = load_cuts() if cuts is None else cuts
    H, W = grid.shape
    n = 0
    for c in cuts:
        lvl = c.get("level", False)
        reach = 1.42 * (spacing or cell)
        fe = c.get("feather", FEATHER)
        pad = fe if lvl else reach
        x_a, y_a, x_b, y_b = c["poly"].bounds
        x_a, y_a, x_b, y_b = x_a - pad, y_a - pad, x_b + pad, y_b + pad
        c0, c1 = max(int((x_a - x0) / cell) - 1, 0), min(int((x_b - x0) / cell) + 2, W)
        r0, r1 = max(int((y1 - y_b) / cell) - 1, 0), min(int((y1 - y_a) / cell) + 2, H)
        if c0 >= c1 or r0 >= r1:
            continue
        cc, rr = np.meshgrid(np.arange(c0, c1), np.arange(r0, r1))
        pts = shapely.points(x0 + (cc + 0.5) * cell, y1 - (rr + 0.5) * cell)
        if lvl:                                   # graded level, blended back to the survey outside
            out = shapely.distance(c["poly"], pts)
            near = out < fe
            g = grid[rr[near], cc[near]]
            ok = np.isfinite(g)
            w = (out[near] / fe)[ok]
            r, k = rr[near][ok], cc[near][ok]
            if "spots" in c:
                grade = _spot_surface(c, grid, x0, y1, cell, datum)(np.c_[shapely.get_x(pts[near][ok]), shapely.get_y(pts[near][ok])])
            elif "surface" in c:                    # between the grid's points; past its edge, the edge's level
                from scipy.ndimage import map_coordinates
                o, ax, lv = c["surface"]
                grade = map_coordinates(lv, ax @ (np.c_[shapely.get_x(pts[near][ok]), shapely.get_y(pts[near][ok])] - o).T, order=1, mode="nearest")
            elif "profile" in c:                    # the grade at each point from its station along the axis
                st = shapely.line_locate_point(c["axis"], pts[near][ok])
                grade = np.interp(st, c["profile"][:, 0], c["profile"][:, 1])
            else:
                grade = c["grade"] + _tilt(c, pts[near][ok])
            v = grade + datum + (g[ok] - grade - datum) * w
            grid[r, k] = np.minimum(v, g[ok]) if c.get("lower_only") else v     # under a model's own floor: never raised (the Trail's Venice)
            n += int(near.sum())
            continue
        inside = shapely.contains(c["poly"], pts)
        d = np.where(inside, shapely.distance(c["poly"].exterior, pts), -shapely.distance(c["poly"], pts))
        sel = d > -reach
        if not sel.any():
            continue
        run = max(c["run"], 1e-6)
        surf = c["grade"] + _tilt(c, pts[sel]) + datum - c["depth"] * np.clip((d[sel] + reach) / run, 0.0, 1.0) - CLEAR
        r, k = rr[sel], cc[sel]
        grid[r, k] = np.minimum(grid[r, k], surf)
        n += int(sel.sum())
    return n
