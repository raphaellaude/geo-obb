# geo-obb: Geographic Oriented Bounding Boxes

[![CI](https://github.com/raphaellaude/geo-obb/actions/workflows/ci.yml/badge.svg)](https://github.com/raphaellaude/geo-obb/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/geoobb)](https://pypi.org/project/geoobb/)

A lightweight set of utilities for calculating oriented bounding boxes for
[shapely](https://shapely.readthedocs.io/) geometries.

Note: I didn't know about shapely's `minimum_rotated_rectangle` when I first authored this repo.
You may want to use their native implementation, which uses GEOS's implementation. Based on some
quick benching, the Shapely implementation is at least 30x faster. That implementation is also
guaranteed to be a minimum-area rotated rectangle; this implementation does not provide the
same guarantee.

## Installation

```bash
pip install geoobb
# or
uv add geoobb
```

## Usage

```python
import numpy as np
from shapely import affinity
from shapely.geometry import Polygon

from geoobb import (
    geom_to_unique_array,
    obb_angle,
    obb_dimensions,
    oriented_bounding_box,
    polygon_from_obb,
)

parcel = affinity.rotate(Polygon([(0, 0), (30, 0), (30, 10), (0, 10)]), 30)

obb = oriented_bounding_box(geom_to_unique_array(parcel))  # (4, 2) array of corners
obb_dimensions(obb)  # array([30., 10.])  -> [length, width]
np.degrees(obb_angle(obb))  # -150.0 (direction of the long edge; equivalent to 30° mod 180°)
polygon_from_obb(obb)  # shapely Polygon of the box
```

It works on a `geopandas.GeoSeries` with `.map`:

```python
obbs = gdf.geometry.map(geom_to_unique_array).map(oriented_bounding_box)
dims = obbs.map(obb_dimensions)
```

### API

| Function | Description |
| --- | --- |
| `geom_to_unique_array(geom)` | Unique exterior vertices of a geometry as an `(n, 2)` array |
| `geom_to_array(geom, omit_last=True)` | Exterior vertices of a geometry (polygon holes are ignored) |
| `oriented_bounding_box(pts)` | Corners of the OBB, counter-clockwise, first edge along the major axis |
| `obb_dimensions(obb)` | `[length, width]` of an OBB |
| `obb_angle(obb)` | Angle of the OBB's long edge, in radians |
| `polygon_from_obb(obb)` | The OBB as a shapely `Polygon` |
| `pca_eigenvectors(pts)` | Principal axes (a `2×2` rotation matrix, major axis first) |

## Applications

Some notes on what OBBs are useful for (see [`examples/`](examples)):

- Quickly assessing parcel dimensions - yes
- Determining the relationship to the street - maybe better? Would be interesting
- For analyzing the rotational correlation of geographic features - yes
- As a measure of compactness - no not really because the OBBs fit so snugly
- As a measure of longness - yes though what this is useful for dunno
- Improving the speed of spatial operations by reducing the false positive rate of rtree comparisons - yes but not worth the computational work to get to that point
- Classifying urban grid networks - yes
  - Which could be useful as a unit of analysis?
  - Or in identifying corridors that split communities?
  - Could look at the local spatial autocorrelation / homogeneity or heterogeneity of obb orientations to identify the "grid-y-ness" of areas as a measure of urban-ness
    - Perhaps this last application could be used to identify areas of development or track development intensity over time

## Development

This project uses [uv](https://docs.astral.sh/uv/).

```bash
uv sync                          # create .venv with dev dependencies
uv run pytest                    # run the tests
uv run ruff check . && uv run ruff format .

uv sync --group examples         # extra dependencies for the notebooks
uv run --group examples --with jupyterlab jupyter lab examples/
```

### Releasing

1. Bump `version` in `pyproject.toml` and update the [`CHANGELOG.md`](CHANGELOG.md).
2. Merge to `main`, then create a GitHub release with a `vX.Y.Z` tag. The `Publish to PyPI` workflow builds and uploads the package.
