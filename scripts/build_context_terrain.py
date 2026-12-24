r"""Today's ground over the whole massing-viewer footprint, as a compact heightfield the viewer meshes itself.

    python scripts/fetch_lidar.py --bbox <basemap extent> --cell 6 --name viewer_footprint   (once)
    python scripts/build_context_terrain.py

It replaces the viewer's flat map table: the basemaps drape over it, "Elevation" shows it as a gray hillshade,
and the historical pieces sit in it. Reads qgis/terrain/viewer_footprint_dem.tif (DOGAMI 2019 lidar, NAVD88,
6 ft, the basemap extent of basemap_extent.json), averages it to CELL ft, moves it to the city datum
(- 2.10) and classes each cell:
  1 context    today's ground, always shown
  2 hill       the 1906 hills' footprint (M/1698 + M/1697, hills_1906_dem): shown unless the 1906 hill is (it has its own surface)
  3 grounds    the combined 1902-03 terrain's footprint: never shown (that terrain, or its lidar twin, covers it)
Writes qgis/terrain/context_terrain.bin, cell-centre rows north to south:
  uint16 height (ft * 10 + 1000), then uint8 class, then uint8 gray hillshade, each W x H
and context_terrain.json (grid, extent). build_viewer.py ships both.
"""
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
T = ROOT / "qgis" / "terrain"
CELL = 12.0
CITY_DATUM = 2.10


def sample_valid(name, X, Y):
    """True where the grid `name` has data at (X, Y) (nearest cell)."""
    a = cv2.imread(str(T / f"{name}.tif"), cv2.IMREAD_UNCHANGED)
    w = [float(v) for v in (T / f"{name}.tfw").read_text().split()]
    c = np.round((X - w[4]) / w[0]).astype(int); r = np.round((Y - w[5]) / w[3]).astype(int)
    ok = (c >= 0) & (c < a.shape[1]) & (r >= 0) & (r < a.shape[0])
    out = np.zeros(X.shape, bool)
    out[ok] = a[r[ok], c[ok]] > -9000
    return out


def main():
    src = cv2.imread(str(T / "viewer_footprint_dem.tif"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    sw = [float(v) for v in (T / "viewer_footprint_dem.tfw").read_text().split()]
    k = int(round(CELL / sw[0]))
    H, W = src.shape[0] // k, src.shape[1] // k
    z = src[:H * k, :W * k].reshape(H, k, W, k).mean(axis=(1, 3)) - CITY_DATUM
    x0c, y0c = sw[4] - sw[0] / 2 + CELL / 2, sw[5] - sw[3] / 2 - CELL / 2   # first cell centre (top-left)
    X, Y = np.meshgrid(x0c + np.arange(W) * CELL, y0c - np.arange(H) * CELL)
    cls = np.ones((H, W), np.uint8)
    cls[sample_valid("hills_1906_dem", X, Y)] = 2
    cls[sample_valid("combined_dem", X, Y)] = 3
    dzdy, dzdx = np.gradient(z * 1.5, -CELL, CELL)
    slope, aspect = np.arctan(np.hypot(dzdx, dzdy)), np.arctan2(dzdy, -dzdx)
    az, alt = np.radians(315), np.radians(45)
    hs = np.clip(np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - (np.pi / 2 - aspect)), 0, 1)
    shade = (70 + hs * 175).astype(np.uint8)
    h16 = np.clip(np.round(z * 10 + 1000), 0, 65535).astype("<u2")
    (T / "context_terrain.bin").write_bytes(h16.tobytes() + cls.tobytes() + shade.tobytes())
    meta = {"W": W, "H": H, "cell_ft": CELL, "x0": x0c, "y0": y0c, "datum": "city (NAVD88 - 2.10)",
            "source": "DOGAMI 2019 OLC Metro 3DEP bare earth, via fetch_lidar.py --name viewer_footprint"}
    (T / "context_terrain.json").write_text(json.dumps(meta, indent=1))
    print(f"context_terrain: {W} x {H} cells at {CELL} ft, {z.min():.0f}-{z.max():.0f} ft city datum; "
          f"classes context {np.mean(cls == 1):.0%}, hill {np.mean(cls == 2):.1%}, grounds {np.mean(cls == 3):.0%}; "
          f"{(T / 'context_terrain.bin').stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
