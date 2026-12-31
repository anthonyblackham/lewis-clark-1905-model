"""Assemble the 3D viewer folder: the page, the block model (base64, split), the basemaps and model_info.json.

    python scripts/build_viewer.py OUT [PREFIX]     PREFIX = combined (default) or p6 (trial terrain)

Reads qgis/terrain/<PREFIX>_block_model.glb, _block_heights.csv and _block_info.json (build_block_model.py),
the lidar model, basemaps and change summary, and writes OUT/massing.html (from scripts/viewer_template.html)
plus the files it loads. The working viewer is this
folder; artifacts don't serve .glb, so the model ships as base64 text in parts.
Moved into the repo 2026-11-03 from the session scratchpad (was make.py + template.html).
"""
import base64, csv, gzip, json, re, shutil, sys
from pathlib import Path
import numpy as np
from pyogrio.raw import read
from shapely import from_wkb
from pack_glb import pack
root = Path(__file__).resolve().parent.parent
out, tpl = Path(sys.argv[1]), root / "scripts" / "viewer_template.html"
pre = sys.argv[2] if len(sys.argv) > 2 else "combined"
terr = root / "qgis" / "terrain"
def packed(data):
    """gzipped, then base64: the page unpacks it (one page may hold 256 MB; unzipped the fair passed that 2026-12-22)."""
    return base64.b64encode(gzip.compress(data, 9, mtime=0))


def grounds_key(r):
    """The grounds page's id for this building (#b-<key>), or '' when it has no pin there."""
    gp = r.get("gp_no", "")
    if not gp:
        return ""
    key = f"f{r['feature_id']}" if gp == "23" else gp
    return key if key in GROUNDS_KEYS else ""


GROUNDS_KEYS = {r["gp_no"] for r in csv.DictReader(open(root / "data" / "ground_plan_label_px.csv", encoding="utf-8-sig")) if r["gp_no"] != "23"} | \
               {r["key"] for r in csv.DictReader(open(root / "data" / "ground_plan_pins_extra.csv", encoding="utf-8-sig"))}

info = json.loads((terr / f"{pre}_block_info.json").read_text(encoding="utf-8"))
rows = list(csv.DictReader(open(terr / f"{pre}_block_heights.csv", encoding="utf-8")))
info["buildings"] = [{"n": r["display_name"], "id": f"f{r['feature_id']}", "k": r["feature_type"], "a": int(r["area_sqft"]), "h": float(r["height_ft"]),
                      "g": float(r["ground_median"]), "t": int(r["mesh_triangles"]),
                      "b": {"sanborn": "s", "storeys": "f", "photo": "p"}.get(r.get("height_basis", ""), ""),  # height source
                      "r": r.get("roof", ""),
                      "key": grounds_key(r), "c": [float(r["cx"]), float(r["cy"]), float(r["cz"])] if r.get("cx") else None} for r in rows]
