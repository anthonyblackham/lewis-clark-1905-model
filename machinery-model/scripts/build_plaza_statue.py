"""Just 'A Step Toward Civilization' (build_machinery.plaza_statue), for the public archive's model, whose Machinery Building stands on the ground before its regrading.

    python machinery-model/scripts/build_plaza_statue.py  -> out/plaza_statue.glb (same frame as machinery.glb: out/placement.json)"""
from build_machinery import MATS, ROOT, WZ, Mesh, plaza_statue, write_glb

m = Mesh(MATS); plaza_statue(m)
print(write_glb(m, ROOT / 'out' / 'plaza_statue.glb', WZ / 2, 'StepTowardCivilization', 'machinery-model/build_plaza_statue.py'))
