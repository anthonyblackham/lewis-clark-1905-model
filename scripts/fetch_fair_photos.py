"""The fair viewer's photos: one 1905 picture a place, cropped and sized for its card.

    python scripts/fetch_fair_photos.py [ARCHIVE]     ARCHIVE = the guilds-lake-archive folder (default: beside this one)

Run by hand when data/fair_photos.csv or the archive's statue catalogue changes (name in data/fair_list.csv, the catalogue's photo id, a crop as left top right
bottom fractions to lose the scan's mount, a caption). Reads the public archive's own copies, which are public domain or
credit-line items only, and writes data/fair_photos/*.jpg and credits.json. build_viewer.py packs them; it reads nothing outside this folder.
The statues' photos and credits come from the archive's statue catalogue page, by statue number ("statue 4" in credits.json).
"""
import csv, html, io, json, re, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
pics = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "guilds-lake-archive") / "fair" / "grounds"
out = ROOT / "data" / "fair_photos"
out.mkdir(exist_ok=True)
cat = json.loads((pics / "data.json").read_text(encoding="utf-8"))
names = {r["name"] for r in csv.DictReader(open(ROOT / "data" / "fair_list.csv", encoding="utf-8"))}
credits = {}
for r in csv.DictReader(open(ROOT / "data" / "fair_photos.csv", encoding="utf-8")):
    q = cat["photos"][r["photo"]]
    assert r["name"] in names and q["rights"] in ("pd", "credit"), r
    if q.get("url"):
        raw = (pics / q["url"]).read_bytes()
    else:                       # the 1905 printed views: slices of a pack file
        k, o, n = q["f"]
        raw = (pics / "packs" / cat["packs"]["f"][k]).read_bytes()[o:o + n]
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if r["crop"]:
        a = [float(v) for v in r["crop"].split()]
        im = im.crop((round(a[0] * im.width), round(a[1] * im.height), round(a[2] * im.width), round(a[3] * im.height)))
    im.thumbnail((640, 640), Image.LANCZOS)
    f = re.sub(r"[^a-z0-9]+", "-", r["name"].lower()).strip("-") + ".jpg"
    im.save(out / f, quality=82, optimize=True)
    credit = "Printed view, 1905" if q["credit"] == "1905 printed view" else \
        q["credit"].replace("Auditor's Historical Records, ", "").replace(" (Flickr Commons, no known copyright restrictions)", "")
    credits[r["name"]] = {"f": f, "w": im.width, "h": im.height, "c": credit, "s": q.get("src", ""), "t": r["caption"]}
page = pics.parent / "statues"
for m in re.finditer(r'<article id="s(\d+)"><figure><img src="([^"]+)".*?<figcaption>(.*?)</figcaption>.*?</article>', (page / "index.html").read_text(encoding="utf-8"), re.S):
    if "Never at the fair" in m[0]:
        continue
    im = Image.open(page / m[2]).convert("RGB"); im.thumbnail((640, 640), Image.LANCZOS)
    f = f"statue-{m[1]}.jpg"; im.save(out / f, quality=82, optimize=True)
    credit = html.unescape(re.sub(r"<[^>]+>", "", m[3])).replace("Angelus Studio, University of Oregon Libraries, Special Collections & University Archives (PH037), ", "Angelus Studio, University of Oregon Libraries, ")
    src = re.search(r'href="([^"]+)"', m[3]); nos = [m[1], *re.findall(r"<a id=s(\d+)>", m[0])]      # one entry can stand for a pair
    for k in nos:
        credits["statue " + k] = {"f": f, "w": im.width, "h": im.height, "c": credit, "s": html.unescape(src[1]) if src else "", "t": "One of the pair" if len(nos) > 1 else ""}
for old in out.glob("*.jpg"):
    if old.name not in {c["f"] for c in credits.values()}:
        old.unlink()
(out / "credits.json").write_text(json.dumps(credits, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(len(credits), "photos,", round(sum(p.stat().st_size for p in out.glob("*.jpg")) / 1e6, 1), "MB")
