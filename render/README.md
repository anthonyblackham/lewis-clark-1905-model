# The README pictures

`fair_1905_day.jpg` and `fair_1905_night.jpg`: the model rendered in Blender (Cycles) through the solved camera of Multnomah County Library's photograph JWpic-000168, cropped to 2:1. `jwpic-000168.jpg` is [the photograph](https://multco.access.preservica.com/portal/en-US/asset/sdb%3AIO%7Cbce37449-ee8f-4249-bb9b-a6fc6e16def7) in the same crop, otherwise unchanged (public domain; credit Multnomah County Library).

Run from the repository's folder, after `python scripts/build_all.py`. Needs Blender 5.2, Microsoft Edge and an NVIDIA card (written for OptiX). WORKDIR is any folder outside the repository; it fills with about 1.3 GB.

```
python airship-model/scripts/build_airship.py --site
python render/export.py WORKDIR
blender -b -P render/load.py -- WORKDIR
blender -b WORKDIR/fair.blend -P render/scene.py -- WORKDIR 2400 256 day day.png
blender -b WORKDIR/fair.blend -P render/scene.py -- WORKDIR 2400 384 night night.png
```

**From the model:** buildings, walks, lake, near ground, fence, lamps. The airship and the balloon stand where the photograph has them.
**At night** every lamp in view from `night-lights/out/lights.csv` is a glowing ball that lights the scene. Their relative strengths are the model's; the overall brightness was set by eye. The airship is left out: no flight after dark is recorded in the sources used here.
**Dressing, not surveyed:** the far-shore trees and bluff, the brush below the camera, sky, stars, moonlight, haze, ripples, board and plaster textures.