# start view: over the plan 6 survey (the fairgrounds), model origin = DEM centre (as build_block_model.py)
dem = terr / ("p6_trial_dem.tif" if pre == "p6" else f"{pre}_dem.tif")
tfw = [float(v) for v in dem.with_suffix(".tfw").read_text().split()]
import cv2
H, W = cv2.imread(str(dem), cv2.IMREAD_UNCHANGED).shape
cell = tfw[0]; E0 = tfw[4] - cell / 2 + W * cell / 2; N0 = tfw[5] + cell / 2 - H * cell / 2
c = from_wkb(read(root / "qgis" / "expo-model.gpkg", layer="p6_survey_extent")[2][0]).centroid
tx, tz = (c.x - E0) * 0.3048, -(c.y - N0) * 0.3048
info["start"] = {"target": [round(tx, 1), 15, round(tz, 1)], "pos": [round(tx, 1), 700, round(tz + 950, 1)]}
# lake: fair-time water (1905). The Sanborn prints the lake surface at 18 (bandstand landing, the
# Esplanades, the open lake) on the same datum as the model; the lake was pumped up for the fair.
# So: every terrain cell below FAIR_WATER that connects to the author's 1902 lake outline is water,
# plus the outline itself (which also fills gaps in the lake-bed data). Not traced; the 1902 ground
# has no fair-time fills, so water also shows under the Trail and the American Inn (both on piles).
FAIR_WATER = 18.0
if pre != "p6":
    sys.path.insert(0, str(root / "scripts"))
    from build_combined_surface import HUBER_SHIFT
    demv = cv2.imread(str(dem), cv2.IMREAD_UNCHANGED).astype(np.float32)
    okv = demv > -9000
    lake = from_wkb(read(root / "qgis" / "expo-model.gpkg", layer="huber_1902_lakebed_refit")[2][0])
    lring = np.array(lake.exterior.coords)[:, :2] + HUBER_SHIFT
    x0, y0 = tfw[4] - cell / 2, tfw[5] + cell / 2  # top-left corner of the grid
    inlake = np.zeros((H, W), np.uint8)
    cv2.fillPoly(inlake, [np.c_[(lring[:, 0] - x0) / cell, (y0 - lring[:, 1]) / cell].round().astype(np.int32)], 1)
    low = ((okv & (demv < FAIR_WATER)) | (inlake > 0)).astype(np.uint8)
    _n, lab = cv2.connectedComponents(low, connectivity=4)
    keep = np.unique(lab[inlake > 0]); keep = keep[keep > 0]
    water = np.isin(lab, keep).astype(np.uint8)
    from build_block_model import load_fills  # ground built up for the fair (bandstand plaza, shore walk)
    for poly, _lvl, _nm in load_fills():
        fr = np.array(poly.exterior.coords)
        cv2.fillPoly(water, [np.c_[(fr[:, 0] - x0) / cell, (y0 - fr[:, 1]) / cell].round().astype(np.int32)], 0)
    from terrain_cuts import water_rings, land_rings       # the inlet between the shore and the Esplanade; the peninsula's south end
    for r in land_rings():
        fr = np.array(r)
        cv2.fillPoly(water, [np.c_[(fr[:, 0] - x0) / cell, (y0 - fr[:, 1]) / cell].round().astype(np.int32)], 0)
    from shapely.geometry import Polygon as _Pg
    for r in water_rings():
        fr = np.array(_Pg(r).buffer(4.0).exterior.coords)
        cv2.fillPoly(water, [np.c_[(fr[:, 0] - x0) / cell, (y0 - fr[:, 1]) / cell].round().astype(np.int32)], 1)
    contours, hier = cv2.findContours(water, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    to_m = lambda c: np.c_[(x0 + (c[:, 0] + 0.5) * cell - E0) * 0.3048, (y0 - (c[:, 1] + 0.5) * cell - N0) * 0.3048]
    polys = []
    for i, cnt in enumerate(contours):
        if hier[0][i][3] != -1 or cv2.contourArea(cnt) < 50:  # outer rings only here; tiny ponds dropped
            continue
        outer = to_m(cv2.approxPolyDP(cnt, 1.0, True)[:, 0, :].astype(float))
        holes = [to_m(cv2.approxPolyDP(contours[j], 1.0, True)[:, 0, :].astype(float)).round(2).tolist()
                 for j in range(len(contours)) if hier[0][j][3] == i and cv2.contourArea(contours[j]) >= 50]
        polys.append({"ring": outer.round(2).tolist(), "holes": holes})
    info["lake"] = {"y": round(FAIR_WATER * 0.3048, 3), "polys": polys, "acres": round(int(water.sum()) * cell * cell / 43560)}
out.mkdir(parents=True, exist_ok=True)
for old in [*out.glob("*.b64.txt"), *out.glob("*.b64.*.txt")]:
    old.unlink()
def page(kind):
    """One template, two pages: 'full' (every layer) and 'fair' (the model alone). Blocks between #full / #fair and #end marker lines go to one."""
    keep, lines = None, []
    for ln in tpl.read_text(encoding="utf-8").splitlines(keepends=True):
        mark = re.fullmatch(r"(?:<!--|/\*|//)#(full|fair|end)(?:-->|\*/)?", ln.strip())
        if mark:
            assert (mark[1] == "end") == (keep is not None), f"marker out of place: {ln!r}"
            keep = None if mark[1] == "end" else mark[1]
        elif keep in (None, kind):
            lines.append(ln)
    assert keep is None
    return "".join(lines)


(out / "massing.html").write_text(page("full").replace("/*UNPACK_GLB*/", (root / "scripts" / "unpack_glb.js").read_text(encoding="utf-8").replace("export function", "function")), encoding="utf-8", newline="\n")
b64 = packed(pack((terr / f"{pre}_block_model.glb").read_bytes(), exact=True))  # artifacts don't serve .glb
CH = 12_000_000  # chars per part (a multiple of 4, so the parts join back exactly)
info["glb_parts"] = []
for i in range(0, len(b64), CH):
    name = f"{pre}_block_model.glb.b64.{i // CH}.txt"
    (out / name).write_bytes(b64[i:i + CH]); info["glb_parts"].append(name)
# modern terrain (2019 lidar on the city datum, fetch_lidar.py + build_block_model.py), loaded only when chosen
lid = terr / "lidar_city_block_model.glb"
if pre != "p6" and lid.exists():
    b64 = packed(pack(lid.read_bytes(), exact=True))
    info["lidar_parts"] = []
    for i in range(0, len(b64), CH):
        name = f"lidar_city_block_model.glb.b64.{i // CH}.txt"
        (out / name).write_bytes(b64[i:i + CH]); info["lidar_parts"].append(name)
# the M/1698 hill south of the model (Nov 1906 sheet + today's lidar on the same patch; build_m1698_surface.py,
# build_block_model.py --range 280 560), loaded only when chosen. Its own origin is its DEM centre, so it is
# placed at the offset between the two DEM centres (metres; x east, z = -north; heights are absolute already).
hill = {"1906": terr / "hills_1906_block_model.glb"}  # M/1698 + M/1697 joined (build_m1697_surface.py)  # today's ground there comes from the context terrain below
if pre != "p6" and all(p.exists() for p in hill.values()):
    htfw = [float(v) for v in (terr / "hills_1906_dem.tfw").read_text().split()]
    hH, hW = cv2.imread(str(terr / "hills_1906_dem.tif"), cv2.IMREAD_UNCHANGED).shape
    hE0 = htfw[4] - htfw[0] / 2 + hW * htfw[0] / 2; hN0 = htfw[5] + htfw[0] / 2 - hH * htfw[0] / 2
    from compare_m1698_lidar import OFFSET   # the 1906 sheets read OFFSET ft high: draw the hills piece on the city datum
    info["hill"] = {"offset": [round((hE0 - E0) * 0.3048, 3), round(-OFFSET * 0.3048, 4), round(-(hN0 - N0) * 0.3048, 3)], "parts": {}}
    for k, p in hill.items():
        b64 = packed(pack(p.read_bytes(), exact=True)); info["hill"]["parts"][k] = []
        for i in range(0, len(b64), CH):
            name = f"{p.stem}.glb.b64.{i // CH}.txt"
            (out / name).write_bytes(b64[i:i + CH]); info["hill"]["parts"][k].append(name)
# today's ground over the whole footprint (build_context_terrain.py): replaces the flat map table; the page meshes it.
# Cell (i, j) centre in model metres = (x0 + j*step, -, z0 + i*step); texture u = u0 + j*du, v = v0 + i*dv.
ctx = terr / "context_terrain.bin"
if pre != "p6" and ctx.exists():
    cm = json.loads((terr / "context_terrain.json").read_text())
    bmx = json.loads((terr / "basemap_extent.json").read_text())
    c = cm["cell_ft"]; bw, bh = bmx["x1"] - bmx["x0"], bmx["y1"] - bmx["y0"]
    from fair_rest import graded_context, lapped
    _m, was, now = graded_context(); raw = ctx.read_bytes(); n_ = cm["W"] * cm["H"]
    b64 = packed(raw[:2 * n_] + lapped(cm, was).tobytes() + raw[3 * n_:])
    info["context"] = {"W": cm["W"], "H": cm["H"], "x0": round((cm["x0"] - E0) * 0.3048, 3), "z0": round(-(cm["y0"] - N0) * 0.3048, 3),
                       "step": c * 0.3048, "u0": (cm["x0"] - bmx["x0"]) / bw, "du": c / bw,
                       "v0": (bmx["y1"] - cm["y0"]) / bh, "dv": c / bh, "parts": []}
    # the fair's grading where it runs past the 1902-03 survey: [cell index, height m], used with the 1902-03 terrain only
    ch = np.flatnonzero(np.abs(now - was).ravel() > 0.05)
    (out / "context_graded.json").write_text(json.dumps([[int(k), round(float(now.ravel()[k]) * 0.3048, 3)] for k in ch], separators=(",", ":")), encoding="utf-8")
    info["context"]["graded"] = "context_graded.json"
    # the simple backdrop and the plain ground colours the page opens with (backdrop.py); the cells above load when a map is picked
    import backdrop
    glb_, said = backdrop.build(out, E0, N0); bd64 = packed(pack(glb_)); assert len(bd64) < CH; print(said)
    (out / "backdrop.glb.b64.0.txt").write_bytes(bd64)
    info["backdrop"] = {"parts": ["backdrop.glb.b64.0.txt"], "credit": backdrop.CREDIT}
    for i in range(0, len(b64), CH):
        name = f"context_terrain.bin.b64.{i // CH}.txt"
        (out / name).write_bytes(b64[i:i + CH]); info["context"]["parts"].append(name)
# detailed building models that replace their Sanborn block (<name>-model/: camera-matched, placed on the Sanborn
# footprint by place.py). The page collapses the block's triangles and draws the GLB in its place, as a child of the
# model so it follows the exaggeration. GLB: metres, origin = footprint centre at grade, -Z = plan top.
sys.path.insert(0, str(root / "scripts"))
from pieces import SMALL, TRAIL, load as load_pieces  # noqa: E402
PIECES = load_pieces(lambda e, n: ((e - E0) * 0.3048, -(n - N0) * 0.3048))   # what lights under the pointer (data/pieces.csv)
DETAIL = [("forestry-model", "forestry.glb", "Forestry Building", "Ion Lewis's plan, Drawing No. 5 and camera-matched photos"),
          ("mining-model", "mining.glb", "Mining Building", "the catalogue floor plan and camera-matched photos"),
          ("manufactures-model", "manufactures.glb", "Manufacturers, Liberal Arts and Varied Industries Building",
           "the catalogue floor plan scaled to the Sanborn and camera-matched photos"),
          ("agricultural-model", "agricultural.glb", "Agricultural & Horticultural Building",
           "the Sanborn footprint, camera-matched photos and a coloured view"),
          ("foreign-model", "foreign.glb", "Foreign Palace",
           "the Sanborn footprint, the catalogue floor plan and camera-matched photos"),
          ("government-model", "government.glb", "U. S. Government Building",
           "the Sanborn footprints, camera-matched photos and a coloured panorama",
           ["Alaska Building", "Fisheries Building"]),
          ("machinery-model", "machinery.glb", "Machinery, Electricity and Transportation Building",
           "the Sanborn footprint, the catalogue floor plan and square-on photos of the court front"),
          ("oriental-model", "oriental.glb", "Oriental Building",
           "the Sanborn footprint, the catalogue floor plan, two camera-matched photos and the Reid colour panorama"),
          ("california-model", "california.glb", "California Building",
           "the Sanborn footprint and a camera-matched photo from above, with photos of the front, the bell tower and the west end"),
          ("water-tower-model", "water_tower.glb", "Water Tower",
           "the Sanborn's three tanks on a 42 ft trestle, a fair-time photo and the Reid colour panorama"),
          ("oregon-model", "oregon.glb", "Oregon Building",
           "the Sanborn footprint and two camera-matched photos of the front, with photos of the terrace and the west end"),
          ("entrance-model", "entrance.glb", "Main Entrance",
           "the Sanborn sheet, two camera-matched photos of the Administration Building and colonnade, and photos of the gate, "
           "the restaurant and the entrance row, with the colour panorama",
           ["Administration Building Colonnade", "Administration Building", "Administration Restaurant",
            "Fire Dept. Station, Photo Gallery, Express Office (entrance row)", "Post Office", "Utilities", "Check Room",
            "f73", "f380"]),
          ("washington-model", "washington.glb", "Washington Building",
           "the Sanborn footprint and three camera-matched photos (the north front, the west end, the east end from above)"),
          ("coos-model", "coos.glb", "Coos County Building",
           "the Sanborn footprint and two camera-matched photos (the front and east side; the dedication-day plate), "
           "on a level pad with gravel walks from its side stairs", ["Coos County Exhibit"]),
          ("american-inn-model", "american_inn.glb", "American Inn",
           "the author's trace of the Sanborn (main block, wells, verandahs, porches, low buildings) and camera-matched "
           "photos: two of the lake front and one from the hillside"),
          ("ncr-model", "ncr.glb", "National Cash Register",
           "the Sanborn footprint and two camera-matched photos (from the north-east and the west); the dome checked "
           "against today's lidar of the building, which stands in St. Johns"),
          ("missouri-model", "missouri.glb", "Missouri Building",
           "the Sanborn footprint and two camera-matched photos (from the north and the west); the annexes behind "
           "from the plan only, their height a guess"),
          ("auditorium-model", "auditorium.glb", "Auditorium",
           "the Sanborn footprint and two camera-matched photos (both from the north-east); the west side and the "
           "stage end, which no photo shows, repeat the east side"),
          ("massachusetts-model", "massachusetts.glb", "Massachusetts Building",
           "the Sanborn footprint (its two-storey block, a cross, and one-storey open decks) and two camera-matched "
           "photos of the front; the terrace and its stair are built up, the sides and back assumed"),
          ("masonic-model", "masonic.glb", "Masonic Building",
           "the Sanborn footprint, a camera-matched photo of the front and a straight-on view; the earth pad is "
           "built up, the sides and back assumed; likely survives as the house at 1209 NW 26th Ave"),
          ("fine-arts-model", "fine_arts.glb", "Fine Arts Building",
           "the Sanborn footprint, a camera-matched photo of the entrance front and the LoC bird's-eye view "
           "(2022653974); it steps down the slope, the west entrance gate, porch and booth from the bird's-eye view, "
           "the east side assumed",
           ["f381", "f148", "f372"]),
          ("trail-model", "trail_fair.glb", "Carnival of Venice",      # f221, the roast beef stand, stands in it at the deck's height
           "the whole Trail on its pier: the Sanborn's shared walls and 32 photos matched to them; far fronts, backs and "
           "some roofs assumed, colors mostly assumed", TRAIL),
          ("roast-beef-model/f48", "roast_beef_48.glb", "Roast Beef Sandwiches",
           "the Trail stand's deck, sign and roaster on the Sanborn footprint beside the Missouri Building, with verandas, "
           "round columns, a baluster rail and striped awnings from a corner of it in MCL JWpic-000114", ["f48"]),
          ("colorado-model", "colorado.glb", "Colorado Building",
           "the Sanborn octagon and a camera-matched photo of the front (MCL JWpic-000115); the portico's projection from "
           "Sights & Scenes p. 54; north, south and back faces assumed"),
          ("geological-model", "geological.glb", "Geological Building",
           "PLACEHOLDER (no photograph yet): the Sanborn outline, open sides and east-end ore bins; the roof, heights and "
           "machinery are assumed"),
          ("police-row-model", "police_row.glb", "Ambulance, Armory and Police Station",
           "one building with three uses (the three Sanborn outlines joined) and a camera-matched photo of the west front "
           "(UO PH037 00865); red roof as the fire station's; east side and north end assumed", ["f64", "f366"]),
          ("hungarian-model", "hungarian.glb", "Hungarian Rest.",
           "the Sanborn plan and two photos solved together (OHS bb000403, MCL JWpic-000103): hall, four spired towers, "
           "curved bars, gate and gangway; the inlet beside it is the Sanborn's; colors, lake side and tables assumed", ["f109"]),
          ("utah-model", "utah.glb", "Utah Building",
           "the Sanborn plan and three photos solved together (MCL JWpic-000117, Official Photographic no. 22, Sights & Scenes "
           "p. 54); north side, back, rear rooms and Concentrating Mill assumed; the ground leveled at the Sanborn's 50 ft", ["f91"]),
          ("idaho-model", "idaho.glb", "Idaho Building",
           "the Sanborn plan and three photos solved together (MCL JWpic-000118, Official Photographic no. 22, LoC stereo "
           "2022654038); north end, back and rear room assumed; the lawn and drive graded from the photos", ["f92"]),
          ("homestead-model", "homestead.glb", "Lincoln Homestead",
           "with the Maine State Building behind it, which is not on the Sanborn (placed from photos, about 4 ft either way); five photos "
           "solved together (MCL JWpic-000113 and 000111, UW PH Coll 105.12 and 105.20, the Illinois report's plate); both backs, "
           "Maine's south side and colors assumed; the bank and road graded from the photos", ["f93"]),
          ("illinois-pavilion-model", "pavilion.glb", "Illinois Rest Pavilion",
           "the Sanborn plan and four photos solved together with the Lincoln Homestead beside it (MCL JWpic-000113, Sights & Scenes p. 51 among "
           "them); back, the room's outer walls and colors assumed", ["f94"]),
          ("ywca-model", "ywca.glb", "Y.W.C.A. Building",
           "the Sanborn plan and three photos solved together (MCL JWpic-000109, Sights & Scenes p. 58, UO PH037 00460); back, north end, "
           "kitchen and yard, most ground-floor openings and colors assumed", ["f80"]),
          ("newyork-model", "newyork.glb", "New York Building",
           "the Sanborn plan and four photos solved together (MCL JWpic-000112, OHS ba020846, Portland Archives A2004-002.789, LoC stereo "
           "2022654010); the wing's south and east sides and part of the back assumed; awnings and vines left out; the lawn and the slope "
           "west of it graded from the photos", ["f98"]),
          ("utah-booth-model", "utah_booth.glb", "Utah Literature booth",
           "the Utah Literature (Mormonism) booth: the Sanborn booth at the Esplanade's north-east end and a camera-matched photo "
           "(UO PH037 00671); lake side and mast top assumed", ["f105"]),
          ("sunken-gardens-model", "sunken_gardens.glb", "Sunken Gardens",
           "the author's trace, a camera match of the view down the gardens (Z01503) and fair-time photos; "
           "the terrain is cut to its sunken floor (scripts/terrain_cuts.py)"),
          ("buffalo-dance-model", "buffalo_dance.glb", "The Buffalo Dance (statue)",
           "Solon H. Borglum's group, made for St. Louis in 1904: UW AWC2871, Sights and Scenes and Reid (1905), and a photo of his sketch model "
           "(Missouri Historical Society N16533). Placed from Portland City Archives A2004-002.781 and AP/16793, about 15 ft either way, and sized from the same photos (about 19 ft over all); its right side and back are partly assumed"),
          ("cowboy-model", "cowboy.glb", "The Cowboy at Rest (statue)",
           "Solon H. Borglum's group, made for St. Louis in 1904: MCL JWpic-000144. Placed on the wooded west hillside from a stereograph that "
           "shows it head-on among the trees (LoC 2022653985), about 20 ft either way; the pedestal's exact moldings are assumed"),
          ("lakefront-model", "lakefront.glb", "Lake front: the Band Stand, its plaza, the Esplanade and the Grand Stairway",
           "the author's trace of the Esplanade, the Sanborn's levels, the ground plan and camera-matched photos "
           "(UO PH037 00891, 00922, 00870); the hillside is graded to the stair and its walks (terrain_cuts profiles)",
           ["Band Stand on Terrace", "Bandstand plaza (fill)", "Lake shore esplanade (fill)", "Esplanade (east of the Trail)", "f138"]),
          ("walks-model", "walks.glb", "Walkways",
           "the author's QGIS trace (qgis/walks.gpkg) and, round the Grand Stairway, a DRAFT of the hillside walks from "
           "the author's lines on 00870; draped on the graded ground (scripts/build_walks.py)"),
          ("airship-model", "airship_fair.glb", "Aeronautic Concourse",
           "the Sanborn plan and three photos solved together (LoC stereo 2002722167, MCL JWpic-000168, UO PH037 00472): shed, ticket "
           "entrance, office, captive balloon and Baldwin's airships; Gelatine flies where the stereo caught it; the back of the shed, "
           "hoist engine, City of Portland's place and colors assumed", ["f318", "f325"]),
          ("bridge-model", "bridge.glb", "Bridge of Nations",
           "the Sanborn plan and photos: 28 bays measured off MCL JWpic-000171, the sides from LoC stereos 2022654017 and 2022654027; both "
           "landings' sizes +-5 ft, the east landing's sculpture probably Philip Martiny's Venus and Neptune from St. Louis, the west landing's an interpretation, colors assumed; the end posts and lamps at the Government end from MCL JWpic-000136 and 000170"),
          ("peninsula-model", "peninsula.glb", "U. S. Life Saving Station",
           "the Government peninsula: the station, Piehl's restaurant, seats, hatchery, landings and the thirteen Alaskan totem poles, from the "
           "Sanborn's inset and matched photos (MCL JWpic-000135, 000146 and 000170, UO PH037 00826 and 00484, a lantern slide); walks a "
           "DRAFT from two photos; tree crowns, interiors and colors assumed", ["f351", "f355", "f358", "f362", "f363", "f364"]),
          ("camps-model", "camps.glb", "Military Camp Grounds",
           "the Exposition Guards' tents by the pergola (LoC stereo 2022654047) and the U.S. Military Camp on the peninsula (UO PH037 AM00165; "
           "tents within 50-100 ft); mess house and stage on the Sanborn's outlines, their fronts assumed", ["f340"]),
          ("igorrote-village-model", "village.glb", "Igorrote Village",
           "ARRIVED IN SEPTEMBER 1905; the rest of the model is June, when this ground was empty. Igorot people from the mountains of Luzon, in "
           "the Philippines, lived here and were put on display to fairgoers. Huts, tent, lean-to, board fence and striped canvas from a "
           "camera-matched stereograph (LoC 2022654047), good to a few feet across the view and 10 ft or more along it; hut walls and the stone "
           "platform from MCL JWpic-000149 and UW AWC2307. The platform's place, the east side, the entrance and all colors assumed"),
          ("trail-stairway-model", "stairway.glb", "Trail stairway",
           "the author's trace and a camera-matched photo (UO PH037 b216 00022): log steps, rails, lamps and rockery; upper flight's step count, "
           "fence line and the booth's far sides assumed; the bank and the road junction graded to it", ["f189"]),
          ("lamps-model", "lamps.glb", "Promenade, park and road lamps",
           "placed from matched photos (qgis/lamps_draft.gpkg holds the certainty of each): 17 from two or more views, 26 from one, "
           "three at the row's own spacing; lamps along the Trail road and in the Government court are good to 25-40 ft only; globes hung in the "
           "trees below the Washington Building from two night stereographs, about 30 ft either way"),
          ("davenport-model", "davenport.glb", "Davenport's Farm",
           "Homer Davenport's Farm and the Holland Bakery: the Sanborn plan and matched photos; bird-house interiors, the backs and the "
           "bakery's front door assumed. The bakery's stepped billboard was added during the fair (LoC 2022654047, UO PH037 b216 00474); only three of its letters can be seen, probably BLA", ["f375", "f234"]),
          ("hospital-model", "hospital.glb", "Emergency Hospital",
           "the Sanborn plan and matched photos, with the rustic shelter beside it; north and west sides and colors assumed", ["f191", "f192"]),
          ("burns-model", "burns.glb", "Burns Cottage",
           "at its June 1905 site on the Sanborn, with the ginseng lattice, from matched photos (it was moved east of the Trail later in the "
           "fair); the lattice above its outline and colors assumed", ["f299", "f297"]),
          ("dancing-model", "dancing.glb", "Dancing Pavilion",
           "the Sanborn plan and matched photos (MCL JWpic-000112 and 000113); parts no photo shows assumed", ["f78"]),
          ("majestic-model", "majestic.glb", "Majestic Ranges",
           "the Sanborn plan and matched photos (Sights and Scenes p. 58, UO PH037 00008); parts no photo shows assumed", ["f79"]),
          ("chalet-model", "chalet.glb", "Olympia Brewing Co. Swiss Chalet",
           "H. J. Hefty, architect: the Sanborn plan, Hefty's own cross-section of February 1905 (Olympia Tumwater Foundation) and the Official "
           "Guide's plate; west gable and colors assumed. It was moved to Priest Point Park, Olympia, after the fair", ["f322"]),
          ("irrigation-model", "irrigation.glb", "Forestry and Irrigation Building",
           "the Sanborn plan and a camera-matched photo (Sights & Scenes p. 29); north-west and north-east sides and colors assumed", ["f341"]),
          ("small-buildings-model", "small.glb", "Small buildings: booths, pergola, garden fountain, St. Helens Road entrance, Fraternal Building, Boat Landing",
           "nineteen small buildings on the Sanborn's outlines. From photos: the St. Helens Road entrance and its refreshment stand, the garden fountain, the Wilhoit water booth, the plaza and boulevard booths, the shelter over "
           "the lake, the booths by the Auditorium and the gardens, the white block by the Coos County house and the pergola. ASSUMED above their "
           "outlines, no photo known: the Fraternal Building, the Health-Food Restaurant, the peninsula W.C., the two exhibit sheds, two sheds by the American Inn and the booth by "
           "the Agricultural Building", SMALL),
          ("gardens-model", "gardens.glb", "Experimental Gardens",
           "the crop rows, beds, paths, urns and young trees traced on a camera-matched stereograph (LoC 2022654047), positions good to about "
           "2 ft across the view and 10 ft along it; which crops grew where and all colors assumed. The photo is later than June 1905: the "
           "fenced yard it shows beside the Holland Bakery is the Igorrote Village (September), a model of its own"),
          ("trees-model", "trees.glb", "Trees",
           "the main grounds and Centennial Park. From the 1902 topographic survey (60: 22 seen again in 1905 photos, the rest assumed "
           "kept where nothing was built), about 100 placed from camera-matched photos, and about 200 in Centennial Park ASSUMED to match the thick "
           "young planting the photos show; kinds and leaves simplified (trees-model/data/trees_1905.csv says what each rests on)"),
          ("lake-wall-model", "lake_wall.glb", "Lake wall",
           "a tall white board wall in the lake, measured from two stereographs taken from Willamette Heights (LoC 2022653974 by day, "
           "2022653978 by night): line good to about 80 ft, about 27 ft above the water; posts, piles and braces assumed"),
          ("lighthouse-model", "lighthouse.glb", "Model lighthouse",
           "a 60 ft tower in the lake with a searchlight on top (Morning Oregonian, 13 April 1905, p. 9); outline from a rooftop photo (UO PH037 b228 00071), "
           "place from it and a night stereograph (LoC 2022653978), good to about 30 ft across and 100 ft in depth; gallery rail, searchlight, piles and night colors assumed"),
          ("fence-model", "fence.glb", "Boundary fence",
           "the author's perimeter line split and typed from the Sanborn (board, wire, buildings as the wall, gates) and "
           "photos (00955, JWpic-000171); board on piles into the lake on the east as far as the tall lake wall, wire round the north and west; "
           "all 10 ft (scripts/build_fence.py)")]   # f73/f380: the unnamed booths outside the gate; optional 5th: other blocks the one model also replaces (names, or fNNN feature ids)
for folder, glb, bname, src, *also in DETAIL:
    det = root / folder / "out"
    if pre == "p6" or not (det / glb).exists() or not (det / "placement.json").exists():
        continue
    pl = json.loads((det / "placement.json").read_text())
    b64 = packed(pack((det / glb).read_bytes(), leave_out="ground")); parts = []
    for i in range(0, len(b64), CH):
        name = f"{glb}.b64.{i // CH}.txt"
        (out / name).write_bytes(b64[i:i + CH]); parts.append(name)
    info.setdefault("detail", []).append({"name": bname, "parts": parts,
                       "pos": [round((pl["origin_e"] - E0) * 0.3048, 3), round(pl["grade_ft"] * 0.3048, 3), round(-(pl["origin_n"] - N0) * 0.3048, 3)],
                       "rot_y": round(np.radians(pl["rotation_ccw_deg"]), 6),
                       "note": f"detailed model ({folder}/): {src}", **({"also": also[0]} if also else {})})
    if folder in PIECES:
        info["detail"][-1]["pieces"] = PIECES[folder]
# what moves (author, 2026-12-23): the camel in the Streets of Cairo and Baldwin's captive balloon (rigWalk, rigLift in viewer_template.html)
xz = lambda p: [round((p[0] - E0) * 0.3048, 3), round(-(p[1] - N0) * 0.3048, 3)]
if pre != "p6":
    cam = json.loads((root / "camel-model/out/placement.json").read_text()); bal = json.loads((root / "airship-model/out/placement.json").read_text())["balloon"]; bx, bz = xz(bal["at_2913"])
    for glb, bname, note, move in (
            ("camel-model/out/camel.glb", "A camel in the Streets of Cairo", "Camels did parade here (Library of Congress stereograph 2022653981). This one's walk is made up.",
             {"kind": "walk", "path": [xz(p) for p in cam["path_2913"]], "y": round(cam["deck_ft"] * 0.3048, 3), "speed": cam["speed_m_s"], "pivots": cam["pivots_m"]}),
            ("airship-model/out/captive_balloon.glb", "Captive balloon", "Captain Baldwin's balloon rose nearly 1,600 feet on a wire cable wound in by a gasoline engine. Here it stops at 500 feet, to stay in view.",
             {"kind": "lift", "at": [bx, bz], "low": round(bal["basket_ft"] * 0.3048, 3), "winch": round(bal["winch_ft"] * 0.3048, 3), "rise": 152.4})):
        name = Path(glb).name + ".b64.0.txt"; data = packed(pack((root / glb).read_bytes())); assert len(data) <= CH
        (out / name).write_bytes(data)
        info["detail"].append({"name": bname, "parts": [name], "pos": [0, 0, 0], "rot_y": 0, "note": note, "pieces": [{"n": bname, "note": note}], "move": move})
tram = root / "streetcar-model/out/placement.json"          # streetcars to the Main Entrance (author, 2026-12-24)
if pre != "p6" and tram.exists():
    tr = json.loads(tram.read_text()); ox, oz = xz((tr["origin_e"], tr["origin_n"])); info["tram"] = tr["tram"]
    CAR = ("Streetcars ran from downtown to the Main Entrance on a loop by 27th, Upshur and 25th streets (Street Railway Journal, 19 August 1905). Built from two period "
           "blueprints of an open and a closed car and a photograph of the gate; which company's cars the drawings show, the width and the colors are guesses.")
    for glb, bname, note, pos, move in (
            ("line.glb", "Streetcar line", "The Fair loop on Thurman, 27th, Upshur and 25th streets, from the 1905 diagram and OpenHistoricalMap. Poles and wire are placed by guess.", [ox, 0, oz], None),
            ("car_open.glb", "Open streetcar", CAR, [0, 0, 0], {"kind": "tram", "phase": 0}), ("car_closed.glb", "Closed streetcar", CAR, [0, 0, 0], {"kind": "tram", "phase": .25}),
            ("car_open.glb", "Open streetcar", CAR, [0, 0, 0], {"kind": "tram", "phase": .5}), ("car_closed.glb", "Closed streetcar", CAR, [0, 0, 0], {"kind": "tram", "phase": .75}),
            ("passengers.glb", "Fair visitors", "Off the streetcar and in at the gate. Made up.", [0, 0, 0], {"kind": "crowd"})):
        name = glb + ".b64.0.txt"; data = packed(pack((root / "streetcar-model/out" / glb).read_bytes())); assert len(data) <= CH
        (out / name).write_bytes(data)
        info["detail"].append({"name": bname, "parts": [name], "pos": pos, "rot_y": 0, "note": note, "pieces": [{"n": bname, "note": note}], **({"move": move} if move else {})})
lit = root / "night-lights" / "out" / "lights.csv"      # night mode's lamps (night-lights/scripts/build_lights.py): x y z m, candlepower, globe m
if lit.exists() and pre != "p6":
    L_ = [[(float(r["e"]) - E0) * 0.3048, float(r["elev_ft"]) * 0.3048, -(float(r["n"]) - N0) * 0.3048, float(r["cp"]), float(r["globe_ft"]) * 0.3048] for r in csv.DictReader(open(lit, encoding="utf-8"))]
    (out / "lights.b64.txt").write_bytes(packed(np.array(L_, np.float32).tobytes())); info["lights"] = {"parts": ["lights.b64.txt"], "n": len(L_)}
if (terr / "basemap_change.jpg").exists() and pre != "p6":  # build_change_map.py
    summ = json.loads((terr / "change_summary.json").read_text())
    info["basemaps"]["change"] = {"file": "basemap_change.jpg", "credit": "change = 2019 lidar minus the 1902–03 surveys (city datum)"}
    info["change"] = summ
info["basemaps"] = {k: v for k, v in info["basemaps"].items() if (terr / v["file"]).exists()}   # the 2025 aerial is not in the repository
for v in info["basemaps"].values():
    shutil.copy(terr / v["file"], out / v["file"])
if "backdrop" in info:
    info["basemaps"]["plain"] = {"file": "basemap_plain.png", "credit": info["backdrop"]["credit"]}
(out / "model_info.json").write_text(json.dumps(info), encoding="utf-8")
print(sorted((p.name, round(p.stat().st_size / 1e6, 1)) for p in out.iterdir()), info["start"])

# ---- the fair viewer (author, 2026-12-23): the model alone, with a list of buildings after the printed ground plan (data/fair_list.csv).
# Its own folder beside the full one, holding only the files it uses.
if pre != "p6" and "backdrop" in info:
    fair = out.parent / "fair"
    fair.mkdir(exist_ok=True)
    shutil.rmtree(fair)
    (fair / "photos").mkdir(parents=True)
    one = {k: info[k] for k in ("start", "lake", "glb_parts", "backdrop", "detail", "lights", "tram") if k in info}
    one["basemaps"] = {"plain": info["basemaps"]["plain"]}
    one["context"] = {k: v for k, v in info["context"].items() if k not in ("parts", "graded")}      # only its grid: the backdrop's map is laid out on it
    names = list(csv.DictReader(open(root / "data" / "fair_list.csv", encoding="utf-8")))
    pages = {r["block"]: r["page"] for r in names if r["page"] and r["block"] != "piece"}
    # the U. S. Military Camp carries the Esplanade's number (84) on the plans; printings differ: no page link rather than the wrong one
    one["buildings"] = [{**b, "key": "" if b["id"] == "f339" else pages.get(b["id"], b.get("key", ""))} for b in info["buildings"]]
    one["list"] = []
    for r in names:
        e = {"s": r["section"], "no": r["gp_no"], "n": r["name"], "key": r["page"]}
        if r["block"] == "piece":        # part of a model, with no Sanborn block: the middle of its outline
            d, p = next((d, p) for d in info["detail"] for p in d.get("pieces", []) if p.get("n") == r["name"])
            pts = np.array([q for ring in p["rings"] for q in ring]) if p.get("rings") else np.array([[d["pos"][0], d["pos"][2]]])
            lo, hi = pts.min(0), pts.max(0)
            e["at"] = [round(float((lo[0] + hi[0]) / 2), 1), d["pos"][1], round(float((lo[1] + hi[1]) / 2), 1)]
            e["a"] = round(float(max(hi - lo)) ** 2 * 10.76 / 3)
        else:
            assert any(b["id"] == r["block"] and b["c"] for b in info["buildings"]), r
            e["b"] = r["block"]
        one["list"].append(e)
    pics = root / "data" / "fair_photos"          # one 1905 photo a place, with its credit (scripts/fetch_fair_photos.py)
    if (pics / "credits.json").exists():
        cr = json.loads((pics / "credits.json").read_text(encoding="utf-8"))
        for e in one["list"]:
            if e["n"] in cr:
                e["ph"] = {**cr[e["n"]], "f": "photos/" + cr[e["n"]]["f"]}
                shutil.copy(pics / cr[e["n"]]["f"], fair / "photos")
        one["statues"] = {k[7:]: {**c, "f": "photos/" + c["f"]} for k, c in cr.items() if k.startswith("statue ")}
        for c in one["statues"].values():
            shutil.copy(pics / c["f"][7:], fair / "photos")
    (fair / "index.html").write_text(page("fair").replace("/*UNPACK_GLB*/", (root / "scripts" / "unpack_glb.js").read_text(encoding="utf-8").replace("export function", "function")), encoding="utf-8", newline="\n")
    (fair / "model_info.json").write_text(json.dumps(one), encoding="utf-8")
    for n in [*one["glb_parts"], *one["backdrop"]["parts"], *(p for d in one["detail"] for p in d["parts"]), *one.get("lights", {}).get("parts", []), one["basemaps"]["plain"]["file"]]:
        shutil.copy(out / n, fair / n)
    print("fair viewer:", len(one["list"]), "names,", sum("ph" in e for e in one["list"]), "photos,", len(one.get("statues", {})), "statue photos,", round(sum(p.stat().st_size for p in fair.rglob("*") if p.is_file()) / 1e6, 1), "MB")
