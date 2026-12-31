"""Build variable-width ribbons with a minimum gap between elevation contours."""

import argparse
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import fiona
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.warp import reproject
from scipy.ndimage import gaussian_filter
import shapely
from shapely.geometry import MultiPolygon, mapping, shape


def trace_smoothed_contours(dem, directory, args):
    with rasterio.open(dem) as source:
        if source.count != 1 or not source.crs or not source.crs.is_projected:
            raise ValueError("The DEM must have one band and a projected metre CRS")
        if source.crs.linear_units_factor[1] != 1 or source.transform.b or source.transform.d:
            raise ValueError("The DEM must use unrotated metre coordinates")
        values = source.read(1, masked=True).astype(float).filled(np.nan)
        valid = np.isfinite(values)
        sigma = (args.smoothing_metres / abs(source.transform.e),
                 args.smoothing_metres / abs(source.transform.a))
        weights = gaussian_filter(valid.astype(float), sigma, mode="constant")
        weighted = gaussian_filter(np.where(valid, values, 0), sigma, mode="constant")
        smoothed = np.divide(weighted, weights, out=np.full_like(values, np.nan), where=valid)
        # Trace at a finer grid spacing to show the smoothed surface without pixel corners.
        factor = 4
        height, width = source.height * factor, source.width * factor
        transform = source.transform * source.transform.scale(1 / factor, 1 / factor)
        fine = np.empty((height, width), dtype=np.float32)
        reproject(smoothed, fine, src_transform=source.transform, dst_transform=transform,
                  src_crs=source.crs, dst_crs=source.crs, src_nodata=np.nan, dst_nodata=np.nan,
                  resampling=Resampling.cubic)
        raster = directory / "smoothed_elevation.tif"
        with rasterio.open(raster, "w", driver="GTiff", height=height, width=width, count=1,
                           dtype="float32", nodata=np.nan, crs=source.crs, transform=transform) as output:
            output.write(fine, 1)
    contours = directory / "smoothed_contours.gpkg"
    subprocess.run([args.gdal_contour, "--quiet", "-a", "ELEV", "-i", str(args.interval),
                    str(raster), str(contours)], check=True, stdout=sys.stderr)
    return contours


def collect(source, interval, min_length):
    lines, elevations = [], []
    for feature in source:
        level = feature.properties["ELEV"]
        if level is None or feature.geometry is None:
            continue
        if not math.isclose(level / interval, round(level / interval), rel_tol=0, abs_tol=1e-8):
            continue
        for line in shapely.get_parts(shape(feature.geometry)):
            if line.geom_type != "LineString" or line.is_empty or line.length == 0 or line.length < min_length:
                continue
            lines.append(line)
            elevations.append(level)
    return lines, elevations


def pressure_widths(length, distances, closed, minimum, maximum, rng):
    if minimum is None:
        return np.full(len(distances), maximum)
    # Vary the distance between pressure changes and ease into each new width.
    knots = np.r_[0, np.cumsum(rng.uniform(300, 1100, max(3, round(length / 650))))]
    knots *= length / knots[-1]
    widths = rng.uniform(minimum, maximum, len(knots))
    if closed:
        widths[-1] = widths[0]
    index = np.searchsorted(knots, distances, side="right") - 1
    fraction = (distances - knots[index]) / (knots[index + 1] - knots[index])
    blend = (1 - np.cos(np.pi * fraction)) / 2
    return (1 - blend) * widths[index] + blend * widths[index + 1]


def build_ribbons(lines, width, gap, segment_length, min_stroke=None, seed=42):
    segments, owners, centres, nominal_widths = [], [], [], []
    rng = np.random.default_rng(seed)
    for owner, line in enumerate(lines):
        coords = shapely.get_coordinates(shapely.segmentize(line, segment_length))
        lengths = np.linalg.norm(np.diff(coords, axis=0), axis=1)
        keep = lengths > 0
        segments.extend(shapely.linestrings(np.stack((coords[:-1], coords[1:]), axis=1)[keep]))
        owners.extend(np.full(np.count_nonzero(keep), owner))
        distances = (np.cumsum(lengths) - lengths / 2)[keep]
        centres.extend(distances)
        nominal_widths.extend(pressure_widths(
            lengths.sum(), distances, line.is_closed, min_stroke, width, rng
        ))

    segments = np.asarray(segments)
    owners = np.asarray(owners)
    centres = np.asarray(centres)
    lengths_by_owner = shapely.length(lines)
    closed = shapely.is_closed(lines)
    tree = shapely.STRtree(segments)
    left, right = tree.query(segments, predicate="dwithin", distance=width + gap)
    # Adjacent pieces of a single ribbon are expected to join. Also limit width
    # around folds where two more distant parts of the same contour run close.
    same_line = owners[left] == owners[right]
    along = np.abs(centres[left] - centres[right])
    loops = same_line & closed[owners[left]]
    along[loops] = np.minimum(along[loops], lengths_by_owner[owners[left[loops]]] - along[loops])
    constrain = (left < right) & (~same_line | (along > 2 * width))
    left, right = left[constrain], right[constrain]
    distances = shapely.distance(segments[left], segments[right])
    # Each radius is at most half of the space available between the pieces.
    # The extra centimetre keeps rounding away from the minimum-gap boundary.
    limits = np.maximum(0, (distances - gap - 0.01) / 2)
    radii = np.array(nominal_widths) / 2
    np.minimum.at(radii, left, limits)
    np.minimum.at(radii, right, limits)

    buffers = shapely.buffer(segments, radii, quad_segs=12)
    boundaries = np.r_[0, np.flatnonzero(np.diff(owners)) + 1, len(owners)]
    ribbons = []
    for start, end in zip(boundaries[:-1], boundaries[1:], strict=True):
        ribbon = shapely.union_all(buffers[start:end][radii[start:end] > 0])
        if ribbon.geom_type == "Polygon":
            ribbon = MultiPolygon([ribbon])
        ribbons.append(ribbon)
    return ribbons, radii * 2


