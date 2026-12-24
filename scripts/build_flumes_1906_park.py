r"""Pence's park flume, pipe and first spoil line (winter 1905-06 on) as model structures, from the author's trace.

    python scripts/build_flumes_1906_park.py

Source (the author's, read only): qgis/terrain/pence_flumes_1906_trace.gpkg layer flume_lines, traced on the Parks
Department "Contours along Forestry Extension" sheet (c. 1909-10, flumes in pencil), TPS-georeferenced:
  line 0  the park flume, from the intake pond on Balch Creek (W of the 1897 park) along the canyon's north wall to the
          headgate box ("AA" on the Oregonian's 1 Mar 1906 bird's-eye); ~12 ft fall over 3,444 ft
  lines 1-2  from the box to the first workings in the valley behind the knoll: the pipe to the giants (on the ground)
  line 3  "Spoil": from E of the knob NE down the north side of Balch Gulch toward Thurman St
Ground before the cuts = hills_1906_dem - OFFSET (city datum; includes the Nubbin and the pre-fill gulch) where it has
data, else today's lidar (balch_hills_dem - 2.10); the park and the canyon wall were never cut.
Decks (city datum): a flume must keep falling, so deck = reverse running max of max(grade, ground + CLEAR): never
rising downstream and never below ground + CLEAR, trestles where it crosses ravines. Park flume grade = straight line
from intake + 5 to box + 5 ft; spoil flume = ground + TRESTLE. Writes data/model_flumes_1906_park.csv (columns as
data/model_structures.csv); build_block_model.py adds it to the hills_1906 model (+OFFSET), placing it off the hills
patch too (piers to today's ground there).
"""
import csv
import sys
from pathlib import Path

import cv2
import numpy as np
from pyogrio.raw import read
from shapely import from_wkb

ROOT = Path(__file__).resolve().parent.parent
T = ROOT / "qgis" / "terrain"
sys.path.insert(0, str(ROOT / "scripts"))
from compare_m1698_lidar import OFFSET  # noqa: E402

CITY, SEG, CLEAR, TRESTLE = 2.10, 40.0, 3.0, 6.0


def sampler(name, shift):
    a = cv2.imread(str(T / f"{name}.tif"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    w = [float(v) for v in (T / f"{name}.tfw").read_text().split()]

    def at(x, y):
        c, r = int(round((x - w[4]) / w[0])), int(round((w[5] - y) / -w[3]))
        if 0 <= r < a.shape[0] and 0 <= c < a.shape[1] and a[r, c] > -9000:
            return float(a[r, c]) - shift
        return float("nan")
    return at


def main():
    hills, today = sampler("hills_1906_dem", OFFSET), sampler("balch_hills_dem", CITY)
    ground = lambda x, y: (lambda h: h if np.isfinite(h) else today(x, y))(hills(x, y))
    m, _, g, d = read(T / "pence_flumes_1906_trace.gpkg", layer="flume_lines")
    notes = dict(zip(m["fields"], d))["note"]
    fields = list(next(csv.DictReader(open(ROOT / "data" / "model_structures.csv", encoding="utf-8-sig"))).keys())
    rows = []
    for i, (q, note) in enumerate(zip(from_wkb(g), notes)):
        line = q.simplify(2.0).segmentize(SEG)
        xy = np.array(line.coords)[:, :2]
        gz = np.array([ground(x, y) for x, y in xy])
        if i == 0:                                    # the park flume, on a steady grade
            dist = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
            grade = np.interp(dist, [0, dist[-1]], [gz[0] + 5, gz[-1] + 5])
            deck = np.maximum.accumulate(np.maximum(grade, gz + CLEAR)[::-1])[::-1]
            name, kind, width, rail, piers = "Park flume 1906 (Macleay Park)", "flume", 4.0, 2.0, 16.0
            src_note = "box flume on trestles along the canyon's north wall; deck on a steady grade, heights estimated"
        elif note == "Spoil":
            deck = np.maximum.accumulate((gz + TRESTLE)[::-1])[::-1]
            name, kind, width, rail, piers = "Spoil flume 1906 (down Balch Gulch)", "flume", 4.0, 2.0, 16.0
            src_note = "spoil flume on trestles, falling all the way; over the pre-fill gulch floor; heights estimated"
        else:                                         # the pipe to the giants, laid on the ground
            deck = gz + 1.5
            name, kind, width, rail, piers = "Pipe to the giants 1906", "pipe", 1.5, 0.0, 9999.0
            src_note = "pressure pipe from the headgate box to the first workings, on the ground"
        for k in range(len(xy) - 1):
            rows.append({"name": name, "kind": kind,
                         "e0": f"{xy[k, 0]:.1f}", "n0": f"{xy[k, 1]:.1f}", "e1": f"{xy[k + 1, 0]:.1f}",
                         "n1": f"{xy[k + 1, 1]:.1f}", "width_ft": str(width), "deck_ft": f"{deck[k]:.1f}",
                         "deck_end_ft": f"{deck[k + 1]:.1f}", "deck_thick_ft": "1.0" if kind == "pipe" else "1.5",
                         "pier_every_ft": str(piers), "pier_ft": "1.5", "rail_ft": str(rail),
                         "source": "author's trace on the Parks Dept 'Contours along Forestry Extension' sheet (c. 1909-10)",
                         "note": src_note, "ring": ""})
        print(f"{name}: {len(xy) - 1} segments, {line.length:.0f} ft, deck {deck.max():.0f} -> {deck.min():.0f} ft, "
              f"tallest trestle {np.nanmax(deck - gz):.0f} ft")
    out = ROOT / "data" / "model_flumes_1906_park.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)
    print("wrote", out, len(rows), "segments")


if __name__ == "__main__":
    main()
