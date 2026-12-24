r"""Pence's spoil flumes (winter 1906-07) as model structures, from the 11 Mar 1907 Oregonian picture.

    python scripts/build_flumes_1907.py

Source: qgis/terrain/scotch_nubbin_1907_photo.gpkg layer oregonian_1907_cut_and_flumes (kind "spoil flume"; the
picture's flumes ray-cast onto today's lidar from its solved camera, scripts/cam1907). Each line becomes a run of
short segments: a box flume WIDTH ft wide with SIDE ft sides on a trestle TRESTLE ft above the ground before the cuts
(the same composite as the 1907 comparison: today's lidar with the hills piece and the 1902-03 grounds laid in, so near
the bridge the posts stand on the pre-fill gulch floor), posts every POST_EVERY ft. City datum.
Writes data/model_flumes_1907.csv (columns as data/model_structures.csv). build_block_model.py adds these rows to the
hills model (hills_1906, shifted to its datum, +OFFSET; they show with the "Hills before the cuts" button) and to the
1902-03 grounds model (combined, for the run north of Thurman St to the Trail, which shows in the fair view though it
dates from 1906-07; author's choice, 2026-11-13).
Positions near the bridge lean toward the camera (the floor there is now ~55 ft higher; notes, westover_fill.md).
"""
import csv
import sys
from pathlib import Path

import numpy as np
from pyogrio.raw import read
from shapely import from_wkb

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "cam_lifesaving"))
import solve_render as S  # noqa: E402

TRESTLE, WIDTH, SIDE, POST_EVERY, SEG = 8.0, 4.0, 2.0, 16.0, 40.0
CLEAR = 6.0    # ft: the deck stays at least this far above the ground
# Below the junction the picture's line (down the gulch floor and on north) is probably the artist's (author, 2026-11-13).
# The documented route instead: "along the hillsides ... across Macleay Gulch on a bridge, through the old Klondike
# mining building, and across the Trail and the Bridge of Nations on a high pipe line" (Morning Oregonian 7 Mar 1907),
# the gulch crossing on a ~40 ft trestle at the line of Savier St near 31st (Oregonian 16 Feb 1907), with its west
# bent lower than the east (Corvallis Times 19 Feb 1907). Vertices: E, N, planned deck (city datum, falling all the way);
# only the crossing is pinned by a source, the rest is the most direct line that keeps falling and clears the ground
# (east wall of the gulch and under the Thurman bridge, past the Pence office in the old Emergency Hospital, the Klondike building, the Trail,
# the Bridge of Nations, to the Government Building fill).
ROUTE = [(7634916, 688577, 125), (7635040, 688735, 112), (7635160, 688745, 108), (7635300, 688950, 104),
         (7635315, 689120, 100), (7635300, 689250, 95), (7635460, 689360, 88), (7635600, 689450, 80), (7635540, 689900, 60),
         (7635474, 690256, 45), (7635436, 691001, 40), (7635195, 692204, 38), (7635043, 692980, 35)]


def main():
    m, _, g, d = read(ROOT / "qgis" / "terrain" / "scotch_nubbin_1907_photo.gpkg", layer="oregonian_1907_cut_and_flumes")
    f = dict(zip(m["fields"], d))
    before, today, water, gx, gy, cell = S.grounds()
    def zat(x, y):   # ground before the cuts; NaN off the grid (north of it the route is over the lake / peninsula)
        r, c = int(round((gy[0, 0] - y) / cell)), int(round((x - gx[0, 0]) / cell))
        return float(before[r, c]) if 0 <= r < before.shape[0] and 0 <= c < before.shape[1] else float("nan")
    fields = list(next(csv.DictReader(open(ROOT / "data" / "model_structures.csv", encoding="utf-8-sig"))).keys())
    rows = []
    from shapely import LineString
    feats = [(gg, n_) for gg, n_, k_ in zip(from_wkb(g), f["name"], f["kind"])
             if k_ == "spoil flume" and n_ != "flume_to_bridge_and_trail"]
    feats.append((LineString([(x, y) for x, y, _ in ROUTE]), "documented route, junction to the Government Building"))
    write_route()
    for geom, name in feats:
        if name.startswith("documented"):
            line = geom.segmentize(SEG)
            xy = np.array(line.coords)[:, :2]
            d = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
            dv = np.r_[0, np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(ROUTE[:-1], ROUTE[1:])])]
            z = np.interp(d, dv, [r[2] for r in ROUTE])
            z = np.fmax(z, np.array([zat(x, y) for x, y in xy]) + CLEAR)   # fmax: off the grid, the planned deck
        else:
            line = geom.simplify(3.0).segmentize(SEG)   # the cast lines are dense; 3 ft keeps their shape
            xy = np.array(line.coords)[:, :2]
            z = np.array([zat(x, y) for x, y in xy]) + TRESTLE
        for i in range(len(xy) - 1):
            rows.append({"name": f"Spoil flume 1906-07 ({name})", "kind": "flume",
                         "e0": f"{xy[i, 0]:.1f}", "n0": f"{xy[i, 1]:.1f}", "e1": f"{xy[i + 1, 0]:.1f}", "n1": f"{xy[i + 1, 1]:.1f}",
                         "width_ft": str(WIDTH), "deck_ft": f"{z[i]:.1f}", "deck_end_ft": f"{z[i + 1]:.1f}",
                         "deck_thick_ft": "1.5", "pier_every_ft": str(POST_EVERY), "pier_ft": "1.5", "rail_ft": str(SIDE),
                         "source": "Morning Oregonian 11 Mar 1907 p12 picture, ray-cast from the solved camera (scripts/cam1907)",
                         "note": f"box flume on a ~{TRESTLE:.0f} ft trestle over the ground before the cuts; heights estimated",
                         "ring": ""})
        print(f"{name}: {len(xy) - 1} segments, {line.length:.0f} ft, deck {z.min():.0f}-{z.max():.0f} ft")
    out = ROOT / "data" / "model_flumes_1907.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)
    print("wrote", out, len(rows), "segments")


def write_route():
    """The documented route as its own layer in the 1907 GeoPackage (the picture's linework is left as drawn)."""
    from pyogrio.raw import write
    from shapely import LineString, to_wkb
    gp = ROOT / "qgis" / "terrain" / "scotch_nubbin_1907_photo.gpkg"
    write(gp, np.array([to_wkb(LineString([(x, y) for x, y, _ in ROUTE]))], dtype=object),
          [np.array(["Pence spoil route below the junction, as documented (Mar 1907)"], dtype=object),
           np.array([", ".join(str(z) for *_, z in ROUTE)], dtype=object),
           np.array(["Oregonian 7 Mar 1907 (route), 16 Feb 1907 (Savier / 31st crossing); Corvallis Times 19 Feb 1907; "
                     "between the crossing and the Klondike building a best fit"], dtype=object)],
          fields=["name", "planned_deck_ft", "source"], layer="pence_spoil_route_1907_documented", driver="GPKG",
          geometry_type="LineString", crs="EPSG:2913", append=False)


if __name__ == "__main__":
    main()
