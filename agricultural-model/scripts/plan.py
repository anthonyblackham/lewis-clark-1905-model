"""Plan of the Agricultural & Horticultural Building, from the June 1905 Sanborn footprint (expo-model.gpkg
buildings fid 53, feature 95), symmetrised about both axes; the catalogue floor plan (n94) agrees with it (corner
blocks about 50 ft square, a pavilion at the middle of each long side) and gives the inside.

Frame (ft): u along the building from the south-east end (0) to the north-west end (477.6); w across from the
south-west (garden) side (0) to the north-east side (227.2). Model X = u - L/2, Z = w, Y up; plan top (-Z) faces
south-west, plan right (+X) north-west.
"""
L, W = 477.6, 227.2
LONG_WALL = 14.7        # long walls set back from the outer line (Sanborn 14.3-15.5 / 211.7-213.1)
END_WALL = 15.9         # end walls (Sanborn 15.6-16.8)
CB_U, CB_W = 60.0, 59.6 # corner blocks: length along the building / across
CB_FACE = 9.3           # corner block faces (the corner itself is a re-entrant notch, Sanborn)
BAY_L = (20.9, 50.7)    # bay on the long face of each corner block, 0.5 ft from the outer line
BAY_E = (19.1, 48.5)    # bay on the end face
BAY_OUT = 0.6
PAV_HALF = 46.6         # long-side centre pavilions, 93.2 ft wide, front 0.7 ft from the outer line
PAV_OUT = 0.7
X0 = L / 2


def quadrant():
    """Outline of the south quadrant (u from 0 to L/2, w from 0 to W/2), from the long-side middle round to the end middle."""
    return [(X0, PAV_OUT), (X0 - PAV_HALF, PAV_OUT), (X0 - PAV_HALF, LONG_WALL), (CB_U, LONG_WALL), (CB_U, CB_FACE),
            (BAY_L[1], CB_FACE), (BAY_L[1], BAY_OUT), (BAY_L[0], BAY_OUT), (BAY_L[0], CB_FACE), (CB_FACE, CB_FACE),
            (CB_FACE, BAY_E[0]), (BAY_OUT, BAY_E[0]), (BAY_OUT, BAY_E[1]), (CB_FACE, BAY_E[1]), (CB_FACE, CB_W),
            (END_WALL, CB_W), (END_WALL, W / 2)]


def outline_uw():
    q = quadrant()
    a = q                                                   # south quadrant, long side -> end
    b = [(u, W - w) for u, w in reversed(q)][1:]             # east quadrant, end -> NE long side
    c = [(L - u, W - w) for u, w in q][1:]                   # north quadrant
    d = [(L - u, w) for u, w in reversed(q)][1:-1]           # west quadrant
    pts = a + b + c + d
    out = []
    for p in pts:
        if not out or (abs(out[-1][0] - p[0]) > 1e-6 or abs(out[-1][1] - p[1]) > 1e-6):
            out.append(p)
    return out


def outline_xz():
    return [(u - X0, w) for u, w in outline_uw()]


if __name__ == '__main__':
    from shapely.geometry import Polygon
    p = Polygon(outline_uw()); print(len(outline_uw()), round(p.area), p.is_valid, p.bounds)
