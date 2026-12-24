# Experimental Gardens (ground plan "Experimental Gardens", round the fountain, GP 108)

`python scripts/build_gardens.py` -> out/gardens.glb, placement.json; then build_walks.py (it draws the paths, from `roads_2913`) and the viewer.

- Source: LoC stereoview 2022654047, traced in photo pixels (`data/photo_2022654047.json`), laid on the graded ground by `scripts/photo.py`.
  Camera re-solved 2026-12-23 on near points (pergola columns, farm yard's south wall, fountain, W.C.) and the Trail model's far ones
  (`scripts/solve_camera.py`, a record of the solve; it writes to the scratch folder). About 2 ft across the view, 10 ft along it; the yard's SW corner is 17 px off.
- From the photo: bed and path outlines, crop rows (north-south, 7.5 ft apart), five urns (11 ft), thin trunks.
- ASSUMED: which crops, all colours, plant heights by eye, the path hidden behind the pergola's roof, shrubs filling the dark planting east of the walk.
- The traced cross walk (qgis/walks.gpkg, from the pictorial ground plan) is drawn ~45 ft farther north, as in the photo (`replaced_walks_2913`); the trace is untouched.
- The photo is LATER than June 1905: the Burns Cottage is gone, and a fenced yard with a marquee and thatched huts stands by the Holland Bakery.
  That yard is the Igorrote Village (igorrote-village-model). Not modelled: the light strip where the cottage stood, the W.C. at the farm yard's corner (it is on the Sanborn too), power poles, lower right tents.
- `review/photo_vs_model.jpg`, `review/photo_laid_flat.png`.
