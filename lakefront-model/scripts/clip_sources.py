"""Clip the georeferenced fair plans round the lakefront to north-up PNGs + world files (run with QGIS's python).

    python-qgis.bat lakefront-model/scripts/clip_sources.py
"""
from pathlib import Path
from osgeo import gdal
ROOT = Path(__file__).resolve().parents[2]
G = ROOT / 'qgis' / 'georeference'
OUT = Path(__file__).resolve().parents[1] / 'data' / 'clips'
OUT.mkdir(parents=True, exist_ok=True)
BOX = (7635700, 689700, 7637100, 691200)        # x0, y0, x1, y1 (EPSG:2913 ft): bandstand, stair, court end, east bay
SRC = {'sanborn1': 'sanborn07439_005_sheet1_modified.tif', 'schiffers': 'M2859_schiffers-plat_modified.tif',
       'groundplan': 'efiles16943_official-ground-plan_modified.tif'}
for k, f in SRC.items():
    t = OUT / f'{k}.tif'
    gdal.Warp(str(t), str(G / f), dstSRS='EPSG:2913', outputBounds=BOX, xRes=0.5, yRes=0.5, resampleAlg='bilinear')
    gdal.Translate(str(OUT / f'{k}.png'), str(t), format='PNG', options=['-co', 'WORLDFILE=YES'] if False else [])
    gt = gdal.Open(str(t)).GetGeoTransform()
    (OUT / f'{k}.pgw').write_text('\n'.join(str(v) for v in (gt[1], gt[2], gt[4], gt[5], gt[0] + gt[1] / 2, gt[3] + gt[5] / 2)))
    t.unlink()
    print(k, gt)
