r"""Render the 1905 fairgrounds basemap from the working layers (for the then/now slider and review).

    python scripts/fair_basemap_render.py [out.jpg|out.png] [--overlay] [--margin=FT] [--width=PX] [--base]

--base (2026-11-27): read the same layers from the common base (../portland-base/base.gpkg) instead of the
project GeoPackages; the usual route is portland-base/scripts/build_scene.py then_and_now.

Writes <out>.json beside the image with its EPSG:2913 bounds.

--overlay leaves out the ground and draws the lake as a clear wash, on a transparent background (save as .png),
for laying over the modern aerial.

Layers: lewis-and-clark-exposition.gpkg fairgrounds_footprint (Land, Lake), expo-model.gpkg sanborn_structures (roads,
walkways, bridge, buildings), sanborn_Lines (fence), and expo-model.gpkg buildings for any building not yet redrawn in
sanborn_structures. Frame = the slider's frame (the buildings' extent + 500 ft).
"""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from pyogrio.raw import read
from shapely import from_wkb
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parents[1]
Q = HERE / "qgis"
COL = dict(paper="#ebe5d6", land="#e3dcc4", lake="#9fc4d6", shore="#4f86a3", road="#cdbf9f", road_edge="#a8977a",
           walk="#d9cfb4", bridge="#b98a55", building="#e8c66a", building_edge="#7a4e1f", city="#cfc8b8",
           fence="#5a4632", ink="#3a2410")


def layer(f, name):
    m, _, g, d = read(f, layer=name)
    fl = dict(zip(m["fields"], d))
    return [(q, {k: v[i] for k, v in fl.items()}) for i, q in enumerate(from_wkb(g)) if q is not None]


def fill(ax, q, fc, ec=None, lw=0.0, z=1, hatch=None):
    """Fill polygons with their holes left open (a compound path), so what lies beneath shows through them."""
    from matplotlib.path import Path as MPath
    from matplotlib.patches import PathPatch
    for p in getattr(q, "geoms", [q]):
        if p.geom_type != "Polygon":
            continue
        if p.is_empty:
            continue
        verts, codes = [], []
        for ring in [p.exterior, *p.interiors]:
            c = [xy[:2] for xy in ring.coords]
            if len(c) < 4:
                continue
            verts += c
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(c) - 2) + [MPath.CLOSEPOLY]
        if not verts:
            continue
        ax.add_patch(PathPatch(MPath(verts, codes), facecolor=fc, edgecolor=ec or "none", lw=lw, zorder=z,
                               hatch=hatch))


BASE = HERE.parent / "portland-base" / "base.gpkg"


def base_layers():
    """The same inputs from the common base (portland-base/base.gpkg), in the shapes main() uses:
    buildings rows (role city -> status city), the fence as lines, land and lake, and the 'sanborn_structures'
    list (fair roads, walks and bridge from fair_ways, plus the redrawn building parts)."""
    S = layer(BASE, "structures")
    bld = [(q, {"status": "city" if a["role"] == "city" else "fair", "display_name": a["name"], "area_sqft": q.area})
           for q, a in S if a["source"] == "buildings"]
    red = [(q, {"kind": a["kind"], "label": a["name"]}) for q, a in S if a["source"] == "sanborn_structures"]
    ways = [(q, {"kind": a["kind"], "label": a["name"]}) for q, a in layer(BASE, "fair_ways")]
    G = layer(BASE, "grounds")
    fence = [p.exterior for q, a in G if a["kind"] == "fence" for p in getattr(q, "geoms", [q])]
    land = [(q, {"kind": "land"}) for q, a in G if a["kind"] == "fair ground"]
    lake = [(q, {"kind": "lake"}) for q, a in layer(BASE, "water")
            if a["kind"] == "lake" and a["preferred"] == 1 and a["year_from"] == 1905]
    return bld, ways + red, fence, land + lake


