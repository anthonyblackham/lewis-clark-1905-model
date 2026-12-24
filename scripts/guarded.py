"""Run one build script and check that it stays inside this project.

python scripts/guarded.py <script.py> [args]
Stops on any read or write of a project file outside this folder. Lists files the script looked for and did not find
(some are optional; a missing input can also change a model without an error).
"""
import builtins, io, os, runpy, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIBLINGS = os.path.normcase(str(ROOT.parent)) + os.sep
HERE = os.path.normcase(str(ROOT)) + os.sep
missing = set()


def check(p):
    if not isinstance(p, (str, os.PathLike)):
        return
    q = os.path.normcase(os.path.abspath(os.fspath(p)))
    if q.startswith(SIBLINGS) and not (q + os.sep).startswith(HERE):
        raise PermissionError(f'outside the project: {q}')
    if q.startswith(HERE) and 'odr' != os.path.basename(q) and 'matplotlibrc' not in q and not os.path.lexists(q) and '__pycache__' not in q:
        missing.add(q[len(HERE):])


def audit(event, args):
    if event == 'open' and isinstance(args[0], str) and not args[0].startswith('<'):
        check(args[0])


real_open, pending = io.open, {}


def safe_open(file, mode='r', *a, **k):
    """Models are built several at a time and read each other's placement.json: a new one is written beside the old and
    swapped in when the script ends, so nobody reads half a file."""
    if isinstance(file, (str, os.PathLike)) and os.path.basename(os.fspath(file)) == 'placement.json':
        q = os.path.abspath(os.fspath(file))
        if 'w' in mode:
            check(q); f = real_open(f'{q}.{os.getpid()}.tmp', mode, *a, **k); pending.setdefault(q, []).append(f)
            return f
        if q in pending:                                         # the script reads back what it has just written
            [f.flush() for f in pending[q] if not f.closed]
            return real_open(f'{q}.{os.getpid()}.tmp', mode, *a, **k)
    return real_open(file, mode, *a, **k)


def swap_in(ok):
    for q, fs in pending.items():
        [f.close() for f in fs]
        t = f'{q}.{os.getpid()}.tmp'
        if not ok:
            os.remove(t); continue
        for i in range(50):                                      # Windows: wait while a neighbour has it open
            try:
                os.replace(t, q); break
            except PermissionError:
                time.sleep(.1)
        else:
            raise PermissionError(f'could not replace {q}')


def wrap(mod, name):
    f = getattr(mod, name)

    def g(p, *a, **k):
        check(p)
        return f(p, *a, **k)
    setattr(mod, name, g)


if __name__ == '__main__':
    import cv2, pathlib, pyogrio, pyogrio.raw
    sys.addaudithook(audit)
    for m, n in ((cv2, 'imread'), (pyogrio.raw, 'read'), (pyogrio, 'read_dataframe'), (pathlib.Path, 'exists'), (os.path, 'exists')):
        wrap(m, n)
    script = Path(sys.argv[1]).resolve(); sys.argv = [str(script)] + sys.argv[2:]
    sys.path[0] = str(script.parent)
    builtins.open = io.open = safe_open; ok = False
    try:
        runpy.run_path(str(script), run_name='__main__'); ok = True
    finally:
        swap_in(ok)
        for q in sorted(missing):
            if not (ROOT / q).is_file():
                print('NOT FOUND:', q)
