# Continuum V2 · Mapped slopes

Open the [Aso Caldera QGZ](aso_caldera/continuum_aso_caldera_mapped_slopes_v2.qgz) in QGIS 4.4 to see the finished layers together. Keep the Continuum folder intact so the project can find its data and assets.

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

Larger dots show higher elevation. The ribbons follow contours at 200 m intervals inside the rim and 100 m on the outer slopes. Yellow or ochre dots and a contrasting fill mark rugged terrain on both sides of the rim.

## Layers in the Aso project

The visible layers are listed from top to bottom. Their files are in `aso_caldera/data/v2/` unless noted.

| Layer | Source | What it does |
|---|---|---|
| Rim line | `rim_line` in `aso_caldera_inner_mesh_zones.gpkg` | Outlines the interpreted rim in teal. |
| Interior elevation dots | `interior_dots_repacked.gpkg` | Sizes SVG dots by elevation and colours them white or yellow. |
| Outer elevation dots | `outer_dots.gpkg` | Extends elevation dots onto the slopes in near-black or ochre. |
| Slope ribbons · 100 m | `slope_contours` in `aso_caldera_slope_contours.gpkg` | Draws green contours on the outer slopes using **Darken**. |
| Interior ribbons · 200 m | `organic_ribbons` in `aso_caldera_inner_mesh_zones.gpkg` | Draws light teal contours inside the basin using **Screen**. |
| Ruggedness fill inside and outside | `ruggedness_inside` and `ruggedness_outside` in `aso_caldera_ruggedness_fill.gpkg` | Styles the same ruggedness cutoff on either side of the rim. |
| Caldera basin | `caldera_zone` in `aso_caldera_inner_mesh_zones.gpkg` | Gives the basin an olive fill and defines the split for the ruggedness patches. |
| Background Colour | `aso_caldera/data/aso_caldera_extent.gpkg` | Gives the map its cream background. |

The DEMs and ruggedness raster are also loaded. You can leave them hidden. The dot colour expressions still need the ruggedness raster in the project.

## Use the styles on your own map

- Reuse the [dot QML](styles/elevation_dots.qml) and the SVGs in `assets/dots/`. Use the [dot preset](presets/README.md) to create points from your DEM with `svg_width_m`, `svg_variant` and `rotation_deg`. Keep `assets/dots/` beside your project or one folder above it.
- Reuse the [ribbon QML](styles/organic_ribbons.qml) and the ink textures in `aso_caldera/assets/ink/`. Generate ribbon polygons from your own DEM or contour lines with the [ribbon preset](presets/README.md). Choose the contour intervals that work at your map scale.
- Prepare a polygon and outline for the area you want to distinguish from its surroundings, plus a background polygon for the map extent. Generate a ruggedness raster from your DEM. Split its qualifying patches at the boundary so you can style each side independently.

With your layer selected, open **Layer → Layer Properties… → Symbology**. Choose **Styles → Load Style → From File**, select the QML with **…**, and click **Load Style**.

## Reproduce the terrain encoding

### Build a mask from your data

Follow the [shared mask steps in Version 1](README-v1.md#build-a-mask-from-your-data) through **Dissolve**. Start with the full map extent. In Aso, the qualifying cells have ruggedness of 20 m or higher. You can also inspect the prepared `ruggedness_mask` layer in `aso_caldera/data/v2/aso_caldera_ruggedness_mesh.gpkg`.

For the Aso interior dot repack, the placement obstacles are the area outside the rim and the interior ribbon polygons, buffered by 20 m. The [preset guide](presets/README.md) gives the sizing and packing settings. Keep 45 m clear around those obstacles and 25 m between dots. Run the interior repack without prior-point seeding or a palette seam constraint.

### Apply the ruggedness treatment

1. **Save the inside patches.** In the **Processing Toolbox**, open **Vector overlay → Clip**. Set **Input layer** to the full dissolved patches and **Overlay layer** to the basin polygon (`caldera_zone` in Aso). Beside **Clipped**, click **…** to save the result and click **Run**. This makes the inside fill.
2. **Save the outside patches.** Open **Vector overlay → Difference**. Use the same full dissolved patches as **Input layer** and the same basin as **Overlay layer**. Save the output and click **Run**. This keeps the part outside the rim. Both outputs together cover the original cutoff footprint. [QGIS 4.4 vector overlay tools](https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoroverlay.html#difference)
3. **Style each side.** Place both outputs above **Caldera basin** and below the ribbons and dots. On both, set **Simple Fill** to `#342C20` with **Stroke style → No Line**. Under **Layer Rendering**, set the layer **Blending mode** to **Normal** inside and **Soft Light** outside. The different blend modes let the same colour work on both backgrounds.
4. **Change the dot colours.** In **SVG Marker**, open **Data defined override → Edit…** beside **Fill color**. Use the expression below for **Interior elevation dots**. For **Outer elevation dots**, use `'#9E8300'` after `THEN` and `'#080814'` after `ELSE`. Click **OK**, then **Apply**. The expression samples the ruggedness raster at each dot centre.

   ```qgis
   CASE
     WHEN raster_value('aso_caldera_ruggedness', 1, $geometry) >= 20 THEN '#CABB48'
     ELSE '#FFFFFF'
   END
   ```

### Finish the ribbons

1. Apply the ribbon QML to both ribbon layers. In **Simple Fill**, set **Stroke style** to **No Line**. Use `#688645` outside and `#8BD5C8` inside. Under **Layer Rendering**, set the layer **Blending mode** to **Darken** outside and **Screen** inside.
2. Follow [Finish the ribbons in Version 1](README-v1.md#finish-the-ribbons) for the shared **Inner Glow** and **Raster Image Fill** setup. Use muted teal (`#597F82`) and [monochrome ink](aso_caldera/assets/ink/ink_fade_monochrome.png) outside. Use teal (`#63AEA5`) and [black fade](aso_caldera/assets/ink/black_fade.png) inside. Aso uses the same **29,300 Map Units** texture width on both layers.
