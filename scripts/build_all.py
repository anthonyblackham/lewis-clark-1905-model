"""Rebuild the whole fair in the right order.

python scripts/build_all.py [--jobs 6] [--only NAME ...] [--from STEP] [--viewer FOLDER]

1 models   every building and ground model (they read each other's out/placement.json, which is kept in the repository)
2 ground   the walks, lawns and terraces, and the plain block model with the 1902-03 terrain: they need every placement
3 placed   what stands on the finished ground: fence, trees, lamps, small buildings
4 lights   night mode's lamps: read from the finished models
5 viewer   the web page and its files, into dist/viewer (or --viewer); gis, the map data and flat map in gis/
Every script runs through scripts/guarded.py. Logs: logs/build/.
"""
import argparse, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / 'logs' / 'build'
PLACED = {'fence-model', 'igorrote-village-model', 'lamps-model', 'small-buildings-model', 'streetcar-model', 'trees-model', 'walks-model'}
AGAIN = {'airship-model': [[], ['--fair']], 'roast-beef-model': [[], ['--f48']], 'trail-model': [[], ['--fair']]}   # runs one after the other
FIRST = {'roast-beef-model', 'police-row-model', 'terraces-model', 'american-inn-model'}     # the Trail sets the first two in as they are; Massachusetts reads the terraces' lawn levels, the lake front the inn's floor


def script(d):
    s = [p for p in sorted((d / 'scripts').glob('build_*.py')) if p.stem not in ('build_artifact', 'build_hospital_bar', 'build_lake_groups', 'build_plaza_statue')]      # the last two: pieces for the public archive
    assert len(s) == 1, (d.name, s)
    return s[0]


def job(name, path, runs=([],)):
    t = time.time(); LOGS.mkdir(parents=True, exist_ok=True); ok = True
    with open(LOGS / f'{name}.log', 'w', encoding='utf-8') as fh:
        for args in runs:
            r = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'scripts/guarded.py'), str(path), *args], cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT, env={**os.environ, 'PYTHONHASHSEED': '0'})
            ok &= r.returncode == 0
    print(f"{'ok    ' if ok else 'FAILED'} {time.time() - t:6.1f} s  {name}", flush=True)
    return ok


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--jobs', type=int, default=6); ap.add_argument('--only', nargs='*')
    ap.add_argument('--from', dest='start', type=int, default=1); ap.add_argument('--viewer', default=str(ROOT / 'dist' / 'viewer'))
    a = ap.parse_args(); S = ROOT / 'scripts'
    if a.only and 'trees-model' in a.only:
        a.only.append('tree-list')
    models = [d for d in sorted(ROOT.glob('*-model')) if d.name not in PLACED]
    fast = lambda d: [['--fast']] if "'--fast' not in" in script(d).read_text(encoding='utf-8') else [[]]   # leave out the review-page copy
    m = lambda d: (d.name, script(d), AGAIN.get(d.name) or fast(d))
    steps = [(1, [m(d) for d in models if d.name in FIRST]), (1, [m(d) for d in models if d.name not in FIRST]),
             (2, [('walks', S / 'build_walks.py'), ('blocks', S / 'build_block_model.py', [['--dem', 'qgis/terrain/combined_dem.tif', '--step', '4', '--base']])]),
             (3, [('tree-list', ROOT / 'trees-model/scripts/plant.py')]),       # data/trees_1905.csv from the author's tree layer, the photos and the drawn turf
             (3, [m(ROOT / 'trees-model'), ('fence', S / 'build_fence.py'), m(ROOT / 'lamps-model'), m(ROOT / 'small-buildings-model'), m(ROOT / 'igorrote-village-model'), m(ROOT / 'streetcar-model')]),
             (4, [('lights', ROOT / 'night-lights/scripts/build_lights.py')]),
             (5, [('viewer', S / 'build_viewer.py', [[a.viewer]]), ('gis', S / 'export_gis.py')])]
    Path(a.viewer).mkdir(parents=True, exist_ok=True)
    for d in [*models, *(ROOT / n for n in PLACED), ROOT / 'night-lights']:
        for sub in ('out', 'viewer', 'review'):
            (d / sub).mkdir(exist_ok=True)
    for n, jobs in steps:
        jobs = [j for j in jobs if n >= a.start and (not a.only or j[0] in a.only)]
        with ThreadPoolExecutor(a.jobs) as ex:
            if not all(list(ex.map(lambda j: job(*j), jobs))):
                sys.exit(f'step {n} failed: see {LOGS}')
    v = Path(a.viewer) / 'massing.html'
    if v.exists():
        shutil.copyfile(v, v.with_name('index.html'))
    print('all built')


if __name__ == '__main__':
    main()
