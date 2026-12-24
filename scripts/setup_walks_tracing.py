"""Set up QGIS for tracing the fair's walks and paths (the Sanborn did not map them).

Run with QGIS's Python:  "C:\\Program Files\\QGIS 4.2.3\\bin\\python-qgis.bat" scripts/setup_walks_tracing.py

Writes:
- qgis/walks.gpkg: the author's tracing layers, walk_lines and walk_areas (EPSG:2913). Created ONCE, never
  overwritten: once it exists this script leaves it alone.
- qgis/walks_reference.gpkg: generated reference layers, rebuilt each run: photo_cameras (the 369 camera spots
  set in the photo tagger, with bearing, building tags and catalogue title) and photo_views (a 300 ft sight line
  from each).
- qgis/walks_tracing.qgz: a small project of its own (the main lewis-and-clark-expo.qgz is not touched), rebuilt
  each run: the two tracing layers with drop-down fields and snapping, the camera spots, the Sanborn footprints,
  Olmsted plan 6 contours (joined by the author), the 1902-05 terrain as a hillshade, the auto-traced ground plan walks,
  the Schiffers plat and the Official Ground Plan (the author's georeferences).
"""
import csv
import math
import sys
from pathlib import Path

from qgis.core import (QgsApplication, QgsCoordinateReferenceSystem, QgsEditorWidgetSetup, QgsFeature, QgsField,
                       QgsFields, QgsGeometry, QgsPointXY, QgsProject, QgsRasterLayer, QgsRectangle, QgsVectorFileWriter,
                       QgsVectorLayer, QgsWkbTypes, QgsHillshadeRenderer, QgsSnappingConfig, QgsTolerance,
                       QgsPalLayerSettings, QgsVectorLayerSimpleLabeling, QgsTextFormat, QgsSymbol,
                       QgsCategorizedSymbolRenderer, QgsRendererCategory, QgsProperty, QgsSymbolLayer)
from qgis.PyQt.QtCore import QMetaType
from qgis.PyQt.QtGui import QColor

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT / 'qgis'
WALKS = Q / 'walks.gpkg'
REF = Q / 'walks_reference.gpkg'
PROJ = Q / 'walks_tracing.qgz'
DEM = ROOT / 'layers' / 'c1902_05_navd88.tif'
CRS = QgsCoordinateReferenceSystem('EPSG:2913')
BANDSTAND = (7636299.0, 690591.7)      # Sanborn feature 140, Band Stand on Terrace: the first area to trace

LINE_KINDS = ['walk', 'path', 'esplanade', 'stairway', 'steps', 'ramp', 'road', 'bridge', 'edge']
AREA_KINDS = ['plaza', 'terrace', 'esplanade', 'stairway', 'sunken garden', 'garden bed', 'lawn', 'pool', 'other']
SOURCES = ['Schiffers plat', 'Official Ground Plan', 'Olmsted', 'photo', 'terrain', 'inferred']
CONF = ['sure', 'probable', 'guess']


def fld(name, t, n=0):
    f = QgsField(name, t); f.setLength(n) if n else None
    return f


def make_walks():
    """The author's tracing layers. Only ever created, never rewritten."""
    if WALKS.exists():
        print('kept', WALKS.name, '(exists; not touched)')
        return
    common = [fld('name', QMetaType.Type.QString, 80), fld('kind', QMetaType.Type.QString, 20),
              fld('surface', QMetaType.Type.QString, 30), fld('elev_ft', QMetaType.Type.Double),
              fld('source', QMetaType.Type.QString, 40), fld('confidence', QMetaType.Type.QString, 12),
              fld('note', QMetaType.Type.QString, 254)]
    for i, (layer, geom, extra) in enumerate((
            ('walk_lines', QgsWkbTypes.Type.LineString,
             [fld('width_ft', QMetaType.Type.Double), fld('elev_from_ft', QMetaType.Type.Double), fld('elev_to_ft', QMetaType.Type.Double)]),
            ('walk_areas', QgsWkbTypes.Type.Polygon, []))):
        fields = QgsFields()
        for f in common[:2] + extra + common[2:]:
            fields.append(f)
        o = QgsVectorFileWriter.SaveVectorOptions()
        o.driverName = 'GPKG'; o.layerName = layer
        o.actionOnExistingFile = (QgsVectorFileWriter.ActionOnExistingFile.CreateOrOverwriteFile if i == 0
                                  else QgsVectorFileWriter.ActionOnExistingFile.CreateOrOverwriteLayer)
        w = QgsVectorFileWriter.create(str(WALKS), fields, geom, CRS, QgsProject.instance().transformContext(), o)
        del w
    print('created', WALKS.name)


