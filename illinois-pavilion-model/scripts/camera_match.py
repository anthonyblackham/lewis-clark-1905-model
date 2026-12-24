"""Solve this building's photos together (building-kit/jointfit.py; points in data/photo_points.py).
    python scripts/camera_match.py [--write]"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT.parent / 'building-kit'), str(ROOT / 'scripts'), str(ROOT / 'data')]
import jointfit, photo_points  # noqa: E402
jointfit.solve(ROOT, photo_points, '--write' in sys.argv)
