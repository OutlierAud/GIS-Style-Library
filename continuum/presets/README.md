# Continuum presets

Run these scripts when you want to make new layers. Once you have the GeoTIFFs or GeoPackages, open them in QGIS and apply the styles.

## What each script does

| Preset | Input | Output |
|---|---|---|
| `calculate_ruggedness.py` | Projected elevation raster | Ruggedness in metres around a locally fitted slope |
| `generate_organic_ribbons.py` | Projected DEM or contour lines with an `ELEV` field | Contour ribbons with clear gaps |
| `generate_organic_dot_field.py` | Projected elevation or curvature raster | Sampled points with dot size, SVG variant and rotation |

Use a Python environment with NumPy, SciPy, Rasterio, Fiona and Shapely. Put GDAL’s `gdal_contour` and `ogr2ogr` on your PATH, or pass their locations with `--gdal-contour` and `--ogr2ogr`. From the library root, these examples use a metre-based elevation raster named `dem.tif` and write new files.

```bash
python presets/calculate_ruggedness.py dem.tif ruggedness.tif
python presets/generate_organic_ribbons.py dem.tif ribbons.gpkg --smoothing-metres 220
python presets/generate_organic_dot_field.py dem.tif dots.gpkg --elevation-range 400 1400 --avoid-ribbons ribbons.gpkg
```

Choose an elevation range that suits your terrain. Run each script with `--help` to see the size, gap and smoothing options. The dot style reads `svg_width_m`, `svg_variant` and `rotation_deg`. It looks for `assets/dots/` beside the QGIS project or one folder up.

## Reproduce the Aso layers

Use `aso_caldera/data/aso_caldera_dem_100.tif` as the DEM. The ruggedness preset defaults to a 450 m neighbourhood and 180 m display smoothing. Both published maps use a ruggedness cutoff of 20 m. Version 1 changes the palette and Version 2 uses teal fill.

The full Aso ribbons use `--smoothing-metres 220 --interval 100 --min-length 700 --width 390 --min-stroke 95 --gap 60`. The example uses 200 m intervals inside the rim and adds 100 m intervals on the outer slopes in Version 2. The rim and mesh are design geometry saved with the example.

For the approved dot layouts, pass `--seed 42 --elevation-range 400 1400 --diameter-range 70 1000 --diameter-power 2.15 --prioritise-high`. For Version 1 and the Version 2 outer dots, add `--palette-score aso_caldera/data/aso_caldera_ruggedness.tif --palette-threshold 20`. Pass the files below from `aso_caldera/data/reproduction/` to `--avoid-ribbons` and `--preferred-points` respectively.

| Layer | Mask | Prior points | Extra settings |
|---|---|---|---|
| Version 1 | `v1_placement_mask.gpkg` | `v1_preferred_dots.gpkg` | `--gap 38 --ribbon-gap 65 --attempts 1152 --middle-dot-emphasis 57` |
| Version 2 outside | `v2_outer_placement_mask.gpkg` | `v2_outer_preferred_dots.gpkg` | Version 2 options below and `--ribbon-gap 65` |

Both Version 2 layers use `--gap 25 --attempts 2304 --large-dot-boost 1.5 --boost-cap 675 --large-dot-emphasis 220 --middle-dot-emphasis 42`. Use `--ribbon-gap 45` and the rim and ribbon obstacles in the [Version 2 README](../README-v2.md#reproduce-the-terrain-encoding) for the repacked interior dots. The Version 1 preparation script in `aso_caldera/data/reproduction/scripts/` takes the Aso data folder and a new output folder.
