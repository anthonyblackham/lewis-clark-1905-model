"""Give qgis/statues.gpkg its look (numbered points, coloured by what became of the statue), saved inside the file as each layer's default style.
Run with QGIS's Python:  python-qgis.bat scripts/statues_style.py . Changes no features. Already done for the file in the repository."""
from pathlib import Path

from qgis.core import QgsApplication, QgsCategorizedSymbolRenderer, QgsMarkerSymbol, QgsPalLayerSettings, QgsRendererCategory, QgsSingleSymbolRenderer, QgsTextBufferSettings, QgsTextFormat, QgsVectorLayer, QgsVectorLayerSimpleLabeling

app = QgsApplication([], False); app.initQgis()
src = Path(__file__).resolve().parent.parent / 'qgis' / 'statues.gpkg'
dot = lambda c: QgsMarkerSymbol.createSimple({'name': 'circle', 'color': c, 'outline_color': '#ffffff', 'size': '3.4'})      # noqa: E731
for name, label in (('statues_1905', "\"no\" || '  ' || \"name\""), ('statues_today', '"name"')):
    v = QgsVectorLayer(f'{src.as_posix()}|layername={name}', name, 'ogr'); assert v.isValid()
    if name == 'statues_1905':
        v.setRenderer(QgsCategorizedSymbolRenderer('status', [QgsRendererCategory(s, dot(c), s) for s, c in (('standing', '#8a4b14'), ('packed for return to St. Louis', '#a3202c'), ('not traced', '#40494f'))] + [QgsRendererCategory(None, dot('#000000'), 'other')]))
    else:
        v.setRenderer(QgsSingleSymbolRenderer(dot('#8a4b14')))
    s = QgsPalLayerSettings(); s.fieldName, s.isExpression = label, True; f = QgsTextFormat(); f.setSize(8); b = QgsTextBufferSettings(); b.setEnabled(True); b.setSize(.8); f.setBuffer(b); s.setFormat(f)
    v.setLabeling(QgsVectorLayerSimpleLabeling(s)); v.setLabelsEnabled(True)
    print(name, v.featureCount(), v.saveStyleToDatabase(name, 'catalog', True, '') or 'style saved')
    w = QgsVectorLayer(f'{src.as_posix()}|layername={name}', name, 'ogr'); print('  opens as', w.renderer().type(), 'labels', w.labelsEnabled()); del v, w
app.exitQgis()
