"""The simple backdrop round the fair, and the plain colouring of the ground (author, 2026-12-23: full detail inside the fence and
the whole lakebed, a simple backdrop beyond, no modern map). build_viewer.py calls build().

The backdrop is one light mesh with the viewer's surrounding cells (context_terrain.bin, graded_context) as its points:
every 12 ft where it meets the 1902-03 surveys and inside the fence and lake, every 48 ft beyond. In it:
- today's ground (2019 lidar), city datum;
- the hills from before the cuts where they are traced (hills_1906_dem.tif, read OFFSET ft lower), today's ground eased to meet
  them over EASE ft outside the trace, so the hills do not stand on a step. That easing is a guess, not a survey;
- the lake's whole bed: where the 1902 survey has none, a flat stand-in at BED ft instead of today's fill;
- the Willamette's 1902-05 shore (layers/river_1905.gpkg: the 1885 chart round Swan Island, today's banks beyond), flat at RIVER ft.
basemap_plain.png colours all the ground pieces: land, river, and a border that fades out."""
import json
import struct

import cv2
import numpy as np
import shapely
from pyogrio.raw import read
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import Delaunay

from compare_m1698_lidar import OFFSET
from fair_rest import ROOT, T, drawn_lake, graded_context, lapped

NEAR, COARSE = 60.0, 4        # ft of 12 ft cells round the survey's edge and the fair; the rest every COARSE cells
EASE, CLEAR = 150.0, 150.0    # ft; the hills change nothing within CLEAR of the fair
BED = 16.0                    # ft; the lake's bed where the 1902 survey has none (30 acres in the west and north-west): a stand-in, as in layers/c1902_05_navd88.tif
RIVER = 4.5                   # ft, city datum: the water in today's lidar
FADE = 1500.0                 # ft
LAND, WATER = (134, 145, 110), (52, 92, 138)      # RGB
CREDIT = ("plain backdrop: today's ground (DOGAMI 2019 lidar), the hills before the cuts where they are traced (City Archives M/1698, 1906; "
          "Westover sheet, 1917), eased to meet; the Willamette's shore from the 1885 chart round Swan Island, today's banks beyond")


def mask(geom, shape, x0, y0, sx, sy):
    m = np.zeros(shape, np.uint8)
    for p in shapely.get_parts(geom):
        for i, r in enumerate([p.exterior, *p.interiors]):
            q = np.array(r.coords)[:, :2]; cv2.fillPoly(m, [np.c_[(q[:, 0] - x0) / sx, (y0 - q[:, 1]) / sy].round().astype(np.int32)], 0 if i else 1)
    return m > 0


def heights():
    """(metadata, heights ft, cells left to the surveys, cells kept fine)"""
    m, was, h = graded_context(); h = h.copy(); c = m['cell_ft']; shape = h.shape; x0, y0 = m['x0'], m['y0']
    survey = lapped(m, was) == 3
    g = read(ROOT / 'layers' / 'base.gpkg', layer='grounds'); kind = list(g[0]['fields']).index('kind')
    lake = drawn_lake().buffer(0)
    fair = shapely.union_all([shapely.from_wkb(w).buffer(0) for w, k in zip(g[2], g[3][kind]) if k == 'fence'] + [lake])
    inner = mask(fair, shape, x0, y0, c, c); away = distance_transform_edt(~(inner | survey)) * c
    # the hills before the cuts
    d = cv2.imread(str(T / 'hills_1906_dem.tif'), cv2.IMREAD_UNCHANGED).astype(np.float32); t = [float(v) for v in (T / 'hills_1906_dem.tfw').read_text().split()]
    ok = (d > -900).astype(np.float32); k = int(c / t[0]) | 1; s = cv2.blur(np.where(ok > 0, d, 0), (k, k)); n = cv2.blur(ok, (k, k))      # cell means
    J, I = np.meshgrid(np.arange(shape[1]), np.arange(shape[0])); u = ((x0 + J * c - t[4]) / t[0]).astype(np.float32); v = ((t[5] - (y0 - I * c)) / t[0]).astype(np.float32)
    s, n = (cv2.remap(a, u, v, cv2.INTER_NEAREST, borderValue=0) for a in (s, n)); has = n > .5
    diff = np.where(has, s / np.maximum(n, 1e-6) - OFFSET - h, 0)
    far, (i, j) = distance_transform_edt(~has, return_indices=True); w = np.clip(1 - far * c / EASE, 0, 1); w = w * w * (3 - 2 * w)
    out = gaussian_filter(diff, 2) / np.maximum(gaussian_filter(has.astype(float), 2), 1e-6)       # the step to ease, without the edge's own noise
    lift = np.where(has, diff, out[i, j] * w) * np.clip(away / CLEAR, 0, 1); h += lift
    # the river
    r = read(ROOT / 'layers' / 'river_1905.gpkg', layer='river'); river = shapely.union_all(shapely.from_wkb(r[2])); wet = mask(river, shape, x0, y0, c, c) & (away > 0)
    h[wet] = RIVER
    soft = gaussian_filter(h, 1.2); h = np.where((away > NEAR) & ~wet, soft, h)
    h = np.where(mask(lake, shape, x0, y0, c, c), np.minimum(h, BED), h)      # today's fill stood out of the water there
    return m, h, survey, away <= NEAR, river, has


