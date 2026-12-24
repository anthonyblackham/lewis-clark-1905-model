"""Plan of the Hungarian Rest. / Csarda (expo feature 109, Ground Plan 20) from the June 1905 Sanborn, sheet 1.

Model frame (ft): x = u along the hall toward the SW, z = v toward the lake (NW), y up from the deck floor. Origin: the
hall's NE end, on its lake-side wall. Hall: u 0..L, v -HW..0. Deck on posts: u 0..DL, v 0..DW. The Sanborn draws
the towers as four squares marked 2X (two storeys, shingle roof), in two pairs, and a 20 ft gangway to the Esplanade.
Points were read on qgis/georeference/sanborn07439_005_sheet1_modified.tif at 6 px/ft from (7636520, 690840).
"""
import math

_px = lambda x, y: (7636520 + x / 6, 690840 - y / 6)
HE, HN, HWc, HS = _px(1152, 535), _px(998, 373), _px(518, 825), _px(660, 980)
O = HN
_a = math.atan2(((HWc[1] - HN[1]) + (HS[1] - HE[1])), ((HWc[0] - HN[0]) + (HS[0] - HE[0])))
EU = (math.cos(_a), math.sin(_a))
EV = (EU[1], -EU[0])                 # toward the lake: u turned 90 deg clockwise


# The water the Sanborn draws between the shore and the Esplanade, from the booth NE of the restaurant to the bandstand
# plaza (the panorama OHS bb000403 shows it too). Read on a crop at 2.6316 px/ft from (7636230, 691000).
_lg = lambda x, y: (7636230 + x / 2.6316, 691000 - y / 2.6316)
LAGOON = [_lg(*p) for p in ((1248, 297), (985, 540), (945, 580), (683, 818), (353, 878), (300, 888), (353, 1052), (420, 1030), (500, 992),
                            (610, 920), (730, 845), (840, 780), (905, 728), (970, 660), (1040, 595), (1070, 545), (1095, 480), (1130, 435),
                            (1195, 380), (1235, 335))]

# and the open lake along the Esplanade's outer edge, where the 1902 survey still has a strip of shore
LAKESIDE = [_lg(*p) for p in ((1300, 140), (645, 750), (322, 800), (306, 730), (0, 784), (0, 690), (330, 620), (600, 605), (1215, 40), (1330, 60))]


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(e, n):
    d = (e - O[0], n - O[1])
    return (d[0] * EU[0] + d[1] * EU[1], d[0] * EV[0] + d[1] * EV[1])


if __name__ == '__main__':
    for n, p in (('hall E', (1152, 535)), ('hall W', (518, 825)), ('hall S', (660, 980)), ('deck N', (857, 207)), ('deck W', (318, 700)),
                 ('deck SW ret', (475, 860)), ('T1 inner NE', (888, 345)), ('T2 outer NE', (753, 342)), ('T3 inner SW', (448, 743)),
                 ('T4 outer SW', (463, 607)), ('gangway a deck', (630, 405)), ('gangway a espl', (500, 275)), ('gangway b deck', (535, 500)), ('gangway b espl', (412, 360))):
        print(n, [round(c, 1) for c in to_plan(*_px(*p))])
    print('EV', EV, 'rot', math.degrees(_a))