def make_reference():
    """Camera spots from the photo tagger (data/photo_tags.csv), with titles from the archive catalogue."""
    titles = {}
    cat = ROOT.parent / 'guilds-lake-archive' / 'catalog' / 'sources.csv'
    for r in csv.DictReader(open(cat, encoding='utf-8')):
        titles[r['id']] = (r['title'], r['local_path'])
    rows = [r for r in csv.DictReader(open(ROOT / 'data' / 'photo_tags.csv', encoding='utf-8-sig')) if r['cam_x']]
    pf = QgsFields()
    for f in (fld('photo_id', QMetaType.Type.QString, 120), fld('title', QMetaType.Type.QString, 254),
              fld('bearing', QMetaType.Type.Int), fld('buildings', QMetaType.Type.QString, 120),
              fld('places', QMetaType.Type.QString, 120), fld('view', QMetaType.Type.QString, 30),
              fld('confidence', QMetaType.Type.QString, 12), fld('local_path', QMetaType.Type.QString, 254),
              fld('note', QMetaType.Type.QString, 254)):
        pf.append(f)
    for i, (layer, geom) in enumerate((('photo_cameras', QgsWkbTypes.Type.Point), ('photo_views', QgsWkbTypes.Type.LineString))):
        o = QgsVectorFileWriter.SaveVectorOptions()
        o.driverName = 'GPKG'; o.layerName = layer
        o.actionOnExistingFile = (QgsVectorFileWriter.ActionOnExistingFile.CreateOrOverwriteFile if i == 0
                                  else QgsVectorFileWriter.ActionOnExistingFile.CreateOrOverwriteLayer)
        w = QgsVectorFileWriter.create(str(REF), pf, geom, CRS, QgsProject.instance().transformContext(), o)
        for r in rows:
            x, y, b = float(r['cam_x']), float(r['cam_y']), float(r['cam_bearing'] or 0)
            t, lp = titles.get(r['id'], ('', ''))
            f = QgsFeature(pf)
            f.setAttributes([r['id'], t[:254], int(b), r['buildings'], r['places'], r['view'], r['confidence'], lp, r['note'][:254]])
            if geom == QgsWkbTypes.Type.Point:
                f.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, y)))
            else:
                a = math.radians(b)
                f.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x, y), QgsPointXY(x + 300 * math.sin(a), y + 300 * math.cos(a))]))
            w.addFeature(f)
        del w
    print('reference', REF.name, len(rows), 'camera spots')


def dropdown(layer, field, values):
    i = layer.fields().indexOf(field)
    layer.setEditorWidgetSetup(i, QgsEditorWidgetSetup('ValueMap', {'map': [{v: v} for v in values]}))


def label(layer, field, size=8, color='#303030'):
    s = QgsPalLayerSettings(); s.fieldName = field
    fmt = QgsTextFormat(); fmt.setSize(size); fmt.setColor(QColor(color)); s.setFormat(fmt)
    layer.setLabeling(QgsVectorLayerSimpleLabeling(s)); layer.setLabelsEnabled(True)


