# Continuum: A Kusama-Inspired GIS Style Library

## Contents

- [CONCEPT](#concept)
- [THE EXPERIMENT](#the-experiment-mapping-terrain-through-the-use-of-organic-dots-ribbons-and-mesh)
- [Folder structure](#folder-structure)
- [When to use this style](#when-to-use-this-style)
- [Use the library](#use-the-library)
- [Validate the Aso maps](#validate-the-aso-maps)

## CONCEPT

How would the world look if we brought Yayoi Kusama’s signature use of pattern and repetition into cartography? Continuum is a GIS style library that tries to illustrate that by expressing geographical information through increasingly dense, repetitive patterns. I experimented with having the patterns gradually transition from recognisable topography into overwhelming abstraction, without a distinct boundary between the two. As the patterns accumulate, the landscape becomes an intricate artwork. The geographical information remains embedded within it, but interpreting it becomes less immediate.

The idea combines the literary imagination of Jorge Luis Borges’s [On Exactitude in Science](https://en.wikipedia.org/wiki/On_Exactitude_in_Science) with the visual language of Yayoi Kusama. Borges imagined a map so detailed it was as big as the land it showed. Kusama’s *Infinity Nets* repeat the same shapes in patterns that seem to stretch into infinity, while her pumpkin works show how changes in the size, spacing, density and arrangement of repeated elements can create gradation. [Yayoi Kusama](https://en.wikipedia.org/wiki/Yayoi_Kusama)

***At what point does a map cease to communicate geography and become art?***

I talk a little more on the concept and artistic inspiration in my github pages here: [Continuum: A Kusama-Inspired GIS Style Library](https://outlieraud.github.io/post.html?cat=stories&id=05_continuum).

## THE EXPERIMENT: Mapping terrain through the use of organic dots, ribbons and mesh.

**Study area: Aso Caldera, Kumamoto, Japan.**\
Dot size shows elevation, ribbon spacing shows how steeply the terrain rises, and colour marks rugged areas.

I started with two terrain variables in one dot pattern. Dot size represented elevation, and row spacing represented slope. In the finished maps, I kept elevation in the dots, used contour ribbons to show slope, and added colour to mark rugged terrain.

The challenge was to give each variable room to show through the same pattern without excessive overlap.

### The Two Maps

***In both Aso Caldera maps, dot size shows elevation, ribbons trace the contours, and colour marks rugged terrain. The challenge was to let detail build without overwhelming the viewer. I explored two variations to see how the same styles could serve two goals: drawing the eye into the caldera and showing how it sits within the surrounding terrain.***

**Version 1** highlights the caldera, framing it within a decorative pink on near black infinity mesh which automatically draws the eye towards the basin. Inside the caldera rim, elevation dots and contour ribbons drawn at 200 m elevation intervals trace the terrain. Pale peach dots sit on a plum basin fill, while pink dots on dark teal mark rugged terrain.

**Version 2** takes a wider view of the caldera and its surrounding slopes. Elevation dots extend beyond the rim, with contour ribbons drawn at 100 m intervals on the outer slopes and 200 m intervals inside the rim. Yellow and ochre dots, together with a contrasting fill, mark rugged terrain on both sides of the rim.


![Aso Caldera](aso_caldera/Continuum_AsoCaldera.jpg)

Dot elevations were checked against the 100 m DEM at each final point. The caldera outline is an **approximate rim interpreted from the 100 m DEM**. It was traced by eye, smoothed, and closed at the western outlet as a design choice. Its positional accuracy has not been checked against an independent geologic boundary.

The Aso example uses the Geospatial Information Authority of Japan’s DEM10B elevation tiles. The included elevation grids were made by decoding, mosaicking and reprojecting those tiles to WGS 84 / UTM zone 52N. The 100 m grid is used for terrain encoding and validation. [GSI elevation tiles](https://maps.gsi.go.jp/development/ichiran.html#dem) · [GSI terms of use](https://www.gsi.go.jp/ENGLISH/page_e30286.html)

## Folder structure

```text
continuum/
├── assets/dots/   Organic SVG markers
├── presets/       Reusable GIS scripts and instructions
├── styles/        QGIS layer styles
└── aso_caldera/   Working QGZ, source and derived data, approved exports
    └── validation/  Terrain data checks
```

## When to use this style

Continuum seems to work well in giving the reader a general view of the terrain. The dots, ribbons, and colours help them see where the land rises, steepens, or becomes more rugged. However, the style appears less suited to detailed terrain analysis because it shows broad patterns rather than exact elevations, slope angles, and ruggedness values, which are hard to read.

## Use the library

- [Version 1 mapping guide](README-v1.md)
- [Version 2 mapping guide](README-v2.md)
- [Presets](presets/README.md) explains how to generate terrain layers for another landscape.

Apply the QGIS styles directly when your layers have the required fields. Run the presets when you need to prepare new layers from a DEM.

## Validate the Aso maps

Want to see how closely the maps follow the terrain data? Run the [validation script](aso_caldera/validation/validate_terrain.py) from the Continuum folder.

```bash
uv run --with shapely python aso_caldera/validation/validate_terrain.py
```

It checks the elevation, size and ruggedness colour of every dot in both maps. It also checks the Version 2 ruggedness fills against the raster cells with values of 20 or higher, reporting any missing or extra area. The latest run found zero mismatches across 24,751 dots and zero missing or extra fill area.

The script uses the source rasters as its reference. Contours, the interpreted rim and the print layouts are reviewed separately.
