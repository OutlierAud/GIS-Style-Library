from pathlib import Path
import sys

import fiona
import numpy as np
import rasterio
from scipy.interpolate import CubicSpline
from scipy.spatial import Voronoi
import shapely
from shapely.geometry import LineString, MultiPolygon, Polygon, mapping, shape

data, output = map(Path, sys.argv[1:])
dem_path = data / 'aso_caldera_dem_100.tif'
output.mkdir(parents=True, exist_ok=True)
if any((output / name).exists() for name in ('aso_caldera_zones.gpkg', 'placement_mask.gpkg')):
    sys.exit('Choose a directory with new output paths.')

with rasterio.open(dem_path) as dem:
    left, bottom, right, top = dem.bounds
    crs = dem.crs.to_wkt()
frame = shapely.box(left, bottom, right, top)
# Interpreted rim traced against the elevation panel. The western outlet is a visual closure.
px = np.array([
    [229,225],[251,207],[284,204],[310,214],[337,218],[357,233],
    [372,256],[387,252],[402,231],[420,246],[432,267],[455,276],
    [467,297],[459,324],[458,351],[447,373],[435,390],[443,414],
    [465,436],[487,457],[503,481],[495,510],[478,536],[463,558],
    [453,584],[446,609],[427,630],[400,639],[372,637],[347,635],
    [318,639],[290,648],[267,650],[238,643],[213,628],[189,613],
    [179,584],[178,554],[166,532],[159,500],[150,480],[151,454],
    [139,429],[141,407],[158,385],[176,359],[191,334],[211,307],
    [224,284],[220,253],[229,225],
])
xy = np.column_stack((left + (px[:, 0] - 35) / 528 * (right - left),
                      top - (px[:, 1] - 112) / 611 * (top - bottom)))
arc_length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
rim = Polygon(CubicSpline(arc_length, xy, bc_type='periodic')(np.linspace(0, arc_length[-1], 650)))
assert rim.is_valid and frame.covers(rim)
exterior = frame.difference(rim)

def polygons(geom):
    return [g for g in shapely.get_parts(geom) if g.geom_type == 'Polygon' and g.area > 0]

def save(path, layer, geometry, schema, rows):
    fields = {'geometry': geometry, 'properties': schema}
    with fiona.open(path, 'w', layer=layer, driver='GPKG', crs_wkt=crs, schema=fields) as sink:
        sink.writerecords({'geometry': mapping(geom), 'properties': attrs} for geom, attrs in rows)

landscape = output / 'aso_caldera_zones.gpkg'
save(landscape, 'caldera_zone', 'Polygon', {'source': 'str'},
     [(rim, {'source': 'Interpreted from DEM relief for the design'})])
save(landscape, 'rim_line', 'LineString', {}, [(LineString(rim.exterior.coords), {})])

interior_ribbons = []
with fiona.open(data / 'reproduction' / 'aso_caldera_broad_contours.gpkg') as layers:
    for feature in layers:
        elevation = feature.properties['ELEV']
        if round(elevation) % 200:
            continue
        clipped = polygons(shape(feature.geometry).intersection(rim))
        if clipped:
            interior_ribbons.append((MultiPolygon(clipped), {'ELEV': elevation}))
save(landscape, 'organic_ribbons', 'MultiPolygon', {'ELEV': 'float'}, interior_ribbons)
obstacles = output / 'placement_mask.gpkg'
rim_clearance = polygons(exterior)
save(obstacles, 'organic_ribbons', 'MultiPolygon', {'ELEV': 'float'},
     [*interior_ribbons, (MultiPolygon(rim_clearance), {'ELEV': -1})])

rng = np.random.default_rng(125)
step = 760
seeds = np.array([
    (x, y) for y in np.arange(bottom - step * 3, top + step * 3, step)
    for x in np.arange(left - step * 3, right + step * 3, step)
])
seeds += rng.uniform(-0.42 * step, 0.42 * step, seeds.shape)
web = Voronoi(seeds)
curves = []
for indices in web.ridge_vertices:
    if len(indices) != 2 or min(indices) < 0:
        continue
    a, b = web.vertices[indices]
    tangent = b - a
    length = np.linalg.norm(tangent)
    if length == 0:
        continue
    u = np.linspace(0, 1, 11)
    perpendicular = np.array([-tangent[1], tangent[0]]) / length
    bend = rng.uniform(-1, 1) * min(125, 0.20 * length)
    coords = a + u[:, None] * tangent + bend * np.sin(np.pi * u[:, None]) * perpendicular
    clipped = LineString(coords).intersection(exterior)
    curves.extend((curve, {}) for curve in shapely.get_parts(clipped)
                  if curve.geom_type == 'LineString' and curve.length > 0)
save(landscape, 'outer_web', 'LineString', {}, curves)
print(f'Interpreted rim encloses {rim.area / 1e6:.1f} km²; {len(interior_ribbons)} ribbons; {len(curves)} exterior web segments.')
