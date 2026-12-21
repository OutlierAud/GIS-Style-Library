# Create a watercolour basemap in QGIS

![Watercolour basemap exported from QGIS](references/japan_basemap_qgis.png)

## Contents

- [Style overview](#style-overview)

- [1. Prepare the layers](#1-prepare-the-layers)
  - [Set the custom CRS for the example maps](#set-the-custom-crs-for-the-example-maps)
  - [Using the supplied example](#using-the-supplied-example)
  - [Creating a basemap for your own map area](#creating-a-basemap-for-your-own-map-area)
- [2. Load the reusable QGIS watercolour styles](#2-load-the-reusable-qgis-watercolour-styles)
- [3. Change the colours in QGIS](#3-change-the-colours-in-qgis)
- [4. Build the effect from scratch](#4-build-the-effect-from-scratch)
  - [Land](#land)
  - [Sea](#sea)
  - [Paper grain](#paper-grain)
- [5. Export a GeoTIFF (optional)](#5-export-a-geotiff-optional)
  - [Example projects and exported basemaps](#example-projects-and-exported-basemaps)
- [License and attribution](#license-and-attribution)

The menu instructions are for QGIS 4.4 on macOS.


## Style overview

See the library-wide [GIS and cartographic terminology](../../TERMINOLOGY.md) for definitions of common terms used in this guide.

Create a soft, painted basemap using coastline polygons and reusable grayscale PNG textures. Translucent pigment washes, paper grain and fine coastline outlines create the watercolour effect.

The [Japan](japan_basemap.qgz) and [Pacific](pacific_basemap.qgz) QGIS projects are ready to use and customise. Colours and textures can be adjusted in QGIS, while the PNG assets can be adapted for other software. The supplied PNGs can be reused directly in QGIS.

| Setting | Purpose |
| --- | --- |
| Watercolour wash opacity | Controls the pigment effect |
| Paper grain opacity | Controls the paper texture |
| Fill colours | Define the colour palette |


## 1. Prepare the layers

### Set the custom CRS for the example maps

The example uses a Pacific-centred Albers equal-area projection. QGIS may display its name as `unknown` because it has a custom definition without an EPSG code. To set it up from a new project:

1. Open **Settings → Custom Projections…** in QGIS 4.4.
2. Click **Add new CRS** (+). Name it `Pacific Albers Equal Area`.
3. Choose **Proj String (Legacy — Not Recommended)** as the format and paste this exact definition into Parameters.

   ```text
   +proj=aea +lat_0=35 +lon_0=180 +lat_1=23 +lat_2=53 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs +type=crs
   ```

4. Switch the format to **WKT (Recommended)** to convert the definition, click **Validate**, then **OK** to save the custom CRS.
5. Click the project CRS indicator at the bottom right of QGIS. Search for `Pacific Albers Equal Area` and select it, then click **OK**.
6. For the supplied `land`, `sea_extent` and optional `japan_basemap.tif` layers, if QGIS still displays `unknown` in their CRS selector, select the same custom CRS in **Layer Properties → Source → Assigned Coordinate Reference System (CRS)**. These example files already use coordinates in this projection. Use the assigned CRS option only for these supplied files, or for other data you know uses this exact projection.
7. Continue to **Using the supplied example** below and add the supplied extent polygon, or use the instructions for creating an extent for your own map.

[QGIS custom CRS guide](https://docs.qgis.org/4.4/en/docs/user_manual/working_with_projections/working_with_projections.html#custom-coordinate-reference-system)

[QGIS create layer from extent](https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorcreation.html#create-layer-from-extent) · [QGIS extract layer extent](https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/layertools.html#extract-layer-extent)

### Using the supplied example

1. Start a new QGIS project and set the custom CRS using the steps above.
2. Add the `land` layer from [synthetic_layers.gpkg](../watercolourmap/data/synthetic_layers.gpkg).
3. Add the `sea_extent` layer from [japan_sea_extent.gpkg](data/japan_sea_extent.gpkg) for the Japan example, or [pacific_sea_extent.gpkg](data/pacific_sea_extent.gpkg) for the Pacific example. Select it and click **Zoom to Layer(s)** in the Map Navigation toolbar. The rectangle covers the whole map area and provides the sea background underneath the land.
4. Select `sea_extent` and choose **Layer → Duplicate Layer(s)**, or right-click and choose **Duplicate Layer**. Rename the copy `Paper grain`.
5. **Arrange the visible layers from top to bottom in this order: Paper grain, Land, Sea extent.**

The extent polygons are supplied with the library. You can proceed straight to loading the styles in section 2. If you want to compare the finished look, add [japan_basemap.tif](../watercolourmap/assets/japan_basemap.tif) as a reference and switch its visibility off before styling.

### Creating a basemap for your own map area

1. Add your coastline polygons and choose a projected CRS suitable for your map area. Zoom to the area you want to map.
2. Open **Processing → Toolbox** and search for **Create layer from extent** (under Vector creation).
3. In the Extent selector, choose the map canvas extent, draw a rectangle on the canvas, or calculate the extent from a reference layer in your chosen CRS. You can also enter the four coordinates yourself.
4. At the output field labelled **Extent**, open the (…) menu, choose **Save to File…** and save the rectangle as `sea_extent.gpkg` (GeoPackage). Click **Run**. Rename the result `Sea extent`.
5. Duplicate the rectangle for `Paper grain`, arrange the layers as described above, and continue to section 2.

If you already have a georeferenced raster that covers your map area, you can also use **Extract layer extent** (under Layer tools). Set **Input layer** to the reference raster, leave **Round values to** at zero and use **Extent → … → Save to File…** to save the polygon to a GeoPackage. Both methods create the rectangular sea background.

## 2. Load the reusable QGIS watercolour styles

For each layer, open **Layer Properties → Symbology**. From the **Style** menu, choose **Load Style…**. In **Database Styles Manager**, choose **From file**, browse to the corresponding QML file, select **Symbology** and **Rendering** under **Categories**, then click **Load Style**, **Apply** and **OK**.

| Layer | QGIS style |
| --- | --- |
| Land | [land_sage_wash.qml](styles/land_sage_wash.qml) |
| Sea | [sea_teal_wash.qml](styles/sea_teal_wash.qml) |
| Paper grain | [paper_grain_overlay.qml](styles/paper_grain_overlay.qml) |

The styles contain the grayscale images and all the settings for the colours, pigment bleed and grain. You can use them straight away.

## 3. Change the colours in QGIS

The wash PNGs are neutral images with varying transparency. Where a wash is more transparent, more of the coloured fill shows through. Where pigment is lighter, the mask lets pale paper tones show. The paper grain PNGs add a fine texture. Change the underlying fill colour and the same patterns take on a new colour.

1. Open **Layer Properties → Symbology** for the Land or Sea layer.
2. Select the bottom **Simple Fill** symbol layer and choose a new fill colour. This is the pigment colour that shows through the translucent wash mask.
3. Select the **Raster Image Fill** containing the wash mask and adjust its opacity if you want a stronger or lighter wash. Lower opacity reveals more of the pigment colour.
4. Select the paper Raster Image Fill to adjust the paper grain opacity. To adjust the coastline, select the top Simple Fill symbol layer of Land and change its stroke colour.
5. Click **Apply** to preview your changes. Save your own QML style when you're happy with the result.

You only need to change the fill colour in QGIS to recolour the wash. The same textures work with any colour, and you can adjust their opacity to suit your map.

## 4. Build the effect from scratch

Choose **Single Symbol** in Symbology and add the following symbol layers in order, from bottom to top. For every **Raster Image Fill**, set **Unit** to **Millimeters**, **Coord mode** to **Object**, and rotation and offset to zero. Leave **Height** at **Automatic** to keep the aspect ratio.

Use the neutral PNGs as raster image fills. Keep the Simple Fill underneath the wash and the paper grain above it. Colour comes from the Simple Fill layer, while the mask controls how much of that colour shows through.

### Land

| Symbol layer | Settings |
| --- | --- |
| Simple Fill | `#AEBE8C`, solid fill, no stroke |
| Raster Image Fill | [Land wash mask](textures/land_wash_mask.png), width 115 mm, opacity 100% |
| Raster Image Fill | [Land paper grain](textures/land_paper_gray.png), width 44 mm, opacity 16% |
| Simple Fill (coastline) | No fill, solid stroke `#757E6D`, width 0.15 mm |

### Sea

| Symbol layer | Settings |
| --- | --- |
| Simple Fill | `#BED9DD`, solid fill, no stroke |
| Raster Image Fill | [Sea wash mask](textures/sea_wash_mask.png), width 120 mm, opacity 100% |
| Raster Image Fill | [Sea paper grain](textures/sea_paper_gray.png), width 46 mm, opacity 16% |

### Paper grain

| Symbol layer | Settings |
| --- | --- |
| Simple Fill | No fill, no stroke |
| Raster Image Fill | [Coarse granulation](../presets/textures/granulation/coarse_granulation.png), width 65 mm, opacity 18% |
| Raster Image Fill | [Fine granulation](../presets/textures/granulation/fine_granulation.png), width 48 mm, opacity 62% |

In the **Layer Rendering** section, use **Overlay** blending for the Paper grain layer and set its layer opacity to 43%. Leave Land and Sea at Normal blending and 100% layer opacity. Switch Paper grain off or reduce its opacity if you prefer a quieter background.

The wash texture should be wider than the map item so its edges do not repeat on the page. The widths above are for a 101.6 mm wide map. Scale the wash widths for a different page size, keeping the paper grain widths at the size you like.

[QGIS symbol settings](https://docs.qgis.org/4.4/en/docs/user_manual/style_library/symbol_selector.html) · [Layer blending modes](https://docs.qgis.org/4.4/en/docs/user_manual/introduction/general_tools.html#blending-modes)

## 5. Export a GeoTIFF (optional)

1. Choose **Project → New Print Layout…** and give the layout a name.
2. Right-click an empty part of the page and choose **Page Properties…**. Set the page dimensions. Choose **Add Item → Add Map**. In **Item Properties → Position and Size**, place the map at X = 0 and Y = 0 with the same width and height as the page. Set its CRS and geographic bounds in **Main properties** and **Extents**, leave map rotation at 0° and turn off **Frame**.
3. In the map item's **Item Properties → Layers**, leave **Follow map theme** unchecked and check **Lock layers** while only Paper grain, Land and Sea are visible in the main QGIS window. Leave **Lock styles for layers** unchecked so that you can adjust the colours.
4. In the **Layout** panel, select the map item under **Reference map** in General settings and set **Export resolution** under Export settings.
5. Choose **Layout → Export as Image…**, save a TIFF, and leave **Crop to Content** unchecked to export the full page. Open the TIFF in QGIS to check that it sits at the same geographic extent as the source layers. The reference map gives the export its geographic coordinates.

[QGIS georeferenced layout exports](https://docs.qgis.org/4.4/en/docs/user_manual/print_layout/overview_layout.html)

### Example projects and exported basemaps

The [Japan](japan_basemap.qgz) and [Pacific](pacific_basemap.qgz) examples use the same Pacific-centred Albers equal-area CRS. Each QGIS project stores its own map extent, layout dimensions and styling settings. These are example-specific settings, not requirements for applying the watercolour technique elsewhere.

The [Japan GeoTIFF](../watercolourmap/assets/japan_basemap.tif) and [Pacific GeoTIFF](../watercolourmap/assets/pacific_basemap.tif) are finished, georeferenced basemap exports available for reuse as references or raster backgrounds. The [QGIS watercolour map](../watercolourmap/pacific_qgis_watercolour.qgz) uses the editable land, sea and paper-grain polygon layers directly.

You can place an exported watercolour basemap beneath other geographic data. Its raster extent describes the area it covers; it does **not** automatically define or constrain the study area for a new map. Choose your own study area, suitable CRS and output dimensions, and keep the original vector and raster datasets for analysis.

## License and attribution

Original materials in this guide are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [repository license](../../LICENSE.md) for full attribution guidance and third-party material terms.

When reusing the watercolour style, credit OutlierAud, link to the original source and license, and indicate any modifications. For example, include this credit in your map, its caption or accompanying documentation.

> Map styling from GIS Style Library by OutlierAud, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
