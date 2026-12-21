# GIS and cartographic terminology

A shared reference for the GIS Style Library. The definitions explain the terms used across the style guides, from preparing geographic data to applying visual effects and exporting finished maps.

## Contents

- [Geographic data](#geographic-data)
- [Coordinates and scale](#coordinates-and-scale)
- [Data processing](#data-processing)
- [Cartographic styling](#cartographic-styling)
- [Textures and artistic effects](#textures-and-artistic-effects)
- [3D and voxel cartography](#3d-and-voxel-cartography)
- [QGIS and file formats](#qgis-and-file-formats)

## Geographic data

| Term | Meaning |
| --- | --- |
| **GIS (Geographic Information System)** | A system for storing, analysing, displaying and managing information linked to geographic locations. |
| **Dataset** | An organised collection of related data, such as a raster file, a vector feature table or a database. |
| **Data source** | The file, database or service from which a GIS retrieves its data. |
| **Spatial data** | Information that includes a geographic location, shape or spatial extent. |
| **Raster** | A grid of cells, each storing a value such as temperature, rainfall, elevation or colour. Together, the cells describe how something varies across an area. |
| **Raster cell (pixel)** | One element of a raster grid, representing a particular area on the ground. |
| **Band** | A set of values across a raster grid. A temperature raster might have one band, while a colour photograph typically has red, green and blue bands. |
| **NoData** | A designated value or mask indicating where raster data is missing or invalid. Zero can be a valid measurement. |
| **Continuous data** | A quantity that can vary throughout an area, such as elevation or temperature. |
| **Categorical data** | Data grouped into distinct classes, such as land-cover types or geological units. |
| **Vector** | Geographic features represented by coordinates as points, lines or polygons. |
| **Point** | A single location, such as a sampling station or city. |
| **Line** | A connected sequence of locations representing a path or linear feature, such as a river or trajectory. |
| **Polygon** | A closed area representing a feature such as an island, administrative region or habitat. Polygons can contain holes or multiple separate parts. |
| **Geometry** | The spatial representation of a feature, including its coordinates and shape. |
| **Feature** | An individual geographic object in a vector layer, together with its associated attributes. |
| **Attribute** | A value associated with a feature, such as its name, population or measured concentration. Attributes are organised into fields in an attribute table. |
| **Attribute table** | A table associated with a vector dataset, typically containing one row per feature and one column per attribute. |
| **Field** | A column in a table that stores a particular kind of information, such as a name, integer or date. |
| **Record** | A row in a table representing a single observation or feature. |
| **Metadata** | Information describing a dataset, including its source, date, CRS, resolution, methods and limitations. |
| **Layer** | A dataset and its display settings within a GIS project. Layers can be stacked to compose a map. |
| **Basemap** | A background providing geographic context, such as coastlines, land, water, roads or terrain. |
| **Remote sensing** | Collecting information from a distance using sensors, commonly on satellites or aircraft. |
| **Digital elevation model (DEM)** | A dataset representing surface elevation, commonly stored as a raster. |

## Coordinates and scale

| Term | Meaning |
| --- | --- |
| **Coordinate** | A numerical position in a specified reference system, such as an X and Y pair or X, Y and Z values. |
| **Latitude and longitude** | Angular coordinates specifying position north or south of the equator and east or west of the prime meridian, respectively. |
| **Coordinate reference system (CRS)** | The system that defines how geographic positions are expressed as coordinates. |
| **Geographic CRS** | A coordinate system expressing locations in angular units, generally latitude and longitude in degrees. |
| **Projected CRS** | A coordinate system that represents the curved Earth on a plane, usually using linear units such as metres. |
| **Datum** | A reference framework for positioning coordinates in relation to the Earth, such as the WGS 84 geodetic datum. |
| **Map projection** | A mathematical method for transforming geographic positions onto a flat surface. Different projections preserve or distort area, shape, distance and direction to varying degrees. |
| **EPSG code** | A numeric identifier for a registered coordinate reference system or other geodetic definition. EPSG:4326, for example, identifies the WGS 84 geographic CRS. |
| **Georeferencing** | Associating an image or dataset with real-world coordinates so that it aligns with other geographic data. |
| **Extent** | The bounds of a dataset or map view, usually expressed as minimum and maximum X and Y coordinates. |
| **Map scale** | The relationship between a distance on the map and the equivalent distance on the ground. At 1:50,000, 1 cm on the map represents 500 m on the ground. |
| **Spatial resolution** | The level of spatial detail in a dataset. In a raster, it commonly refers to the ground dimensions of a cell, such as 30 m × 30 m. |
| **Geodesic** | A shortest path along a specified curved reference surface, such as the Earth’s reference ellipsoid. |
| **DPI (dots per inch)** | The print or export resolution of a map image. A 300 dpi export has more image pixels across a fixed physical page size than a 100 dpi export. |

## Data processing

| Term | Meaning |
| --- | --- |
| **Geoprocessing** | Performing operations on geographic data to produce new data or information, such as clipping, buffering or merging layers. |
| **Spatial analysis** | Using the locations, shapes and relationships of geographic features to investigate a question. |
| **Interpolation** | Estimating values between known measurements or sampled locations. For example, estimates from weather stations can be used to create a temperature surface. |
| **Classification** | Grouping numerical or categorical data into classes for analysis or display. |
| **Class breaks (thresholds)** | Values separating one numerical class from the next, such as 0–10, 10–20 and 20–30 mm of rainfall. |
| **Equal interval** | A classification method that divides the numerical value range into equally sized intervals. |
| **Quantile** | A classification method that aims to place approximately the same number of observations in each class. |
| **Natural breaks (Jenks)** | A classification method that seeks to minimise variation within classes and maximise differences between classes. |
| **Contour line** | A line connecting locations estimated to have the same value, such as a particular elevation. |
| **Contour polygon (isoband)** | An area between two contour levels, representing a range of continuous data values. This is how the watercolour guide converts a numeric raster into editable colour washes. |
| **Contour interval** | The difference in value between successive regularly spaced contour levels. |
| **Polygonisation** | Converting connected raster cells of the same value into vector polygons. Contour polygon generation uses interpolated value boundaries and is a different operation. |
| **Rasterisation** | Converting vector geometry into a raster grid. |
| **Reprojection** | Transforming coordinates into another coordinate reference system. |
| **Resampling** | Estimating values on a new raster grid when changing its resolution, alignment or projection. |
| **Clip** | Restricting data to a specified geographic boundary or area. |
| **Buffer** | A zone extending a specified distance around a point, line or polygon. |
| **Dissolve** | Combining adjacent or overlapping features according to shared attributes or into a single geometry, removing internal boundaries as appropriate. |
| **Intersection** | An overlay operation retaining areas or features where input geometries overlap, generally carrying attributes from both inputs. |
| **Union** | A polygon overlay operation retaining the combined coverage of both inputs and splitting features along their intersecting boundaries. |
| **Merge** | Combining compatible datasets into a single dataset. |
| **Spatial join** | Transferring attributes between layers based on a spatial relationship, such as containment or proximity. |
| **Attribute join** | Linking tables using values shared by a field in each table, such as an area code. |
| **Topology** | The spatial relationships and rules governing features, including connectivity, adjacency, overlaps and gaps. |
| **Geocoding** | Converting addresses or place descriptions into geographic coordinates. |
| **Field calculator** | A GIS tool for creating or updating attribute values using expressions. |
| **Raster calculator** | A tool for deriving new raster values through mathematical expressions applied to existing rasters. |
| **Zonal statistics** | Calculating raster summaries, such as mean elevation or rainfall, within defined geographic zones. |
| **Mask** | A layer, shape or image used to control which areas or pixels are visible or included in an operation. A mask may have hard or partial transparency. |
| **Filter** | A condition selecting which features or values to include or display, such as a particular date or a numerical range. |
| **Synthetic data** | Artificially constructed data used for demonstrations, development or testing. |

## Cartographic styling

| Term | Meaning |
| --- | --- |
| **Cartography** | The practice of designing and creating maps to communicate geographic information. |
| **Thematic map** | A map emphasising a particular topic or variable, such as population density, land cover or climate. |
| **Choropleth map** | A thematic map colouring defined geographic areas according to an attribute, often a rate or proportion. |
| **Heat map** | A map using colour intensity to convey density or concentration, often derived from the distribution of points. |
| **Proportional symbols** | Symbols scaled so that their size represents numerical data, such as circles whose areas correspond to population. |
| **Symbology** | The visual rules used to display data, including colours, markers, lines and fills. |
| **Symbol** | The visual representation of a geographic feature, which may combine several symbol layers. |
| **Symbol layer** | One component of a symbol, such as its solid fill, outline or texture. |
| **Fill** | The colour, pattern or image inside a polygon or other shape. |
| **Stroke (outline)** | A line drawn along the edge of a shape or along a path. |
| **Marker** | A symbol drawn at a point location, such as a dot or triangle. |
| **Colour ramp** | An ordered series or gradient of colours used to represent a range of values. |
| **Graduated symbology** | Displaying numerical values using classes distinguished by colour or symbol size. |
| **Rule-based symbology** | Assigning symbols to features according to conditions written as expressions. |
| **Data-defined override** | A setting driven by a feature's attributes or an expression, such as a marker whose size varies with population. |
| **Opacity** | How much a symbol or layer obscures what is beneath it. A fully opaque layer has 100% opacity. |
| **Blend mode** | The mathematical method used to combine the colours of overlapping images, symbols or layers. |
| **Visual hierarchy** | The relative prominence of map elements, guiding attention towards the most important information. |
| **Label** | Text placed on a map to identify a feature or communicate an attribute value. |
| **Map frame** | The area of a print layout displaying a particular map view, extent and scale. |
| **Legend** | An explanation of what the map's colours, symbols and patterns represent. |
| **Print layout** | The arrangement of map frames, legends, titles, scale bars and other elements on an exportable page. |
| **Inset map** | A smaller map placed alongside the main map, often showing local detail or wider geographic context. |

## Textures and artistic effects

| Term | Meaning |
| --- | --- |
| **Texture** | A visual pattern that adds surface variation, such as paper fibres, pigment deposits or brush marks. |
| **Wash** | A broad, translucent area of colour inspired by diluted watercolour paint. |
| **Pigment** | The colouring material in a paint or ink; in these digital styles, the colour simulating that material. |
| **Granulation** | The uneven distribution of pigment, producing a fine or coarse mottled appearance. |
| **Paper grain** | The visual texture of the paper surface beneath or within a painted area. |
| **Stipple** | A pattern of individual dots used to create texture, shading or visual density. |
| **Brush stroke** | A mark with variations in width, texture or opacity that resembles a brush applied to paper. |
| **Ink wash** | A translucent ink effect that uses varied tone and opacity to suggest ink diluted with water. |
| **Wet-on-wet** | A painting technique in which pigment spreads into a wet area, producing soft transitions between colours. |
| **Raster image fill** | A polygon symbol layer that fills part of a symbol with an image or repeated texture. |
| **Draw effect** | A visual effect applied during rendering, such as blur, glow or shadow, while the source data stays intact. |
| **Blur (feathering)** | Softening the hard visual edge of a symbol or area so that colour fades into its surroundings. |
| **Hillshade** | Shading derived from terrain to simulate illumination and apparent relief. |

## 3D and voxel cartography

| Term | Meaning |
| --- | --- |
| **Voxel** | A volume element, usually a cell in a three-dimensional grid. A voxel represents a small volume and can store a value. |
| **Voxel grid** | A regular three-dimensional arrangement of cells used to represent volumes or construct block-based visualisations. |
| **Extrusion** | Extending a two-dimensional feature vertically to create a three-dimensional shape. Height can represent elevation or another attribute. |
| **3D mesh** | A surface formed from connected vertices, edges and faces, used to represent terrain or other three-dimensional objects. |
| **Point cloud** | A collection of points with three-dimensional coordinates, often derived from laser scanning or photogrammetry. |
| **Isometric view** | A form of axonometric projection in which the three coordinate axes are equally foreshortened, commonly used for block-like cartographic illustrations. |

## QGIS and file formats

| Term | Meaning |
| --- | --- |
| **QGIS** | Free and open-source GIS software used to view, process, analyse and style geographic data. |
| **Processing Toolbox** | QGIS's catalogue of geospatial analysis and data conversion tools. |
| **GDAL (Geospatial Data Abstraction Library)** | An open-source library for reading, writing and processing geographic raster and vector formats. Some QGIS processing algorithms use GDAL. |
| **GeoTIFF (`.tif`, `.tiff`)** | A TIFF image format with geographic reference information, commonly used for numeric raster data and georeferenced imagery. |
| **GeoPackage (`.gpkg`)** | A SQLite-based geographic data container that can store multiple vector layers and raster tiles. |
| **GeoJSON (`.geojson`)** | A text-based format for exchanging geographic vector geometry and its attributes. |
| **Shapefile (`.shp`)** | A vector data format consisting of several related files that together store geometry and attributes. |
| **WMS (Web Map Service)** | An online map service providing rendered map images. |
| **WMTS (Web Map Tile Service)** | An online service providing pre-rendered map tiles at defined scales. |
| **WFS (Web Feature Service)** | An online service providing geographic vector features and their attributes. |
| **QGIS layer style (`.qml`)** | A file storing QGIS layer symbology and other selected layer settings. It can be loaded onto compatible data layers. |
| **QGIS project (`.qgz`, `.qgs`)** | A saved project containing layer references, styles, map settings and layouts. A QGZ is the compressed project format. |
| **QGIS layout template (`.qpt`)** | A file storing a print layout that can be imported into another QGIS project. |
| **PNG (`.png`)** | A lossless raster image format supporting transparency, useful for paper textures, pigment masks and map exports. |
| **SVG (`.svg`)** | A scalable vector graphics format, useful for symbols and graphical elements that must remain sharp at different sizes. |