def make_project():
    p = QgsProject.instance(); p.clear(); p.setCrs(CRS); p.setTitle('Fair walks: tracing')
    root = p.layerTreeRoot()

    def add(layer, visible=True, group=None):
        if not layer.isValid():
            print('  could not open', layer.name()); return None
        p.addMapLayer(layer, False)
        (group or root).addLayer(layer).setItemVisibilityChecked(visible)
        return layer

    trace = root.addGroup('Trace here')
    ref = root.addGroup('Reference')
    base = root.addGroup('Plans and terrain')

    lines = add(QgsVectorLayer(f'{WALKS}|layername=walk_lines', 'walk_lines', 'ogr'), group=trace)
    areas = add(QgsVectorLayer(f'{WALKS}|layername=walk_areas', 'walk_areas', 'ogr'), group=trace)
    for lyr, kinds in ((lines, LINE_KINDS), (areas, AREA_KINDS)):
        dropdown(lyr, 'kind', kinds); dropdown(lyr, 'source', SOURCES); dropdown(lyr, 'confidence', CONF)
    sym = QgsSymbol.defaultSymbol(QgsWkbTypes.GeometryType.LineGeometry); sym.setColor(QColor('#d7301f')); sym.setWidth(0.7)
    cats = [QgsRendererCategory(k, sym.clone(), k) for k in LINE_KINDS]
    stair = cats[LINE_KINDS.index('stairway')].symbol(); stair.setColor(QColor('#7a0177'))
    cats[LINE_KINDS.index('steps')].symbol().setColor(QColor('#7a0177'))
    cats[LINE_KINDS.index('esplanade')].symbol().setColor(QColor('#0570b0'))
    cats.append(QgsRendererCategory(None, sym.clone(), 'other'))
    lines.setRenderer(QgsCategorizedSymbolRenderer('kind', cats))
    label(lines, 'name')
    asym = QgsSymbol.defaultSymbol(QgsWkbTypes.GeometryType.PolygonGeometry)
    asym.setColor(QColor(244, 165, 130, 110)); asym.symbolLayer(0).setStrokeColor(QColor('#d7301f'))
    areas.renderer().setSymbol(asym)
    label(areas, 'name')

    cams = add(QgsVectorLayer(f'{REF}|layername=photo_cameras', 'photo_cameras', 'ogr'), group=ref)
    csym = QgsSymbol.defaultSymbol(QgsWkbTypes.GeometryType.PointGeometry)
    csym.symbolLayer(0).setShape(csym.symbolLayer(0).shape().__class__.Arrow) if hasattr(csym.symbolLayer(0), 'shape') else None
    csym.setColor(QColor('#1a9850')); csym.setSize(3.2)
    csym.symbolLayer(0).setDataDefinedProperty(QgsSymbolLayer.Property.Angle, QgsProperty.fromField('bearing'))
    cams.renderer().setSymbol(csym)
    views = add(QgsVectorLayer(f'{REF}|layername=photo_views', 'photo_views (300 ft)', 'ogr'), visible=False, group=ref)
    vsym = QgsSymbol.defaultSymbol(QgsWkbTypes.GeometryType.LineGeometry); vsym.setColor(QColor(26, 152, 80, 120)); vsym.setWidth(0.3)
    views.renderer().setSymbol(vsym)
    blds = add(QgsVectorLayer(f'{Q / "expo-model.gpkg"}|layername=buildings', 'Sanborn footprints (buildings)', 'ogr'), group=ref)
    bsym = QgsSymbol.defaultSymbol(QgsWkbTypes.GeometryType.PolygonGeometry)
    bsym.setColor(QColor(80, 80, 80, 60)); bsym.symbolLayer(0).setStrokeColor(QColor('#202020'))
    blds.renderer().setSymbol(bsym); blds.setReadOnly(True)
    label(blds, 'display_name', 7)
    con = add(QgsVectorLayer(f'{Q / "expo-model.gpkg"}|layername=p6_contours_joined', 'Olmsted plan 6 contours, 1903 (city datum)', 'ogr'), group=ref)
    ksym = QgsSymbol.defaultSymbol(QgsWkbTypes.GeometryType.LineGeometry); ksym.setColor(QColor('#8c510a')); ksym.setWidth(0.25)
    con.renderer().setSymbol(ksym); con.setReadOnly(True)
    label(con, 'elev', 7, '#8c510a')
    auto = add(QgsVectorLayer(f'{Q / "groundplan_walks_auto.gpkg"}|layername=walks', 'ground plan walks (auto-traced, rough)', 'ogr'),
               visible=False, group=ref)
    wsym = QgsSymbol.defaultSymbol(QgsWkbTypes.GeometryType.PolygonGeometry)
    wsym.setColor(QColor(255, 237, 160, 90)); wsym.symbolLayer(0).setStrokeColor(QColor('#b8860b'))
    auto.renderer().setSymbol(wsym); auto.setReadOnly(True)

    plat = add(QgsRasterLayer(str(Q / 'georeference' / 'M2859_schiffers-plat_modified.tif'), 'Schiffers plat (200 ft/in)'), group=base)
    if plat:
        plat.renderer().setOpacity(0.7)                                  # the hillshade shows through
    add(QgsRasterLayer(str(Q / 'georeference' / 'efiles16943_official-ground-plan_modified.tif'), 'Official Ground Plan (pictorial)'),
        visible=False, group=base)
    dem = add(QgsRasterLayer(str(DEM), 'terrain 1902-05 (hillshade)'), group=base)
    if dem:
        dem.setCrs(CRS)                                                  # the GeoTIFF carries no CRS; it is EPSG:2913 ft
        hs = QgsHillshadeRenderer(dem.dataProvider(), 1, 315, 40); hs.setZFactor(1.5); hs.setMultiDirectional(True)
        dem.setRenderer(hs); dem.renderer().setOpacity(0.55)

    sc = p.snappingConfig()
    sc.setEnabled(True); sc.setMode(QgsSnappingConfig.SnappingMode.AdvancedConfiguration)
    for lyr in (lines, areas):
        sc.setIndividualLayerSettings(lyr, QgsSnappingConfig.IndividualLayerSettings(
            True, QgsSnappingConfig.SnappingTypes.VertexFlag | QgsSnappingConfig.SnappingTypes.SegmentFlag, 10, QgsTolerance.UnitType.Pixels, 0, 0))
    p.setSnappingConfig(sc); p.setTopologicalEditing(True)

    x, y = BANDSTAND
    p.viewSettings().setDefaultViewExtent(__import__('qgis.core', fromlist=['QgsReferencedRectangle']).QgsReferencedRectangle(
        QgsRectangle(x - 900, y - 1300, x + 900, y + 300), CRS))
    p.write(str(PROJ))
    print('project', PROJ.name, [l.name() for l in p.mapLayers().values()])


if __name__ == '__main__':
    app = QgsApplication([], False); app.initQgis()
    make_walks()
    make_reference()
    make_project()
    app.exitQgis()
