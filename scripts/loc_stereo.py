"""Fetch the Library of Congress stereographs of the Exposition (LOT 11035) as uncompressed TIFFs.

    python loc_stereo.py list       # item metadata + TIFF urls/sizes -> data/stereographs.csv
    python loc_stereo.py download   # TIFFs -> sources/loc/stereographs/<lccn>_<n>.tif (resumable)

Uses the loc.gov JSON API. loc.gov rejects browser-style User-Agents from scripts,
so this sends an honest one, and paces requests a few seconds apart.
"""
import csv
import json
import sys
import time
import urllib.request
from pathlib import Path

SEARCH = "https://www.loc.gov/photos/?q=%22LOT+11035%22&fo=json&c=100"
UA = "research-script/1.0 (Lewis and Clark Exposition project)"
DELAY = 10  # loc.gov starts returning 520s at a 3 s pace

OUT = Path(__file__).resolve().parent.parent  # project root (this script lives in scripts/)
CSV_PATH = OUT / "data" / "stereographs.csv"
TIFF_DIR = OUT / "sources" / "loc" / "stereographs"

_last = 0.0


def get(url, binary=False):
    global _last
    wait = DELAY - (time.time() - _last)
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = r.read()
                _last = time.time()
                return data if binary else json.loads(data)
        except Exception as e:
            _last = time.time()
            print(f"  retry {attempt + 1} for {url}: {e}", flush=True)
            time.sleep(60 * (attempt + 1))
    raise RuntimeError(f"failed: {url}")


def join(v):
    return "; ".join(v) if isinstance(v, list) else (v or "")


def cmd_list():
    cache = TIFF_DIR / "_json"
    cache.mkdir(parents=True, exist_ok=True)
    search = cache / "_search.json"
    if not search.exists():
        search.write_text(json.dumps(get(SEARCH)), encoding="utf-8")
    hits = json.loads(search.read_text(encoding="utf-8"))["results"]
    rows, failed = [], []
    for n, h in enumerate(hits, 1):
        item_url = h["id"].replace("http://", "https://")
        lccn = item_url.rstrip("/").rsplit("/", 1)[-1]
        cached = cache / f"{lccn}.json"
        if cached.exists():
            d = json.loads(cached.read_text(encoding="utf-8"))
        else:
            try:
                d = get(item_url + "?fo=json")
            except RuntimeError:
                failed.append(lccn)
                continue
            cached.write_text(json.dumps(d), encoding="utf-8")
        it = d["item"]
        tiffs = []
        for res in d.get("resources", []):
            for grp in res.get("files", []):
                # the largest TIFF in each group is the master scan of that view
                ts = [f for f in grp if f.get("mimetype") == "image/tiff"]
                if ts:
                    tiffs.append(max(ts, key=lambda f: f.get("size") or 0))
        if not tiffs:
            print(f"[{n}/{len(hits)}] {lccn}  no TIFF  {it.get('title', '')[:60]}", flush=True)
            continue
        for k, f in enumerate(tiffs, 1):
            rows.append({
                "lccn": lccn,
                "file": f"{lccn}_{k}.tif" if len(tiffs) > 1 else f"{lccn}.tif",
                "title": it.get("title", ""),
                "date": join(it.get("created_published")),
                "call_number": join(it.get("call_number")),
                "notes": join(it.get("notes")),
                "summary": join(it.get("summary")),
                "width": f.get("width", ""),
                "height": f.get("height", ""),
                "bytes": f.get("size", ""),
                "tiff_url": f["url"],
                "jpeg_url": next((g["url"] for grp in d["resources"][0].get("files", []) for g in grp
                                  if g.get("mimetype") == "image/jpeg"), ""),
                "item_url": item_url,
            })
        mb = sum((f.get("size") or 0) for f in tiffs) / 1e6
        print(f"[{n}/{len(hits)}] {lccn}  {len(tiffs)} tiff  {mb:.1f} MB  {it.get('title', '')[:60]}", flush=True)
    with open(CSV_PATH, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    total = sum(int(r["bytes"] or 0) for r in rows) / 1e9
    print(f"{len(rows)} TIFFs from {len({r['lccn'] for r in rows})} items, {total:.2f} GB -> {CSV_PATH.name}")
    if failed:
        print(f"{len(failed)} items failed, re-run to retry: {' '.join(failed)}")


def cmd_download():
    TIFF_DIR.mkdir(parents=True, exist_ok=True)
    with open(CSV_PATH, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    failed = []
    for n, r in enumerate(rows, 1):
        dest = TIFF_DIR / r["file"]
        if dest.exists() and (not r["bytes"] or dest.stat().st_size == int(r["bytes"])):
            continue
        try:
            data = get(r["tiff_url"], binary=True)
        except RuntimeError:
            failed.append(r["file"])
            continue
        tmp = dest.with_suffix(".part")
        tmp.write_bytes(data)
        tmp.replace(dest)
        print(f"[{n}/{len(rows)}] {r['file']}  {len(data) / 1e6:.1f} MB", flush=True)
    print(f"done, {len(failed)} failed{': ' + ' '.join(failed) if failed else ''}")


if __name__ == "__main__":
    {"list": cmd_list, "download": cmd_download}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
