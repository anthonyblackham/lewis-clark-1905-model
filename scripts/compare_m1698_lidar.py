r"""M/1698 surface (build_m1698_surface.py) against today's ground: DOGAMI 2019 lidar on the city datum.

    python scripts/compare_m1698_lidar.py

today = balch_hills_dem (3 ft, NAVD88) - 2.10 (1896 city datum), sampled bilinearly onto the m1698_dem grid.
Prints the raw difference (sheet - today) overall, by height band, by source line (hand / scribe), by distance
from today's roads (osm_roads_m1698.json) and by today's slope, and a shift search (the lidar moved by up to
30 ft each way). Draws qgis/review/m1698_vs_lidar.png: the difference after OFFSET (the sheet's datum offset from
the index-line fit), with the combined contours and today's roads.
"""
import json
from pathlib import Path

import cv2
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from pyogrio.raw import read  # noqa: E402
from pyproj import Transformer  # noqa: E402
from shapely import from_wkb  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
T = ROOT / "qgis" / "terrain"
OFFSET = 3.4  # ft the sheet reads high (topo_index.md, index-line fit)


def grid(name):
    a = cv2.imread(str(T / f"{name}.tif"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    return a, [float(v) for v in (T / f"{name}.tfw").read_text().split()]


def sample(lid, lw, X, Y):
    mx, my = ((X - lw[4]) / lw[0]).astype(np.float32), ((Y - lw[5]) / lw[3]).astype(np.float32)
    return cv2.remap(lid, mx, my, cv2.INTER_LINEAR, borderValue=-9999).astype(float)


def bands(label, d, keys, edges):
    for lo, hi in zip(edges[:-1], edges[1:]):
        s = ~np.isnan(d) & (keys >= lo) & (keys < hi)
        if s.sum():
            v = d[s]
            print(f"  {label} {lo:g}-{hi:g}: median {np.median(v):+.1f}, IQR {np.percentile(v, 25):+.1f}..{np.percentile(v, 75):+.1f}, "
                  f"share {s.sum() / (~np.isnan(d)).sum():.0%}")


def main():
    m, mw = grid("m1698_dem")
    lid, lw = grid("balch_hills_dem")
    H, W = m.shape
    X, Y = np.meshgrid(mw[4] + np.arange(W) * mw[0], mw[5] + np.arange(H) * mw[3])
    today = sample(lid, lw, X, Y)
    ok = (m != -9999) & (today > -1000)
    city = np.where(ok, today - 2.10, np.nan)
    d = np.where(ok, m - city, np.nan)
    v = d[ok]
    print(f"sheet - today: median {np.median(v):+.2f} ft, IQR {np.percentile(v, 25):+.1f}..{np.percentile(v, 75):+.1f}, "
          f"5-95% {np.percentile(v, 5):+.1f}..{np.percentile(v, 95):+.1f} ({ok.sum():,} cells)")
    bands("height", d, m, list(range(290, 591, 30)))

    meta, _, g, f = read(ROOT / "qgis" / "expo-model.gpkg", layer="m1698_contours_combined")
    F = dict(zip(meta["fields"], f))
    by = {}
    for geom, e, src in zip(from_wkb(g), F["elev"], F["source"]):
        xy = np.array(geom.segmentize(4).coords)
        z = sample(lid, lw, xy[:, 0].reshape(1, -1), xy[:, 1].reshape(1, -1)).ravel()
        by.setdefault(src, []).extend((e - (z[z > -1000] - 2.10)).tolist())
    for src, vals in by.items():
        print(f"  on the {src} lines: median {np.median(vals):+.1f}, IQR {np.percentile(vals, 25):+.1f}..{np.percentile(vals, 75):+.1f}")

    tr = Transformer.from_crs(4326, 2913, always_xy=True)
    roads = [(np.array([tr.transform(p["lon"], p["lat"]) for p in el["geometry"]]), el.get("tags", {}).get("name"))
             for el in json.load(open(T / "osm_roads_m1698.json"))["elements"] if el["type"] == "way" and "geometry" in el]
    mask = np.zeros((H, W), np.uint8)
    for xy, _ in roads:
        cv2.polylines(mask, [np.c_[(xy[:, 0] - mw[4]) / mw[0], (xy[:, 1] - mw[5]) / mw[3]].round().astype(np.int32)], False, 1, 1)
    bands("ft from a road", d, cv2.distanceTransform(1 - mask, cv2.DIST_L2, 5) * mw[0], [0, 30, 60, 100, 200, 1e9])
    gy, gx = np.gradient(city, mw[0])
    bands("today's slope deg", d, np.degrees(np.arctan(np.hypot(gx, gy))), [0, 10, 20, 30, 40, 90])
    best = []
    for dx in range(-30, 31, 5):
        for dy in range(-30, 31, 5):
            t = sample(lid, lw, X + dx, Y + dy)
            o = ok & (t > -1000)
            dd = (m - (t - 2.10))[o][::7]
            best.append((np.median(np.abs(dd - np.median(dd))), dx, dy))
    best.sort()
    print("shift search (spread, dx, dy):", [(round(float(s), 2), x, y) for s, x, y in best[:3]])

    ext = [mw[4], mw[4] + W * mw[0], mw[5] + H * mw[3], mw[5]]
    fig, ax = plt.subplots(figsize=(17, 8.5))
    im = ax.imshow(d - OFFSET, extent=ext, cmap="RdBu_r", vmin=-20, vmax=20, interpolation="nearest")
    for geom, e in zip(from_wkb(g), F["elev"]):
        ax.plot(*geom.xy, color="k", lw=0.9 if e % 50 == 0 else 0.3, alpha=0.6)
        if e % 50 == 0:
            p = geom.interpolate(0.5, normalized=True)
            ax.text(p.x, p.y, int(e), fontsize=7)
    for xy, nm in roads:
        ax.plot(xy[:, 0], xy[:, 1], color="#2a2", lw=1.6, alpha=0.85)
        mid = xy[len(xy) // 2]
        if nm and len(xy) > 3 and ext[0] < mid[0] < ext[1] and ext[2] < mid[1] < ext[3]:
            ax.text(*mid, nm, fontsize=7, color="#060")
    ax.set_xlim(ext[:2]); ax.set_ylim(ext[2:]); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"M/1698 (Nov 1906) minus today's ground (DOGAMI 2019 lidar, city datum), after the sheet's {OFFSET} ft offset.\n"
                 "Red = 1906 ground higher (cut since), blue = lower (filled since). Green = today's roads (OSM). "
                 "Contours: combined trace.", fontsize=11)
    fig.colorbar(im, ax=ax, shrink=0.7).set_label("ft")
    plt.tight_layout()
    plt.savefig(ROOT / "qgis" / "review" / "m1698_vs_lidar.png", dpi=90)


if __name__ == "__main__":
    main()
