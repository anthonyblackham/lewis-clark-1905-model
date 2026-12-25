r"""The fair as map data: gis/lewis_clark_fair_1905.gpkg, then its map gis/fair-map.png (scripts/fair_map.py).

    python scripts/export_gis.py          (the last step of build_all.py)

Reads qgis/*.gpkg, layers/, data/, trees-model/data/ and the finished placements; never writes to them. Layers and fields: gis/README.md.
The lake is the one the 3D model draws (fair_rest.drawn_lake), stopped at the dam on the outlet slough. layers/archive_pages.json is a copy
from the Guild's Lake Archive (2026-12-24): which buildings have a page there.
Left out on purpose: estimated building heights, the model's assumed park trees, four placeholder lamps.
"""
import csv
import json
import re
import runpy
import sys
from pathlib import Path

import numpy as np
from pyogrio import set_gdal_config_options
from pyogrio.raw import read, write
from shapely import from_wkb, make_valid, to_wkb
from shapely.geometry import MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

M = Path(__file__).resolve().parents[1]
OUT = M / "gis" / "lewis_clark_fair_1905.gpkg"
CRS = "EPSG:2913"
GROUNDS = "https://anthonyblackham.com/guilds-lake-archive/fair/grounds/#b-"
FIELDS = ["building_id", "name", "kind", "plan_no", "plan_name", "plan_section", "sanborn_label", "other_names", "concession_no", "operator",
          "stories", "eave_ft", "roof_ft", "tower_ft", "area_sqft", "date", "match", "confidence", "method", "source", "source_id",
          "evidence", "note", "page_url"]
NUM = {"eave_ft", "roof_ft", "tower_ft", "height_ft", "level_ft_city", "trunk_in", "error_ft", "length_ft"}
INT = {"area_sqft"}
SHEET = {"sheet1": ("Sanborn Fire Insurance Map, Lewis & Clark Exposition, sheet 1", "map-sanborn07439-005-sheet1"),
         "sheet2": ("Sanborn Fire Insurance Map, Lewis & Clark Exposition, sheet 2 (the Trail)", "map-sanborn07439-005-sheet2"),
         "sheet2-inset": ("Sanborn Fire Insurance Map, Lewis & Clark Exposition, sheet 2 (Government peninsula)", "map-sanborn07439-005-sheet2")}
# clearer names than the working layer's (the plan's and the Sanborn's own wording stay in their fields)
NAME = {"234": "Holland Bakery", "208": "California Radium", "170": "Water Chutes", "205": "Jabour's Animal Show", "193": "Bismarck Restaurant",
        "162": "Small building by the Blue Grotto (use unknown)", "318": "Airship concourse ticket entrance", "325": "Airship concourse office",
        "73": "Booth outside the Main Entrance", "380": "Booth outside the Main Entrance"}
