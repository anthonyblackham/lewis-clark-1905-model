r"""Make qgis/fair-model.qgz, the QGIS project for tracing and correcting the fair.

Run with QGIS's Python:  "C:\Program Files\QGIS 4.2.3\bin\python-qgis.bat" scripts/setup_qgis_project.py [--check PICTURE.png]

Made ONCE: it refuses to replace an existing project, which is yours from then on. No layer's data is ever written.
Groups: 'Edit these' (the hand-traced layers the build reads), 'Sanborn traces' (hand-drawn too; the build takes only the American Inn and the Grand Stairway from them), 'Look, don't edit' (read-only sources), 'Scans' (georeferenced
sheets kept outside the repository, in ../lewis-clark-1905/qgis/georeference; they show as missing on another computer), 'Ground'.
Styles for the walks and the Sanborn layers are copied from the earlier projects when those are there.
--check opens the saved project afresh, lists any layer that does not open, and draws it to a picture.
"""
import re
import sys
import zipfile
from pathlib import Path

from qgis.core import (Qgis, QgsApplication, QgsCategorizedSymbolRenderer, QgsCoordinateReferenceSystem, QgsDefaultValue, QgsEditorWidgetSetup,
                       QgsHillshadeRenderer, QgsMapRendererParallelJob, QgsMapSettings, QgsPalLayerSettings, QgsProject,
                       QgsRasterLayer, QgsRasterRange, QgsRectangle, QgsReferencedRectangle, QgsRendererCategory, QgsSnappingConfig, QgsSymbol,
                       QgsTextFormat, QgsTolerance, QgsVectorLayer, QgsVectorLayerSimpleLabeling, QgsWkbTypes)
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtXml import QDomDocument

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT / 'qgis'
PROJ = Q / 'fair-model.qgz'
OLD = ROOT.parent / 'lewis-clark-1905' / 'qgis'
CRS = QgsCoordinateReferenceSystem('EPSG:2913')
P_, L_, A_ = QgsWkbTypes.GeometryType.PointGeometry, QgsWkbTypes.GeometryType.LineGeometry, QgsWkbTypes.GeometryType.PolygonGeometry


def old_styles():
    """name -> layer style of the earlier projects, read without opening their data."""
    out = {}
    for f in ('lewis-and-clark-expo.qgz', 'walks_tracing.qgz'):
        if (OLD / f).exists():
            p = QgsProject(); p.read(str(OLD / f), Qgis.ProjectReadFlag.DontResolveLayers | Qgis.ProjectReadFlag.DontLoadLayouts)
            for lyr in p.mapLayers().values():
                d = QDomDocument(); lyr.exportNamedStyle(d); out[lyr.name()] = d
    return out


def dropdown(layer, field, values):
    layer.setEditorWidgetSetup(layer.fields().indexOf(field), QgsEditorWidgetSetup('ValueMap', {'map': [{v: v} for v in values]}))


def label(layer, field, size=7, color='#303030', expr=False):
    s = QgsPalLayerSettings(); s.fieldName = field; s.isExpression = expr
    fmt = QgsTextFormat(); fmt.setSize(size); fmt.setColor(QColor(color)); s.setFormat(fmt)
    layer.setLabeling(QgsVectorLayerSimpleLabeling(s)); layer.setLabelsEnabled(True)


def symbol(geom, color, size, outline=None):
    s = QgsSymbol.defaultSymbol(geom); s.setColor(QColor(color))
    if geom == P_:
        s.setSize(size); s.symbolLayer(0).setStrokeColor(QColor(outline or '#202020'))
    elif geom == L_:
        s.setWidth(size)
    else:
        s.symbolLayer(0).setStrokeColor(QColor(outline or color)); s.symbolLayer(0).setStrokeWidth(size)
    return s


def by_value(layer, field, geom, colors, size):
    layer.setRenderer(QgsCategorizedSymbolRenderer(field, [QgsRendererCategory(v, symbol(geom, c, size), v) for v, c in colors.items()]
                                                   + [QgsRendererCategory(None, symbol(geom, '#888888', size), 'other')]))


def anonymous(path):
    """Take the computer's author name out of the saved project (QGIS writes it back when you save, unless told not to in its settings)."""
    with zipfile.ZipFile(path) as z:
        items = [(i, z.read(i)) for i in z.infolist()]
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for i, data in items:
            if i.filename.endswith('.qgs'):
                data = re.sub(rb' saveUser(Full)?="[^"]*"', b'', data)
                data = re.sub(rb'<author>[^<]*</author>', b'<author></author>', data)
            z.writestr(i.filename, data)


