"""Plan of the Sunken Gardens and Columbia Court's central fountain (ground plan 89 Sunken Gardens, 91 Fountain),
read from the author's trace in qgis/walks.gpkg (walk_areas: the two garden halves, the fountain, the Sacagawea
statue). The trace is read, never written.

Frame (feet): origin = the centre of the traced fountain; Z along the gardens' axis toward the southeast end (the
Remington statue), X across toward the northeast (the Agricultural Building), Y up from the court round the gardens.
  world (EPSG:2913) = ORIGIN + X * (cos ROT, sin ROT) + Z * (sin ROT, -cos ROT)
Garden +1 is the southeast half (straight far end), garden -1 the northwest half (far end curved round Sacagawea).
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACE = ROOT.parent / 'qgis' / 'walks.gpkg'

ROT = 33.72                      # ccw from east, degrees: the gardens' long sides (the trace)
_c, _s = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))


def _read():
    from pyogrio.raw import read
    from shapely import from_wkb
    meta, fids, geoms, fields = read(str(TRACE), layer='walk_areas', return_fids=True)
    cols = dict(zip(meta['fields'], fields))
    out = []
    for i, g in enumerate(geoms):
        out.append({'fid': int(fids[i]), 'name': cols['name'][i] or '', 'kind': cols['kind'][i] or '', 'geom': from_wkb(g)})
    return out


_T = _read()
_F = [t for t in _T if t['name'] == 'Fountain'][0]['geom']
ORIGIN = (round(_F.centroid.x, 2), round(_F.centroid.y, 2))


def to_world(x, z):
    return (ORIGIN[0] + x * _c + z * _s, ORIGIN[1] + x * _s - z * _c)


def from_world(e, n):
    dx, dy = e - ORIGIN[0], n - ORIGIN[1]
    return (dx * _c + dy * _s, dx * _s - dy * _c)


def _local(geom):
    pts = [from_world(*p) for p in list(geom.exterior.coords)[:-1]]
    return pts


def gardens():
    """{+1: outline (x, z) of the southeast half, -1: the northwest half}: the rim, as traced (counter-clockwise)."""
    def signed_area(p):
        return 0.5 * sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
    out = {}
    for t in _T:
        if t['kind'] != 'sunken garden':
            continue
        p = _local(t['geom'])
        if signed_area(p) < 0:
            p = p[::-1]
        sgn = 1 if sum(z for _, z in p) > 0 else -1
        out[sgn] = p
    return out


FOUNTAIN_R = round(math.sqrt(_F.area / math.pi), 1)                     # the traced basin (an octagon, about 18 ft across)
_S = [t for t in _T if 'Sacagawea' in t['name']][0]['geom']
SACAGAWEA = tuple(round(v, 1) for v in from_world(_S.centroid.x, _S.centroid.y))
SACAGAWEA_R = round(math.sqrt(_S.area / math.pi), 1)

HW = 63.7            # the gardens' half width (trace: -63.5 .. 65.1)
ZN = 26.6            # the near (fountain) end's straight returns, from the origin
RN = 53.0            # the near ends' curve: round the fountain (trace 51.5 .. 53.5)
ZF = 242.5           # the far ends (trace 240.7 .. 244.1)


if __name__ == '__main__':
    print('origin', ORIGIN, 'fountain r', FOUNTAIN_R, 'sacagawea', SACAGAWEA, SACAGAWEA_R)
    for k, v in gardens().items():
        print(k, [(round(x, 1), round(z, 1)) for x, z in v])