def mesh(m, h, survey, fine):
    """points (cell numbers) and triangles, up"""
    H, W = h.shape; edge = cv2.dilate(survey.astype(np.uint8), np.ones((3, 3))) > 0
    use = (fine & ~cv2.erode(survey.astype(np.uint8), np.ones((3, 3))).astype(bool)) | (edge & ~survey)
    a = np.zeros((H, W), bool); I = sorted({*range(0, H, COARSE), H - 1}); J = sorted({*range(0, W, COARSE), W - 1}); a[np.ix_(I, J)] = True
    use |= a; p = np.argwhere(use); f = Delaunay(p[:, ::-1].astype(float)).simplices
    q = p[f]; mid = q.mean(1); i, j = np.minimum(mid.astype(int), [H - 2, W - 2]).T
    f = f[~(survey[i, j] & survey[i + 1, j] & survey[i, j + 1] & survey[i + 1, j + 1])]; q = p[f]
    area = (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0]) - (q[:, 2, 1] - q[:, 0, 1]) * (q[:, 1, 0] - q[:, 0, 0])
    f = f[area != 0]; area = area[area != 0]; f[area > 0] = f[area > 0][:, [0, 2, 1]]                 # rows run south: +z
    u, f = np.unique(f, return_inverse=True); return p[u], f.reshape(-1, 3)


def glb(P, F):
    P, F = P.astype('<f4'), F.astype('<u4'); a, b = P.tobytes(), F.tobytes()
    g = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': 'backdrop'}],
         'meshes': [{'primitives': [{'attributes': {'POSITION': 0}, 'indices': 1}]}], 'buffers': [{'byteLength': len(a) + len(b)}],
         'bufferViews': [{'buffer': 0, 'byteOffset': 0, 'byteLength': len(a)}, {'buffer': 0, 'byteOffset': len(a), 'byteLength': len(b)}],
         'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': len(P), 'type': 'VEC3', 'min': P.min(0).tolist(), 'max': P.max(0).tolist()},
                       {'bufferView': 1, 'componentType': 5125, 'count': F.size, 'type': 'SCALAR'}]}
    j = json.dumps(g).encode(); j += b' ' * (-len(j) % 4); n = 28 + len(j) + len(a) + len(b)
    return struct.pack('<III', 0x46546C67, 2, n) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(a) + len(b), 0x004E4942) + a + b


def plain(path, river, bm, px=6.0):
    W, H = (round((bm[k + '1'] - bm[k + '0']) / px) for k in 'xy'); k = 3
    w = mask(river, (H * k, W * k), bm['x0'], bm['y1'], px / k, px / k).astype(np.float32); w = cv2.resize(w, (W, H), interpolation=cv2.INTER_AREA)[..., None]
    c = np.array(LAND, float) * (1 - w) + np.array(WATER, float) * w
    x = np.minimum(np.arange(W), W - 1 - np.arange(W)) * px; y = np.minimum(np.arange(H), H - 1 - np.arange(H)) * px
    a = np.clip(1 - np.hypot(np.clip(1 - x / FADE, 0, 1)[None], np.clip(1 - y / FADE, 0, 1)[:, None]), 0, 1); a = a * a * (3 - 2 * a)
    cv2.imwrite(str(path), np.dstack([c[..., ::-1], a * 255]).round().astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])


def build(out, e0, n0):
    """writes basemap_plain.png; returns the GLB (model metres) and a line of numbers"""
    m, h, survey, fine, river, has = heights(); p, f = mesh(m, h, survey, fine); c = m['cell_ft']
    h = np.round(h * 0.3048 * 32) / 32 / 0.3048          # 3 cm steps: small to send
    P = np.c_[(m['x0'] + p[:, 1] * c - e0), h[p[:, 0], p[:, 1]], -(m['y0'] - p[:, 0] * c - n0)] * 0.3048
    plain(out / 'basemap_plain.png', river, json.loads((T / 'basemap_extent.json').read_text()))
    return glb(P, f), f'backdrop: {len(f)} triangles, {len(p)} points, hills {has.sum() * c * c / 43560:.0f} acres'
