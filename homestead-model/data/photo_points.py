"""Picked photo points for scripts/camera_match.py. J113/J111 = MCL JWpic-000113/-000111 (1600 px copies); U105, U2820 = UW PH Coll 105.12, 105.20
(1280 px); IL16 = plate in the Illinois Commission's report (JWpic-001190). None = that coordinate not used."""
import plan
FIXED = {'W': plan.W, 'V2': plan.V2, 'UE': plan.UE}
N = None
PRIORS = {  # homestead: y = 0 top of the brick foundation
 'OE': (1.6, .5), 'ET': (20.5, 3), 'RT': (28, 4), 'E2': (18.5, 3), 'OB': (1.6, .5),
 'A1': (36.5, 1.5), 'A2': (28.5, 1.5), 'A3': (20.5, 1.5), 'A4': (12.5, 1.5), 'A5': (4.5, 1.5), 'AW': (1.6, .4),   # window centres, half opening
 'UT': (17.5, 3), 'UB': (11.8, 3), 'GT': (8, 2), 'GB': (2, 1.5),
 'S1': (5.5, 1.5), 'S2': (16, 1.5),                                        # end wall windows' centres (v)
 'KN': (38, 3), 'KS': (3, 3), 'KW': (1.2, .4), 'KD': (1.2, .4), 'KT': (33, 4),   # end chimneys: centre u, half sizes, top
 'KEU': (34, 5), 'KEV': (34, 6), 'KET': (24, 4),                            # the ell's chimney
 'FV': (-9, 3), 'FN': (47, 5), 'FB': (-1, 1.5), 'FP': (2.5, 1.5), 'FG': (22, 4), 'FQ': (34, 5),   # front fence: line, north corner, top of brick, post top, gate post, 2nd post
 'V1': (21.8, 1.5), 'F': (69, 6), 'FH': (3.5, 1.5),
 'MX': (60, 40), 'MZ': (70, 40), 'MA': (0, 25), 'MY': (-8, 6), 'MW': (46, 6), 'MD': (34, 8), 'MO': (2, .6), 'ME': (27, 4), 'MR': (34, 5), 'MRN': (32, 6), 'MRS': (14, 6),
 'B1': (40, 3), 'B2': (31, 3), 'B3': (22.5, 3), 'B4': (13, 3), 'B5': (5, 3), 'BW': (1.6, .25),
 'T3': (26, 3), 'L3': (21.3, 3), 'T2': (17, 3), 'L2': (11.6, 3), 'T1': (8, 2), 'L1': (2.3, 1.5),
 'D1': (6, 3), 'D2': (15, 4), 'D3': (28, 5), 'QN': (43, 4), 'QS': (3, 4), 'QF': (8, 4), 'QB': (26, 6), 'QW': (1.1, .4), 'QD': (1.1, .4), 'QT': (41, 5)}
# starting cameras: position, look-at (homestead frame, ft), focal / width
START = {'J113': ((75, 2, -55), (22, 10, 10), 1.0), 'U105': ((62, -3, -85), (40, 6, 20), 1.1), 'U2820': ((-75, 5, -45), (0, 8, 20), 1.1), 'IL16': ((-38, 4, -42), (-15, 6, 5), 1.0), 'J111': ((115, -7, 25), (80, 6, 85), 1.0)}


def H(n, u, y, v, x, py): return (n, 'H', u, y, v, x, py)
def M(n, u, y, v, x, py): return (n, 'M', u, y, v, x, py)


def hchim(tag, U, x0, x1, xt, yt, V='V1/2', top='KT', face='N'):
    s = '+' if face == 'N' else '-'
    return [H(tag + ' back', f'{U}{s}KW', top, f'{V}+KD', x0, N), H(tag + ' corner', f'{U}{s}KW', top, f'{V}-KD', xt, yt), H(tag + ' far', f'{U}{"-" if face == "N" else "+"}KW', top, f'{V}-KD', x1, N)]


