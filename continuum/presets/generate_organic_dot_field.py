"""Pack raster-sized SVG dots into a projected raster's extent."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

import numpy as np
import rasterio
from scipy.ndimage import distance_transform_edt, gaussian_filter, zoom


@dataclass(frozen=True)
class Dot:
    xy: tuple[float, float]
    sample: float
    sizing_value: float
    diameter: float
    variant: str
    rotation: float
    cell: int


def svg_radius_fraction(path):
    """Bound the filled path with a circle around the centre of the viewBox."""
    root = ET.parse(path).getroot()
    x, y, width, height = map(float, root.attrib["viewBox"].split())
    (outline,) = root
    if (
        width <= 0 or width != height or not outline.tag.endswith("}path")
        or "transform" in root.attrib or "transform" in outline.attrib
        or outline.get("stroke") != "none"
    ):
        raise ValueError(f"{path} must be an untransformed square SVG with one unstroked path")
    commands = re.fullmatch(r"\s*M([^A-Za-z]+)((?:C[^A-Za-z]+)+)Z\s*", outline.attrib["d"])
    if commands is None:
        raise ValueError(f"{path} must use absolute M, C and Z commands")
    centre = np.array([x + width / 2, y + height / 2])
    start = np.array(commands[1].split(), dtype=float).reshape(1, 2)
    maximum = 0.0
    for command in commands[2].split("C")[1:]:
        controls = np.array(command.split(), dtype=float).reshape(3, 2)
        segments = np.concatenate((start, controls))[None, :, :]
        start = controls[-1:]
        # Each subdivided cubic lies inside the convex hull of its four controls.
        for _ in range(8):
            a, b, c, d = np.moveaxis(segments, 1, 0)
            ab, bc, cd = (a + b) / 2, (b + c) / 2, (c + d) / 2
            abc, bcd = (ab + bc) / 2, (bc + cd) / 2
            mid = (abc + bcd) / 2
            segments = np.concatenate((
                np.stack((a, ab, abc, mid), axis=1),
                np.stack((mid, bcd, cd, d), axis=1),
            ))
        maximum = max(maximum, float(np.linalg.norm(segments - centre, axis=2).max()))
    return maximum / width


def sizing_raster(raster, transform, smoothing_metres):
    if smoothing_metres == 0:
        return raster
    # Average only valid neighbours and preserve the original NoData mask.
    sigma = (smoothing_metres / abs(transform.e), smoothing_metres / abs(transform.a))
    valid = np.isfinite(raster)
    weights = gaussian_filter(valid.astype(float), sigma, mode="constant")
    total = gaussian_filter(np.where(valid, raster, 0), sigma, mode="constant")
    return np.divide(total, weights, out=np.full_like(raster, np.nan), where=valid)


class PaletteClearance:
    def __init__(self, path, crs, bounds, threshold):
        with rasterio.open(path) as source:
            if source.crs != crs or source.bounds != bounds:
                raise ValueError("Palette score raster and sampled raster must share CRS and bounds")
            score = source.read(1, masked=True).astype(float).filled(0)
            self.transform = source.transform * source.transform.scale(0.125, 0.125)
        fine_score = zoom(score, 8, order=1, grid_mode=True, mode="nearest")
        inverted = fine_score >= threshold
        pixels = (abs(self.transform.e), self.transform.a)
        distance = np.where(
            inverted, distance_transform_edt(inverted, sampling=pixels),
            distance_transform_edt(~inverted, sampling=pixels),
        )
        # Reserve two pixel diagonals for grid sampling and antialiasing at the seam.
        self.distance = distance - 2 * math.hypot(*pixels)

    def blocked(self, xy, diameters):
        rows, cols = rasterio.transform.rowcol(self.transform, xy[:, 0], xy[:, 1])
        return self.distance[rows, cols] <= diameters / 2


class RibbonClearance:
    def __init__(self, path, crs, gap):
        # Keep vector dependencies optional for standalone dot generation.
        import fiona
        import shapely
        from shapely.geometry import shape

        with fiona.open(path, layer="organic_ribbons") as source:
            if rasterio.crs.CRS.from_wkt(source.crs_wkt) != crs:
                raise ValueError("Ribbons and the sampled raster must use the same CRS")
            ribbons = [shape(feature.geometry) for feature in source]
        if not ribbons or not shapely.is_valid(ribbons).all():
            raise ValueError("The ribbon layer requires valid, nonempty geometries")
        self.original = shapely.STRtree(ribbons)
        # Use shorter polygon pieces for the many candidate lookups. Keep the
        # original geometries for measuring clearances on the final points.
        ribbons = np.asarray(ribbons)
        x0, y0, x1, y1 = shapely.total_bounds(ribbons)
        step = 1000
        pieces = []
        for x in range(math.floor(x0), math.ceil(x1), step):
            for y in range(math.floor(y0), math.ceil(y1), step):
                indices = self.original.query(shapely.box(x, y, x + step, y + step))
                clipped = shapely.clip_by_rect(ribbons[indices], x, y, x + step, y + step)
                pieces.extend(clipped[~shapely.is_empty(clipped)])
        self.tree = shapely.STRtree(pieces)
        self.points = shapely.points
        self.gap = gap

    def blocked(self, xy, diameters):
        valid = np.flatnonzero(np.isfinite(diameters))
        blocked = np.zeros(len(xy), dtype=bool)
        point_ids, _ = self.tree.query(
            self.points(xy[valid]), predicate="dwithin",
            distance=diameters[valid] / 2 + self.gap,
        )
        blocked[valid[point_ids]] = True
        return blocked

    def verify(self, dots):
        points = self.points([dot.xy for dot in dots])
        (point_ids, _), distances = self.tree.query_nearest(
            points, all_matches=False, return_distance=True
        )
        radii = np.array([dot.diameter / 2 for dot in dots])
        gap = float((distances - radii[point_ids]).min())
        if gap < self.gap - 1e-8:
            raise ValueError(f"Dot-to-ribbon gap {gap} m fell below the requested {self.gap} m")
        return gap


def display_diameters(values, args):
    low, high = args.diameter_range
    if args.diameter_power == 1:
        diameter = np.interp(values, args.value_range, args.diameter_range)
    else:
        fraction = np.interp(values, args.value_range, (0, 1))
        diameter = low + (high - low) * fraction ** args.diameter_power
    if args.large_dot_boost > 1:
        size = (diameter - low) / (high - low)
        t = np.clip((size - 0.10) / 0.32, 0, 1)
        taper = t * t * (3 - 2 * t)
        boosted = diameter * (1 + (args.large_dot_boost - 1) * taper)
        if args.boost_cap is None:
            diameter = boosted
        else:
            tail = diameter + 0.12 * np.maximum(0, diameter - args.boost_cap)
            diameter = np.maximum(np.minimum(boosted, args.boost_cap), tail)
    if args.large_dot_emphasis:
        rise = np.clip((diameter - 300) / 210, 0, 1)
        fall = np.clip((780 - diameter) / 270, 0, 1)
        diameter += args.large_dot_emphasis * np.minimum(rise, fall)
    if args.middle_dot_emphasis:
        rise = np.clip((diameter - 85) / 105, 0, 1)
        fall = np.clip((410 - diameter) / 220, 0, 1)
        diameter += args.middle_dot_emphasis * np.minimum(rise, fall)
    return diameter


def preferred_dots(path, src, args, raster, sizing, clearance, palette, fractions, xs, ys):
    if path is None:
        return []
    import fiona

    with fiona.open(path, layer="organic_dots") as source:
        if rasterio.crs.CRS.from_wkt(source.crs_wkt) != src.crs:
            raise ValueError("Preferred points must use the sampled raster CRS")
        features = sorted(source, key=lambda feature: -feature.properties["diameter_m"])[:8]
    if not features:
        return []
    xy = np.array([feature.geometry.coordinates for feature in features])
    rows, cols = rasterio.transform.rowcol(src.transform, xy[:, 0], xy[:, 1])
    if np.any((rows < 0) | (rows >= src.height) | (cols < 0) | (cols >= src.width)):
        raise ValueError("Preferred points must fall within the input raster")
    diameters = display_diameters(sizing[rows, cols], args)
    blocked = clearance.blocked(xy, diameters) if clearance else np.zeros(len(xy), dtype=bool)
    if palette:
        blocked |= palette.blocked(xy, diameters)
    retained = []
    for index, (x, y) in enumerate(xy):
        diameter = diameters[index]
        if blocked[index] or not math.isfinite(diameter):
            continue
        if min(x - xs[0], xs[-1] - x, y - ys[0], ys[-1] - y) < diameter / 2:
            continue
        attrs = features[index].properties
        variant = attrs["svg_variant"]
        if variant not in fractions:
            continue
        if any(math.dist((x, y), old.xy) < (diameter + old.diameter) / 2 + args.gap for old in retained):
            continue
        row = np.searchsorted(ys, y, side="right") - 1
        col = np.searchsorted(xs, x, side="right") - 1
        cell = int(row * (len(xs) - 1) + col + 1)
        retained.append(Dot(
            (float(x), float(y)), float(raster[rows[index], cols[index]]),
            float(sizing[rows[index], cols[index]]), float(diameter), variant,
            float(attrs["rotation_deg"]), cell,
        ))
    return retained


def place(src, args, fractions, raster, sizing, clearance=None, palette=None):
    left, bottom, right, top = src.bounds
    cols = max(1, math.floor((right - left) / args.spacing + 0.5))
    rows = max(1, math.floor((top - bottom) / args.spacing + 0.5))
    # Centre the grid and absorb the remainder into the two edge cells.
    x0 = (left + right - cols * args.spacing) / 2
    y0 = (bottom + top - rows * args.spacing) / 2
    xs = [left, *(x0 + i * args.spacing for i in range(1, cols)), right]
    ys = [bottom, *(y0 + i * args.spacing for i in range(1, rows)), top]

    rng = np.random.default_rng(args.seed)
    variants = sorted(fractions)
    candidates = {}
    retained = preferred_dots(args.preferred_points, src, args, raster, sizing,
                              clearance, palette, fractions, xs, ys)
    seed_dots = retained.copy()
    counts = Counter()
    if args.preferred_points:
        counts["preferred_dots_retained"] = len(retained)
    for row in range(rows):
        for col in range(cols):
            cell = row * cols + col + 1
            xy = rng.uniform((xs[col], ys[row]), (xs[col + 1], ys[row + 1]), (args.attempts, 2))
            rr, cc = rasterio.transform.rowcol(src.transform, xy[:, 0], xy[:, 1])
            inside = (rr >= 0) & (rr < src.height) & (cc >= 0) & (cc < src.width)
            values = np.full(len(xy), np.nan)
            values[inside] = raster[rr[inside], cc[inside]]
            sizing_values = np.full(len(xy), np.nan)
            sizing_values[inside] = sizing[rr[inside], cc[inside]]
            diameters = display_diameters(sizing_values, args)
            blocked = clearance.blocked(xy, diameters) if clearance else np.zeros(len(xy), dtype=bool)
            seam = palette.blocked(xy, diameters) if palette else np.zeros(len(xy), dtype=bool)
            pool = []
            for point, value, sizing_value, diameter, hits_ribbon, hits_seam in zip(
                xy, values, sizing_values, diameters, blocked, seam, strict=True
            ):
                if not math.isfinite(value):
                    counts["nodata_proposals"] += 1
                    continue
                if hits_ribbon:
                    counts["ribbon_proposals_rejected"] += 1
                    continue
                if hits_seam:
                    counts["palette_seam_proposals_rejected"] += 1
                    continue
                x, y = map(float, point)
                variant = variants[rng.integers(len(variants))]
                rotation = float(rng.uniform(0, 360))
                radius = diameter / 2
                if min(x - left, right - x, y - bottom, top - y) < radius:
                    counts["edge_proposals"] += 1
                    continue
                pool.append(Dot((x, y), float(value), float(sizing_value),
                                float(diameter), variant, rotation, cell))
            counts["cells_without_eligible_proposals"] += not pool
            # A starter inside its own cell leaves room for every other starter.
            # Reserve half the required gap on each side of shared boundaries.
            starter_order = range(len(pool))
            if args.prioritise_high:
                starter_order = sorted(starter_order, key=lambda i: -pool[i].sample)
            for index in starter_order:
                dot = pool[index]
                x, y = dot.xy
                distance_to_edge = min(x - xs[col], xs[col + 1] - x, y - ys[row], ys[row + 1] - y)
                if distance_to_edge < (dot.diameter + args.gap) / 2:
                    continue
                if not any(math.dist(dot.xy, fixed.xy) < (dot.diameter + fixed.diameter) / 2 + args.gap
                           for fixed in retained):
                    seed_dots.append(pool.pop(index))
                    break
            candidates[cell] = iter(pool)

    # Each bucket is at least as wide as the largest possible pair search distance.
    bucket_width = float(display_diameters(args.value_range[1], args)) + args.gap
    buckets = defaultdict(list)
    dots = seed_dots.copy()
    counts["cells_with_starter"] = len({dot.cell for dot in seed_dots})
    for dot in seed_dots:
        x, y = dot.xy
        buckets[int((x - left) / bucket_width), int((y - bottom) / bucket_width)].append(dot)
    active = list(candidates)
    while active:
        next_round = []
        for cell in rng.permutation(active):
            for dot in candidates[cell]:
                x, y = dot.xy
                bx, by = int((x - left) / bucket_width), int((y - bottom) / bucket_width)
                neighbours = (
                    other
                    for i in range(bx - 1, bx + 2)
                    for j in range(by - 1, by + 2)
                    for other in buckets.get((i, j), ())
                )
                if any(
                    math.dist(dot.xy, other.xy) < (dot.diameter + other.diameter) / 2 + args.gap
                    for other in neighbours
                ):
                    counts["collision_proposals"] += 1
                    continue
                buckets[bx, by].append(dot)
                dots.append(dot)
                next_round.append(cell)
                break
        active = next_round
    return dots, counts, cols, rows


def validate(src, dots, sizing, args):
    xy = np.array([dot.xy for dot in dots])
    values = np.array([dot.sample for dot in dots])
    sampled = np.array([value[0] for value in src.sample(xy, masked=True)])
    if not np.array_equal(values, sampled):
        raise ValueError("Saved values differ from a fresh raster sample")
    rows, cols = rasterio.transform.rowcol(src.transform, xy[:, 0], xy[:, 1])
    sizing_values = sizing[rows, cols]
    diameters = np.array([dot.diameter for dot in dots])
    expected_diameters = display_diameters(sizing_values, args)
    if not np.array_equal(sizing_values, [dot.sizing_value for dot in dots]):
        raise ValueError("Sizing value differs from the expected value at the output location")
    if not np.array_equal(diameters, expected_diameters):
        raise ValueError("Diameter differs from the raster value mapping")
    radii = diameters / 2
    minimum_centre = math.inf
    minimum_gap = math.inf
    # Check every pair separately from the placement index, with linear memory.
    for index in range(len(xy) - 1):
        distances = np.linalg.norm(xy[index + 1:] - xy[index], axis=1)
        minimum_centre = min(minimum_centre, float(distances.min()))
        minimum_gap = min(minimum_gap, float((distances - radii[index] - radii[index + 1:]).min()))
    if minimum_gap < args.gap - 1e-8:
        raise ValueError(f"Measured gap {minimum_gap} m is below the requested {args.gap} m")
    return minimum_centre, minimum_gap


def write_gpkg(output, crs, dots, fractions, args):
    sample_field = "elevation_m" if args.elevation_range else "curvature_m1"
    features = [
        {
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": dot.xy},
            "properties": {
                sample_field: dot.sample,
                "diameter_m": dot.diameter,
                "svg_width_m": dot.diameter / (2 * fractions[dot.variant]),
                "svg_variant": dot.variant,
                "rotation_deg": dot.rotation,
                "cell_id": dot.cell,
                **({"sizing_curvature_m1": dot.sizing_value} if args.smoothing_metres else {}),
            },
        }
        for dot in dots
    ]
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as directory:
        source = Path(directory) / "dots.geojson"
        target = Path(directory) / "dots.gpkg"
        source.write_text(json.dumps({"type": "FeatureCollection", "features": features}))
        subprocess.run([
            args.ogr2ogr, "-f", "GPKG", "-a_srs", crs.to_wkt(), "-nln", "organic_dots",
            str(target), str(source),
        ], check=True)
        # Publish the completed file without replacing a concurrent writer's output.
        output.hardlink_to(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raster", type=Path, help="single-band curvature or elevation raster in a projected metre CRS")
    parser.add_argument("output", type=Path, help="new GeoPackage path")
    parser.add_argument("--svg-dir", type=Path, default=Path(__file__).resolve().parents[1] / "assets/dots")
    parser.add_argument("--spacing", type=float, default=2000, help="nominal cell spacing in metres")
    parser.add_argument("--gap", type=float, default=100, help="minimum filled-shape gap in metres")
    parser.add_argument("--avoid-ribbons", type=Path, help="optional GeoPackage of ribbons to leave clear")
    parser.add_argument("--ribbon-gap", type=float, default=65,
                        help="minimum clearance between dots and ribbon edges in metres")
    parser.add_argument("--palette-score", type=Path, help="raster whose threshold separates the two palettes")
    parser.add_argument("--palette-threshold", type=float, default=20)
    parser.add_argument("--prioritise-high", action="store_true", help="try higher samples first in each cell")
    parser.add_argument("--smoothing-metres", type=float, default=0,
                        help="Gaussian standard deviation in metres for sizing curvature (0 disables)")
    display_range = parser.add_mutually_exclusive_group()
    display_range.add_argument("--curvature-range", type=float, nargs=2,
                               help="display bounds in inverse metres (default: -0.007 0.007)")
    display_range.add_argument("--elevation-range", type=float, nargs=2,
                               help="use direct elevation sizing with these display bounds in metres")
    parser.add_argument("--diameter-range", type=float, nargs=2, default=(300, 2200),
                        help="minimum and maximum enclosing diameters in metres")
    parser.add_argument("--diameter-power", type=float, default=1,
                        help="curve the size ramp to keep more low values visually small")
    parser.add_argument("--large-dot-boost", type=float, default=1,
                        help="increase the upper end of the size scale by this factor")
    parser.add_argument("--large-dot-emphasis", type=float, default=0,
                        help="add emphasis to diameters between 300 and 780 m")
    parser.add_argument("--middle-dot-emphasis", type=float, default=0,
                        help="add prominence to diameters between 85 and 410 m")
    parser.add_argument("--boost-cap", type=float,
                        help="limit the mid-size boost in metres and soften it for larger sizes")
    parser.add_argument("--preferred-points", type=Path,
                        help="try retaining the largest existing dots first if they still fit")
    parser.add_argument("--attempts", type=int, default=256, help="candidate positions per cell")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--ogr2ogr", default="ogr2ogr", help="GDAL ogr2ogr executable")
    args = parser.parse_args()
    args.value_range = args.elevation_range or args.curvature_range or (-0.007, 0.007)

    if args.output.suffix.lower() != ".gpkg" or args.output.exists():
        parser.error("output must be a new .gpkg path")
    if not all(map(math.isfinite, [args.spacing, args.gap, args.ribbon_gap, args.palette_threshold, args.smoothing_metres, args.diameter_power, args.large_dot_boost, *args.value_range, *args.diameter_range])):
        parser.error("spacing, gap and range bounds must be finite")
    if args.spacing <= 0 or args.gap <= 0 or args.ribbon_gap <= 0 or args.attempts < 1 or args.seed < 0:
        parser.error("spacing, gap and attempts must be positive; seed must be nonnegative")
    if not 0 <= args.middle_dot_emphasis <= 220:
        parser.error("middle-dot emphasis must be between 0 and 220 m to keep sizing monotonic")
    if not 0 <= args.large_dot_emphasis <= 270:
        parser.error("large-dot emphasis must be between 0 and 270 m to keep sizing monotonic")
    if args.boost_cap is not None and not (math.isfinite(args.boost_cap) and args.boost_cap > 0):
        parser.error("boost cap must be finite and positive")
    if args.large_dot_boost < 1:
        parser.error("large dot boost must be at least one")
    if args.diameter_power <= 0:
        parser.error("diameter power must be positive")
    if args.smoothing_metres < 0:
        parser.error("smoothing must be nonnegative")
    if args.elevation_range and args.smoothing_metres:
        parser.error("direct elevation sizing does not support smoothing")
    if not args.value_range[0] < args.value_range[1] or not 0 < args.diameter_range[0] < args.diameter_range[1]:
        parser.error("ranges must be increasing and diameters must be positive")
    fractions = {
        path.stem: svg_radius_fraction(path) for path in sorted(args.svg_dir.glob("organic_dot_*.svg"))
    }
    if not fractions:
        parser.error("no organic_dot_*.svg variants found")

    with rasterio.open(args.raster) as src:
        if src.count != 1 or not src.crs or not src.crs.is_projected or src.crs.linear_units_factor[1] != 1:
            parser.error("use a single-band raster in a projected metre CRS")
        if not src.transform.is_rectilinear or src.transform.b or src.transform.d:
            parser.error("use a raster without rotation or shear")
        raster = src.read(1, masked=True).astype("float64").filled(np.nan)
        sizing = sizing_raster(raster, src.transform, args.smoothing_metres)
        clearance = RibbonClearance(args.avoid_ribbons, src.crs, args.ribbon_gap) if args.avoid_ribbons else None
        palette = (PaletteClearance(args.palette_score, src.crs, src.bounds, args.palette_threshold)
                   if args.palette_score else None)
        dots, counts, cols, rows = place(src, args, fractions, raster, sizing, clearance, palette)
        if not dots:
            parser.error("no valid dot placement found")
        minimum_centre, minimum_gap = validate(src, dots, sizing, args)
        cross_gap = clearance.verify(dots) if clearance else None
        write_gpkg(args.output, src.crs, dots, fractions, args)
    per_cell = Counter(dot.cell for dot in dots)
    print(json.dumps({
        "grid": [cols, rows],
        "cells": cols * rows,
        "occupied_cells": len(per_cell),
        "dots": len(dots),
        "cells_by_dot_count": dict(sorted(Counter(
            per_cell[cell] for cell in range(1, cols * rows + 1)
        ).items())),
        **counts,
        "minimum_centre_distance_m": minimum_centre if len(dots) > 1 else None,
        "minimum_conservative_gap_m": minimum_gap if len(dots) > 1 else None,
        "sample_mismatches": 0,
        **({"minimum_dot_to_ribbon_gap_m": cross_gap} if clearance else {}),
    }, indent=2))


if __name__ == "__main__":
    main()