def make():
    if PROJ.exists():
        sys.exit(f'{PROJ.name} exists and is yours now: not touched')
    style = old_styles(); p = QgsProject.instance(); p.clear(); p.setCrs(CRS); p.setTitle('Lewis and Clark Exposition, 1905: the model'); root = p.layerTreeRoot()

    def add(layer, group, visible=True, read_only=False, styled=None):
        if not layer.isValid():
            print('could not open:', layer.name()); return None
        if styled in style:
            ok, why = layer.importNamedStyle(style[styled])
            if not ok:
                print('style not copied:', styled, why)
        if read_only and isinstance(layer, QgsVectorLayer):
            layer.setReadOnly(True)
        p.addMapLayer(layer, False); group.addLayer(layer).setItemVisibilityChecked(visible)
        return layer

    def vec(file, table, name):
        return QgsVectorLayer(f'{file}|layername={table}', name, 'ogr')

    edit = root.addGroup('Edit these'); look = root.addGroup("Look, don't edit"); scans = root.addGroup('Scans'); base = root.addGroup('Ground')

    lamps = add(vec(Q / 'lamps_draft.gpkg', 'lamps', 'Lamps'), edit)
    by_value(lamps, 'type', P_, {'cluster lamp': '#ffb000', 'tall spray lamp': '#fe6100', 'ring of six and a ball': '#dc267f'}, 2.2)
    night = add(vec(Q / 'lamps_draft_night.gpkg', 'lamps', 'Lamps seen at night (court, Washington slope)'), edit)
    by_value(night, 'type', P_, {'globe hung in a tree': '#ffe08a', 'court lamp, ring of six': '#c08000'}, 2.2)
    for lyr in (lamps, night):
        dropdown(lyr, 'basis', ['two views', 'one view', 'one viewpoint, two photos', 'building model', 'assumed spacing'])
    for lyr in (lamps, night):                                             # the build draws only lamps marked so: the rest belong to a building's own model
        lyr.setDefaultValueDefinition(lyr.fields().indexOf('built_by'), QgsDefaultValue("'lamps-model'"))
    dropdown(lamps, 'type', ['cluster lamp', 'tall spray lamp', 'ring of six and a ball'])
    trees = add(vec(Q / 'survey_trees_draft.gpkg', 'survey_trees_1902', 'Trees of the 1902 survey'), edit)
    by_value(trees, 'species', P_, {'fir': '#1b7837', 'cedar': '#00441b', 'maple': '#7fbc41', 'dogwood': '#de77ae', 'ash': '#a6d96a',
                                    'willow': '#b8e186', 'alder': '#66bd63', 'cherry': '#c51b7d'}, 2.4)
    dropdown(trees, 'status_1905', ['seen in 1905', 'assumed kept', 'left out', 'gone'])
    lines = add(vec(Q / 'walks.gpkg', 'walk_lines', 'walk_lines'), edit, styled='walk_lines')
    areas = add(vec(Q / 'walks.gpkg', 'walk_areas', 'walk_areas'), edit, styled='walk_areas')
    fence = add(vec(Q / 'fence_draft.gpkg', 'fence_segments', 'Boundary fence'), edit)
    by_value(fence, 'kind', L_, {'fence': '#542788', 'gate': '#e08214', 'building': '#bababa'}, .8)
    dropdown(fence, 'kind', ['fence', 'gate', 'building']); dropdown(fence, 'material', ['board', 'wire'])
    own = root.insertGroup(1, 'Sanborn traces')
    struct = add(vec(Q / 'expo-model.gpkg', 'sanborn_structures', 'sanborn_structures'), own, False, styled='sanborn_structures')
    add(vec(Q / 'expo-model.gpkg', 'sanborn_Lines', 'sanborn_Lines'), own, False, styled='sanborn_Lines')
    add(vec(Q / 'expo-model.gpkg', 'sanborn_points', 'sanborn_points'), own, False, styled='sanborn_points')

    cat = root.insertGroup(0, 'Statues')                                  # colours and labels come from inside the file (statues_style.py)
    st = add(vec(Q / 'statues.gpkg', 'statues_1905', 'Statues, 1905'), cat)
    dropdown(st, 'status', ['standing', 'packed for return to St. Louis', 'not traced']); dropdown(st, 'artist_sure', ['sure', 'probable', 'open'])
    add(vec(Q / 'statues.gpkg', 'statues_today', 'Statues standing today (Washington Park)'), cat)

    b = add(vec(Q / 'expo-model.gpkg', 'buildings', 'Sanborn footprints'), look, True, True)
    b.renderer().setSymbol(symbol(A_, '#40505050', .25, '#202020')); label(b, 'display_name', 6)
    for i in range(struct.fields().count()):                              # drop-downs copied from the old project: use this footprint layer
        w = struct.editorWidgetSetup(i)
        if w.type() == 'ValueRelation':
            c = dict(w.config()); c.pop('LayerSource', None); c.update({'Layer': b.id(), 'LayerName': b.name()})
            struct.setEditorWidgetSetup(i, QgsEditorWidgetSetup('ValueRelation', c))
    gp = add(vec(Q / 'expo-model.gpkg', 'ground_plan_points', 'Official Ground Plan numbers'), look, False, True)
    gp.renderer().setSymbol(symbol(P_, '#2166ac', 1.8)); label(gp, "gp_no || ' ' || gp_name", 6, '#2166ac', True)
    lake = add(vec(Q / 'expo-model.gpkg', 'huber_1902_lakebed_refit', 'Lakebed, 1902'), look, True, True)
    lake.renderer().setSymbol(symbol(A_, '#304393c3', .4, '#2166ac'))
    g = add(vec(ROOT / 'layers' / 'base.gpkg', 'grounds', 'Fair grounds (Portland base)'), look, False, True)
    if g:
        print('grounds geometry:', QgsWkbTypes.displayString(g.wkbType()))

    G = OLD / 'georeference'
    for f, name, on in (('sanborn07439_005_sheet1_modified.tif', 'Sanborn 1905, sheet 1', False),
                        ('sanborn07439_005_sheet2_peninsula_clipped_modified.tif', 'Sanborn 1905, sheet 2 (peninsula)', False),
                        ('M2859_schiffers-plat_modified.tif', 'Schiffers plat (200 ft/in)', False),
                        ('efiles16943_official-ground-plan_modified_test.tif', 'Official Ground Plan (pictorial)', False)):
        if (G / f).exists():
            r = add(QgsRasterLayer(str(G / f), name), scans, on)
            if r and not r.crs().isValid():
                r.setCrs(CRS)
    for f, name, on in ((Q / 'terrain' / 'combined_dem.tif', '1902-03 ground, as modelled', True), (Q / 'terrain' / 'viewer_footprint_dem.tif', "Today's ground (2019 lidar)", False)):
        r = add(QgsRasterLayer(str(f), name), base, on); r.setCrs(CRS)
        r.dataProvider().setUserNoDataValue(1, [QgsRasterRange(-9999, -9999)])     # in the project only: writes nothing beside the file
        hs = QgsHillshadeRenderer(r.dataProvider(), 1, 315, 40); hs.setZFactor(1.5); hs.setMultiDirectional(True); hs.setOpacity(.6); r.setRenderer(hs)
    add(QgsRasterLayer('type=xyz&url=https://tile.openstreetmap.org/%7Bz%7D/%7Bx%7D/%7By%7D.png&zmax=19&zmin=0', 'OpenStreetMap', 'wms'), base, False)
    for gr in (look, scans):
        gr.setExpanded(gr is look)

    sc = p.snappingConfig(); sc.setEnabled(True); sc.setMode(Qgis.SnappingMode.AdvancedConfiguration)
    for lyr in (lines, areas, fence, struct):
        sc.setIndividualLayerSettings(lyr, QgsSnappingConfig.IndividualLayerSettings(
            True, Qgis.SnappingType.Vertex | Qgis.SnappingType.Segment, 10, QgsTolerance.UnitType.Pixels, 0, 0))
    p.setSnappingConfig(sc); p.setTopologicalEditing(True)
    p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(QgsRectangle(7634300, 688900, 7638200, 692400), CRS))
    p.setFilePathStorage(Qgis.FilePathType.Relative)
    m = p.metadata(); m.setAuthor(''); p.setMetadata(m)
    assert p.write(str(PROJ)), p.error()
    p.clear(); anonymous(PROJ)
    print('made', PROJ.name)


def check(picture):
    p = QgsProject.instance(); p.clear(); assert p.read(str(PROJ)), p.error()
    for lyr in p.mapLayers().values():
        n = lyr.featureCount() if isinstance(lyr, QgsVectorLayer) else ''
        print('ok     ' if lyr.isValid() else 'MISSING', lyr.name(), n, 'read-only' if lyr.readOnly() else '')
    s = QgsMapSettings(); s.setDestinationCrs(p.crs()); s.setOutputSize(QSize(1500, 1340)); s.setBackgroundColor(QColor('white'))
    s.setExtent(p.viewSettings().defaultViewExtent())
    s.setLayers([lyr for lyr in p.layerTreeRoot().layerOrder() if p.layerTreeRoot().findLayer(lyr.id()).isVisible()])
    j = QgsMapRendererParallelJob(s); j.start(); j.waitForFinished(); j.renderedImage().save(picture)


if __name__ == '__main__':
    app = QgsApplication([], False); app.initQgis()
    if '--check' in sys.argv:
        check(sys.argv[sys.argv.index('--check') + 1])
    else:
        make()
    sys.stdout.flush(); app.exitQgis()