KIND = {"80": "building", "148": "building", "372": "booth", "73": "booth", "380": "booth", "192": "shelter", "139": "shelter", "tank": "water tank", "seating": "seats"}          # 80: the Y.W.C.A., typed 'toilet' in the working layer
NOTE = {"21": "", "27": "", "37": "", "56": "", "59": "Outside the fence.", "51": "Outside the fence.", "52": "Outside the fence.", "136": "Outside the fence. A tent on a frame.", "378": "Outside the fence.", "326": "Outside the fence.",
        "95": "The dome's 150 ft is read from a smudged figure.", "68": "One outline for a row of three.", "73": "", "380": "", "78": "", "157": "",
        "84": "", "370": "", "91": "The attached Concentrating Mill is a separate outline.", "120": "", "115": "The map gives no label.", "148": "", "372": "", "381": "",
        "46": "The plan also prints 23 by the lakeside band stand.", "140": "The plan also prints 23 by the Colorado Building.",
        "103": "The plan's index also uses 111 for a restaurant on the Government peninsula.",
        "109": "On a platform over the lake shore.", "142": "Built mostly of logs.", "162": "The map gives no label.", "192": "", "170": "", "205": "", "225": "", "240": "", "317": "",
        "318": "", "330": "", "343": "", "345": "", "342": "Curved colonnade from the main building to the Alaska Building.",
        "348": "Curved colonnade from the main building to the Fisheries Building.", "351": "", "360": "", "367": "Named from the ground plan; the Sanborn labels the row here Fire Dept. Station, Photo Gallery and Express Office.", "371": "Named from the ground plan; the Sanborn labels it Press Offices.",
        "146": "Hollow artificial stone walls. The Sanborn prints 7,900 sq ft.", "328": "Built on piles over low ground and the lake.",
        "174": "The plan prints 156 here and by the Emergency Hospital; its index gives 156 to the hospital.",
        "191": "The plan prints 156 here and by A Glimpse of the Harem; its index gives 156 to the hospital.",
        "185": "The Sanborn labels one block for this and Diving Elks; where one ends and the other begins is uncertain.",
        "376": "The Sanborn labels one block for this and Darkness and Dawn; where one ends and the other begins is uncertain.",
        "234": "The plan's index calls it Dutch Bakery and also uses 113 for the Mirror Maze.", "219": "The plan's index also uses 113 for the Dutch Bakery.",
        "143": "One of three 100,000 gallon tanks on a trestle 42 ft above the ground.", "337": "The Sanborn marks it 'to be removed'.", "299": "Moved to another spot during the fair; this is its place in June 1905.",
        "339": "The plan prints 84 by the military camp and for the Lake Shore Esplanade.", "41": "City school, there before the fair."}
NOTE["144"] = NOTE["145"] = NOTE["143"]


def layer(path, name):
    m, _, g, d = read(str(path), layer=name)
    f = dict(zip(m["fields"], d))
    return [(q, {k: v[i] for k, v in f.items()}) for i, q in enumerate(from_wkb(g))]


def txt(v):
    s = "" if v is None else str(v).strip()
    return "" if s.lower() in ("nan", "none") else s


def rows_csv(name):
    return list(csv.DictReader(open(M / "data" / name, encoding="utf-8-sig")))


def multi(q):
    q = make_valid(q)
    ps = [p for p in getattr(q, "geoms", [q]) if isinstance(p, Polygon) and p.area > 1]
    return MultiPolygon(ps)


def heights():
    """building -> (eave, roof, tower) as the Sanborn prints them; estimates are left out."""
    h = {}
    for r in rows_csv("building_parts.csv"):
        if r["basis"] != "sanborn":
            continue
        e = h.setdefault(r["feature_id"], [None, None, None])
        if r["part"] == "main":
            e[0], e[1] = float(r["eave_ft"]), float(r["top_ft"])
        elif float(r["top_ft"]) > (e[1] or 0):                 # towers and domes that stand above the roof
            e[2] = max(e[2] or 0, float(r["top_ft"]))
    h["61"][0] = None                                          # one printed height, to the top of the roof
    h["146"][1] = None                                         # only the eaves are printed; the roof is an estimate
    return h


def dump(name, recs, geoms, fields, gt="MultiPolygon"):
    cols = [np.array([np.nan if r[k] is None else float(r[k]) for r in recs]) if k in NUM else np.array([r[k] for r in recs], np.int32) if k in INT else np.array([r[k] for r in recs], object) for k in fields]
    write(str(OUT), to_wkb(np.array(geoms, object)), cols, fields, layer=name, driver="GPKG", geometry_type=gt, crs=CRS,
          append=OUT.exists(), dataset_options=None if OUT.exists() else {"VERSION": "1.3"})
    print(f"{name}: {len(recs)}")


