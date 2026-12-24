"""Just the two sculpture groups at the ends of the Boat Landing (build_small.shell_boats), for the public archive's model, which does not carry the other small buildings.

    python small-buildings-model/scripts/build_lake_groups.py  -> out/lake_groups.glb (same origin as small.glb: out/placement.json)"""
from build_small import MATS, R, Mesh, shell_boats, write_glb

m = Mesh(MATS); shell_boats(m)
print(write_glb(m, R / 'out/lake_groups.glb', 0., 'boat-landing-groups', 'small-buildings-model/build_lake_groups.py'))
