"""Plan of the Foreign Palace (Foreign Exhibits Building; Liberal Arts Building before the fair), from the June 1905
Sanborn footprint (expo-model.gpkg buildings fid 61, feature 111), symmetrised about both axes. The catalogue floor
plan (n117) agrees with it: 30 ft corner towers, an open loggia at each end between the towers, and a towered centre
pavilion on each long side.

Frame (ft): u along the building from the north-west end (0) to the south-east end (473.2); w across from the
north-east side (0, toward the Agricultural Building) to the south-west side (125.2, toward the Oriental Building).
Model X = u - L/2, Z = w, Y up; plan top (-Z) faces north-east, plan right (+X) south-east.
"""
L, W = 473.2, 125.2
LONG_WALL = 12.9        # long walls (Sanborn 12.0-13.4 / 112.1-112.3 from the far side)
END_WALL = 12.9         # back wall of the end loggias (Sanborn 12.5-13.7); the loggia front is open, not drawn
CT = 29.8               # corner towers, square (Sanborn 29.4-30.2)
NOTCH = (9.0, 6.5)      # the stepped outer corner of each tower base (Sanborn)
PAV_HALF = 47.4         # centre pavilions, 94.8 ft wide (Sanborn 95.3 / 94.1)
PAV_T = 15.0            # their corner towers (plan: about 17 ft; Sanborn 7-16)
PAV_TW = 6.0            # pavilion tower fronts, from the outer line (Sanborn 5.5-6.2)
PAV_MW = 8.5            # pavilion front between them (Sanborn 8.3-8.7)
X0 = L / 2


def quadrant():
    """North quadrant: u 0..L/2, w 0..W/2, from the middle of the north-east side round to the middle of the north-west end."""
    a, b = NOTCH
    return [(X0, PAV_MW), (X0 - PAV_HALF + PAV_T, PAV_MW), (X0 - PAV_HALF + PAV_T, PAV_TW), (X0 - PAV_HALF, PAV_TW),
            (X0 - PAV_HALF, LONG_WALL), (CT, LONG_WALL), (CT, 0.0), (0.0, 0.0),
            (0.0, CT), (END_WALL, CT), (END_WALL, W / 2)]


def outline_uw():
    q = quadrant()
    a = q
    b = [(u, W - w) for u, w in reversed(q)][1:]
    c = [(L - u, W - w) for u, w in q][1:]
    d = [(L - u, w) for u, w in reversed(q)][1:-1]
    out = []
    for p in a + b + c + d:
        if not out or abs(out[-1][0] - p[0]) > 1e-6 or abs(out[-1][1] - p[1]) > 1e-6:
            out.append(p)
    return out


def outline_xz():
    return [(u - X0, w) for u, w in outline_uw()]


if __name__ == '__main__':
    import sys
    from pathlib import Path
    from shapely.geometry import Polygon
    p = Polygon(outline_uw()); print(len(outline_uw()), round(p.area), p.is_valid, p.bounds)
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'building-kit'))
    import place
    for td in ('N', 'E', 'S', 'W'):
        pl, poly, san = place.fit(outline_xz(), W / 2, 111, td)
        print(td, pl['fit'], pl['rotation_ccw_deg'])
