"""Check the Aso Caldera dots and Version 2 ruggedness patches.

From the Continuum folder, run:
    uv run --with shapely python aso_caldera/validation/validate_terrain.py

The script reads the two QGZs and their source data. It reports dot sampling,
sizing and ruggedness-rule mismatches, plus missing or extra patch area.
A failed check returns a nonzero exit status.
Contours, rim interpretation and layout appearance are manual checks.
"""

from argparse import Namespace
from functools import cache
from pathlib import Path
import re
import sqlite3
import struct
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np
import rasterio
from rasterio.features import shapes
from shapely import from_wkb, is_valid, make_valid, union_all
from shapely.geometry import shape


ASO = Path(__file__).resolve().parents[1]
ROOT = ASO.parent
sys.path.insert(0, str(ROOT / "presets"))
from generate_organic_dot_field import display_diameters, svg_radius_fraction

PROJECTS = {
    "continuum_aso_caldera_outer_mesh.qgz": {
        "elevation_dots — organic_dots": ("aso_caldera_ruggedness_mask", "=", 1, "#FF1493", "#FFE6D5"),
    },
    "continuum_aso_caldera_mapped_slopes_v2.qgz": {
        "Interior elevation dots": ("aso_caldera_ruggedness", ">=", 20, "#CABB48", "#FFFFFF"),
        "Outer elevation dots": ("aso_caldera_ruggedness", ">=", 20, "#9E8300", "#080814"),
    },
}
COLOUR_RULE = re.compile(
    r"CASE WHEN raster_value\('([^']+)', 1, \$geometry\) (>=|=) (\d+) "
    r"THEN '(#[0-9A-Fa-f]{6})' ELSE '(#[0-9A-Fa-f]{6})' END"
)
TOLERANCE_M = 1e-6
AREA_TOLERANCE_M2 = 0.01
RUGGEDNESS_CUTOFF = 20


def read_layers(project):
    with ZipFile(project) as archive:
        qgs = next(name for name in archive.namelist() if name.endswith(".qgs"))
        root = ET.fromstring(archive.read(qgs))
    return {layer.findtext("layername"): layer for layer in root.findall("./projectlayers/maplayer")}


def source(layer):
    filename, _, options = layer.findtext("datasource").partition("|")
    return (ASO / filename).resolve(), options


def geometry_wkb(blob):
    """Strip the GeoPackage header and optional envelope."""
    if not blob or blob[:2] != b"GP" or blob[3] & 16:
        raise ValueError("Expected a nonempty GeoPackage geometry")
    envelope_code = (blob[3] >> 1) & 7
    offset = 8 + (0, 32, 48, 48, 64)[envelope_code]
    return blob[offset:]


def point_xy(blob):
    wkb = geometry_wkb(blob)
    byte_order = "<" if wkb[0] == 1 else ">"
    geometry_type, x, y = struct.unpack_from(byte_order + "Idd", wkb, 1)
    if geometry_type != 1:
        raise ValueError("Expected a 2D point")
    return x, y


def samples(path, points, expected_crs):
    with rasterio.open(path) as raster:
        if raster.crs != expected_crs:
            raise ValueError(f"CRS mismatch in {path.name}")
        return np.array([
            np.nan if np.ma.is_masked(value[0]) else float(value[0])
            for value in raster.sample(points, indexes=1, masked=True)
        ])


@cache
def svg_fraction(variant):
    return svg_radius_fraction(ROOT / "assets" / "dots" / f"{variant}.svg")


def override(layer, name):
    node = layer.find(
        f"./renderer-v2//layer/data_defined_properties/Option/Option[@name='properties']/Option[@name='{name}']"
    )
    props = {} if node is None else {item.get("name"): item.get("value") for item in node}
    if props.get("active") != "true":
        raise ValueError(f"Missing active {name} override")
    return props


def report(label, matches, ids):
    bad = ids[~matches]
    details = "" if not len(bad) else f" (first feature IDs: {', '.join(map(str, bad[:10]))})"
    print(f"  {label}: {len(bad)} mismatches{details}")
    return len(bad)


