"""Davenport's Farm (expo feature 375, ground plan no. 32) and the Holland Bakery (234, no. 113). June 1905 Sanborn, sheet 2, read in the Trail's
frame (trail-model/scripts/frame.py: u south, v west, y = elevation, feet). Model origin: u 450, v 120, elevation 26."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'trail-model/scripts')); import frame as F
O3 = (450., 26., 120.)
W_FRONT, W_BACK = [(392, 85), (378.6, 114), (373.8, 154)], [(378.3, 79), (363, 110), (359.2, 153)]              # west bird house: roof edge, back wall
E_FRONT, E_BACK = [(405.5, 83), (410.5, 131.5)], [(420.5, 81), (426, 129.8)]                                    # east bird house
S_FRONT, S_BACK = [(437.5, 145), (543.5, 134.2), (545.5, 152.5)], [(436.5, 128.8), (559.8, 116.6), (563, 150.5)]  # south bird house
AVIARY, AV_R = (422, 148), 7.7
ST_FRONT, ST_BACK, ST_ROOM = [(432, 200), (530, 190.5)], [(434, 211.5), (531, 201.5)], .592                       # stable; the exhibit room starts at 59% of its length
CABIN, PORCH = [(376.5, 187), (374, 215), (354.5, 213.5), (357.3, 184.5)], [(378.4, 180.2), (358, 178)]
BAKERY = [(414.4, 19.3), (469.4, -11.2), (486.8, 68.1), (425.6, 81.1)]; BK_WALL = [(416.9, 33.1), (459.95, 3.85)]    # the tall wall's foot, a line inside the plan; its south end from LoC 2022654047 (the south wall is 69.6 ft)
FENCE = [(357.3, 178), (356.2, 178)], [(354.5, 213.5), (384.7, 217), (434, 211.5)], [(531, 201.5), (566.7, 197.9), (563, 150.5)], [(426, 129.8), (436.5, 128.8)]
YARD = [(374.2, 48.7), (398.4, 27.2), (411.5, 40.1), (418, 38.5), (425.6, 81.1), (420.5, 81), (426, 129.8), (436.5, 128.8), (559.8, 116.6), (566.7, 197.9), (434, 211.5), (384.7, 217), (354.5, 213.5), (359.2, 153), (363, 110), (378.3, 79), (387.5, 62.1)]
def to_world(u, v): return F.to_world(u, v)
