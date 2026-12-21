# Watercolour data and masking validation

The [watercolour map](watercolourmap/pacific_qgis_watercolour.qgz) is a design example using synthetic deposition values and movement paths alongside real Natural Earth coastline data. The original numeric rasters remain available for quantitative analysis.

## Deposition classes

QGIS Contour Polygons processing converted the two numeric rasters into five contour features each, using the fixed levels listed below using the [contour polygon workflow](README.md#convert-a-raster-to-contour-polygons). The output attributes retain the minimum and maximum value of each class.

| Layer | Lower value bounds | Contour features |
| --- | --- | ---: |
| Ocean | 0.075, 0.14, 0.27, 0.49, 0.80 | 5 |
| Land | 0.075, 0.12, 0.20, 0.35, 0.60 | 5 |

The five-class rule-based symbols, layer opacity and ocean blur are native QGIS rendering settings. In QGIS 4.4.0, the two contour algorithms were rerun from the source rasters with the documented parameters, producing the same five class ranges. The grain and wash PNGs are embedded in the symbol layers. QGIS draws the Pacific land layer above the ocean wash, covering pigment along the coastline.

## Masking and data containment

The contour ranges were verified. The layer order masks the Pacific ocean wash along the coastline. A quantitative spatial or pixel-level containment comparison of the rendered wash against the original data and coastline has not been recorded here. The blur intentionally softens contour boundaries.

To inspect containment in QGIS, compare the original numeric rasters with the unstyled contour polygons, then toggle the wash styles and land mask. Check that ocean pigment is covered over land and that the land wash corresponds to the source land deposition.

The soft ocean blur interpolates the visual appearance at class boundaries. The figure is illustrative; historical conclusions about Fukushima require measured or reconstructed data with suitable geographic coverage.