POINTS = {
 'J113': [H('eave NW', 'W+OE', 'ET', '-OE', 578, 424), H('eave SW', '-OE', 'ET', '-OE', 1168, 597), H('eave NE', 'W+OE', 'ET', 'V1+OE', 298, 532), H('ridge N', 'W+OE', 'RT', 'V1/2', 421, 356),
  H('ell eave', 'UE+OE', 'E2', 'V2+OE', 101, 638), H('ell foot', 'UE', '0', 'V2', 126, 965), H('block NE foot', 'W', '0', 'V1', 333, 944), H('NW corner', 'W', 'UB', '0', 586, N), H('SW corner', '0', 'UB', '0', 1141, N),
  *[H(f'up{i} N', f'A{i}+AW', 'UT', '0', a, b) for i, a, b in ((1, 650, 524), (2, 771, 554), (3, 884, 583), (4, 987, 609), (5, 1073, 632))],
  *[H(f'up{i} S', f'A{i}-AW', 'UB', '0', a, b) for i, a, b in ((2, 814, 688), (4, 1021, 728), (5, 1104, 743))], H('up4 sill', 'A4+AW', 'UB', '0', 987, 719),
  *[H(f'lo{i} N', f'A{i}+AW', 'GT', '0', a, b) for i, a, b in ((1, 650, 736), (2, 771, 757), (4, 989, 790), (5, 1074, 803))], H('lo1 sill', 'A1+AW', 'GB', '0', 650, 868), H('lo1 S', 'A1-AW', 'GB', '0', 697, 875),
  H('side1 T', 'W', 'GT', 'S1', 508, 735), H('side1 B', 'W', 'GB', 'S1', 506, 875), H('side2 T', 'W', 'GT', 'S2', 387, 762), H('side2 B', 'W', 'GB', 'S2', 387, 895), H('sideU1', 'W', 'UT', 'S1', 512, 530), H('sideU2', 'W', 'UT', 'S2', 390, 573),
  *hchim('chN', 'KN', 445, 495, 472, 279), *hchim('chS', 'KS', 961, 1002, 990, 456), *hchim('chE', 'KEU', 258, 312, 279, 478, 'KEV', 'KET'),
  H('fence NW', 'FN', 'FP', 'FV', 609, 890), H('brick NW', 'FN', 'FB', 'FV', 610, 966), H('gate post', 'FG', 'FH', 'FV', 1043, 893), H('post 2', 'FQ', 'FP', 'FV', 847, 907)],
 'U105': [H('eave NW', 'W+OE', 'ET', '-OE', 674, 141), H('ridge N', 'W+OE', 'RT', 'V1/2', 620, 111), H('ell eave', 'UE+OE', 'E2', 'V2+OE', 530, 317), H('ell corner', 'UE', 'GT', 'V2', 547, N),
  H('NW corner', 'W', 'UB', '0', 692, N), *[H(f'up{i} N', f'A{i}+AW', 'UT', '0', a, b) for i, a, b in ((1, 743, 202), (2, 853, 209), (3, 963, 218), (4, 1067, 226))],
  *[H(f'up{i} S', f'A{i}-AW', 'UB', '0', a, b) for i, a, b in ((1, 788, 293), (3, 1004, 305), (4, 1107, 311))],
  *hchim('chN', 'KN', 644, 670, 652, 53), *hchim('chS', 'KS', 1112, 1145, 1118, 100), H('fence NW', 'FN', 'FP', 'FV', 632, 455), H('brick NW', 'FN', 'FB', 'FV', 628, 504), H('gate post', 'FG', 'FH', 'FV', 1045, 452), H('post 2', 'FQ', 'FP', 'FV', 846, 456),
  M('M eave N', 'MW+MO', 'ME', '-MO', 62, 300), M('M eave S', '-MO', 'ME', '-MO', 469, 326), M('M eave NE', 'MW+MO', 'ME', 'MD+MO', 42, 352), M('M ridge N', 'MRN', 'MR', 'MD/2', 157, 276), M('M ridge S', 'MRS', 'MR', 'MD/2', 355, 292),
  M('M NW', 'MW', 'T1', '0', 66, N), M('M SW', '0', 'L3', '0', 459, N), M('M NE', 'MW', 'T3', 'MD', 51, N),
  M('M 1a', 'B1+BW', 'T1', '0', 101, 491), M('M 1b', 'B1-BW', 'L1', '0', 129, 543), M('M 2a', 'B2+BW', 'T1', '0', 166, 493), M('M 2b', 'B2-BW', 'L1', '0', 197, 544), M('M 21a', 'B1+BW', 'T2', '0', 102, 405), M('M 21b', 'B1-BW', 'L2', '0', 132, 448),
  M('M 3 1', 'B1', 'L3', '0', 121, 360), M('M 3 2', 'B2', 'L3', '0', 187, 363), M('M 3 4', 'B4', 'L3', '0', 356, 372), M('M 3 5', 'B5', 'L3', '0', 415, 375), M('M 5b', 'B5', 'L2', '0', 412, 458), M('M 4b', 'B4', 'L2', '0', 355, 456),
  M('M ch NF', 'QN-QW', 'QT', 'QF-QD', 88, 224), M('M ch NF2', 'QN+QW', 'QT', 'QF-QD', 71, N), M('M ch NB', 'QN+QW', 'QT', 'QB-QD', 59, 261), M('M ch SF', 'QS+QW', 'QT', 'QF-QD', 421, 255), M('M ch SFr', 'QS-QW', 'QT', 'QF-QD', 440, N), M('M ch SB', 'QS+QW', 'QT', 'QB-QD', 389, 284)],
 'J111': [M('eave N', 'MW+MO', 'ME', '-MO', 277, 237), M('eave S', '-MO', 'ME', '-MO', 1391, 367), M('eave NE', 'MW+MO', 'ME', 'MD+MO', 142, 466), M('ridge N', 'MRN', 'MR', 'MD/2', 502, 206), M('ridge S', 'MRS', 'MR', 'MD/2', 1031, 274),
  M('NW', 'MW', 'L2', '0', 302, N), M('SW', '0', 'L3', '0', 1341, N), M('SW2', '0', 'L2', '0', 1343, N), M('NE', 'MW', 'L2', 'MD', 178, N), M('foot NW', 'MW', '0', '0', 303, 1085), M('foot NE', 'MW', '0', 'MD', 178, 1100), M('foot front', 'B4', '0', '0', 1082, 1098),
  *[M(f'3-{i}a', f'B{i}+BW', 'T3', '0', a, b) for i, a, b in ((1, 404, 298), (2, 588, 316), (3, 831, 344), (4, 1049, 370), (5, 1204, 389))], *[M(f'3-{i}b', f'B{i}-BW', 'L3', '0', a, b) for i, a, b in ((1, 486, 442), (2, 666, 459), (3, 900, 482), (4, 1118, 502), (5, 1270, 517))],
  *[M(f'2-{i}a', f'B{i}+BW', 'T2', '0', a, b) for i, a, b in ((1, 403, 564), (2, 588, 580), (3, 831, 600), (4, 1053, 618), (5, 1207, 631))], *[M(f'2-{i}b', f'B{i}-BW', 'L2', '0', a, b) for i, a, b in ((2, 665, 721), (3, 902, 737), (4, 1120, 749), (5, 1271, 758))],
  *[M(f'1-{i}a', f'B{i}+BW', 'T1', '0', a, b) for i, a, b in ((1, 403, 832), (2, 589, 842), (4, 1053, 861), (5, 1207, 867))], *[M(f'1-{i}b', f'B{i}-BW', 'L1', '0', a, b) for i, a, b in ((1, 486, 995), (2, 665, 1000), (4, 1119, 1008), (5, 1270, 1012))],
  M('sA', 'MW', 'T2', 'D1', 281, 572), M('sA1', 'MW', 'T1', 'D1', 281, 832), M('sB', 'MW', 'T2', 'D2', 234, 629), M('sB1', 'MW', 'T1', 'D2', 234, 861), M('sC', 'MW', 'T2', 'D3', 189, 678),
  M('ch NF', 'QN+QW', 'QT', 'QF-QD', 276, 38), M('ch NFr', 'QN-QW', 'QT', 'QF-QD', 323, 41), M('ch NFb', 'QN+QW', 'QT', 'QF+QD', 265, N), M('ch NB', 'QN+QW', 'QT', 'QB-QD', 207, 184), M('ch NBr', 'QN-QW', 'QT', 'QB-QD', 248, 187),
  M('ch SF', 'QS+QW', 'QT', 'QF-QD', 1216, 174), M('ch SFr', 'QS-QW', 'QT', 'QF-QD', 1252, 178), M('ch SFb', 'QS+QW', 'QT', 'QF+QD', 1190, N), M('ch SB', 'QS+QW', 'QT', 'QB-QD', 1062, 281)],
 'U2820': [H('eave SW', '-OE', 'ET', '-OE', 400, 322), H('eave SE', '-OE', 'ET', 'V1+OE', 622, 332), H('ridge S', '-OE', 'RT', 'V1/2', 512, 262), H('eave NW', 'W+OE', 'ET', '-OE', 283, 360), H('SW corner', '0', 'UB', '0', 409, N),
  H('S1', '0', 'UB', 'S1', 464, 417), H('S1 g', '0', 'GB', 'S1', 463, 522), H('ch S', 'KS', 'KT', 'V1/2', 504, 221), H('ch N', 'KN', 'KT', 'V1/2', 378, 273), H('gate post', 'FG', 'FH', 'FV', 237, 542),
  H('Idaho ridge', '99.41', '101.78-F', '20.61', 308, 328),
  H('ch ell', 'KEU', 'KET', 'KEV', 648, 306), M('M ch NF', 'QN', 'QT', 'QF', 849, 284), M('M ch NB', 'QN', 'QT', 'QB', 918, 292)],
 'IL16': [H('ridge S', '-OE', 'RT', 'V1/2', 250, 94), H('eave SE', '-OE', 'ET', 'V1+OE', 408, 255), H('SE corner', '0', 'UB', 'V1', 375, N), H('SW corner', '0', 'UB', '0', 62, N),
  H('S1 T', '0', 'UT', 'S1', 150, 267), H('S1 B', '0', 'UB', 'S1', 152, 397), H('S2 T', '0', 'UT', 'S2', 311, 297), H('S2 B', '0', 'UB', 'S2', 314, 411), H('S1g T', '0', 'GT', 'S1', 155, 471), H('S2g T', '0', 'GT', 'S2', 317, 477),
  H('ch f', 'KS-KW', 'KT', 'V1/2-KD', 199, 9), H('ch b', 'KS-KW', 'KT', 'V1/2+KD', 238, 25), H('ch l', 'KS+KW', 'KT', 'V1/2-KD', 181, N)]}
