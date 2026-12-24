"""The map of gis/lewis_clark_fair_1905.gpkg -> gis/fair-map.png (README).   python scripts/fair_map.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch
from matplotlib.path import Path as MP
from pyogrio import list_layers
from pyogrio.raw import read
from shapely import from_wkb

R = Path(__file__).resolve().parents[1]


def layer(p, n):
    m, _, g, d = read(str(p), layer=n)
    f = dict(zip(m["fields"], d))
    return [(q, {k: v[i] for k, v in f.items()}) for i, q in enumerate(from_wkb(g))]


def draw(ax, q, **k):
    v, c = [], []
    for p in getattr(q, "geoms", [q]):
        for ring in (p.exterior, *p.interiors):
            xy = [(a[0], a[1]) for a in ring.coords]
            v += xy; c += [MP.MOVETO] + [MP.LINETO] * (len(xy) - 2) + [MP.CLOSEPOLY]
    ax.add_patch(PathPatch(MP(v, c), **k))


G = [("Main exhibit buildings", "#b5482f"), ("State buildings", "#d39a2d"), ("Government peninsula", "#3f6d8e"), ("The Trail and concessions", "#7a5a9a"), ("Everything else", "#8a8577")]
def group(r):
    s = r["plan_section"] or ""
    return 0 if s.startswith("Main") else 1 if "State" in s and "Trail" not in s or r["building_id"] in ("f-maine", "f93") else 2 if s.startswith("Government") or "peninsula" in r["source"] else 3 if "Trail" in s or "Concession" in s or "Trail" in r["source"] else 4


plt.rcParams["font.family"] = "Georgia"
B = R / "gis" / "lewis_clark_fair_1905.gpkg"
fig, ax = plt.subplots(figsize=(14, 17.4)); fig.patch.set_facecolor("#f6f1e4"); ax.set_facecolor("#ece5d2")
for q, _ in layer(B, "lake"): draw(ax, q, fc="#bcd5df", ec="#86a9b8", lw=.8, zorder=1)
GC = {"lawn": "#a9c983", "open grass": "#d5dfbb", "sunken garden": "#8fb06c", "pool": "#bcd5df"}
for q, r in layer(B, "lawns_gardens"): draw(ax, q, fc=GC.get(r["kind"], "#d9d2bd"), ec="none", zorder=1.5)
for q, r in layer(B, "walk_surfaces"): draw(ax, q, fc="#dcc391", ec="none", zorder=1.6)
F0, LAND = [q for q, _ in layer(B, "fair_boundary")]                 # the fenced grounds, the river landing
for q, _ in layer(R / "layers" / "river_1905.gpkg", list_layers(str(R / "layers" / "river_1905.gpkg"))[0][0]): draw(ax, q, fc="#bcd5df", ec="#86a9b8", lw=.8, zorder=.9)
draw(ax, LAND, fc="#f3e3b8", ec="#6b3f2a", lw=1.3, ls=(0, (1, 2)), zorder=3.4)
ax.text(7636875, 694560, "Willamette River", ha="center", va="center", fontsize=11, style="italic", color="#4f7d90", rotation=-41, zorder=5)
ax.text(7636350, 692150, "Guild's Lake", ha="center", va="center", fontsize=17, style="italic", color="#4f7d90", zorder=1.2)
c = LAND.centroid; ax.text(c.x, c.y, "River landing\n(approximate)", ha="center", va="center", fontsize=9.5, color="#4a3a2a", zorder=5)
for q, r in layer(B, "paths"):                                 # inside the fence the surfaces show them
    for g in getattr(q.difference(F0), "geoms", [q.difference(F0)]):
        if not g.is_empty: ax.plot(*g.xy, color="#cdb98c", lw=2.6, zorder=1.4, solid_capstyle="round")
for q, r in layer(B, "fence"):
    if r["kind"] != "building wall": ax.plot(*q.xy, color="#6b3f2a", lw=1.3, ls="-" if r["material"] == "board" else (0, (4, 2)) if r["material"] == "wire" else ":", zorder=3.5)
P = lambda n, f=lambda r: True: list(zip(*[(q.x, q.y) for q, r in layer(B, n) if f(r)]))
ax.scatter(*P("trees", lambda r: "standing" in r["status_1905"]), s=16, c="#4f7a3a", lw=0, alpha=.85, zorder=4.5)
ax.scatter(*P("lamps"), s=5, c="#f2b705", ec="#6e5200", lw=.3, zorder=4.6)
ax.scatter(*P("statues"), s=95, c="#ffffff", marker="*", ec="#2b2620", lw=.8, zorder=6)
for q, _ in layer(B, "walkways"): draw(ax, q, fc="#e3cfa6", ec="#b79f6c", lw=.5, zorder=2)
for q, _ in layer(B, "city_buildings"): draw(ax, q, fc="none", ec="#8a8577", lw=.7, zorder=3)
F = layer(B, "fair_buildings")
for q, r in F: draw(ax, q, fc=G[group(r)][1], ec="#2b2620", lw=.45, zorder=4)
for q, r in F:
    if r["plan_no"] and r["area_sqft"] > 3200 and r["building_id"] not in ("f342", "f348", "f370"):
        c = q.representative_point(); ax.text(c.x, c.y, r["plan_no"], ha="center", va="center", fontsize=6.5 if r["area_sqft"] < 9000 else 10, color="white", fontweight="bold", zorder=5)
ax.set_xlim(7633750, 7638550); ax.set_ylim(688900, 694980); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values(): s.set_color("#b9ae93")
ax.legend(handles=[Patch(fc=c, ec="#2b2620", lw=.5, label=n) for n, c in G] + [Patch(fc="none", ec="#8a8577", label="City buildings nearby"), Patch(fc="#a9c983", label="Lawns and gardens"), Patch(fc="#d5dfbb", label="Open grass (assumed)"), Patch(fc="#dcc391", label="Walks and roads"),
          Line2D([], [], color="#6b3f2a", lw=1.5, label="Fence (dashed: wire)"), Line2D([], [], marker="o", ls="", ms=5, color="#4f7a3a", label="Trees"),
          Line2D([], [], marker="o", ls="", ms=4, mfc="#f2b705", mec="#6e5200", mew=.4, label="Lamps"), Line2D([], [], marker="*", ls="", ms=11, mfc="white", mec="#2b2620", label="Statues")], loc="upper right", fontsize=13, facecolor="#f6f1e4", edgecolor="#b9ae93", title="Numbers are the ground plan's", title_fontsize=12)
x, y = 7633900, 689080
ax.plot([x, x + 500], [y, y], color="#2b2620", lw=3); ax.text(x + 250, y + 40, "500 ft", ha="center", fontsize=12)
ax.annotate("N", (7638380, 691480), (7638380, 691180), ha="center", fontsize=14, arrowprops={"arrowstyle": "-|>", "color": "#2b2620", "lw": 1.6})
fig.savefig(R / "gis" / "fair-map.png", dpi=110, bbox_inches="tight", pad_inches=.12, facecolor=fig.get_facecolor())
