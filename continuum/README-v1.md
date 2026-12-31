# Continuum V1 · Outer mesh


Open the [Aso Caldera QGZ](aso_caldera/continuum_aso_caldera_outer_mesh.qgz) in QGIS 4.4 to see the finished layers together. Keep the Continuum folder intact so the project can find its data and assets.


**Contents**

- [Read the map](#read-the-map)
- [Layers in the Aso project](#layers-in-the-aso-project)
- [Use the styles on your own map](#use-the-styles-on-your-own-map)
- [Reproduce the terrain encoding](#reproduce-the-terrain-encoding)
  - [Build a mask from your data](#build-a-mask-from-your-data)
  - [Apply the ruggedness treatment](#apply-the-ruggedness-treatment)
  - [Finish the ribbons](#finish-the-ribbons)

The menu instructions are for QGIS 4.4 on macOS.

## Read the map

Larger dots show higher elevation. The ribbons follow contours at 200 m intervals inside the rim. Pink dots, coral ribbon sections and dark teal patches mark rugged terrain. The pink mesh frames the basin as part of the design.

## Layers in the Aso project

The visible layers are listed from top to bottom. Their files are in `aso_caldera/data/v1/` unless noted.

| Layer | Source | What it does |
|---|---|---|
| Rim line | `rim_line` in `aso_caldera_zones.gpkg` | Outlines the interpreted rim in pink. |
| Elevation dots | `elevation_dots.gpkg` | Sizes SVG dots by elevation and colours rugged dots pink. |
| Clipped ribbons | `aso_caldera_rugged_ribbons.gpkg` | Draws coral ribbon sections where the contours cross rugged ground. |
| Base ribbons | `organic_ribbons` in `aso_caldera_zones.gpkg` | Draws the complete terracotta contour ribbons. |
| Rugged areas | `aso_caldera_rugged_areas.gpkg` | Adds a dark teal fill to rugged patches inside the rim. |
| Caldera basin | `caldera_zone` in `aso_caldera_zones.gpkg` | Fills the basin with plum and defines where to clip the rugged patches. |
| Outer mesh | `outer_web` in `aso_caldera_zones.gpkg` | Frames the basin with a decorative pink mesh. |
| Background Colour | `aso_caldera/data/aso_caldera_extent.gpkg` | Gives the map its near-black background. |

The DEMs, ruggedness raster and binary ruggedness mask are also loaded. You can leave them hidden. The dot colour expression still needs the binary mask in the project.

## Use the styles on your own map

- Reuse the [dot QML](styles/elevation_dots.qml) and the SVGs in `assets/dots/`. Use the [dot preset](presets/README.md) to create points from your DEM with `svg_width_m`, `svg_variant` and `rotation_deg`. Keep `assets/dots/` beside your project or one folder above it.
- Reuse the [ribbon QML](styles/organic_ribbons.qml) and the ink textures in `aso_caldera/assets/ink/`. Generate ribbon polygons from your own DEM or contour lines with the [ribbon preset](presets/README.md). The polygon geometry gives the ribbons their shape and spacing.
- Prepare a polygon and outline for your area of interest, plus a background polygon for the map extent. Add mesh linework outside the study area if you want the same framing. Generate a ruggedness raster from your DEM and pick a cutoff that suits your map.

With your layer selected, open **Layer → Layer Properties… → Symbology**. Choose **Styles → Load Style → From File**, select the QML with **…**, and click **Load Style**.

## Reproduce the terrain encoding

### Build a mask from your data

1. With the ruggedness raster loaded, open **Raster → Raster Calculator…**. Under **Raster Bands**, double-click `aso_caldera_ruggedness@1`. Set the **Raster Calculator Expression** to `"aso_caldera_ruggedness@1" >= 20`. Use your own raster name and cutoff when adapting the map.
2. Under **Result Layer**, leave **Create on-the-fly raster instead of writing layer to disk** unchecked. Save the **Output layer** as a **GeoTIFF**. Match the source extent, **Resolution** and **Output CRS**. Aso uses 293 columns, 339 rows and EPSG:32652. Click **OK**. The Aso QGZ calls this binary raster `aso_caldera_ruggedness_mask`.
3. In the **Processing Toolbox**, open **Vector creation → Raster pixels to polygons**. Use the binary raster as **Raster layer**, set **Band number** to **Band 1 (Gray)** and **Field name** to `VALUE`. Click **Run**. Use **Extract by expression** on the resulting **Vector polygons** with `"VALUE" = 1`.
4. Open **Vector geometry → Dissolve** with **Matching features** as the **Input layer**. Leave the dissolve fields empty and click **Run**. You now have patches with the internal cell boundaries removed. Their outer edges still follow the raster grid.

### Apply the ruggedness treatment

1. **Keep the rugged patches inside the rim.** In the **Processing Toolbox**, open **Vector overlay → Clip**. Set **Input layer** to the dissolved patches and **Overlay layer** to `caldera_zone`. Use **…** beside **Clipped** to save the result and click **Run**. In Aso this is `aso_caldera_rugged_areas.gpkg`. Style it with **Simple Fill**, dark teal (`#153140`) and **Stroke style → No Line**. Place it above the basin and below the ribbons and dots.
2. **Make the ribbon overlay.** Run **Vector overlay → Clip** again. Set **Input layer** to `organic_ribbons` and **Overlay layer** to the clipped rugged patches. Save the **Clipped** result as a separate layer and click **Run**. In Aso this is `aso_caldera_rugged_ribbons.gpkg`. Use coral (`#FA2E52`) with **No Line**. Keep the original terracotta ribbons (`#D87052`) visible underneath. The coral pieces cover just the stretches of ribbon that cross rugged ground.
3. **Change the dot colour.** In the dot layer’s **Symbology**, select **SVG Marker**. Beside **Fill color**, open **Data defined override → Edit…**, enter the expression below, then click **OK** and **Apply**. The raster name in the expression should match the name in your Layers panel.

   ```qgis
   CASE
     WHEN raster_value('aso_caldera_ruggedness_mask', 1, $geometry) = 1 THEN '#FF1493'
     ELSE '#FFE6D5'
   END
   ```

### Finish the ribbons

1. In **Symbology → Layer Rendering**, check **Draw effects** and click the yellow star. Enable **Source** and **Inner Glow**. Set **Spread** to **1.0 mm**, **Blur radius** to **0.3 mm**, and **Opacity** to **35%**. Use **Single color**, **Normal** blend mode and **Render and modify**. Aso uses plum (`#633A52`) on the terracotta ribbons and near-black (`#080808`) on the coral overlay.
2. In **Symbology**, use the green **+** to put a **Raster Image Fill** above **Simple Fill**. Aso uses [pink fade](aso_caldera/assets/ink/pink_fade.png) on the base ribbons and [black fade](aso_caldera/assets/ink/black_fade.png) on the overlay. Set **Unit** to **Map Units** and **Width** to **29,300** on both ribbon layers. Check how the texture looks at your intended map scale.