def check_dots(layer, layers, expected_rule, v1, mask_layer):
    path, options = source(layer)
    if options != "layername=organic_dots":
        raise ValueError(f"Unexpected dot layer source: {options}")
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
        epsg, = db.execute("SELECT srs_id FROM gpkg_geometry_columns WHERE table_name='organic_dots'").fetchone()
        rows = db.execute(
            "SELECT fid, geom, elevation_m, diameter_m, svg_width_m, svg_variant FROM organic_dots"
        ).fetchall()
    if not rows:
        raise ValueError("Dot layer is empty")
    ids, geometries, elevation, diameters, widths, variants = map(tuple, zip(*rows))
    ids = np.array(ids)
    points = [point_xy(geometry) for geometry in geometries]
    crs = rasterio.crs.CRS.from_epsg(epsg)
    sampled = samples(source(layers["aso_caldera_dem_100"])[0], points, crs)
    sizing = Namespace(value_range=(400, 1400), diameter_range=(70, 1000), diameter_power=2.15,
                       large_dot_boost=1 if v1 else 1.5, boost_cap=None if v1 else 675,
                       large_dot_emphasis=0 if v1 else 220, middle_dot_emphasis=57 if v1 else 42)
    expected_diameters = display_diameters(sampled, sizing)
    expected_widths = expected_diameters / (2 * np.array([svg_fraction(variant) for variant in variants]))
    print(f"{layer.findtext('layername')}: {len(ids):,} dots")
    failures = report("DEM elevation", np.isclose(elevation, sampled, rtol=0, atol=TOLERANCE_M), ids)
    failures += report("Diameter", np.isclose(diameters, expected_diameters, rtol=0, atol=TOLERANCE_M), ids)
    failures += report("SVG width", np.isclose(widths, expected_widths, rtol=0, atol=TOLERANCE_M), ids)
    if override(layer, "size").get("field") != "svg_width_m":
        print("  Saved QGIS marker size does not use svg_width_m")
        failures += 1

    expression = override(layer, "fillColor").get("expression", "")
    match = COLOUR_RULE.fullmatch(" ".join(expression.split()))
    if match is None:
        raise ValueError("Unsupported QGIS ruggedness colour expression")
    raster, operator, cutoff, rugged, other = match.groups()
    rule = raster, operator, int(cutoff), rugged.upper(), other.upper()
    if rule != expected_rule:
        print(f"  Saved QGIS colour rule differs from the documented rule: {rule}")
        failures += 1
    raw = samples(source(layers["aso_caldera_ruggedness"])[0], points, crs)
    mask = samples(source(mask_layer)[0], points, crs)
    rugged_cells = raw >= RUGGEDNESS_CUTOFF
    failures += report("Ruggedness raster vs binary mask", np.isfinite(raw) & (mask == rugged_cells), ids)
    rule_values = samples(source(layers[raster])[0], points, crs)
    classified = rule_values >= int(cutoff) if operator == ">=" else rule_values == int(cutoff)
    failures += report("QGIS ruggedness colour class", np.isfinite(rule_values) & (classified == rugged_cells), ids)
    return failures


def polygon_footprint(layer, crs):
    """Read and dissolve the polygons referenced by a saved QGIS layer."""
    path, options = source(layer)
    table = options.removeprefix("layername=")
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
        metadata = db.execute(
            "SELECT table_name, column_name, srs_id FROM gpkg_geometry_columns "
            "WHERE table_name = ? OR ? = ''", (table, table),
        ).fetchall()
        if len(metadata) != 1:
            raise ValueError(f"Could not identify the polygon layer in {path.name}")
        table, column, epsg = metadata[0]
        if rasterio.crs.CRS.from_epsg(epsg) != crs:
            raise ValueError(f"CRS mismatch in {path.name}")
        table = '"' + table.replace('"', '""') + '"'
        column = '"' + column.replace('"', '""') + '"'
        geometries = [from_wkb(geometry_wkb(blob)) for blob, in db.execute(f"SELECT {column} FROM {table}")]
    if not all(g.geom_type in ("Polygon", "MultiPolygon") for g in geometries):
        raise ValueError(f"Expected only polygons in {path.name}")
    if not is_valid(geometries).all():
        raise ValueError(f"Invalid patch or basin geometry in {path.name}")
    return union_all(geometries)


def check_patch_areas(layers):
    with rasterio.open(source(layers["aso_caldera_ruggedness"])[0]) as raster:
        crs = raster.crs
        if not crs or not crs.is_projected or crs.linear_units_factor[1] != 1:
            raise ValueError("Patch areas require a projected raster in metres")
        rugged = (raster.read(1, masked=True) >= RUGGEDNESS_CUTOFF).filled(False)
        footprint = union_all([
            make_valid(shape(geometry))
            for geometry, _ in shapes(rugged.astype("uint8"), mask=rugged, transform=raster.transform)
        ])
    print(f"Ruggedness patches: {np.count_nonzero(rugged):,} qualifying cells, "
          f"{footprint.area / 1e6:.6f} km²")
    basin = polygon_footprint(layers["Caldera basin"], crs)
    failures = 0
    for name, expected in (
        ("Ruggedness fill inside", footprint.intersection(basin)),
        ("Ruggedness fill outside", footprint.difference(basin)),
    ):
        actual = polygon_footprint(layers[name], crs)
        missing = expected.difference(actual).area
        extra = actual.difference(expected).area
        print(f"  {name}: {actual.area / 1e6:.6f} km² mapped, "
              f"{missing:.6f} m² missing, {extra:.6f} m² extra")
        failures += int(missing > AREA_TOLERANCE_M2) + int(extra > AREA_TOLERANCE_M2)
    return failures


def main():
    failures = 0
    v1_layers = read_layers(ASO / next(iter(PROJECTS)))
    mask = v1_layers["aso_caldera_ruggedness_mask"]
    for project, dot_layers in PROJECTS.items():
        print(f"\n{project}")
        layers = read_layers(ASO / project)
        for name, rule in dot_layers.items():
            failures += check_dots(layers[name], layers, rule, len(dot_layers) == 1, mask)
        if project == "continuum_aso_caldera_mapped_slopes_v2.qgz":
            failures += check_patch_areas(layers)
    print(f"\n{'PASS' if not failures else 'FAIL'}: {failures:,} discrepancies.")
    return bool(failures)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, OSError, ValueError, sqlite3.Error) as error:
        sys.exit(f"Validation could not finish: {error}")