def main(out, W=1600, overlay=False, margin=500, base=False):
    if base:
        bld, st_all, fence_lines, footprint = base_layers()
    else:
        bld = layer(Q / "expo-model.gpkg", "buildings")
        st_all = layer(Q / "expo-model.gpkg", "sanborn_structures")
        fence_lines = [q for q, a in layer(Q / "expo-model.gpkg", "sanborn_Lines") if str(a.get("kind")).lower() == "fence"]
        footprint = layer(Q / "lewis-and-clark-exposition.gpkg", "fairgrounds_footprint")
    b = np.array([q.bounds for q, _ in bld])
    X0, Y0, X1, Y1 = b[:, 0].min() - margin, b[:, 1].min() - margin, b[:, 2].max() + margin, b[:, 3].max() + margin
    H = int(round(W * (Y1 - Y0) / (X1 - X0)))
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    if overlay:
        ax.set_facecolor("none")
        fig.patch.set_alpha(0)
    else:
        ax.set_facecolor(COL["paper"])
        fig.patch.set_facecolor(COL["paper"])
    from shapely.ops import polygonize
    grounds = unary_union(list(polygonize(unary_union(fence_lines)))) if fence_lines else None   # inside the fence
    clip = (lambda q: q.intersection(grounds)) if grounds is not None and not grounds.is_empty else (lambda q: q)
    for q, a in footprint:
        k = str(a.get("kind")).lower()
        if k == "land":
            if overlay:                                      # over the aerial: a light sand wash, inside the fence only
                fill(ax, clip(q), (0.93, 0.86, 0.66, 0.42), z=1)
            else:
                fill(ax, q, COL["land"], z=1)
    for q, a in footprint:
        if str(a.get("kind")).lower() == "lake":
            if overlay:                                      # over the aerial: a clear blue wash with a firm shore
                for p in getattr(q, "geoms", [q]):
                    x, y = p.exterior.xy
                    ax.fill(x, y, facecolor=(0.35, 0.62, 0.80, 0.42), edgecolor=(0.12, 0.33, 0.52, 0.95), lw=1.6, zorder=2)
            else:
                fill(ax, q, COL["lake"], COL["shore"], 1.2, z=2)
    st = [(clip(q), a) for q, a in st_all]
    st = [(q, a) for q, a in st if not q.is_empty]
    bld = [(clip(q), a) for q, a in bld if str(a.get("status")) != "city"]   # fair buildings only, inside the fence
    bld = [(q, a) for q, a in bld if not q.is_empty]
    for q, a in st:
        k, lab = str(a.get("kind")).lower(), str(a.get("label")).lower()
        if lab == "road" or k == "road":
            fill(ax, q, COL["road"], COL["road_edge"], 0.6, z=3)
        elif "walkway" in k or "esplanade" in k:
            fill(ax, q, COL["walk"], COL["road_edge"], 0.5, z=3.5)
    for q, a in st:
        if str(a.get("kind")).lower() == "bridge":
            fill(ax, q, COL["bridge"], COL["building_edge"], 0.8, z=4)
    redrawn = unary_union([q for q, a in st if str(a.get("kind")).lower() in ("building", "wing", "shed / outbuilding")])
    halo = [pe.withStroke(linewidth=2.6, foreground="#f6f2e8")]
    for q, a in bld:                                         # buildings not yet redrawn in sanborn_structures
        if redrawn.is_empty or q.intersection(redrawn).area < 0.5 * q.area:
            city = str(a.get("status")) == "city"
            fill(ax, q, COL["city"] if city else COL["building"], "#8a7a5a" if city else COL["building_edge"], 0.6, z=5)
    for q, a in st:
        if str(a.get("kind")).lower() in ("building", "wing", "shed / outbuilding"):
            fill(ax, q, COL["building"], COL["building_edge"], 0.8, z=6)
    for q in fence_lines:
        for p in getattr(q, "geoms", [q]):
            x, y = p.xy
            ax.plot(x, y, color="#111111", lw=4.0, solid_joinstyle="round", zorder=7)
    SHORT = {"Manufacturers, Liberal Arts and Varied Industries": "Manufactures", "Machinery, Electricity and "
             "Transportation": "Machinery", "Agricultural & Horticultural": "Agriculture",
             "Pullman Palace Inn (lodgings)": "Pullman Inn", "U. S. Government": "U.S. Government"}
    for q, a in bld:
        try:
            ar = float(a.get("area_sqft") or 0)
        except ValueError:
            ar = 0
        nm = str(a.get("display_name") or "")
        if str(a.get("status")) != "city" and nm and nm != "None" and ar > 18000:
            c = q.representative_point()
            t = nm.replace(" Building", "").replace("Palace of ", "")
            ax.text(c.x, c.y, SHORT.get(t, t), fontsize=9, ha="center", va="center", color=COL["ink"],
                    fontweight="bold", path_effects=halo, zorder=9)
    for q, a in st:
        if str(a.get("kind")).lower() == "bridge":
            c = q.representative_point()
            ax.text(c.x, c.y, "Bridge of Nations", fontsize=8, ha="center", va="center", color=COL["ink"],
                    rotation=0, path_effects=halo, zorder=9)
    ax.set_xlim(X0, X1)
    ax.set_ylim(Y0, Y1)
    if overlay:
        fig.savefig(out, dpi=100, transparent=True)          # PNG with alpha, to lay over the aerial
    else:
        fig.savefig(out, dpi=100, facecolor=COL["paper"], pil_kwargs={"quality": 84})
    import json                                              # the frame, so other tools can place points on it
    Path(str(out) + ".json").write_text(json.dumps({"crs": "EPSG:2913", "bounds": [X0, Y0, X1, Y1], "size": [W, H]}))
    print(out, W, H)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mg = next((int(a.split("=")[1]) for a in sys.argv if a.startswith("--margin=")), 500)
    wd = next((int(a.split("=")[1]) for a in sys.argv if a.startswith("--width=")), 1600)
    main(args[0] if args else str(HERE / "qgis" / "review" / "fair_basemap.jpg"), W=wd, overlay="--overlay" in sys.argv, margin=mg,
         base="--base" in sys.argv)
