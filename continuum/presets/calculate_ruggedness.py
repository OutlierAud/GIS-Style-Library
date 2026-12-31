"""Calculate local detrended terrain ruggedness from a projected elevation raster."""

import argparse
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import rasterio
from scipy.ndimage import correlate, gaussian_filter


def terrain_metrics(src, radius):
    """Fit a plane over the valid DEM cells in a circular window."""
    dem = src.read(1, masked=True).astype(float).filled(np.nan)
    valid = np.isfinite(dem)
    elevation = np.where(valid, dem, 0)
    dx, dy = src.transform.a, -src.transform.e
    rows, cols = np.mgrid[-math.ceil(radius / dy):math.ceil(radius / dy) + 1,
                          -math.ceil(radius / dx):math.ceil(radius / dx) + 1]
    east, north = cols * dx / radius, -rows * dy / radius
    window = (east ** 2 + north ** 2 <= 1).astype(float)
    support = correlate(valid.astype(float), window, mode="constant")
    keep = valid & (support >= max(6, window.sum() * 0.45))
    if not keep.any():
        raise ValueError("No raster cells have enough valid neighbours for a plane fit")

    design = (np.ones_like(east), east, north)
    lhs = np.empty((keep.sum(), 3, 3))
    rhs = np.empty((keep.sum(), 3))
    mask = valid.astype(float)
    for i, a in enumerate(design):
        rhs[:, i] = correlate(elevation, window * a, mode="constant")[keep]
        for j, b in enumerate(design[:i + 1]):
            lhs[:, i, j] = lhs[:, j, i] = correlate(mask, window * a * b, mode="constant")[keep]
    coefficients = np.linalg.solve(lhs, rhs[..., None])[..., 0]
    squared = correlate(elevation ** 2, window, mode="constant")[keep]
    error = squared - np.einsum("ij,ij->i", coefficients, rhs)
    roughness = np.full_like(dem, np.nan)
    roughness[keep] = np.sqrt(np.maximum(0, error / support[keep]))
    heading = np.full_like(dem, np.nan)
    heading[keep] = np.arctan2(coefficients[:, 2], coefficients[:, 1])
    return roughness, heading


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dem", type=Path)
    parser.add_argument("output", type=Path, help="new GeoTIFF path")
    parser.add_argument("--radius-metres", type=float, default=450,
                        help="radius of the circular plane-fit neighbourhood")
    parser.add_argument("--smooth-metres", type=float, default=180,
                        help="Gaussian standard deviation for the display score (0 keeps raw values)")
    args = parser.parse_args()

    if args.output.suffix.lower() not in (".tif", ".tiff") or args.output.exists():
        parser.error("use a new GeoTIFF output path")
    if not math.isfinite(args.radius_metres) or args.radius_metres <= 0:
        parser.error("radius must be finite and positive")
    if not math.isfinite(args.smooth_metres) or args.smooth_metres < 0:
        parser.error("smoothing distance must be finite and nonnegative")

    with rasterio.open(args.dem) as source:
        transform = source.transform
        if (source.count != 1 or not source.crs or not source.crs.is_projected
                or source.crs.linear_units_factor[1] != 1 or transform.b or transform.d
                or transform.a <= 0 or transform.e >= 0):
            parser.error("use a north-up, single-band DEM in a projected metre CRS")
        roughness, _ = terrain_metrics(source, args.radius_metres)
        if args.smooth_metres:
            sigma = (args.smooth_metres / abs(transform.e), args.smooth_metres / transform.a)
            valid = np.isfinite(roughness)
            weights = gaussian_filter(valid.astype(float), sigma, mode="reflect")
            total = gaussian_filter(np.where(valid, roughness, 0), sigma, mode="reflect")
            roughness = np.divide(
                total, weights, out=np.full_like(total, np.nan), where=weights > 0.1
            )
        profile = source.profile.copy()
        profile.update(driver="GTiff", dtype="float32", nodata=np.nan, compress="deflate")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as directory:
        path = Path(directory) / "ruggedness.tif"
        with rasterio.open(path, "w", **profile) as result:
            result.write(roughness.astype(np.float32), 1)
            result.update_tags(
                units="m",
                terrain_window_radius_m=args.radius_metres,
                presentation_smoothing_sigma_m=args.smooth_metres,
            )
        args.output.hardlink_to(path)


if __name__ == "__main__":
    main()