def num(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return None if np.isnan(v) else v


# ---- the grounds: everything that isn't a building ----
SAN = "Sanborn Fire Insurance Map, Lewis & Clark Exposition, 1905"
PLANS = "Schiffers plat (M/2859) and Official Ground Plan, 1905"
PLAN = "Official Ground Plan, Lewis and Clark Exposition, 1905"
CITE = [(r"^\w+(?:-\w+)*:(?=[A-Z0-9])", ""), (r"^999$", "A2004-002.999"), (r"\bLoC (?=2)", "Library of Congress "), (r"^hospital:hospital$", "Multnomah County Library JWpic-000164a"),
        (r"\bJ(?:W)?(1\d\d)\b", r"Multnomah County Library JWpic-000\1"), (r"\bA123\b", "Multnomah County Library JWpic-000123"),
        (r"\bB132\b", "UO PH037 b228 00132"), (r"\bUO460\b", "UO PH037 b229 00460"), (r"^00904$", "UO PH037 00904"),
        (r"\bBB(\d{3})\b", r"Oregon Historical Society bb000\1"), (r"\bBA847\b", "Oregon Historical Society ba020847"), (r"\bO24\b", "Official Photographic Co. no. 24"),
        (r"(?<!PH037 )\bb(2\d\d) (\d{5})\b", r"PH037 b\1 \2"), (r"\bUO Z01556\b", "UO PH037 Z01556"), (r"\bUO H00524 \(P403\)", "Oregon Historical Society bb000403"), (r"\bP524\b", "UO PH037 b144 H00524"), (r"\bMCL JW", "Multnomah County Library JW"),
        (r"(?<![\w.])A2004-002", "Portland Archives A2004-002"), (r"\bAWC2825\b", "University of Washington AWC2825"), (r"^S38; ST10$", "Library of Congress 2022654038 and 2022654010"), (r"^S38$", "Library of Congress 2022654038"), (r"user's lantern slide", "a lantern slide (author's collection)")]


def parts(q):
    """The pieces of a surface, without specks under 20 sq ft or needless points."""
    return [g for g in getattr(q.simplify(.15), "geoms", [q]) if g.geom_type == "Polygon" and g.area > 20]


def cite(s):
    s = txt(s)
    for a, b in CITE:
        s = re.sub(a, b, s)
    return s.replace("the user's", "the author's").replace("the user", "the author")


# The river landing's parcel, traced from Huber & Maxwell's August 1902 survey: its side lines, the railroad's edge and the river bank
LANDING = [(7635810, 694440), (7636130, 694875), (7636220, 694798), (7636262, 694771), (7636287, 694743), (7636317, 694718), (7636367, 694683), (7636420, 694645),
           (7636470, 694609), (7636497, 694599), (7636519, 694584), (7636262, 694095), (7636200, 694147), (7636100, 694229), (7636000, 694310), (7635900, 694380)]
DAM_N = 695307          # the dam across the outlet slough on the same survey (at E 7632488); the fair's lake stopped there


def grounds(built):
    q = next(q for q, r in layer(M / "layers" / "base.gpkg", "grounds") if r["kind"] == "fence")
    dump("fair_boundary", [{"name": "Lewis and Clark Exposition grounds", "kind": "fenced grounds", "confidence": "high", "area_sqft": round(q.area), "date": "1905-06", "method": "traced",
                            "source": SAN + ", with the lake side from photographs", "note": "Everything inside the fence, water included: 391 acres. The town side and St. Helens Road are on the Sanborn; the line through the lake and round its north side is the author's."},
                           {"name": "Exposition Boat Landing (river landing)", "kind": "river landing", "confidence": "probable", "area_sqft": round(Polygon(LANDING).area), "date": "1905", "method": "traced",
                            "source": "Huber & Maxwell survey, August 1902 (parcel lines); Olmsted's preliminary plan, April 1903 (steamboat wharf on this parcel); Official Ground Plan, 1905 (no. 104, Exposition Boat Landing)",
                            "note": "The parcel between the railroad and the river where visitors came by steamer. An inference: no lease or fence line for it has been found, and the landing itself isn't placed. In 1922 it was part of a tract owned by the Reed Institute, which also owned the peninsula."}],
         [multi(q), multi(Polygon(LANDING))], ["name", "kind", "area_sqft", "date", "method", "confidence", "source", "note"])
    F = []
    for q, r in layer(M / "qgis" / "fence_draft.gpkg", "fence_segments"):
        s, k = txt(r["source"]), txt(r["kind"])
        off = s.startswith("off the Sanborn")
        if r["seg"] is not None and int(r["seg"]) == 44:        # open ground before the turnstiles (scripts/build_fence.py, forecourt)
            F.append((q, {"kind": "gate", "material": "", "height_ft": None, "over_water": "no", "length_ft": round(q.length, 1), "date": "1905", "method": "traced", "confidence": "high",
                          "source": "Photograph of the gate (UO PH037 b228 00001); Street Railway Journal, 19 August 1905", "note": "Main Entrance: open from the street to the turnstiles"}))
            continue
        F.append((q, {"kind": "building wall" if k == "building" else k, "material": txt(r["material"]), "height_ft": 10.0 if "10'" in s else None, "over_water": "yes" if r["over_water"] else "no",
                      "length_ft": round(q.length, 1), "date": "1905", "method": "traced",
                      "confidence": "probable" if off else "high",
                      "source": (SAN + (", sheet 2" if "sheet 2" in s else ", sheet 1")) if s.startswith("Sanborn") else "Author's line, from photographs (UO PH037 b228 00955)" if off and "board" in s else "Author's line, from photographs (Multnomah County Library JWpic-000171)" if off else "Building outline on the boundary",
                      "note": re.sub(r" \(Sanborn.*", "", txt(r["gate"])) if k == "gate" else ""}))
    dump("fence", [r for _, r in F], [q for q, _ in F], ["kind", "material", "height_ft", "over_water", "length_ft", "date", "method", "confidence", "source", "note"], "LineString")

    # lake, walks and grass as the finished 3D model draws them: its own scripts, read only
    sys.path[:0] = [str(M / d) for d in ("scripts", "building-kit", "lakefront-model/scripts")]
    import build_ground_cover as GC
    import build_walks as BW
    import fair_rest as FR
    q = FR.drawn_lake()
    q_lake = max(getattr(q.intersection(box(0, 0, 9e6, DAM_N)), "geoms", [q.intersection(box(0, 0, 9e6, DAM_N))]), key=lambda g: g.area)
    dump("lake", [{"name": "Guild's Lake", "date": "1905", "method": "derived", "level_ft_city": FR.FAIR_WATER, "area_sqft": round(q_lake.area),
                   "source": "Huber & Maxwell survey, August 1902 (ground and lake bed), filled to the lake level printed on the 1905 Sanborn (18 ft), less the ground built up for the fair",
                   "source_id": "map-job02399-plan09-huber-maxwell-survey-blu",
                   "note": "The shoreline follows the Sanborn along the bandstand plaza and the shore walk. The level is uncertain: Olmsted planned 12 ft, and the Oregon Daily Journal's 'eight feet of water' (8 Mar 1907, p. 5) works out to about 13. "
                           "West of the fence the water stops where the survey does. The Esplanade, the Trail and the American Inn stood on piles over it."}], [multi(q_lake)],
         ["name", "level_ft_city", "area_sqft", "date", "method", "source", "source_id", "note"])
    P = []
    for n, k, w, q, mat, src in BW.lines():
        n = n.replace("Louis and Clark", "Lewis and Clark")
        photo = mat != "walk" or "A2004" in src
        P.append((q, {"name": n, "kind": k, "width_ft": float(w), "length_ft": round(q.length, 1), "date": "1905", "method": "placed from photographs" if photo else "traced",
                      "confidence": "probable" if photo else "", "source": "1905 photographs of the Grand Stairway and the hillside" if photo else PLANS,
                      "note": "City street outside the fence." if n == "Thurman Street" else ""}))
    dump("paths", [r for _, r in P], [q for q, _ in P], ["name", "kind", "width_ft", "length_ft", "date", "method", "confidence", "source", "note"], "LineString")

    site, other = GC.walk_areas()
    lawn, court = GC.cover(site, other, GC.grass_source()[1])
    _, turf, walk, drafted, _ = FR.rest()
    lawn, turf, walk = lawn.difference(built), turf.difference(built), walk.difference(built)
    turf = turf.difference(multi(q_lake))                       # the model runs its turf a little way under the water
    PH, ASS = "period photographs", "Inside the fence and not water, building or walk: taken as grass, not traced from a plan."
    A = [(g, "", "lawn", "", PLANS + ", fitted to the buildings", "") for g in parts(lawn)] + [(g, "", "open grass", "assumed", PH, ASS) for g in parts(turf)]
    for q, r in layer(M / "qgis" / "walks.gpkg", "walk_areas"):
        n, k = txt(r["name"]), txt(r["kind"])
        k = {"Bandstand": "bandstand", "Sacagawea Statue": "statue base", "Fountain": "pool"}.get(n, k)
        if k in ("bandstand", "statue base", "pool", "sunken garden"):
            A.append((q, n.replace("Sacagawea", "Sacajawea"), k, "", PLANS, ""))
    A.sort(key=lambda t: (t[2], t[1], -t[0].area))
    dump("lawns_gardens", [{"name": n, "kind": k, "area_sqft": round(q.area), "date": "1905", "confidence": c, "source": s, "note": t} for q, n, k, c, s, t in A], [multi(q) for q, *_ in A],
         ["name", "kind", "area_sqft", "date", "confidence", "source", "note"])
    V = [(g, "main grounds", "", PLANS) for g in parts(court)] + [(g, "park and lake side", "", PLANS + "; Sanborn, 1905") for g in parts(walk)] + [(g, "drafted from photographs", "probable", PH) for g in parts(drafted)]
    dump("walk_surfaces", [{"kind": k, "area_sqft": round(q.area), "date": "1905", "confidence": c, "source": s} for q, k, c, s in V], [multi(q) for q, *_ in V], ["kind", "area_sqft", "date", "confidence", "source"])

    T = []
    for q, r in layer(M / "qgis" / "survey_trees_draft.gpkg", "survey_trees_1902"):
        st, ev = txt(r["status_1905"]), cite(r["evidence"])
        no = int(float(r["survey_no"]))
        if no in GONE:                                         # ruled out by photographs after the layer was made
            st, ev = "gone", GONE[no]
        elif st == "left out":
            st, ev = "unknown", ev
        T.append((q, {"tree_id": f"s{no}", "kind": txt(r["species"]), "status_1905": {"assumed kept": "probably standing", "seen in 1905": "standing"}.get(st, st),
                      "trunk_in": num(r["trunk_in"]) or None, "height_ft": num(r["height_ft"]) or None, "size_date": "1902", "basis": "1902 survey",
                      "source": "Huber & Maxwell survey, 1902", "evidence": ev, "note": txt(r["check_reading"])}))
    n = 0
    for r in rows_csv("../trees-model/data/trees_1905.csv"):
        if r["basis"] == "photo":
            n += 1
            T.append((Point(float(r["e"]), float(r["n"])), {"tree_id": f"p{n}", "kind": TREE[r["kind"]], "status_1905": "standing", "trunk_in": None, "height_ft": num(r["height_ft"] if "height_ft" in r else r["h"]),
                      "size_date": "1905", "basis": "photograph", "source": "1905 photographs matched to the ground", "evidence": cite(r["why"]), "note": ""}))
    dump("trees", [r for _, r in T], [q for q, _ in T], ["tree_id", "kind", "status_1905", "trunk_in", "height_ft", "size_date", "basis", "source", "evidence", "note"], "Point")

    G = []
    for f in ("lamps_draft.gpkg", "lamps_draft_night.gpkg"):
        for q, r in layer(M / "qgis" / f, "lamps"):
            if r["built_by"] == "peninsula-model":             # placeholders; the court's real posts are in the second file
                continue
            s = txt(r["sources"])
            place = {"lakefront": "Lake front", "bridge": "Bridge of Nations", "small buildings": "Beside small buildings", "sunken gardens": "Sunken Gardens", "trail stairway": "Stairway to the Trail",
                     "hospital": "Emergency Hospital", "oriental": "Oriental Building", "newyork": "New York Building"}.get(r["place"], txt(r["place"]))
            note = txt(r["note"])
            note = note if note.startswith("height") else ""
            G.append((q, {"lamp_id": txt(r["id"]), "kind": txt(r["type"]), "place": place, "basis": "photographs, with the building" if r["basis"] == "building model" else txt(r["basis"]), "error_ft": num(r["error_ft"]),
                          "date": "1905", "source": "See the 3D model's " + s.split("; ")[-1] if s.endswith("README.md") else cite(s), "note": note}))
    dump("lamps", [r for _, r in G], [q for q, _ in G], ["lamp_id", "kind", "place", "basis", "error_ft", "date", "source", "note"], "Point")

    S = []
    for q, r in layer(M / "qgis" / "statues.gpkg", "statues_1905"):
        S.append((q, {**{k: txt(r[k]) for k in ("name", "other_names", "artist", "artist_sure", "material", "made_for", "place", "position_from", "status", "fate", "fate_sure", "today", "photo_credit", "sources", "note")},
                      "statue_id": txt(r["no"]), "error_ft": num(r["error_ft"]), "page_url": f"{STATUES}#s{txt(r['no'])}"}))
    dump("statues", [r for _, r in S], [q for q, _ in S], ["statue_id", "name", "other_names", "artist", "artist_sure", "material", "made_for", "place", "position_from", "error_ft", "status", "fate", "fate_sure", "today",
                                                         "photo_credit", "sources", "note", "page_url"], "Point")

    N = []
    for q, r in layer(M / "qgis" / "expo-model.gpkg", "ground_plan_points"):
        fp = txt(r["position_source"]) == "sanborn footprint"
        N.append((q, {"plan_no": txt(r["gp_no"]), "plan_name": txt(r["gp_name"]), "plan_section": txt(r["gp_section"]).strip("()"), "printing": txt(r["printing"]),
                      "building_ids": "; ".join("f" + b for b in re.findall(r"\d+", txt(r["footprint_ids"]))), "position": "building footprint" if fp else "number on the plan",
                      "confidence": txt(r["confidence"]), "error_ft": num(r["est_error_ft"]), "source": PLAN}))
    dump("plan_numbers", [r for _, r in N], [q for q, _ in N], ["plan_no", "plan_name", "plan_section", "printing", "building_ids", "position", "confidence", "error_ft", "source"], "Point")


STATUES = "https://anthonyblackham.com/guilds-lake-archive/fair/statues/"
GONE = {82: "Portland Archives A2004-002.781: open lawn there", 86: "Portland Archives A2004-002.781 and UO PH037 b225 00025: no fir there"}
TREE = {"young": "young tree", "fir": "fir", "shrub": "shrub", "broad": "broadleaf", "clip": "clipped evergreen", "birch": "birch", "cone": "slim evergreen", "cedar": "cedar", "palm": "palm", "old": "old tree", "snag": "ragged conifer", "oldfir": "old fir"}


def main():
    H = heights()
    piece = {r["block"][1:]: r["name"] for r in rows_csv("pieces.csv") if r["name"] and r["block"][1:].isdigit()}
    pages = set(json.loads((M / "layers" / "archive_pages.json").read_text(encoding="utf-8")))
    raw = sorted(layer(M / "qgis" / "expo-model.gpkg", "buildings"), key=lambda t: int(t[1]["feature_id"]))
    fair, near, done = [], [], []
    for q, r in raw:
        i = txt(r["feature_id"])
        for d in done:                                         # neighbours overlap by slivers (under 40 sq ft): the later one gives way
            if d.intersects(q) and d.intersection(q).area > 0:
                assert d.intersection(q).area < 40, (i, d.intersection(q).area)
                q = q.difference(d)
        done.append(q)
        gp = txt(r["gp_no"])
        key = next((k for k in (f"f{i}", gp if gp not in ("23", "84", "111", "113", "156") or i in ("191", "103", "219") else "") if k in pages), "")
        city = txt(r["status"]) == "city" or "city blocks" in txt(r["note"])
        panel = txt(r["panel"]) or txt(min((t for t in raw if txt(t[1]["panel"])), key=lambda t: t[0].distance(q))[1]["panel"])   # outlines split by hand: the neighbour's sheet
        src, sid = SHEET[panel]
        note = NOTE[i] if i in NOTE else "" if city else txt(r["note"])
        if city:
            name = "House" if txt(r["sanborn_label"]) == "D" else txt(r["display_name"]) or "Outbuilding"
        else:
            name = NAME.get(i) or piece.get(i) or txt(r["display_name"]) or "Small building (use unknown)"
        other = txt(r["other_names"])
        e = H.get(i, [None, None, None])
        rec = {"building_id": f"f{i}", "name": name, "kind": KIND.get(i) or KIND.get(txt(r["feature_type"]), txt(r["feature_type"])),
               "plan_no": txt(r["gp_no"]), "plan_name": txt(r["gp_name"]), "plan_section": txt(r["gp_section"]).strip("()"), "sanborn_label": "" if i == "367" else txt(r["sanborn_label"]),
               "other_names": other, "concession_no": txt(r["concession_no"]), "operator": txt(r["operator"]), "stories": txt(r["stories"]),
               "eave_ft": e[0], "roof_ft": e[1], "tower_ft": e[2], "area_sqft": round(q.area), "date": "1905-06",
               "match": txt(r["match_basis"]), "confidence": txt(r["confidence"]), "method": "traced", "source": src, "source_id": sid,
               "evidence": txt(r["evidence"]), "note": note, "page_url": GROUNDS + key if key else ""}
        if city:
            rec["kind"] = "school" if i == "41" else "house" if name == "House" else "outbuilding"
        (near if city else fair).append((multi(q), rec))
    ring = json.loads((M / "homestead-model" / "out" / "placement.json").read_text(encoding="utf-8"))["maine_footprint_2913"]
    q = Polygon(ring)
    fair.append((multi(q), {**{k: "" for k in FIELDS}, "building_id": "f-maine", "name": "Maine State Building", "kind": "building", "eave_ft": None, "roof_ft": None, "tower_ft": None,
                            "area_sqft": round(q.area), "date": "1905", "confidence": "probable", "method": "placed from photographs",
                            "source": "Period photographs matched together (lewis-clark-1905-model, homestead-model)",
                            "note": "Not on the Sanborn map. A copy of Longfellow's birthplace; its place is good to about 4 ft.", "page_url": GROUNDS + "f-maine"}))
    set_gdal_config_options({"OGR_CURRENT_DATE": "2026-12-24T00:00:00.000Z"})     # the same data gives the same file
    OUT.unlink(missing_ok=True)
    dump("fair_buildings", [r for _, r in fair], [g for g, _ in fair], FIELDS)
    nf = ["building_id", "name", "kind", "sanborn_label", "area_sqft", "date", "method", "source", "source_id", "note"]
    dump("city_buildings", [r for _, r in near], [g for g, _ in near], nf)
    W = {"BRIDGE OF NATIONS": ("Bridge of Nations", "bridge"), "THE TRAIL": ("The Trail", "deck over the lake"), "": ("Lake Shore Esplanade", "esplanade")}
    ways = [(multi(q), {"name": W[txt(r["name"])][0], "kind": W[txt(r["name"])][1], "area_sqft": round(q.area), "date": "1905-06", "method": "traced",
                        "source": "Sanborn Fire Insurance Map, Lewis & Clark Exposition, sheets 1 and 2", "source_id": "map-sanborn07439-005-sheet1"})
            for q, r in layer(M / "layers" / "base.gpkg", "fair_ways") if txt(r["name"]) in W]
    dump("walkways", [r for _, r in ways], [g for g, _ in ways], ["name", "kind", "area_sqft", "date", "method", "source", "source_id"])
    grounds(unary_union([g for g, _ in fair]))
    runpy.run_path(str(M / "scripts" / "fair_map.py"))


if __name__ == "__main__":
    main()