def verify(output, gap):
    with fiona.open(output, layer="organic_ribbons") as source:
        shapes = [shape(feature.geometry) for feature in source]
    if not shapes or not np.all(shapely.is_valid(shapes)):
        raise ValueError("The exported ribbons are empty or invalid")
    if len(shapes) == 1:
        return None
    left, right = shapely.STRtree(shapes).query(shapes, predicate="dwithin", distance=gap - 1e-7)
    if np.any(left < right):
        raise ValueError(f"Exported ribbons came within {gap:g} m of one another")
    return gap


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="metre-CRS contours with ELEV, or a DEM when smoothing")
    parser.add_argument("--smoothing-metres", type=float, default=0,
                        help="Gaussian standard deviation for a DEM in metres (0 loads existing contours)")
    parser.add_argument("--min-length", type=float, default=0, help="omit shorter contours in metres")
    parser.add_argument("--gdal-contour", default="gdal_contour", help="GDAL gdal_contour executable")
    parser.add_argument("output", type=Path, help="new GeoPackage path")
    parser.add_argument("--interval", type=float, default=100, help="retained elevation interval in metres")
    parser.add_argument("--width", type=float, default=110, help="maximum ribbon width in metres")
    parser.add_argument("--min-stroke", type=float,
                        help="vary the nominal stroke width between this value and --width")
    parser.add_argument("--seed", type=int, default=42, help="seed for the stroke-width variation")
    parser.add_argument("--gap", type=float, default=60, help="minimum gap between ribbons in metres")
    parser.add_argument("--segment-length", type=float, default=20, help="maximum width-control segment length in metres")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".gpkg" or args.output.exists():
        parser.error("output must be a new .gpkg path")
    if not all(math.isfinite(value) and value > 0
               for value in (args.interval, args.width, args.gap, args.segment_length)):
        parser.error("interval, width, gap and segment length must be finite and positive")

    if not all(math.isfinite(value) and value >= 0 for value in (args.smoothing_metres, args.min_length)):
        parser.error("smoothing and minimum length must be finite and nonnegative")
    if args.min_stroke is not None and not 0 < args.min_stroke < args.width:
        parser.error("minimum stroke must be positive and less than the maximum width")
    if args.seed < 0:
        parser.error("seed must be nonnegative")
    with TemporaryDirectory() as work:
        contours = trace_smoothed_contours(args.source, Path(work), args) if args.smoothing_metres else args.source
        with fiona.open(contours) as source:
            if not source.crs.is_projected or source.crs.linear_units_factor[1] != 1:
                parser.error("contours must use a projected metre CRS")
            if "ELEV" not in source.schema["properties"]:
                parser.error("input requires an ELEV field")
            lines, elevations = collect(source, args.interval, args.min_length)
            crs = source.crs
    if not lines:
        parser.error("no contour lines match the elevation interval")

    ribbons, widths = build_ribbons(
        lines, args.width, args.gap, args.segment_length, args.min_stroke, args.seed
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as directory:
        target = Path(directory) / "ribbons.gpkg"
        schema = {"geometry": "MultiPolygon", "properties": {"ELEV": "float"}}
        with fiona.open(target, "w", layer="organic_ribbons", driver="GPKG", crs=crs, schema=schema) as sink:
            sink.writerecords(
                {"geometry": mapping(ribbon), "properties": {"ELEV": level}}
                for level, ribbon in zip(elevations, ribbons, strict=True) if not ribbon.is_empty
            )
        minimum_gap = verify(target, args.gap)
        args.output.hardlink_to(target)
    retained = [level for level, ribbon in zip(elevations, ribbons, strict=True) if not ribbon.is_empty]
    print(json.dumps({
        "retained_contour_lines": len(lines),
        "ribbon_features": len(retained),
        "disconnected_ribbons": sum(len(ribbon.geoms) > 1 for ribbon in ribbons if not ribbon.is_empty),
        "elevation_levels": sorted(set(retained)),
        "maximum_nominal_width_m": args.width,
        "widths_after_clearance_m": [float(widths.min()), float(widths.max())],
        "complete_contour_centre_lines": int(np.count_nonzero(shapely.covers(ribbons, lines))),
        "verified_gap_lower_bound_m": minimum_gap,
    }, indent=2))


if __name__ == "__main__":
    main()
