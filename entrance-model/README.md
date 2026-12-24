# Main Entrance group, 1905

Parametric model of the Lewis and Clark Exposition's main entrance group, from the June 1905 Sanborn outlines. It includes:

- the curved colonnade (feature 370), with the inscription WESTWARD THE COURSE OF EMPIRE TAKES ITS WAY, a balustrade, urns and flags
- the Administration Building (84)
- the Administration Restaurant (101), on its raised lawn: angled north-west front with the sign, open upper gallery ("OPEN 2nd"), flat roof, a second sign on the south side, one-storey kitchen at the south end (colour aerial)
- the entrance row down N. 26th (68 + the Sanborn sheet: Fire Dept. Station, Photo Gallery, Express Office, Photos, Check Room), with its 55 ft lookout tower
- the Press Offices along the south side (Sanborn sheet)
- the gate line of turnstile and ticket booths (369), with its gate house and free-standing ticket booths

## How it was built

- `scripts/plan.py`: the frame. The origin is the centre of the colonnade's arc, with x east and z south.
- `data/colonnade_centreline.json`: the colonnade's traced centreline (IoU 0.93 against the Sanborn).
- `scripts/camera_match.py`: a joint camera match of GP013 (Sights and Scenes p. 37) and JW122 (Multnomah County Library JWpic-000122). Error is 5-9 px rms.
  - Administration Building: wall top about 23-27 ft; length 142 ft, held to the Sanborn.
  - Colonnade columns: about 17-19 ft to the top of the capitals, on a bay of about 8-11 ft.
- The restaurant, the entrance row and the gate are read by proportion against those heights, from:
  - PDX768 (Portland City Archives A2004-002.768)
  - UO PH037 b228_00010
- Ground: one plane fitted to the fair model's ground under the group. It is 93.1 ft (city datum) at the origin and falls about 8 ft to the north-east, within about 1 ft everywhere. The restaurant sits on its own lawn at 106.

## Running it

Run `python scripts/build_entrance.py`, which writes `out/entrance.glb` and `out/placement.json`. Then run `python scripts/build_artifact.py`.

## Where it's shown

- Fair viewer: it replaces the colonnade, Administration Building, Restaurant, entrance-row and Check Room blocks. It also replaces the ground plan's Post Office and Utilities blocks, which stand where the Sanborn puts the range and the press offices, and the two unnamed ticket-booth blocks outside the gate (f73, f380; the viewer's hide list takes feature ids for unnamed blocks).
- Public archive model, guilds-lake-archive c2996a8, as `f369`. It also replaces f370, f84, f101, f68, f367, f371, f368, f73 and f380.
