"""Clip the ground plan (Sanborn sheet 2 is not georeferenced) over the Esplanade's west arm and long leg (QGIS python)."""
from pathlib import Path
from osgeo import gdal
ROOT = Path(__file__).resolve().parents[2]
G = ROOT / 'qgis' / 'georeference'
OUT = Path(__file__).resolve().parents[1] / 'data' / 'clips'
BOX = (7633900, 690300, 7636400, 691300)
for k, f in {'groundplan_west': 'efiles16943_official-ground-plan_modified.tif'}.items():
    ds = gdal.Open(str(G / f)); print(k, ds.GetGeoTransform(), bool(ds.GetProjection()), ds.GetGCPCount())
    t = OUT / f'{k}.tif'
    gdal.Warp(str(t), ds, dstSRS='EPSG:2913', outputBounds=BOX, xRes=1.0, yRes=1.0, resampleAlg='bilinear', tps=ds.GetGCPCount() > 0)
    gdal.Translate(str(OUT / f'{k}.png'), str(t), format='PNG')
    gt = gdal.Open(str(t)).GetGeoTransform()
    (OUT / f'{k}.pgw').write_text('\n'.join(str(v) for v in (gt[1], gt[2], gt[4], gt[5], gt[0] + gt[1] / 2, gt[3] + gt[5] / 2)))
    t.unlink()
