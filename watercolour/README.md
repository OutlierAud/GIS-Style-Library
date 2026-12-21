# Watercolour Cartography Style Library

![Watercolour map exported from QGIS](watercolourmap/pacific_qgis_watercolour.png)

## Contents

- [Overview](#overview)
- [1. Choose your components](#1-choose-your-components)
- [2. Apply the supplied styles](#2-apply-the-supplied-styles)
- [3. Create a watercolour wash from your data](#3-create-a-watercolour-wash-from-your-data)
- [4. Customise the effect](#4-customise-the-effect)
- [5. Compose and export your map](#5-compose-and-export-your-map)
- [Working example](#working-example)
- [License and attribution](#license-and-attribution)

The menu instructions are for QGIS 4.4 on macOS.

## Overview

See the library-wide [GIS and cartographic terminology](../TERMINOLOGY.md) for definitions of common terms used in this guide.

This library contains reusable wash and paper textures, QGIS layer styles for areas, lines and points, and editable example projects. Combine these components to give your own geographic data the appearance of layered watercolour pigment and ink. The workflow takes place entirely in QGIS using the supplied PNG and QML files.

Watercolour cartography is particularly suited to continuous or gradually changing spatial data, such as rainfall, temperature, pollution concentration and vegetation cover, as well as overlapping phenomena and movement patterns.

### Inspiration

This library grew out of *The Invisible Reach*, a mapping collaboration with [Oğuzhan Köse](https://oguzhankose.com/) exploring the spread of radioactive material following the Fukushima Daiichi accident. Translucent washes, pigment granulation and ink textures helped illustrate overlapping areas and movement of the radioactive fallout. Read more about the collaboration in [The Invisible Reach](https://outlieraud.github.io/post.html?cat=projects&id=06-the-invisible-reach).

The library's Pacific map illustrates the technique with synthetic deposition values and movement paths over real coastlines, while the original collaboration used measured deposition and modelled atmospheric and ocean transport data.

## 1. Choose your components

| Effect | Reusable assets |
| --- | --- |
| Soft or uneven wash | [Smooth wash PNG](presets/textures/washes/smooth_wash.png), [uneven wash PNG](presets/textures/washes/uneven_wash.png) |
| Pigment granulation | [Fine granulation PNG](presets/textures/granulation/fine_granulation.png), [coarse granulation PNG](presets/textures/granulation/coarse_granulation.png) |
| Paper texture | [Fine paper PNG](presets/textures/paper/fine_paper.png), [subtle paper grain PNG](basemaps/textures/land_paper_gray.png) |
| Textured land and water | [Basemap styles and guide](basemaps/README.md) |
| Coloured washes for numerical data | [Soft-edged wash QML](watercolourmap/styles/ocean_deposition_qgis.qml), [defined-edge wash QML](watercolourmap/styles/land_deposition_qgis.qml) |
| Ink lines and trajectories | [Smooth line QMLs](watercolourmap/styles/), [clustered ink QMLs](watercolourmap/styles/clustered_ink/) |
| Stipple and small dots | [Stipple QML](watercolourmap/styles/ocean_stipple/parcel_positions.qml), [small dot QML](watercolourmap/styles/04_ocean_endpoints.qml) |
| Textured extent outlines | `05_air_extent_1.qml` through `05_air_extent_4.qml` in the [QML styles folder](watercolourmap/styles/) |

Start with whichever components suit the data and visual hierarchy of your map. The supplied QML files contain editable symbology, image fills and rendering settings.

## 2. Apply the supplied styles

1. Choose **Project → New**, set a suitable projected CRS for your study area, and add your data by dragging it from Finder into QGIS, or choose **Layer → Add Layer → Add Vector Layer…** or **Add Raster Layer…** and select the file. Save the project with **Project → Save As…**.
2. In the **Layers** panel, right-click a vector layer and choose **Properties…**. Open **Symbology**.
3. From the **Style** menu at the bottom, choose **Load Style…**. In **Database Styles Manager**, choose **From file**, select a `.qml` with a matching geometry type, check **Symbology** and **Rendering** under **Categories**, and click **Load Style**.
4. Click **Apply** and **OK**. Repeat for other layers, choosing line styles for paths or boundaries, point styles for markers, and fill styles for polygons. Adjust any attribute-based rules to match your own data.

For a textured basemap, follow the [basemap guide](basemaps/README.md#creating-a-basemap-for-your-own-map-area) with your own coastline and sea extent. The guide includes ready-to-use styles and instructions for building land, sea and paper grain by hand.

## 3. Create a watercolour wash from your data

If you have vector polygons already, proceed to **Style the polygons**. If your data is a continuous numerical raster, such as rainfall, temperature or concentration, first convert its value ranges into polygons. Keep the original raster for quantitative analysis.

### Convert a raster to contour polygons

1. Open **Processing → Toolbox** and search for **Contour Polygons** (GDAL, Raster extraction).
2. Select your raster as **Input layer** and choose the appropriate **Band number**. Leave **Attribute name for minimum elevation of contour polygon** and **Attribute name for maximum elevation of contour polygon** as `ELEV_MIN` and `ELEV_MAX`.
3. Choose an interval appropriate to your data. For uneven class breaks, set **Interval between contour lines** greater than your raster's full value range, leave **Offset from zero relative to which to interpret intervals** at 0, and expand **Advanced Parameters**. Enter your desired fixed levels in **Additional command-line parameters**, for example:

   ```text
   -fl 0.075 0.14 0.27 0.49 0.8
   ```

   These example values suit the synthetic ocean data in the working project. Use thresholds that make sense for your dataset and verify that no unintended regular intervals are produced. Leave **Produce 3D vector** and **Treat all raster values as valid** unchecked. Check that the raster's NoData definition is correct. (*For the watercolour map example, **Input pixel value to treat as NoData*" is left as "Not set" because I wanted to prevent pigment from appearing where data is missing.*)
4. Under **Outputs** > **Contours**, use the output menu (…) and **Save to File…** to save a GeoPackage, or enter its full file path in the output field. Keep **Open output file after running algorithm** checked. Click **Run**, then **Close**.
5. Right-click the output layer and choose **Open Attribute Table**. Verify the ranges in `ELEV_MIN` and `ELEV_MAX`, then hide the original raster. Compare the contours with the source data, especially around missing values and any geographic mask.

[QGIS 4.4 Contour Polygons documentation](https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/gdal/rasterextraction.html#contour-polygons)

### Style the polygons

**Quick method.** Load the [soft-edged wash](watercolourmap/styles/ocean_deposition_qgis.qml) or [defined-edge wash](watercolourmap/styles/land_deposition_qgis.qml) QML as described in section 2. The supplied rules use `ELEV_MIN`. Open **Properties… → Symbology**, double-click each rule and edit its **Filter** to match your own value intervals and field name. Update the rule labels and remove or add classes as needed.

**Build the wash yourself.** For a single-colour area, use **Single Symbol**. For multiple data classes, choose **Rule-based** in the **Symbology** renderer drop-down.

1. For multiple classes, in **Rule-based**, double-click a rule or use **Add rule** (+). Enter a **Label** and select **Filter**. An example range expression for contour polygons is `"ELEV_MIN" >= 0.074999 AND "ELEV_MIN" < 0.139999`. The small tolerance accommodates rounded values in the example. Use your own field, class bounds and appropriate numeric precision; keep the final class open-ended if needed. Check **Symbol**.
2. For either renderer, select **Simple Fill** in the symbol layer tree. Set **Fill color** to your pigment colour, **Fill style** to **Solid**, and **Stroke style** to **No Line**.
3. Use **Add symbol layer** (+), set **Symbol layer type** to **Raster Image Fill**, and select the [wash mask PNG](basemaps/textures/land_wash_mask.png). This introduces uneven pigment coverage.
4. Add another **Raster Image Fill** using the [paper grain PNG](basemaps/textures/land_paper_gray.png). Arrange grain above wash mask, and wash mask above Simple Fill. For both image fills, set **Unit** to **Millimeters**, **Height** to **Automatic**, **Coord mode** to **Object**, and leave rotation and offsets at zero. Use the starting values below.
5. For multiple classes, click **OK** to finish editing the rule, then copy it, changing its filter, label and bottom Simple Fill colour for each range. Remove any unconditional rule and confirm the filters cover all intended data values without overlaps. Click **Apply** and **OK** in Layer Properties.

| Symbol settings | Broad, diffuse wash | Small, defined wash |
| --- | --- | --- |
| Wash mask | 180 mm width, 28% opacity | 48 mm width, 22% opacity |
| Paper grain | 25 mm width, 26% opacity | 16 mm width, 40% opacity |
| Whole-layer opacity | 72% | 81% |

These settings come from the 378 mm wide main map and 96 mm inset in the working example. Adjust the texture scale for your map's printed dimensions. The example uses a five-colour palette of `#FAE9A5`, `#F4C47E`, `#F19B72`, `#ED786E` and `#D73354` from low to high values.

### Soften the pigment edges (optional)

1. In **Properties… → Symbology**, expand **Layer Rendering**. Set layer **Opacity** as desired and leave both blending modes at Normal.
2. Enable **Draw effects** and click **Customize effects (star icon)**. In **Effects Properties**, add or select an effect and set **Effect type** to **Blur**.
3. Choose **Stack Blur (fast, doesn't support high dpi)**, set **Blur strength** to 1.3225 **Millimeters**, **Opacity** to 100%, **Blend mode** to Normal and **Draw mode** to **Render and modify**. Enable only Blur; turn off Source and other effects. Click **OK**, then **Apply**.

For sharper boundaries, leave Draw effects off. The blur changes displayed pigment edges and can extend across a geographic boundary. Where pigment must stay within land, water or other mapped zones, check the source polygons and use an appropriate overlying mask to cover any spill. Review the [data and masking validation](VALIDATION.md).

## 4. Customise the effect

Edit **Layer Properties → Symbology** to adjust the style for your data and intended output size.

| To change… | Adjust… |
| --- | --- |
| Pigment hue | Bottom Simple Fill colour in each polygon symbol |
| Wash variation | Wash mask PNG, texture width and opacity |
| Granulation | Paper or grain image, texture width and opacity |
| Overall transparency | **Layer Rendering → Opacity** |
| Softness of boundaries | Blur strength in **Draw effects** |
| Ink or stipple | Line or marker colour, size and layer opacity |

Use **Style → Save Style…** to save your own QML with **Symbology** and **Rendering** selected. Reuse it on compatible layers in future projects.

## 5. Compose and export your map

Arrange the layers in the **Layers** panel so that important symbols and labels remain legible. Try this order from top to bottom.

- Labels, points and prominent outlines
- Paper grain overlay (optional)
- Geographic masking layer, where needed to hide wash spill
- Data wash and subtle ink lines
- Basemap land and sea fills

The correct place for a masking layer depends on which geographic area the wash represents. Check the effect at the intended print scale and confirm that the legend reflects your own class colours and value ranges.

Choose **Project → New Print Layout…**, then **Add Item → Add Map** to place your map. Use **Item Properties** to set its size and extent. Add titles, labels, a legend and a picture item for paper texture if desired. To reuse the supplied page texture, select [layout_paper.png](watercolourmap/assets/layout_paper.png) as the picture, lower its opacity and place it behind the other page items.

Choose **Layout → Export as Image…** or **Export as PDF…** and set your preferred resolution. For high-resolution print output with blurred washes, consider **Gaussian Blur (quality, supports high dpi)**, and adjust the strength to suit your design.

## Working example

[Open the editable QGIS project](watercolourmap/pacific_qgis_watercolour.qgz) · [View the exported map](watercolourmap/pacific_qgis_watercolour.png)

The supplied QGIS project is an illustrative design example with synthetic deposition values and movement paths over real coastlines. Its editable contour polygons, styles, two map groups and finished print layout demonstrate how the components work together. Open it and use **Project → Save As…** to keep your own copy. Toggle layer visibility or inspect **Layer Properties → Symbology** to explore the styles. The saved layout is available at **Project → Layouts → Watercolour map**.

The library also has separate editable [Japan](basemaps/japan_basemap.qgz) and [Pacific](basemaps/pacific_basemap.qgz) basemaps.

## Credits

The mock map uses the [Natural Earth 1:50m land dataset](https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-land/) for its coastline. The original grayscale textures were generated using a Python script developed with help from ChatGPT. The supplied PNGs are ready to use in QGIS.

## License and attribution

Original materials in this guide are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [repository license](../LICENSE.md) for full attribution guidance and third-party material terms.

When reusing the watercolour style, credit OutlierAud, link to the original source and license, and indicate any modifications. For example, include this credit in your map, its caption or accompanying documentation.

> Map styling from GIS Style Library by OutlierAud, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
